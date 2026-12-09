# C13 | Reopen the question whose evidence was withdrawn

A paper review had two questions. The desk reconciled the local order row and event and answered “40 units,” while the requester's authority stayed open. At the next paper stage, an explicit custodian withdrawal targeting that confirmation reopens **only the quantity question**. The desk should get fresh scoped evidence, not keep relying on the old confirmation. The withdrawal is about the **review evidence**, not a correction of the native quantity or order outcome.

A second read starts from identical history but receives **no current copy and no notice**. It reports “historically answered; current support unavailable,” not “withdrawn” or “40 is false.” First try to retrieve the original. Both reads retain the exact stage-3 finding and evidence digest and leave the independently open mandate question untouched. A pre-existing, unrelated T/B desk ticket keeps its prior recommendation and original review cut; it was not rechecked.

From this directory:
```sh
python3 -B reopen.py --case contrast
../../../.venv/bin/python -B -m unittest -v test_reopen
shasum -a 256 -c MANIFEST.sha256
```
[Observed readback](observed.json) SHA‑256 `ca07bfa8c50421127a3c745c93989d3a622fa78c172f44208067d8d82c612697`. The test reproduces the [earlier C13 result](../c13_review_reason_history/observed.json) byte for byte from its existing CLI. It checks scope, case revision, reason, evidence digest and stage mismatches, and that the no-delivery branch never opens either the previous confirmation or the withdrawal notice from outside its closed intake. The [existing T/B queue record](../../memory_architecture/w1_scoped_review_refresh/queue.json) is identified by source and before/after content digests, not claimed as a fresh observation.

**Boundaries:** the withdrawal and empty intake are explicitly fictional, pinned fixtures. Trust is external to these simulated records, not a real custodian authentication protocol. The earlier native paper HELD snapshot remains *last observed*, not re-read or updated at the new stage. Nothing here releases cash, changes a reservation, adjudicates authority, sends a notification, writes to a native ledger or changes any previous file. This is an opt-in readback, not a running evidence feed.
