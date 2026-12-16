"""Author smoke tests: all cases invoke the CLI in freshly disposable roots."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def wire(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


class TestReceiver(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.addCleanup(self.root.cleanup)
        self.tmp = Path(self.root.name)
        scope = {"tenant": "terrarium", "book": "north", "generation": "2026"}
        cut = {"scope": scope, "committed_seq": 17, "head_sha256": "a" * 64, "effective_tick": 51}
        entries = [
            {"seq": 15, "claim_key": "humidity", "arrival_id": "r15", "producer": "grower",
             "kind": "revision", "source_text": "向北: 47 lux."},
            {"seq": 17, "claim_key": "calibration", "arrival_id": "r17", "producer": "grower",
             "kind": "decision", "source_text": "check northern sensor."},
        ]
        rows = []
        slices = ["47 lux", "northern sensor"]
        for source, quote in zip(entries, slices):
            one = {k: v for k, v in source.items() if k != "source_text"}
            orig = source["source_text"].encode()
            part = quote.encode()
            start = orig.index(part)
            one.update(source_sha256=sha(orig), quote=quote, start=start,
                       end=start + len(part), span_sha256=sha(part))
            rows.append(one)
        receipt = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED",
                   "authorizes_action": False, "cut": cut, "roots": ["calibration"],
                   "required": rows, "optional": [], "optional_truncated": False}
        receipt["receipt_sha256"] = sha(wire(receipt))
        self.enroll = {"schema": "og.single-review.enrollment/v1", "scope": scope, "issuer": "custodian",
                       "review": "calibration", "job_id": "new-job", "notice_id": "c" * 64,
                       "current_cut": cut, "receipt_sha256": receipt["receipt_sha256"], "required": entries}
        self.available = {"status": "VERIFIED_PICKUP", "job_id": "new-job", "notice_id": "c" * 64,
                          "job_status": "pending", "authorizes_action": False, "current_cut": cut,
                          "current_proof": receipt, "changed_source": copy.deepcopy(rows[0]),
                          "historical_completion": {"status": "historical",
                                                    "receipt": {"forbidden": "never show 91 lux"}}}
        self.unavailable = {**{k: self.available[k] for k in (
            "job_id", "notice_id", "job_status", "authorizes_action")},
            "status": "CURRENT_EVIDENCE_UNAVAILABLE", "message": "current evidence unavailable"}
        self.obs = {"schema": "og.single-review.observation/v1", "issuer": "custodian", "run_id": "r1",
                    "observed_scope": copy.deepcopy(scope), "fresh_cut": copy.deepcopy(cut)}

    def cli(self, packet, *, obs=None, enroll=None, supplied_raw=None, bad_observation_pin=False):
        eraw = wire(self.enroll if enroll is None else enroll)
        raw = wire(packet) + b"\n"
        observed = {**(self.obs if obs is None else obs), "pickup_wire_sha256": sha(raw),
                    "enrollment_sha256": sha(eraw)}
        oraw = wire(observed)
        epath, opath = self.tmp / "e", self.tmp / "o"
        epath.write_bytes(eraw)
        opath.write_bytes(oraw)
        p = subprocess.run(
            [sys.executable, "-B", "-m", "research.offline_single_review_receiver.receive", "--run-id", "r1",
             "--enrollment", str(epath), "--enrollment-sha256", sha(eraw),
             "--observation", str(opath), "--observation-sha256", sha(b"x") if bad_observation_pin else sha(oraw)],
            input=raw if supplied_raw is None else supplied_raw, capture_output=True, timeout=5, check=False)
        self.assertEqual((epath.read_bytes(), opath.read_bytes()), (eraw, oraw))
        self.assertEqual(p.stderr, b"")
        self.assertNotIn(b"91 lux", p.stdout)
        out = json.loads(p.stdout)
        self.assertFalse(out["authorizes_action"])
        self.assertTrue(out["evidence_only"])
        return p.returncode, out

    def test_same_enrollment_derives_two_outcomes(self):
        rc, view = self.cli(self.available)
        self.assertEqual((rc, view["status"]), (0, "VERIFIED_CURRENT"))
        self.assertEqual([r["quote"] for r in view["required"]], ["47 lux", "northern sensor"])
        self.assertEqual(view["observed_pickup_sha256"], sha(wire(self.available) + b"\n"))
        rc, view = self.cli(self.unavailable)
        self.assertEqual((rc, view["status"]), (0, "CURRENT_EVIDENCE_UNAVAILABLE"))
        self.assertNotIn("required", view)
        self.assertNotIn("current_cut", view)

    def test_later_same_scope_cut_cannot_revive_obsolete_evidence(self):
        late = copy.deepcopy(self.obs)
        late["fresh_cut"].update(committed_seq=18, head_sha256="d" * 64)
        rc, view = self.cli(self.available, obs=late)
        self.assertEqual((rc, view["status"]), (0, "CURRENT_EVIDENCE_UNAVAILABLE"))
        self.assertNotIn("required", view)

    def test_foreign_only_from_trusted_observation(self):
        foreign = {**self.obs, "observed_scope": {**self.obs["observed_scope"], "book": "west"},
                   "fresh_cut": None}
        rc, view = self.cli(self.available, obs=foreign)
        self.assertEqual((rc, view["status"]), (0, "FOREIGN_SCOPE"))
        self.assertEqual(set(view), {"schema", "status", "evidence_only", "authorizes_action"})
        rc, view = self.cli(self.available, obs=foreign, bad_observation_pin=True)
        self.assertEqual((rc, view["status"]), (2, "WITHHELD_UNVERIFIED"))

    def test_wrong_run_or_unobserved_wire_is_unverified(self):
        for choice in ({"obs": {**self.obs, "run_id": "old"}},
                       {"supplied_raw": wire(self.unavailable) + b"\n"}):
            rc, view = self.cli(self.available, **choice)
            self.assertEqual((rc, view["status"]), (2, "WITHHELD_UNVERIFIED"))
            self.assertNotIn("job_id", view)

    def test_resealed_changed_evidence_or_job_does_not_bind(self):
        forged = copy.deepcopy(self.available)
        forged["current_proof"]["required"][0]["quote"] = "91 lux"
        forged["current_proof"].pop("receipt_sha256")
        forged["current_proof"]["receipt_sha256"] = sha(wire(forged["current_proof"]))
        wrong_job = {**self.available, "job_id": "unbound"}
        for packet in (forged, wrong_job):
            rc, view = self.cli(packet)
            self.assertEqual((rc, view["status"]), (2, "WITHHELD_UNVERIFIED"))

    def test_required_source_bytes_must_match_even_with_known_receipt(self):
        enrollment = copy.deepcopy(self.enroll)
        enrollment["required"][0]["source_text"] = "向北: 15 lux."
        rc, view = self.cli(self.available, enroll=enrollment)
        self.assertEqual((rc, view["status"]), (2, "WITHHELD_UNVERIFIED"))

    def test_expected_status_or_future_wire_not_accepted_in_enrollment(self):
        for extra in ({"status": "VERIFIED_CURRENT"}, {"wire_sha256": sha(wire(self.available))}):
            rc, view = self.cli(self.available, enroll={**self.enroll, **extra})
            self.assertEqual((rc, view["status"]), (2, "WITHHELD_UNVERIFIED"))


if __name__ == "__main__":
    unittest.main()
