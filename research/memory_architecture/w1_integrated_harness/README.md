# W1 integrated paper decision harness • v0 candidate frozen for review

A synthetic integer-cent buy request moves all the way from quoted scoped facts, to model input bytes, to a structured response and independent paper gate. There is **no model API, broker, exchange, network client or market strategy**. Success in a fixture is not a production-risk endorsement. Current disposition: **conditionally working slice, not release-ready**. The independent acceptance suite has a real failure described below.

## Run (from the Bud checkout)

```sh
python3 -B research/memory_architecture/w1_integrated_harness/harness.py \
  research/memory_architecture/w1_integrated_harness/smoke.jsonl
python3 -B research/memory_architecture/w1_integrated_harness/harness.py \
  research/memory_architecture/w1_scenario_campaign/wire-exact.jsonl
(cd research/memory_architecture/w1_integrated_harness && python3 -B -m unittest -v test_harness)
```

Accepts stdin or a positional UTF-8 JSONL tape. Outputs one JSONL response per accepted row. Exit 0 requires a complete tape; malformed row, unsupported shape or scope ordering/truncation exits 2 and reports details on stderr. Consumers must check exit status before treating the stream as a completed run. Use `--artifacts /path/to/NEW-directory` to keep the two local SQLite files for synthetic packet/ledger inspection. The default keeps them in memory. New directory required, no implicit resume. Full wire: [CONTRACT.md](CONTRACT.md).

## What is connected, and why

1. **One tape, independently scoped books.** Tenant/book is part of IDs, not a filter applied after retrieval. New evidence is archived canonically. Only fixture-declared authority and quote events can become decision facts. Notes, including repeated supposed orders in prose, do not.
2. **Existing provenance candidate**, `../w1_proof_receipt/candidate.py`: source + exact field span + read at a pinned SQLite cut + origin verification. The wire cut and store cut are distinct; both travel in the packet. We verify the resolved fact's input sequence is not later than the wire cut. No present-day facts are substituted on an old/future cut.
3. **Presentation seam.** The same candidate captures canonical bytes of a scoped packet at its local model-request boundary. Only the packet retrieved for that scope, receiver and digest reaches the stub. The stub returns a digest of the buffer it actually received, a request ID, units and a proposal or abstention; the hard gate checks that correlation. This demonstrates arrival at a local function, not network delivery, model comprehension, human read, or owner authorization. Safe abstention or bad receiver output does not reserve.
4. **Independent paper gate**, `../paper_risk_retry_candidate/candidate.py`: existing SQLite transaction reserves integer cost (wire units × admission-price cents); this bridge uses the candidate's first two integer snapshot fields in cents, **not** its legacy fixed-price reporting multiplier. Unverified delivery/fill hints leave reserve intact. A supported verified cumulative fill transfers from reserve to position only once. Authority, quote timing and current cut are deterministic preconditions; the adapter itself cannot submit anything.
5. **Inspectability.** Decision rows carry request ID, scoped evidence IDs actually presented, post-operation exposure, prospective exposure when available and exact packet digest. Timed phases summarize observable facts, not private reasoning. Phase timings are local wall-clock samples, **not** capacity/latency promises.

## Verified (this frozen revision)

- Candidate SHA-256: `60f1edfb361ee3923bbaab5705410900a9e78059c5b172fb6f196bf290321446`.
- 15/15 local cases: exact cap equality, fill/cancel/unknown, repeated ID, mismatched ID/amounts, cross-book isolation, stale/future/missing evidence, abstention/malformed adapter return, exact presentation bytes/receiver/scope, price change with pinned reservation, integer overflow guard, incomplete tape and artifact retention.
- Simulator team's process check: 30/30 scoped emitted rows; 8/8 expected decision + held exposure + projected exposure triples on the three-book D078 example. Independent results live in sibling `w1_scenario_campaign/wire-result.json`.
- **Known red, independently reproduced** on `../w1_harness_acceptance/frozen/capacity.tape.jsonl`: rows 12 and 13 present the same terminal cancellation for one order under different delivery IDs. Row 12 releases, row 13 enters reconciliation, then row 14 holds an affordable 1,300-cent request while 8,700 cents remain projected. Conflicting terminal observations must stay blocked, but consistent re-observation should not deprive a book of service. The parent review must freeze what establishes semantic equivalence and authority before extending the gate; no silent adapter fix. This is an availability/correctness failure despite funds not being over-committed.
- Noncurrent cuts produce HOLD before presenting a packet, so no model-packet digest exists on that branch. This is an observable refusal, **not** a cryptographic receipt linking the refused request (nor historical-read support). No attempt to fob off a fake model-packet hash there.

## What this experiment does not establish

Single-process, single-writer, fixed-mark buy-side exposure arithmetic, no slippage/fees, shorts, asset mix or venue-specific semantics. Aggregate prior exposure and open notional are **not** repriced. The trusted fixture is the source of limits, time, event type and paper lifecycle labels; nothing authenticates a real counterparty or proves network arrival. It archives normalized event content, **not** original transport whitespace/encoding/signatures. Scope labels are test inputs, not tenant authentication. A receipt archive and a paper ledger are separate databases; in-memory event/request replay indices are intentionally **not** a crash-resumable cross-database transaction. A fresh replay can be compared; restarting midway cannot be certified. Event records, indices and evidence grow with the session. This is not a 181-day throughput result or a GPU/model benchmark. Notes are retained but not searched or ranked for these economic outcomes. The independent simulator's deeper text corrections, memory retrieval and semantic drift tasks therefore remain outside v0, not passes.

This revision is frozen pending independent plan review. No changes to the existing proof/ledger candidates or real accounts.
