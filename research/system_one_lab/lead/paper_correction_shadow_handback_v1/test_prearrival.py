import importlib.util,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest import mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("og_shadow_handback_control_v1",D/"read.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def cli(*args):
    return json.loads(subprocess.check_output([sys.executable,"-I","-B",str(D/"read.py"),*args]))
class Prearrival(unittest.TestCase):
    def test_real_old_source_is_only_an_old_original(self):
        v=cli("prior-original-only");d=v["original_at_cut"]
        self.assertEqual((d["original_units"],d["source_event_seq"],d["cut"]["seq"]),(40,1,3))
        for k in ("replacement_at_cut","updated_order_total","position","buying_power","cash_change","venue_state"):
            self.assertIsNone(v[k])
        self.assertEqual(v["action"],"none")
    def test_wrong_book_head_or_order_get_no_facts_before_any_read(self):
        for kw in ({"expected_scope":"another-patron"},{"expected_original":"different-file"},{"expected_cut":"different-cut"}):
            with mock.patch.object(m,"old_control",side_effect=AssertionError("must not open file")):
                self.assertEqual(m.read("prior-original-only",**kw),m.blank())
    def test_input_label_is_not_a_revision(self):
        self.assertEqual(cli("approved-correction-38"),m.blank())
        self.assertNotIn("approved-correction-38",json.dumps(cli("approved-correction-38")))
    def test_changed_previously_pinned_wire_does_not_revive_unsupported_history(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);(d/"MANIFEST.sha256").write_bytes((m.OLD/"MANIFEST.sha256").read_bytes())
            doc=json.loads((m.OLD/"direct-original.json").read_bytes())
            doc["replacement"]={"authority":"unsupported-written-label"}
            (d/"direct-original.json").write_text(json.dumps(doc))
            with mock.patch.object(m,"OLD",d):
                self.assertEqual(m.read("prior-original-only"),m.blank())
if __name__=="__main__":unittest.main()
