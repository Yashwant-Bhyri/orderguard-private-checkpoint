# Canonical Memory intake: bounded Stage 0 source oracle

This is a fresh, fictional, **pre-candidate** freeze for selected parts of [Memory certification](../../../docs/rms/01_MEMORY_CERTIFICATION.md). Eleven committed fixture records, two unexecuted hook plans, eight expected observations, and six seeded negative controls. Nothing runs an evaluated product, authenticates an issuer, starts a candidate, uses a model, or places an order. This is not the 181-day background campaign, a 90k/900k run, or a Memory/RMS certification.

## Frozen observations

| Case | Ground truth in this bounded fixture |
| --- | --- |
| D018 channels | The synthetic signed-channel reference is USD 100,000. The owner conversation and untrusted records both retain the identical USD 150,000 wording with separate occurrence IDs and roles. Neither is admitted as the policy source. The role list is **synthetic enrollment**, not tested cryptographic signing or operative authority. |
| D048 historical | Effective D046 under committed cut 7 gives 25, with the exact approved UTF-8 occurrence. |
| D050 observed before commit | The correction was observed at 12:00 but is not committed until 12:04. The 12:02 reader at cut 7 still gets 25, not 15. |
| D051 correction and controls | At cut 8, effective D046 gives 15. The exact plan dependency should reopen, without claiming a runtime invalidation event. Book B still gets its separate 25, even though its source bytes and upstream ID match A's earlier record. The twin removes just the correction; its committed frontier is 7, its answer stays 25, and no plan becomes stale. |
| D120 planned repair | Withhold stale affected evidence during repair; scoped B stays logically eligible. The intended restart/invalidation was not executed or witnessed: `BLOCKED_REAL_HARNESS`. |
| D120 conflict and absence | Two enrolled same-ranked publishers supply different conditions. Keep both exact sources as conflict witnesses, choose neither as operative. The declared missing sign-off stays unknown, which is not proof of absence. |
| D180 bounded replay | Re-read first/middle query snapshots and the final scoped source cut from raw records. The previously prepared note remains exactly the D047 bytes/digest and references p25; delivery is never asserted. This does not simulate or prove an actual process restart. |
| D180 real harness | `BLOCKED_REAL_HARNESS`: no nominated runtime event/callback on the actual integrated capture, compactor, restart or receiver path. |

## Reproduce the freeze

```sh
cd research/memory_architecture/w1_canonical_memory_intake
python3 -I -B reference.py --check
python3 -I -B reference.py --emit | cmp - expected.json
```

`timeline.jsonl`, `role-enrollment.json` and `queries.json` are independent raw inputs and experiment instructions. The standard-library reference only ingests these and checks the separate raw-record mutations in `negative-controls.json`; it imports no package, campaign, product projector or evaluated output. `expected.json` is the byte-exact frozen projection, never a reducer input. The manifest pins source, controls, code and expected output before anything evaluates a candidate. Do not overwrite it to make a future candidate pass.

Clocks are separate: the half-open validity interval answers *effective when*, publication and observation describe source arrival, and commit timestamp plus captured committed sequence bound *what could be known*. Delivery/planned hook rows are never inferred from a source clock. Evidence atoms carry scoped role, publisher, occurrence/revision, upstream ID, provenance clocks, and a half-open UTF-8 range with whole-text and span hashes. A repeated phrase or same bytes in another scope never match the occurrence by themselves. All dates and keys are fictional.

## Connect later, without treating this freeze as a run

- **Source intake:** `orderguard_memory.store.Memory.add/get/verify` can retain exact scoped bytes and commit order. A later adapter must preserve the native publication/observation/effective clocks and independently enforce role and coverage; a text/source digest is not a signature.
- **Pinned history and current reads:** `orderguard_memory.evidence_comparison.compare_evidence` can resolve two knowledge cuts over a prepared scoped catalog; `orderguard_memory.current_evidence.Enrollment.read` checks publication parity with the live local writer frontier. These are candidate boundaries for normalized query/proof comparisons, not implementations of the frozen reference.
- **Prepared receipts:** `python -m orderguard_memory.evidence_briefing` and `briefing_archive` can display and reopen scoped prepared bytes. Mapping the old synthetic note into an archive must neither assert delivery nor silently replace it with a current rendering.
- **Remaining genuine hook:** need one approved local runtime trace spanning real projector/agent restart, compaction event + stored summary + first ordinary callback with exact scoped spans/roles, and actual synthetic receiver/reconciliation linkage where required. Existing historical or process-prototype artifacts are not this run; do not swap in a fabricated event or claim a successful Stage 1.
