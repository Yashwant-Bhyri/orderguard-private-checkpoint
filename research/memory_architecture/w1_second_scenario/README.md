# Second scenario: two custodians, one lawful handover

**Result:** a familiar duplicate is handled correctly. A previously unseen partial receipt arriving after cancellation cannot safely be classified as old or contradictory in the v0 wire. The harness freezes that book, including after a lawful regrant. This is an availability gap relative to the product scenario, not an observed unsafe approval. No live orders, real institution, external services, GPU, or model were used.

## What the scenario establishes

A fictional museum endowment keeps two independent archive books. Both start at 3,000 cents against a 10,000-cent cap with 1,000 cents per unit. Book A reserves five units and receives a cumulative partial fill of two; retries and an unknown status cannot release the outstanding three. A's delegation is revoked. A plausible handover note is not a mandate. B remains usable even with colliding source and order IDs. A terminal cancellation should leave A holding 5,000 cents, unreserved. An identical cancellation and late historical partial must not create room or reopen a terminal order. With a refreshed quote, a new authority grant should allow exactly five units; retaining the revocation should refuse those same five. B also tests a missing quote and a stale-to-fresh transition.

Two frozen input tapes differ only in A's boolean authority at row 27. Each contains 32 actual input records, including 12 decisions. Gold verdicts and post-decision balances/reservations were written before inspecting/running the candidate. Golds are product requirements for the *historical late receipt* world, not published exchange behavior. All hashes are in `fixtures/FROZEN.sha256`. No expected result was adjusted following the first run.

|What was tested|Observed result|
|---|---|
|Fresh-process CLI vs 24 frozen decisions, historical partial with new transport ID|18/24 exact verdict + projected/reserved amounts. Same stable outputs on replay. Book B unchanged.|
|Independent marginal control: change only row 21 receipt ID to the already seen partial's ID, no gold changes|24/24 exact in two fresh process replays per condition. Genuine regrant allowed the 5,000-cent reservation; still-revoked condition refused it.|
|Accounting at the disputed cut|5,000 cents position, zero reserve after A's partial and terminal cancellation in both conditions; no double credit.|
|Scorer negative controls on passing marginal control|7/7 deliberately wrong output mutations detected. This is scorer sensitivity, not seven code mutations.|
|Two rich worlds project to identical v0 bytes|An authenticated receiver sequence of 41 before terminal 42 vs an observation of 43 after terminal 42 produce identical v0 SHA-256 (80f44be20d9d…). A verdict that distinguishes them needs additional verified information. This is an information-loss example, **not** an implemented new protocol.|

The three mismatching decision rows in each original case are 24, 28 and 30. The triggering receipt, 21, produces `reconciliation_required`. The following A decisions return `scope_frozen`. For the product, a verified-old message should not hold a lawful order indefinitely; for this v0 input, freezing rather than silently treating a new message as a harmless duplicate is defensible. Do not “fix” this by equating all receipts with the same cumulative quantity.

## Reproduce offline

From `research/memory_architecture/w1_second_scenario`, Python 3 stdlib:

```sh
python3 -B verify.py
python3 -B verify.py --cli ../w1_integrated_harness/harness.py
python3 -B receipt_control.py --cli ../w1_integrated_harness/harness.py
python3 -B collision_witness.py
```

The original candidate verdict intentionally exits **1** until the product/contract gap is resolved; reproducibility alone, the identical-ID control and the projection witness exit zero. Snapshot results: `result.json`, `control-result.json`, `collision-result.json`. Tested candidate SHA-256: `60f1edfb361ee3923bbaab5705410900a9e78059c5b172fb6f196bf290321446`. The verifier checks all fixture hashes, reproducible generation, exact coverage, a manually narrated economic-delta ledger and stable fields (not timings). The CLI is a subprocess; neither oracle nor fixture generator imports OrderGuard. Consider rerunning after any candidate change instead of treating stored outputs as current.

## Next acceptance requirement, not a delivered capability

Use authenticated receiver identity/order lineage and monotonic sequence or status watermark; define late/corrective events separately from contradictions and retain an audited reconciliation-and-resume path. A sequenced fixture must prove genuine old partials do not interrupt an already settled order, true post-terminal contradictions still block only the affected scope, and replay cannot clear or redeliver twice. Unverified timestamps alone cannot distinguish these worlds. The five other rich-source facts intentionally not scored by v0 are listed in `fixtures/rich-extensions.v1.jsonl`. This fixture does not establish cryptographic identity, realistic traffic scale, crash recovery, semantic intelligence or venue-readiness.
