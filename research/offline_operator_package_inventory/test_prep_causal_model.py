from dataclasses import replace
import unittest

from .prep_causal_model import Append, Enrollment, Event, Kind, OrderFact, Start, State, Wait, assess_prefix
from .prep_operation_model import Cut
from .test_prep_phase_model import fixture, sha


class CausalTests(unittest.TestCase):
    def setUp(self):
        self.ops, _, self.phases, _ = fixture()
        self.enrollment = Enrollment(sha("attempt"), sha("observer"), sha("separate order witness"))
        self.events = []
        for n, expected in enumerate(self.ops, 1):
            process = sha(f"process {n}")
            self.add(Kind.START, expected.step.scope, Start(expected.step, expected.before), n, process)
            # Both physically possible close orderings, all on an equal synthetic tick.
            close = ((Kind.EOF, expected.output), (Kind.WAIT, Wait(0, expected.after)))
            for kind, detail in close if n % 2 else reversed(close):
                self.add(kind, expected.step.scope, detail, n, process)
            if n in (3, 4, 7, 8):
                p = self.phases[(3, 4, 7, 8).index(n)]
                self.add(Kind.READBACK, p.scope, p, n)
        c3, c4 = self.phases[-2:]
        self.add(Kind.APPEND, c4.scope, Append(Cut(6, c3.prefix[-1].head, c3.pointer),
                                               Cut(8, c4.prefix[-1].head, c4.pointer)))
        self.add(Kind.READBACK, c4.scope, c4)
        self.events = tuple(self.events)

    def add(self, kind, scope, detail, child=None, process=None):
        e = self.enrollment
        self.events.append(Event(e.attempt, e.observer, sha(str(len(self.events))), kind,
                                 17, scope, child, process, detail))

    def assess(self, events, stamps=None):
        if stamps is None:
            stamps = tuple(OrderFact(self.enrollment.order_witness, i + 1, e)
                           for i, e in enumerate(events))
        return assess_prefix(self.enrollment, self.ops, self.phases, events, stamps)

    def stopped(self, events, at, stamps=None):
        result = self.assess(events, stamps)
        self.assertEqual((result.state, result.accepted_events, result.next_child), (State.STOP, at, None))

    def test_all_and_only_complete_prefix_has_pair_eligibility(self):
        for i in range(30):
            self.assertIsNot(self.assess(self.events[:i]).state, State.PAIR)
        result = self.assess(self.events)
        self.assertEqual((result.state, result.accepted_events, result.next_child), (State.PAIR, 30, None))

    def test_eligibility_is_incremental_and_required_readback_is_a_gate(self):
        wanted = {0: 1, 3: 2, 6: 3, 10: 4, 14: 5, 17: 6, 20: 7, 24: 8}
        for i in range(30):
            result = self.assess(self.events[:i])
            with self.subTest(i=i):
                self.assertEqual(result.next_child, wanted.get(i))
                self.assertEqual(result.state, State.NEXT if i in wanted else State.WAIT)
        self.stopped(self.events[:9] + (self.events[10],), 9)

    def test_wait_and_eof_can_swap_but_neither_can_be_omitted(self):
        self.assertEqual(self.assess((self.events[0], self.events[2], self.events[1])).state, State.NEXT)
        for omitted in (1, 2):
            shortened = self.events[:omitted] + self.events[omitted+1:]
            self.stopped(shortened, 2)
        self.stopped(self.events[:2] + (replace(self.events[2], detail=Wait(9, self.ops[0].after)),), 2)

    def test_swapping_process_identity_or_scope_refuses(self):
        self.stopped(self.events[:1] + (replace(self.events[1], process=sha("other life")),), 1)
        self.stopped(self.events[:9] + (replace(self.events[9], scope=self.phases[-1].scope),), 9)
        self.stopped(self.events[:3] + (replace(self.events[3], process=self.events[0].process),), 3)

    def test_equal_ticks_require_separate_exact_order_proof(self):
        a, b, c = self.events[:3]
        w = self.enrollment.order_witness
        stamp_a, stamp_b, stamp_c = OrderFact(w, 1, a), OrderFact(w, 2, b), OrderFact(w, 3, c)
        self.stopped((a, b, c), 0, (stamp_a, stamp_b))
        self.stopped((a, b, c), 1, (stamp_a, stamp_c, stamp_b))
        self.stopped((a, b, c), 1, (stamp_a, replace(stamp_b, witness=a.reporter), stamp_c))
        self.stopped((a, b, c), 2, (stamp_a, stamp_b, replace(stamp_c, exact_event=b)))

    def test_required_readback_wrong_bytes_do_not_admit_next(self):
        rb = self.events[9]
        self.stopped(self.events[:9] + (replace(rb, detail=replace(rb.detail, current_packet=sha("stale"))),)
                     + self.events[10:], 9)
        self.stopped(self.events[:9] + (replace(rb, detail=replace(rb.detail, prefix=self.phases[1].prefix)),), 9)

    def test_c4_is_in_process_not_ninth_child_and_lag_is_null(self):
        self.assertEqual(self.assess(self.events[:28]).state, State.WAIT)
        self.stopped(self.events[:28] + (replace(self.events[28], child=8, process=self.events[25].process),), 28)
        self.stopped(self.events[:28] + (self.events[29],), 28)
        lag = self.events[29]
        self.stopped(self.events[:29] + (replace(lag, detail=replace(lag.detail, current_receipt=sha("old"))),), 29)
        self.stopped(self.events + self.events[-1:], 0)

    def test_other_attempt_reused_event_and_clock_regression_refuse(self):
        first, second = self.events[:2]
        self.stopped((first, replace(second, attempt=sha("another attempt"))), 1)
        self.stopped((first, replace(second, event_id=first.event_id)), 1)
        self.stopped((first, replace(second, tick=first.tick-1)), 1)
