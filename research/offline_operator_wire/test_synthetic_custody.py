"""Only the new disposable custody corner; no runtime/host/old suite."""
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import replace
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from .review_evidence import Binding, Capture, assemble
from .reviewer_ack import ReceiptAcknowledgement
from .synthetic_custody import DisposableSlot, Member, Seal, Withheld, OBS_LIMIT, TEARDOWN_LIMIT


def raw(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()


def member(data):
    return Member(len(data), sha256(data).hexdigest())


def example(run="green", case="foreign", teardown_run=None, link=None):
    # No integrity/cleanliness inference: this teardown observation is explicitly unresolved.
    end = raw(dict(schema="og.synthetic-teardown-observation/v1", run=teardown_run or run,
                   case=case, verdict="unresolved", detail="seen \u2603"))
    b = Binding(run, case, "2"*64, "3"*64)
    roles = ("callback", "recipient") if case == "foreign" else ("lineage","pickup","system_one","callback","recipient")
    frames = tuple(Capture(b, r, f"event{i}", "same-synthetic-actor", 2 if i == len(roles)-1 else 0,
                           bytes((i, 255, 0))) for i, r in enumerate(roles))
    obs = assemble(b, frames, inventory_after=b.inventory_sha256,
                   teardown_receipt_sha256=link or member(end).sha256)
    s = Seal(run, case, "sender", "reviewer", member(obs), member(end))
    return s, obs, end


class SyntheticCustody(unittest.TestCase):
    def test_fresh_reader_reopens_after_scratch_removed_not_foreign(self):
        s, obs, end = example()
        with DisposableSlot(s) as slot:
            with TemporaryDirectory() as t:
                scratch = Path(t)
                (scratch/"obs").write_bytes(obs); (scratch/"end").write_bytes(end)
                self.assertIsNone(slot.offer("sender", BytesIO((scratch/"obs").read_bytes()),
                                             BytesIO((scratch/"end").read_bytes())))
            self.assertFalse(scratch.exists())
            for peer, expected in (("foreign",s), ("impostor",replace(s, reviewer="impostor")),
                                   ("reviewer",replace(s, case="lag")), ("reviewer",replace(s,run="green.2"))):
                with self.assertRaises(Withheld):
                    slot.reader().reopen(peer, expected)
            self.assertEqual(slot.reader().reopen("reviewer", s), (obs, end))

    def test_both_losses_unconfirmed_never_reoffer(self):
        s, obs, end = example()
        for fault in ("before_commit", "after_commit"):
            with self.subTest(fault=fault), DisposableSlot(s) as slot:
                with self.assertRaisesRegex(Withheld,"^unconfirmed$"):
                    slot.offer("sender",BytesIO(obs),BytesIO(end),loss_at=fault)
                with self.assertRaisesRegex(Withheld,"^unconfirmed$"):
                    slot.sender().offer("sender",BytesIO(obs),BytesIO(end))
                if fault == "before_commit":
                    with self.assertRaises(Withheld): slot.reader().reopen("reviewer",s)
                else:
                    self.assertEqual(slot.reader().reopen("reviewer",s),(obs,end))

    def test_cancel_before_commit_before_ack_and_after_valid_ack(self):
        s, obs, end = example()
        for where in ("before_commit","before_ack","after_ack"):
            with self.subTest(where=where), DisposableSlot(s) as slot:
                out,err=StringIO(),StringIO()
                with redirect_stdout(out),redirect_stderr(err):
                    if where == "before_commit":
                        slot.cancel("sender")
                        with self.assertRaises(Withheld):slot.reader().reopen("reviewer",s)
                    else:
                        slot.offer("sender",BytesIO(obs),BytesIO(end))
                        guard=ReceiptAcknowledgement(s.run,s.reviewer,obs)
                        if where=="after_ack":
                            self.assertTrue(guard.acknowledge(s.reviewer,guard.offer))
                        # Supervisor revokes its unconfirmed ACK guard, independent of storage.
                        slot.cancel("sender");guard.abandon()
                        self.assertFalse(guard.acknowledge(s.reviewer,guard.offer))
                        self.assertEqual(slot.reader().reopen("reviewer",s),(obs,end))
                    with self.assertRaises(Withheld): slot.sender().offer("sender",BytesIO(obs),BytesIO(end))
                self.assertEqual((out.getvalue(),err.getvalue()),("",""))

    def test_fail_closed_prefix_truncated_wrong_bytes_and_unlinked_record(self):
        s,obs,end=example()
        for key,source,tail in (("short",obs,end[:-1]),("suffix",obs,end+b"z"),("wrong",obs,b"X"+end[1:]),
                                ("absent",obs,b"")):
            with self.subTest(key=key),DisposableSlot(s) as slot:
                with self.assertRaises(Withheld):slot.offer("sender",BytesIO(source),BytesIO(tail))
                with self.assertRaises(Withheld):slot.reader().reopen("reviewer",s)
        for s,obs,end in (example(link="c"*64),example(teardown_run="other")):
            with DisposableSlot(s) as slot:
                with self.assertRaises(Withheld):slot.offer("sender",BytesIO(obs),BytesIO(end))

    def test_new_reader_revalidates_corruption_and_missing_record(self):
        s,obs,end=example()
        for change in ("digest","truncate","missing-member","excess","missing-pair"):
            with self.subTest(change=change),DisposableSlot(s) as slot:
                slot.offer("sender",BytesIO(obs),BytesIO(end))
                f=slot._root/"pair"  # independent fault injection inside this synthetic slot only
                blob=f.read_bytes()
                if change=="missing-pair": f.unlink()
                else: f.write_bytes({"digest":blob[:-1]+b"X","truncate":blob[:-1],
                                     "missing-member":blob[:-len(end)],"excess":blob+b"!"}[change])
                with self.assertRaises(Withheld):slot.reader().reopen("reviewer",s)

    def test_caps_and_unauthorized_sender_does_not_burn_slot(self):
        s,obs,end=example()
        for wrong in (replace(s,observations=Member(OBS_LIMIT+1,"a"*64)),
                      replace(s,teardown=Member(TEARDOWN_LIMIT+1,"b"*64))):
            with self.assertRaises(Withheld):DisposableSlot(wrong)
        with DisposableSlot(s) as slot:
            with self.assertRaises(Withheld):slot.offer("other",BytesIO(obs),BytesIO(end))
            slot.offer("sender",BytesIO(obs),BytesIO(end))
            self.assertEqual(slot.reader().reopen("reviewer",s),(obs,end))

    def test_stale_handles_stop_without_reopening_removed_namespace(self):
        s,obs,end=example()
        with DisposableSlot(s) as slot:
            sender,reader=slot.sender(),slot.reader()
            sender.offer("sender",BytesIO(obs),BytesIO(end))
        with self.assertRaises(Withheld):reader.reopen("reviewer",s)
        with self.assertRaises(Withheld):sender.cancel("sender")
        with self.assertRaises(Withheld):sender.offer("sender",BytesIO(obs),BytesIO(end))
