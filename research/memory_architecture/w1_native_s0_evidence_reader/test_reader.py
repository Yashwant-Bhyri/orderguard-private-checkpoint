import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest
from reader import FROZEN_PIN, safe, sha

HERE=Path(__file__).resolve().parent
class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="s0-tamper-control-");self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/"export";shutil.copytree(HERE/"frozen",self.root);self.pin=FROZEN_PIN
    def get(self):return safe(self.root,self.pin)
    def change_manifest(self,f):
        dest=self.root/"manifest.json";m=json.loads(dest.read_bytes());f(m)
        b=(json.dumps(m,sort_keys=True,indent=2)+"\n").encode();dest.write_bytes(b);self.pin=sha(b)
    def mutate_db(self,sql):
        f=self.root/"scope-a.closed.sqlite"
        # Mutate only a disposable in-memory negative control, then use SQLite backup
        # to produce a fresh closed single-file export, never strip a live WAL.
        src=sqlite3.connect(f.as_uri()+"?mode=ro&immutable=1",uri=True)
        db=sqlite3.connect(":memory:");src.backup(db);src.close();db.executescript(sql);db.commit()
        new=f.with_name("negative-control.new");dst=sqlite3.connect(new);db.backup(dst);dst.close();db.close()
        new.replace(f);self.change_manifest(lambda m:m["books"]["A"].update(snapshot_sha256=sha(f.read_bytes())))
    def test_control_real_native_export(self):
        r=self.get();self.assertEqual(r["result"],"READ_OK")
        a=r["books"]["A"];b=r["books"]["B"];ao=a["orders"][0];bo=b["orders"][0]
        self.assertEqual((ao["client_order_id"],ao["historical_admission_event"]["type"],ao["current_row_state"]),("O1","held","cancelled"))
        self.assertEqual(ao["original_observation"]["decision"],"held")
        self.assertFalse(ao["original_observation"]["ledgerEffect_returned"])
        self.assertFalse(ao["original_observation"]["original_receipt_proved"])
        self.assertEqual((a['recorded_native_order_rows'],ao['recorded_notional_cents'],a['current_held_notional_cents']),(1,60000,0))
        self.assertEqual((bo['client_order_id'],bo['current_row_state'],bo['recorded_notional_cents']),('O1','filled',40000))
    def test_no_external_economics_or_promoted_fields(self):
        r=self.get();self.assertIsNone(r["external_economic_effect_count"])
        self.assertEqual(set(r["native_v2_fields"].values()),{"NOT_REPRESENTED"})
        for v in r["books"].values():
            for o in v["orders"]:self.assertEqual(o["recorded_reference_price"],100);self.assertEqual(o["quote_freshness"],"NOT_REPRESENTED")
    def test_snapshot_not_supplied_is_null_not_zero(self):
        self.change_manifest(lambda m:m["books"]["A"].update(snapshot_sha256=None))
        r=self.get();self.assertEqual(r["result"],"INCOMPLETE_EVIDENCE");self.assertIsNone(r["books"]["A"]["recorded_native_order_rows"])
        self.assertIsNone(r["books"]["A"]["current_held_notional_cents"])
    def test_archive_not_supplied_event_is_not_receipt(self):
        self.change_manifest(lambda m:m.update(archive_sha256=None));o=self.get()["books"]["A"]["orders"][0]
        self.assertEqual(o["original_observation"]["state"],"ARCHIVE_NOT_SUPPLIED")
        self.assertIsNone(o["original_observation"]["response"]);self.assertEqual(o["historical_admission_event"]["type"],"held")
    def test_declared_missing_is_failure_not_zero(self):
        (self.root/"scope-a.closed.sqlite").unlink()
        r=self.get();self.assertEqual(r["result"],"REJECTED");self.assertIsNone(r["recorded_native_order_rows"])
    def test_bad_manifest_pin(self):
        self.pin="0"*64;self.assertEqual(self.get()["reason"],"digest_mismatch")
    def test_corruption_before_sql(self):
        (self.root/"scope-a.closed.sqlite").write_bytes(b"not sqlite");self.assertEqual(self.get()["reason"],"digest_mismatch")
    def test_unrecognized_schema_even_with_new_pin(self):
        self.mutate_db("create table v2_guess(quote_fresh boolean)");self.assertEqual(self.get()["reason"],"unrecognized_native_schema")
    def test_unrecognized_schema_meta(self):
        self.mutate_db("update meta set v='2' where k='schema'");self.assertEqual(self.get()["reason"],"unrecognized_native_schema")
    def test_rehashed_wrong_scope_is_not_independent(self):
        f=self.root/"scope-a.closed.sqlite";shutil.copyfile(self.root/"scope-b.closed.sqlite",f)
        self.change_manifest(lambda m:m["books"]["A"].update(snapshot_sha256=sha(f.read_bytes())))
        self.assertEqual(self.get()["reason"],"wrong_scoped_snapshot")
    def test_changed_status_with_unchanged_events(self):
        self.mutate_db("update orders set status='held'");self.assertEqual(self.get()["reason"],"current_state_disagrees_with_events")
    def test_broken_event_chain(self):
        self.mutate_db("update events set hash=substr(hash,2)||'0' where seq=1");self.assertEqual(self.get()["reason"],"event_chain_mismatch")
    def test_untrusted_original_capture_not_current_row(self):
        f=self.root/"observations.json";j=json.loads(f.read_bytes());j["observations"]["native_seed"]["decisions"]["held"]["decision"]="filled"
        f.write_text(json.dumps(j));self.change_manifest(lambda m:m.update(archive_sha256=sha(f.read_bytes())))
        self.assertEqual(self.get()["reason"],"capture_and_scoped_origin_disagree")
    def test_actual_measured_zero_requires_known_scoped_snapshot(self):
        # Deliberately altered synthetic copy only. A known empty table is a measurable local zero.
        self.mutate_db("delete from events; delete from orders; delete from meta where k='revoked_seq';")
        self.change_manifest(lambda m:m.update(archive_sha256=None));a=self.get()["books"]["A"];self.assertEqual(a["recorded_native_order_rows"],0)
        self.assertEqual(a["current_held_order_rows"],0);self.assertEqual(a["snapshot_evidence"],"OBSERVED_CLOSED_COPY")
        self.assertIsNone(self.get()["external_economic_effect_count"])
    def test_native_pre_revoke_held_control_not_free(self):
        # Construction is an explicitly manufactured state control, not an earlier archived DB.
        self.mutate_db("delete from events where seq=2; delete from meta where k='revoked_seq'; update orders set status='held';")
        self.assertEqual(self.get()["books"]["A"]["current_held_notional_cents"],60000)
    def test_even_an_empty_sidecar_blocks_sqlite(self):
        (self.root/"scope-a.closed.sqlite-wal").touch();self.assertEqual(self.get()["reason"],"sidecar_present_not_a_closed_export")
    def test_no_writes_or_sidecars_in_export(self):
        before={x.name:sha(x.read_bytes()) for x in self.root.iterdir()};self.get()
        self.assertEqual({x.name:sha(x.read_bytes()) for x in self.root.iterdir()},before)
    def test_symlink_rejected(self):
        f=self.root/"scope-a.closed.sqlite";f.unlink();f.symlink_to("scope-b.closed.sqlite");self.assertEqual(self.get()["result"],"REJECTED")
    def test_paths_cannot_be_supplied_in_manifest(self):
        self.change_manifest(lambda m:m["books"]["A"].update(path="../../another.db"))
        self.assertEqual(self.get()["reason"],"unrecognized_manifest_or_shape")
if __name__=="__main__":unittest.main()
