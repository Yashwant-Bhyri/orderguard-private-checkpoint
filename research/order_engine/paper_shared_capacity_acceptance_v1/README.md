# Two eligible callers raced for one remaining paper allowance

There was $80 left of a $100 shared paper budget. Either request could fit alone. A buyer for $60 and a buyer for $55 each passed their individual checks. **Both native processes were alive and paused at the same pre-reservation boundary**: after seeing both arrivals, the controller issued a new challenge, received both answers, and queried the physical native ledger. Both original signed intakes existed but neither contender had a charge yet. Only then did it release them.

Red's $60 was recorded in this run; blue's actual call returned `budget-exceeded` for the common ceiling. The physical pool ended at **$80 charged** ($20 opening + $60), not $135. Which participant wins is deliberately not prescribed. A later, genuinely submitted $65 charge was then accepted on a separately signed $80 pool with $5 previously charged: $70 total. The first pool's economic records stayed identical. This is local budget accounting, not money changing hands.

**What was established:** The native R5 `PaperLedgerStore.commit` was called from two distinct processes. Independent reading verified the signed fixture enrollment, signed child delegations and individually signed requests. The hook paused each actual process after eligibility and before native commit. The datastore is allowed to serialize the atomic charge, which is what protects the ceiling. The winner's physical row and both direct call outcomes were checked separately. The loser's intake and absence of an economic row do not, on their own, attest to the original refusal. This is one run, not statistics on process fairness, load testing, production multi-human mandate enrollment or multi-host fault tolerance.

**Negative controls for the observer itself:** two benign processes really met the readiness challenge; a second process that exited early and one deliberately waiting for the first to finish were both refused without releasing either participant. These controls perform no economic simulation.

[Before conditions](expected.md) · [Frozen independent witness](witness.json), SHA-256 `92479b955121f654914b7b736a2b28885a8293aaf896565871ef0f6b12817ea4`.

To run on this Mac using the project's existing dependencies:
```sh
.venv/bin/python -B research/order_engine/paper_shared_capacity_acceptance_v1/test_barrier.py
.venv/bin/python -B research/order_engine/paper_shared_capacity_acceptance_v1/accept.py
```
The second command uses temporary local paper state, OS-denied network and pinned fixture sources. It emits a new witness without replacing the frozen evidence. Generated signatures, process IDs and winner may differ. No live receiver or broker, signing authority, GPU or API key is used.
