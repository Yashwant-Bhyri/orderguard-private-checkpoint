# OrderGuard: build the harness and simulator in parallel

**Internal design checkpoint, December 9.** Engineer the core from first principles while a separate team builds one or two rich simulation worlds. Simulation should challenge actual harness decisions, not congratulate a generator for satisfying its own labels. This is offline execution assurance, not portfolio selection or live trading.

## 1. What the core must own, even if the model changes

Use a deterministic core with interchangeable input transport, storage and model adapters. The model sees context and returns a proposal, abstention or evidence request. It cannot sign or revise authority, mark an order filled, change a limit, release a reservation, or execute a command. No adapter is exempt from the hard gate.

1. **Ingress:** exact occurrence bytes and source/version/role; verify role/scope and normalize types. Separate what a fact refers to, when it arrived and the committed sequence at which it became visible. Persist explicit rejects and gaps. Event identity plus scope is not a timestamp. Receipt identity plus payload makes retries idempotent.
2. **Evidence assembly:** pin read cut, relevant source heads, policy epoch, pending-set version and data freshness. Preserve the ordered evidence actually shown to the model; don't recreate it with today's index. Cut nonoperative notes before required instructions. Missing or stale mandatory evidence yields an explicit hold. Search and semantic guesses are advisory.
3. **Model seam:** versioned structured snapshot and schema-validated PROPOSE / ABSTAIN / ASK_FOR_EVIDENCE, no tool authority. Test deterministic, forgetful and noisy stubs before using an authorized model. Record reported rationale and evidence links, not hidden reasoning. Judge on product outcomes, not prose.
4. **Decision and reservation:** integer cents and units, trusted fresh prices, signed current policy, and all nonterminal positions/reservations. Recheck scope and version atomically before commit. Deliberate reserved hold differs from waiting for review. The proposed paper contract persists an exact refusal; a new explicit request can be evaluated on fresh evidence. Unknown acknowledgment does not release room.
5. **Outcome and recovery:** a paper receiver's checked events advance lifecycle. Partial fills move remaining reservation into positions without releasing twice. A verified terminal event frees only the residual. Read restart/crash state against independent expected receipts. Unknown remains explicit. A scratch result cannot certify native or production semantics.
6. **Owner/operations:** user status comes from actual lifecycle and exact evidence. Record reason class, phase latency, receipt lag, queue age, false allows/holds, incompleteness, backlog/drain and storage. Add Prometheus/Grafana traces when useful; do not put raw account IDs, quotes or credentials in metric labels. CI reruns deterministic invariants before scale gates; capture schema versions, fixture hashes and rollback/replay steps.

## 2. First runnable wire: og-sim-v0

JSONL: every row has v = og-sim-v0, op, seq (positive contiguous from 1 globally), tenant, and book. Each scope begins and ends separately; interleaving allowed.

| Operation | Additional fields |
|---|---|
| begin | cap_cents, position_cents (nonnegative ints). Fixture starting parameters, not general proof of authority. |
| event | kind, id plus payload: authority → active boolean from trusted synthetic role; quote → price_cents, asof_ms, max_age_ms; note → text, non-authoritative; receipt → request_id, state in partial/filled/canceled/unknown, cumulative_units. |
| decision | request_id, units (positive fixture buy units), now_ms; optional read_cut defaults to prior sequence, adapter defaults to propose or can abstain. |
| end | No payload. |

One output per row: op, seq, tenant, book, status, reason. Decisions also include verdict (ALLOW/REFUSE/HOLD), projected/reserved cents, exact packet digest and ordered evidence IDs. Measure every attempted decision, not just fills. Replay stable correctness fields separately from volatile timing. Include a clean allow, a stale read, a missing input, over-cap proposal, unknown receipt that cannot release, and authoritative terminal release.

**What v0 does not claim:** not a full signed-policy service, durable cross-process admission, portfolio strategy, whole W1 Memory, actual OpenCode compaction, external model calls, or venue integration. Rich fixture history can keep source revisions, due obligations, publication times and complete receiver facts; a versioned translation declares omitted v0 events and untested assertions. Never silently revise the wire. If a limited contract cannot represent a critical decision correctly, report the gap before widening.

## 3. Parallel owners and measurable gates

- **Core builder:** build/rerun the versioned CLI, deterministic gates, adapter stub, trace and reason codes. Own one directory and demonstrate a tiny positive/negative smoke.
- **Simulator:** one 181-day synthetic institution with corrections, meaningful routine noise, competing paper orders and a separate clean control. Small exact slice first, then expanded chronology via seeds. Only add a second structurally distinct scenario (e.g. lawful mandate change and reordered receipt) if it tests something new. No claim that generation is ingestion or throughput.
- **Independent acceptance:** freeze oracle and expectations before reading the candidate; assess every decision and reservation. Include mutation controls and equal conditions. Report separate verdicts for machine, semantic and scale.
- **Bud:** own interface, cross-lane decisions and verification. Resolve disagreement as a test issue or design issue with evidence, then rerun the failing pair. Keep existing independent Memory and paper-order packets separate.

**G0 Fidelity:** exact small tape drives the actual harness CLI and every normative decision matches the independent oracle. Check same-tape repeatability and a matched one-cause variant.  
**G1 Robustness:** scoped authority/time/corrections and receiver lifecycle on multi-day tape; bounded races and actual process restart/crash. OpenCode native runtime separately verified, not inferred from stub.  
**G2 Performance:** measured environment, preloads separate from offered/acked/committed rates; repeat cold/warm, hot-book and late-receipt bursts; report tail, queue age, drain and RSS/storage. Then try 90k and 900k mixed loads from the existing scale spec. Deliberate stall and false acknowledgment controls must be observed.  
**G3 Product intelligence:** real model only after machine acceptance and route authorization. Fixed evidence budget, rules-only and forgetful baseline, same frozen cases, track unsafe approval vs clean pass, useful escalation, grounded evidence, drift, cost and latency.  
**G4 Operations:** deterministic CI regression, verified recovery and rollback, monitoring thresholds with evidence; separate later authorization for real external adapters and credentials. No live connection in this design.

G0 is underway. An individual test, generated dataset, or single-host proof does not move the other four gates.
