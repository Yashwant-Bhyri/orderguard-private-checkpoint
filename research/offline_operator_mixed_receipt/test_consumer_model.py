from dataclasses import replace
from hashlib import sha256
import unittest

from .consumer_model import Archive, Extraction, Invocation, Member, Package, Replay, Start, Stream, Verdict, Wait, classify


def pin(b):
    return sha256(b if type(b) is bytes else b.encode()).hexdigest()


def fixture():
    prefix = "research/offline_operator_mixed_receipt/"
    receipt = b'{"synthetic":"representative"}\n'
    entries = {"closure.json": b"example checked closure", "verify_and_run.mjs": b"fake entry",
               "expected_fixture_receipt.json": receipt}
    entries.update((f"input{i}.mjs", f"opaque {i}".encode()) for i in range(9))
    members = tuple(Member(prefix + path, "regular", len(data), pin(data)) for path, data in sorted(entries.items()))
    archive_bytes = b"independently held synthetic archive bytes; never extracted here"
    package = Package(pin("synthetic revision")[:40], pin(archive_bytes), len(archive_bytes),
                      members, pin(receipt), len(receipt))
    inv = Invocation(*(pin(x) for x in ("invocation", "reviewer", "archive object", "extraction root",
                                       "process", "stdout", "stderr", "Node identity", "startup settings")), 4, 20)
    image = pin("sealed extraction image")
    archive = Archive(inv.reviewer, package.revision, inv.archive_object, archive_bytes, 5)
    before = Extraction(inv.reviewer, inv.invocation, inv.archive_object, inv.extraction, image,
                        members, True, 6)
    start = Start(inv.reviewer, inv.invocation, package.revision, inv.archive_object, inv.extraction,
                  image, inv.process, inv.node, inv.startup, pin(entries["verify_and_run.mjs"]), 7)
    stdout = Stream(inv.reviewer, inv.invocation, inv.process, inv.stdout_stream, receipt, True, True, 9)
    stderr = Stream(inv.reviewer, inv.invocation, inv.process, inv.stderr_stream, b"", True, True, 12)
    wait = Wait(inv.reviewer, inv.invocation, inv.process, True, 0, 11)
    replay = Replay(archive, before, start, stdout, stderr, wait, replace(before, tick=13))
    return package, inv, replay, receipt


class ConsumerTests(unittest.TestCase):
    def setUp(self):
        self.p, self.inv, self.replay, self.receipt = fixture()

    def see(self, **replay_changes):
        return classify(self.p, self.inv, replace(self.replay, **replay_changes), checked_at=14)

    def test_fresh_exact_replay_is_synthetic_only(self):
        self.assertIs(self.see(), Verdict.SYNTHETIC_REPLAY)

    def test_receipt_remains_only_historical_without_fresh_causal_observation(self):
        self.assertIs(classify(self.p, saved=self.receipt), Verdict.FIXTURE_MATCH)
        self.assertIs(classify(self.p, self.inv, saved=self.receipt), Verdict.FIXTURE_MATCH)
        self.assertIs(classify(self.p, saved=self.receipt[:-1]), Verdict.UNVERIFIED)
        wrong = replace(self.replay, wait=replace(self.replay.wait, invocation=pin("unrelated exit zero")))
        self.assertIs(classify(self.p, self.inv, wrong, checked_at=14, saved=self.receipt),
                      Verdict.UNVERIFIED)

    def test_received_archive_and_revision_are_bound_to_same_root(self):
        a = self.replay.archive
        for other in (replace(a, raw=a.raw[:-1] + b"?"), replace(a, revision=pin("other revision")[:40]),
                      replace(a, object_id=pin("different copy"))):
            self.assertIs(self.see(archive=other), Verdict.UNVERIFIED)
        self.assertIs(self.see(before=replace(self.replay.before, extraction=pin("different root"))),
                      Verdict.UNVERIFIED)

    def test_closure_and_immutable_attestations_pre_and_post(self):
        before, after = self.replay.before, self.replay.after
        file = self.p.members[0]
        alternatives = (self.p.members[:-1], self.p.members + (file,),
                        (replace(file, kind="symlink"), *self.p.members[1:]),
                        (replace(file, digest=pin("edited bytes")), *self.p.members[1:]))
        for members in alternatives:
            self.assertIs(self.see(before=replace(before, members=members)), Verdict.UNVERIFIED)
            self.assertIs(self.see(after=replace(after, members=members)), Verdict.UNVERIFIED)
        self.assertIs(self.see(after=replace(after, immutable_image=pin("same lengths different image"))),
                      Verdict.UNVERIFIED)
        self.assertIs(self.see(before=replace(before, no_competing_writer=False)), Verdict.UNVERIFIED)

    def test_oracle_rejects_nonadjacent_file_parent_collision(self):
        values = []
        for member in self.p.members:
            for suffix, alias in (("input0.mjs", "research/unit"), ("input1.mjs", "research/unit-part"),
                                  ("input2.mjs", "research/unit/part")):
                if member.path.endswith(suffix):
                    member = replace(member, path=alias)
                    break
            values.append(member)
        p = replace(self.p, members=tuple(sorted(values, key=lambda member: member.path)))
        self.assertIs(classify(p, saved=self.receipt), Verdict.UNVERIFIED)

    def test_other_node_startup_entry_and_invocation_fail(self):
        start = self.replay.start
        for field in ("node", "startup", "entry_digest", "process", "invocation"):
            self.assertIs(self.see(start=replace(start, **{field: pin(field + " changed")})),
                          Verdict.UNVERIFIED)

    def test_both_owned_streams_and_natural_eofs_and_wait_are_required(self):
        a, b = self.replay.stdout, self.replay.stderr
        self.assertIs(self.see(stdout=replace(a, raw=a.raw[:-1])), Verdict.UNVERIFIED)
        self.assertIs(self.see(stdout=replace(a, process=pin("other process"))), Verdict.UNVERIFIED)
        self.assertIs(self.see(stderr=replace(b, raw=b"diagnostic")), Verdict.UNVERIFIED)
        self.assertIs(self.see(stderr=replace(b, stream=a.stream)), Verdict.UNVERIFIED)
        self.assertIs(self.see(stderr=replace(b, natural_eof=False)), Verdict.UNVERIFIED)
        self.assertIs(self.see(stdout=replace(a, complete=False)), Verdict.UNVERIFIED)
        self.assertIs(self.see(wait=replace(self.replay.wait, normal_exit=False)), Verdict.UNVERIFIED)

    def test_empty_same_child_exit_two_is_refusal_not_success(self):
        w = replace(self.replay.wait, code=2)
        a = replace(self.replay.stdout, raw=b"")
        self.assertIs(self.see(wait=w, stdout=a), Verdict.REFUSAL)
        self.assertIs(self.see(wait=w), Verdict.UNVERIFIED)
        self.assertIs(self.see(stdout=a), Verdict.UNVERIFIED)
        self.assertIs(self.see(wait=replace(w, invocation=pin("unrelated")), stdout=a), Verdict.UNVERIFIED)

    def test_stale_or_invalid_timing_and_missing_capture_refuse(self):
        self.assertIs(classify(self.p, self.inv, self.replay, checked_at=20), Verdict.UNVERIFIED)
        self.assertIs(self.see(after=replace(self.replay.after, tick=11)), Verdict.UNVERIFIED)
        self.assertIs(self.see(wait=replace(self.replay.wait, tick=7)), Verdict.UNVERIFIED)
        self.assertIs(self.see(stderr=None), Verdict.UNVERIFIED)
