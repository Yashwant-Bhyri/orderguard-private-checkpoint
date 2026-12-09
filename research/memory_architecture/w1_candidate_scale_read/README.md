# Candidate discovery: does the small operator path need an index?

**Not on this evidence.** The actual, unmodified discovery CLI returned the two expected competing amendments in roughly 30 ms on both tested sizes. Directly reopening its *previously identified* paths read fewer source envelopes, but took longer end-to-end in our separate Python/SQLite process. A bare initial source reference cannot discover incoming amendments by primary-key lookup. Nothing here justifies introducing another index or calling a single result authoritative.

| Fixed synthetic records | Full operator CLI: envelopes touched; corpus input | Full CLI median | Known-path reopen: source work | Reopen CLI median | Result |
|---:|---|---:|---|---:|---|
| 16 | 16 visited; 10,536 bytes parsed | 29.354 ms | 3 archived envelopes, 1,712 logical source bytes; 1 extra snapshot-marker read | 46.340 ms | Both emitted the **same 3,217 bytes** |
| 128 (larger, max enrolled tier) | 128 visited; 151,855 bytes parsed | 29.599 ms | Same 3 envelopes + marker; same payload | 45.515 ms | Identical 3,217 bytes |
| 129 (limit control) | 153,120 bytes parsed; rejected before source iteration | Not used as a timing measurement | No successful first-discovery receipt to replay | Not run | `CORPUS_BUDGET_EXCEEDED`, no candidates |

[Medians, individual wall times, digests, costs and citations](measured.json). Eight fresh CLI processes per arm per measured tier, alternating which arm went first. Wall time runs from process launch to exit after stdout is captured, **including interpreter/import, parsing, SQLite and rendering as applicable**. This is not a cold disk run, a service SLO, or evidence that SQLite is intrinsically slower. Logical payload bytes are not device I/O, SQLite pages, or RSS. The 897-byte replay receipt, the 64-byte marker value and the common query are separate from the 1,712 source bytes.

**Operator paths.** For first discovery, `bench.py` shells out to the [actual adapter CLI](../w1_retrieval_scope_adapter/adapter.py) with a full on-disk JSON corpus and ordinary scoped dependency query. A separate instrumented invocation counts the unmodified function's real source-list iterations; its packet must match CLI output. For repeat review only, we gather the three unique scoped exact references from both paths in that actual response, then fetch their archived envelope bodies with existing `orderguard_memory.Memory.get` primary keys. A fourth key checks the fixture marker. We feed the recovered envelopes and the same query to the unchanged adapter function. There is no reverse-edge index; the direct route **already knows what to open**, relies on a caller-held receipt for this immutable specimen and cannot substitute for initial discovery.

The generated tier holds the focal fork plus a mirror book that deliberately reuses occurrence IDs. Additional unrelated filings appear in both the focal scope and other scopes. The labeled synthetic fork has exactly two expected visible candidates: `folio-11` quoting `[violet lamp]` and `folio-7` quoting `[five lamps]`. Both routes independently preserve the intended scope, both competing leaves, their span hashes and their seed-to-leaf paths. Output equality was checked byte-for-byte in every timed invocation; the cited bytes were also recomputed from original fixture text. That establishes the expected set for this declared specimen, not corpus completeness in general.

**Unmeasured:** unknown/mutated receipts, live corpus changes, real publisher binding, disk cold starts, concurrency, longer chains, performance above 128 nodes, network, private data and external systems. Preloading/archiving and first discovery are reported separately rather than hidden inside a “fast lookup” comparison. The synthetic snapshot marker is a fixture identity, not a production coverage proof. No common-clock decisions, orders or economic effects.

Reproduce from this folder, using the checkout's local Python, all offline:

```sh
../../../.venv/bin/python -B bench.py bench --output /tmp/og-candidate-scale-fresh.json
```

Use a new output filename; temporary fixture databases are discarded after the run. Expect identical candidate output hashes, not identical process timings.
