"""Only the exact custody parse delta; use an independent seal even for ambiguous bytes."""
from dataclasses import asdict
from hashlib import sha256
from io import BytesIO
import json
import unittest

from .synthetic_custody import DisposableSlot, Member, Seal, Withheld


def comp(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":")).encode()


def member(b):
    return Member(len(b), sha256(b).hexdigest())


def vector(where=None, extra=b''):
    end = comp({"case":"lag","run":"row-seven","schema":"og.synthetic-teardown-observation/v1"})
    if where == "end":
        end = b"{" + extra + b"," + end[1:]
    obs = comp({"case":"lag","run":"row-seven","schema":"og.private-observations/v2",
                "state":"observations_only","teardown_receipt_sha256":sha256(end).hexdigest()})
    if where == "obs":
        obs = b"{" + extra + b"," + obs[1:]
    return Seal("row-seven","lag","custodian-J","reader-P",member(obs),member(end)),obs,end


def legacy_wire(s, o, t):
    # Independent reconstruction of the previous on-disk format; no sender required.
    return b"OG-DISPOSABLE-PAIR-v1\n" + sha256(comp(asdict(s))).digest() + o + t


class StrictMemberBinding(unittest.TestCase):
    def test_reject_even_when_independent_digests_match(self):
        for side,extra in (("obs",b'"run":"wrong"'),("obs",b'"teardown_receipt_sha256":"wrong"'),
                           ("end",b'"case":"foreign"'),("end",br'"x":[{"a":0,"\u0061":1}]'),
                           ("obs",b'"x":[{"y":NaN}]'),("end",b'"x":Infinity'),("obs",b'"x":-Infinity')):
            s,o,t=vector(side,extra)
            with self.subTest(side=side,extra=extra),DisposableSlot(s) as slot:
                with self.assertRaises(Withheld):slot.offer(s.sender,BytesIO(o),BytesIO(t))
                self.assertFalse((slot._root/"pair").exists())
                with self.assertRaises(Withheld):slot.reader().reopen(s.reviewer,s)
                with self.assertRaises(Withheld):slot.sender().offer(s.sender,BytesIO(o),BytesIO(t))

    def test_old_ambiguous_pair_withheld_without_sender(self):
        for side,extra in (("end",b'"case":"foreign"'),("obs",b'"x":[{"a":0,"a":1}]'),
                           ("end",b'"x":[-Infinity]'),("obs",b'"x":NaN'),("obs",b'"x":Infinity')):
            s,o,t=vector(side,extra)
            with self.subTest(side=side,extra=extra),DisposableSlot(s) as slot:
                (slot._root/"pair").write_bytes(legacy_wire(s,o,t))
                with self.assertRaises(Withheld):slot.reader().reopen(s.reviewer,s)
                self.assertFalse((slot._root/"spent").exists())

    def test_exact_unambiguous_pair_unchanged(self):
        s,o,t=vector()
        with DisposableSlot(s) as slot:
            self.assertIsNone(slot.offer(s.sender,BytesIO(o),BytesIO(t)))
            self.assertEqual(slot.reader().reopen(s.reviewer,s),(o,t))
        s,o,t=vector("end",b'"advisory":[{"x":"NaN"},{"x":"Infinity"}]')
        with DisposableSlot(s) as slot:
            self.assertIsNone(slot.offer(s.sender,BytesIO(o),BytesIO(t)))
            self.assertEqual(slot.reader().reopen(s.reviewer,s),(o,t))
