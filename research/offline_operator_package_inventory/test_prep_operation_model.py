from dataclasses import replace
from hashlib import sha256
import unittest

from .prep_operation_model import Cut, Expected, Observed, Status, Step, verify_operations


def digest(value):
    return sha256(value.encode()).hexdigest()


def oracle():
    expected, actual = [], []
    for lane in ("healthy", "lag"):
        scope, pointer = digest(lane), None
        for seq, role, mode in ((2, "prepare", "none"), (2, "publish", "initial"),
                                (4, "publish", "previous"), (6, "publish", "previous")):
            n = len(expected) + 1
            step = Step(lane, scope, n, role, mode, digest(f"{lane} argv {role} {seq}"))
            head = digest(f"{lane} writer {seq}")
            before = Cut(seq, head, pointer)
            pointer = None if role == "prepare" else digest(f"{lane} pointer {seq}")
            after = Cut(seq, head, pointer)
            out = digest(f"{lane} output {role} {seq}")
            expected.append(Expected(step, before, after, out))
            actual.append(Observed(step, before, after, out, n * 10, n * 10 + 3,
                                   n * 10 + 2, 0, "exited"))
    return tuple(expected), tuple(actual)


class OperationTests(unittest.TestCase):
    def setUp(self):
        self.expected, self.actual = oracle()

    def changed(self, index, **values):
        return self.actual[:index] + (replace(self.actual[index], **values),) + self.actual[index + 1:]

    def unavailable(self, rows, count, status=Status.UNKNOWN):
        got = verify_operations(self.expected, rows)
        self.assertEqual((got.status, got.confirmed, got.stop_at, got.operation_pair),
                         (status, count, count + 1, None))

    def test_eight_rows_yield_pair(self):
        got = verify_operations(self.expected, self.actual)
        self.assertEqual(got.status, Status.COMPLETE)
        self.assertEqual(got.confirmed, 8)
        self.assertEqual(got.operation_pair, (self.expected[3], self.expected[7]))

    def test_missing_any_row_and_foreign_or_extra_refuse(self):
        for lost in range(8):
            with self.subTest(lost=lost):
                self.unavailable(self.actual[:lost] + self.actual[lost + 1:], lost)
        foreign = replace(self.actual[-1], step=replace(self.actual[-1].step, lane="foreign"))
        self.unavailable(self.actual + (foreign,), 8)
        self.unavailable(self.actual[:-1] + (foreign,), 7)
        self.unavailable(self.changed(2, step=replace(self.actual[2].step, role="service")), 2)

    def test_foreign_scope_equal_book_bytes_and_relabels_refuse(self):
        receipt = self.actual[4]
        self.unavailable(self.changed(4, step=replace(receipt.step, scope=self.actual[0].step.scope)), 4)
        self.unavailable(self.changed(4, step=replace(receipt.step, ordinal=4)), 4)
        self.unavailable(self.changed(4, step=replace(receipt.step, argv_config=digest("other command"))), 4)

    def test_pointer_initial_vs_previous_and_wrong_writer_output_refuse(self):
        first, later = self.actual[1], self.actual[2]
        self.unavailable(self.changed(1, step=replace(first.step, mode="previous")), 1)
        self.unavailable(self.changed(1, before=replace(first.before, pointer=digest("present"))), 1)
        self.unavailable(self.changed(2, before=replace(later.before, pointer=None)), 2)
        self.unavailable(self.changed(2, after=replace(later.after, writer_head=digest("other head"))), 2)
        self.unavailable(self.changed(2, output=digest("different output")), 2)

    def test_exact_previous_wait_and_eof_count_separately(self):
        prior = self.actual[1]
        self.unavailable(self.changed(2, start_tick=prior.wait_tick), 2)  # Wait but not EOF.
        self.unavailable(self.changed(1, eof_tick=None), 1)
        self.unavailable(self.changed(1, wait_tick=None), 1)
        altered = self.changed(2, start_tick=prior.eof_tick)
        self.assertEqual(verify_operations(self.expected, altered).status, Status.COMPLETE)

    def test_partial_failure_distinct_from_unknown_and_no_pair(self):
        current = self.actual[2]
        self.unavailable(self.changed(2, ended="timeout", wait_tick=None, exit_code=None), 2)
        self.unavailable(self.changed(2, exit_code=7, after=None), 2)
        self.unavailable(self.changed(2, exit_code=7, after=current.before), 2, Status.PARTIAL)

    def test_oracle_cannot_enroll_extra_rows_or_wrong_pointer_chains(self):
        i, row = 2, self.expected[2]
        bad = self.expected[:i] + (replace(row, before=replace(row.before, pointer=None)),) + self.expected[i+1:]
        for malformed in (bad, self.expected[:-1], self.expected + self.expected[:1]):
            with self.subTest(malformed=malformed):
                got = verify_operations(malformed, self.actual)
                self.assertEqual((got.status, got.confirmed, got.operation_pair),
                                 (Status.REFUSED_ORACLE, 0, None))

    def test_overlapping_lanes_are_not_an_oracle(self):
        first = self.expected[0]
        overlap = self.expected[:4] + tuple(
            replace(row, step=replace(row.step, scope=first.step.scope)) for row in self.expected[4:])
        self.assertEqual(verify_operations(overlap, self.actual).status, Status.REFUSED_ORACLE)
