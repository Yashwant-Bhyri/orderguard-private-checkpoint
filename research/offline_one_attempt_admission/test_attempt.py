"""Disposable fictional fixtures, fake callbacks and two deliberate process losses."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import hmac
import json
import multiprocessing
import os
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from . import attempt as a

TICK = 19
TRUST = a.Trust("inert-issuer", b"A"*32, b"B"*32, b"C"*32)


def freeze(schema, value, key, *, noncanonical=False):
    full = {"schema": schema, **value}
    raw = json.dumps(full).encode() if noncanonical else a.canonical(full)
    return a.Sealed(raw, hmac.new(key, schema.encode() + b"\0" + raw, hashlib.sha256).hexdigest())


def pin(label):
    return hashlib.sha256(label.encode()).hexdigest()


def decision(path, **changes):
    return {"issuer": TRUST.issuer, "decision_id": "inert-run-decision-17", "kind": "RUN",
            "valid_from": 12, "valid_until": 24, "store_path_sha256": pin(str(path)),
            "slots": [{"slot": slot, "run_id": "inert-" + slot,
                       **{field: pin(slot + "/" + field) for field in a.BINDINGS - {"run_id"}}}
                      for slot in a.ORDER], **changes}


def approved(path, **changes):
    noncanonical = changes.pop("noncanonical", False)
    return freeze(a.APPROVAL, decision(path, **changes), TRUST.approval_key, noncanonical=noncanonical)


def request(signed, slot):
    obj = json.loads(signed.raw)
    c = obj["slots"][a.ORDER.index(slot)]
    return {k: c[k] for k in a.BINDINGS} | {"packet_sha256": a.digest(signed.raw)}


def control(signed, *, tick=TICK, revoked=False):
    obj = json.loads(signed.raw)
    return freeze(a.CONTROL, {"issuer": obj["issuer"], "decision_id": obj["decision_id"],
                             "packet_sha256": a.digest(signed.raw), "tick": tick, "revoked": revoked},
                  TRUST.control_key)


def witness(signed, slot, nonce, kind, finding, **changes):
    obj = json.loads(signed.raw)
    return freeze(a.EVIDENCE, {"issuer": obj["issuer"], "decision_id": obj["decision_id"],
                              "packet_sha256": a.digest(signed.raw), "slot": slot, "attempt_nonce": nonce,
                              "run_id": request(signed, slot)["run_id"], "kind": kind, "finding": finding,
                              "receipt_sha256": pin("fake/observer/" + slot + "/" + kind), **changes},
                  TRUST.evidence_key)


def invoke(state, signed, hook, *, slot="healthy", tick=TICK, decision_control=None, requested=None):
    return a.attempt(state, signed, TRUST, control(signed) if decision_control is None else decision_control,
                     tick, slot, request(signed, slot) if requested is None else requested, hook)


def process_loss(state, signed, stage, marker):
    def fake():
        if stage == "before":
            # If called before the expected boundary this is the wrong exit.
            os._exit(74)
        with open(marker, "xb") as f:
            f.write(b"inert-dispatch-invoked\n")
            f.flush()
            os.fsync(f.fileno())
        os._exit(72)

    if stage == "before":
        # A real process disappears between successful COMMIT and the first
        # post-commit observation, while fake dispatch has not been called.
        a._project = lambda *_: os._exit(71)
    invoke(state, signed, fake)
    os._exit(73)


class OneAttempt(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.file = self.root / "attempt.db"
        self.signed = approved(self.file)
        self.state = a.provision(str(self.file), self.signed, TRUST)
        self.calls = []

    def fake(self):
        self.calls.append("inert-callback")

    def bad_dispatch(self):
        self.fail("must not dispatch")

    def read(self):
        return a.status(self.state, self.signed, TRUST)

    def send_fact(self, slot, kind, finding, **changes):
        nonce = self.read()[slot]["attempt_nonce"]
        return a.observe(self.state, self.signed, TRUST, slot, witness(self.signed, slot, nonce, kind, finding, **changes))

    def test_prep_revocation_stale_control_and_wrong_bindings_deny_before_spend(self):
        for offered, sample, tick in ((approved(self.file, kind="PREP"), None, TICK),
                                      (self.signed, control(self.signed, revoked=True), TICK),
                                      (self.signed, control(self.signed, tick=TICK-1), TICK),
                                      (self.signed, control(self.signed, tick=25), 25),
                                      (self.signed, b"not an authenticated sample", TICK),
                                      (replace(self.signed, mac="1"*64), None, TICK)):
            with self.subTest(offered=offered.raw, sample=sample, tick=tick):
                self.assertEqual(invoke(self.state, offered, self.bad_dispatch, tick=tick, decision_control=sample),
                                 a.DENIED)
        for k in request(self.signed, "healthy"):
            wrong = {**request(self.signed, "healthy"), k: "9"*64}
            with self.subTest(k=k):
                self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, requested=wrong), a.DENIED)
        self.assertFalse(self.read()["healthy"]["spent"])

    def test_simultaneous_exact_claims_commit_one_before_callback(self):
        ready = Barrier(2)
        def hook():
            self.assertTrue(self.read()["healthy"]["spent"])
            self.fake()
        def claim():
            ready.wait(timeout=3)
            return invoke(self.state, self.signed, hook)
        with ThreadPoolExecutor(max_workers=2) as pool:
            claims = [pool.submit(claim) for _ in range(2)]
            results = [r.result(timeout=8) for r in claims]
        self.assertCountEqual(results, [a.RETURNED, a.SPENT])
        self.assertEqual(self.calls, ["inert-callback"])
        self.assertEqual(self.read()["healthy"]["launch"], "UNKNOWN")

    def test_rewrap_reminted_run_and_decision_ids_cannot_retry(self):
        self.assertEqual(invoke(self.state, self.signed, self.fake), a.RETURNED)
        fresh = decision(self.file)["slots"]
        fresh[0]["run_id"] = "different-wrapper-run"
        for offer, outcome in ((approved(self.file, noncanonical=True), a.DENIED),
                               (approved(self.file, slots=fresh), a.UNAVAILABLE),
                               (approved(self.file, decision_id="attempted-remint"), a.UNAVAILABLE),
                               (self.signed, a.SPENT)):
            with self.subTest(offer=offer.raw):
                self.assertEqual(invoke(self.state, offer, self.bad_dispatch), outcome)
        self.assertEqual(self.calls, ["inert-callback"])

    def test_missing_replaced_unavailable_or_incomplete_state_do_not_reinitialize(self):
        copied = self.root / "copied.db"
        shutil.copyfile(self.file, copied)
        copied.chmod(0o600)
        self.assertEqual(invoke(replace(self.state, path=str(copied)), self.signed, self.bad_dispatch), a.UNAVAILABLE)
        missing = self.root / "missing.db"
        self.assertEqual(invoke(replace(self.state, path=str(missing)), self.signed, self.bad_dispatch), a.UNAVAILABLE)
        self.assertFalse(missing.exists())
        with self.assertRaises(a.Refused):
            a.provision(str(missing), self.signed, TRUST)
        self.assertFalse(missing.exists())
        with self.assertRaises(FileExistsError):
            a.provision(str(self.file), self.signed, TRUST)
        with sqlite3.connect(self.file) as db:
            db.execute("DELETE FROM attempt WHERE slot='healthy'")
        self.assertIsNone(self.read())
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch), a.UNAVAILABLE)

    def test_lost_commit_reply_and_projection_refuse_reissue(self):
        class ReplyLost:
            def __init__(self, real):
                self.real = real

            def __getattr__(self, name):
                return getattr(self.real, name)

            def commit(self):
                self.real.commit()
                raise sqlite3.OperationalError("inert lost commit acknowledgement")

        original = a._connect
        with patch.object(a, "_connect", side_effect=lambda state: ReplyLost(original(state))):
            self.assertEqual(invoke(self.state, self.signed, self.fake), a.UNKNOWN)
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch), a.SPENT)
        self.assertEqual(self.read()["healthy"]["launch"], "UNKNOWN")
        other_path = self.root / "other.db"
        other_signed = approved(other_path, decision_id="fresh-projection-case")
        other = a.provision(str(other_path), other_signed, TRUST)
        with patch.object(a, "_project", side_effect=OSError("inert missing post-commit projection")):
            self.assertEqual(invoke(other, other_signed, self.fake), a.UNKNOWN)
        self.assertEqual(invoke(other, other_signed, self.bad_dispatch), a.SPENT)
        self.assertEqual(self.calls, [])

    def test_actual_process_loss_before_callback_after_commit_and_after_fake_callback_entry(self):
        for stage, code in (("before", 71), ("after", 72)):
            with self.subTest(stage=stage):
                path = self.root / (stage + ".db")
                signed = approved(path, decision_id="inert-loss-"+stage)
                state = a.provision(str(path), signed, TRUST)
                marker = self.root / (stage + ".fake")
                ctx = multiprocessing.get_context("spawn")
                p = ctx.Process(target=process_loss, args=(state, signed, stage, str(marker)))
                p.start()
                try:
                    p.join(10)
                    self.assertFalse(p.is_alive(), "inert subprocess did not terminate")
                    self.assertEqual(p.exitcode, code)
                finally:
                    if p.is_alive():
                        p.terminate()
                        p.join(3)
                    if not p.is_alive():
                        p.close()
                self.assertEqual(marker.exists(), stage == "after")
                if marker.exists():
                    self.assertEqual(marker.read_bytes(), b"inert-dispatch-invoked\n")
                view = a.status(state, signed, TRUST)
                self.assertEqual((view["healthy"]["spent"], view["healthy"]["launch"],
                                  view["healthy"]["teardown"], view["healthy"]["result"]),
                                 (True, "UNKNOWN", "UNKNOWN", "UNKNOWN"))
                self.assertEqual(invoke(state, signed, self.bad_dispatch), a.SPENT)
                self.assertEqual(invoke(state, signed, self.bad_dispatch, slot="lag"), a.DENIED)

    def test_distinct_trusted_evidence_and_exact_order(self):
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, slot="lag"), a.DENIED)
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, slot="foreign"), a.DENIED)
        self.assertEqual(invoke(self.state, self.signed, self.fake), a.RETURNED)
        self.assertFalse(self.send_fact("healthy", "RESULT", "EXPECTED"))
        self.assertFalse(self.send_fact("healthy", "TEARDOWN", "CLEAN"))
        self.assertFalse(self.send_fact("healthy", "START", "START_OBSERVED", attempt_nonce="b"*64))
        self.assertFalse(self.send_fact("healthy", "START", "START_OBSERVED", run_id="inert-other"))
        self.assertTrue(self.send_fact("healthy", "START", "START_OBSERVED"))
        self.assertTrue(self.send_fact("healthy", "START", "START_OBSERVED"))  # exact idempotence
        self.assertFalse(self.send_fact("healthy", "START", "START_OBSERVED", receipt_sha256="b"*64))
        self.assertTrue(self.send_fact("healthy", "RESULT", "EXPECTED"))
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, slot="lag"), a.DENIED)
        self.assertTrue(self.send_fact("healthy", "TEARDOWN", "CLEAN"))
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch), a.SPENT)
        self.assertEqual(invoke(self.state, self.signed, self.fake, slot="lag"), a.RETURNED)
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, slot="foreign"), a.DENIED)
        self.assertTrue(self.send_fact("lag", "START", "START_OBSERVED"))
        self.assertTrue(self.send_fact("lag", "TEARDOWN", "CLEAN"))
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, slot="foreign"), a.DENIED)
        self.assertTrue(self.send_fact("lag", "RESULT", "EXPECTED"))
        self.assertEqual(invoke(self.state, self.signed, self.fake, slot="foreign"), a.RETURNED)
        self.assertEqual(self.calls, ["inert-callback"]*3)

    def test_failed_result_and_throwing_callback_do_not_refund_or_advance(self):
        def throw():
            self.fake()
            raise ValueError("inert dispatch error")
        self.assertEqual(invoke(self.state, self.signed, throw), a.UNKNOWN)
        self.assertTrue(self.send_fact("healthy", "START", "START_OBSERVED"))
        self.assertTrue(self.send_fact("healthy", "TEARDOWN", "CLEAN"))
        self.assertTrue(self.send_fact("healthy", "RESULT", "FAILED"))
        self.assertFalse(self.send_fact("healthy", "RESULT", "EXPECTED"))
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch), a.SPENT)
        self.assertEqual(invoke(self.state, self.signed, self.bad_dispatch, slot="lag"), a.DENIED)


if __name__ == "__main__":
    unittest.main()
