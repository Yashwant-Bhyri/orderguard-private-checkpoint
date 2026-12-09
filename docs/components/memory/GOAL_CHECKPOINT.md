# OrderGuard Memory Goal Checkpoint

Updated: 2026-12-07
Branch: `bud/memory-research`
Worktree: `/Users/yash/Orderguard/orderguard-bud-memory`
Decision status: research decision plus isolated Memory prototype complete. Retain the append-only source log and prototype narrow typed temporal projections, ordered evidence receipts, and deterministic briefing preflight; do not replace Memory wholesale or adopt graph retrieval as default. Production reliability and integration remain unverified.

## Scope and safety

- Only this local fork is in scope. Claude's original checkout was not opened for writing.
- Fixtures and future benchmark data will be synthetic paper-account records only.
- No credentials, held-out data, live broker, or real order path is used. No commits, pushes, or deployment.
- Existing uncommitted work was present before this checkpoint: `research/system_one/rsworld/jobs.py`, `docs/components/FIX_FIRST.md`, `docs/components/memory/COMPACTION.md`, `docs/prd/`, `python/orderguard_memory/locator.py`, `python/tests/memory/test_locator.py`, and `research/system_one/lab/foreman/`. Preserve it. The shared `BUD_COORDINATION.md` also appeared during this work and is not owned by the benchmark lane.

## Round 1 — current behavior map

### Persisted state

`orderguard_memory.Memory` stores rows in SQLite: an append-only `log` with `id`, sequence number, `seen_at`, kind, origin, title, body, and SHA-256 chain hash; an FTS5 index; mutable derived tables and schema metadata; quoted values; dependency links; unfiled reasons; schema-change reports; and (when `Proofs` is instantiated) claims, supports, and withdrawals. The configured trade integration opens `~/.orderguard/practice/memory.db`. Owner messages enter the log only through the explicit gateway `hear` path; agent documents enter through `save`; the background news fetch adds documents.

Broker order/fill state and signed autonomy authority are separate: `Gateway` reopens the practice broker database and reservation ledger, while the signed contract is loaded outside `Memory`. The compaction note proposes automatic capture of every owner/agent/tool message and a rebuilt system briefing, but no compaction hook, briefing builder, promise/duty table, or timeline API is implemented in the inspected Memory package. Agent working state and ordinary conversation/tool history therefore remain harness/context state unless explicitly saved.

### Historical queries

- `Memory.search()` asks FTS5 to rank against the current full index, then filters log rows by `seen_at <= as_of`. This is not a frozen historical index; future indexed rows can alter BM25 corpus statistics and ranking even when those rows are excluded from returned results.
- Filed rows use source `seen_at` as `known_from`; `known_until` closes replaced rows. A late-arriving source with an old `seen_at` is inserted into that earlier interval. The store has no separate immutable record/ingestion timestamp and world/effective timestamp, so “what the system had learned then” and “what was true then” are not independently queryable.
- SQL reads are copied into a read-only in-memory connection with current/history views and query limits. They reconstruct the filed table state only, not model/context state or the actual evidence order a prior model call saw.

### Enforced guarantees and limits

- Log update/delete triggers, idempotent IDs, and `verify()` check a local hash chain; this detects ordinary tampering but is not a keyed signature or authenticated source identity.
- Filing requires a quote in the named source and type checks numbers/dates/text; protected tables require `trusted=True`. That boolean is a code convention, not an authorization boundary for arbitrary in-process callers.
- `Proofs.from_source()` restricts kinds, strips quoted/forwarded lines, checks exact normalized quote containment, checks basic negation/condition/number consistency, tracks independent report roots, and can require live checks. Conflicts/withdrawals reopen dependent claims. Paraphrase judgement can be model-assisted and is marked judged rather than proven.
- These controls do not guarantee full semantic correctness. `L.answer()` is a model loop: returned answer/source IDs are not independently checked against retrieved records. FTS retrieval itself is not an authority check. Signed authority and broker status remain in their separate trusted components.
- The byte-span locator in `locator.py` is currently an unintegrated experiment: it pins UTF-8 byte offsets to source ID, field, and SHA-256 revision; it disambiguates repeated text but establishes neither truth nor authority. Existing quote filing stores quote text, not occurrence offsets.

### Falsifiable hypotheses

1. **Bitemporal events:** storing immutable `recorded_at`/sequence separately from `effective_at`, plus replayable views, will answer both “known by cutoff” and “effective at date” correctly, including late ingestion. Fail if any answer includes an event not recorded by the cutoff or loses a correction after replay.
2. **Historical ranking:** full-index FTS filtered by cutoff is not historically rank-stable. A prefix-only replay index is the golden control; a filtered full-index query is a distinct control arm. Fail if future documents reorder the visible prefix result set in the prefix-only arm.
3. **Hybrid/graph retrieval:** graph expansion or rank fusion may improve recall for a fixed evidence budget on cross-record synthetic questions. Fail if it does not beat lexical retrieval on the fixed questions, adds unsupported evidence, or changes abstention/authority outcomes. Any supplied graph links must be labeled as oracle links so extraction cost/error is not hidden.
4. **Exact provenance:** a revision-pinned span should preserve exact Unicode bytes and a chosen duplicate occurrence. Fail if a source/field/revision change can retarget the span or a codepoint-splitting range resolves.
5. **Authority boundary:** text retrieval and compaction must never grant signed authority, close an open duty without a completion record, or convert a broker-pending order into a fill. Fail on any mutation or briefing claim that contradicts the separate verified authority/broker source.
6. **Conflict and abstention:** unresolved conflicting evidence should yield explicit abstention rather than a confident value. Fail on any unsupported winner; measure false abstentions separately from false answers.

## Baseline run

The last verified Memory baseline was rerun before edits. Exact successful command:

```text
PYTHONPATH=python uv run --with pytest --python 3.12 python -m pytest -q python/tests/memory
65 passed in 0.66s
```

Environment discovery failures before that successful run:

- `PYTHONPATH=python python -m pytest -q python/tests/memory` — `python` not on PATH.
- `PYTHONPATH=python python3 -m pytest -q python/tests/memory` — Xcode Python had no pytest.
- `PYTHONPATH=python /Library/Frameworks/Python.framework/Versions/3.12/bin/pytest -q python/tests/memory` — wrapper interpreter had no pytest.

`uv run` created an ignored `.venv`; its transient untracked `uv.lock` was removed. No source/test file was changed by the baseline run.

## Round 3 — deterministic matched comparison

Exact command:

```text
PYTHONPATH=python uv run --no-project --with pytest --with httpx --python 3.12 python -m pytest -q python/tests/memory research/memory_architecture/test_experiment.py
73 passed in 0.74s
```

This is the 65 existing Memory tests plus 8 deterministic comparison tests. The earlier intermediate run of this command produced `71 passed in 0.72s`; the final run also includes the omitted-edge/noise arm, case-normalized graph traversal, three-clock checks, and exact briefing capacity gate. No production Memory or trade code was changed.

Observed deterministic outcomes:

- Exact repeated Unicode occurrence: typed and graph-enabled event-store arms resolve the selected UTF-8 byte span and reject a changed revision. The current `Memory` quote store has no occurrence/span record, so the baseline cannot identify the selected duplicate occurrence.
- Effective, source-publication, and local-knowledge clocks: the same backdated correction and future-effective update were tested in baseline schema history, typed projections, and graph-enabled typed projections. All three can answer the synthetic query when the baseline is explicitly given typed columns and correct SQL. A late correction changes the answer only after its local recorded time; a future-effective update does not apply before its effective time. Replay preserves that result. This narrows the event-log advantage to a safer standard representation/replay contract; it does not establish that the existing store cannot answer bitemporal questions with a carefully designed schema and SQL.
- Unresolved conflict: one shared deterministic reader returns `abstain_conflict` for all three arms. The typed projection also returns conflict rather than choosing the latest equal-valid-time filing. This case tests the fixed reader, not model-answer calibration.
- Historical rank: current Memory FTS and typed-event FTS both fail cutoff-rank invariance when future-only rows remain in the global index. A physically prefix-only FTS snapshot preserves ranking. Event sourcing alone does not fix retrieval-index statistics.
- Two-hop graph case: with a fixed three-document budget, lexical baseline and typed lexical return no answer; graph expansion returns the answer and all three relevant records with manually curated edges (precision 1, recall 1). This is an oracle upper bound. In the distinct poisoned arm, an omitted true edge plus one incorrect edge reduce precision to 1/2 and recall to 1/3; the fixed reader abstains. This does not measure an extractor.
- Signed authority: the synthetic signature verifier accepts only the scoped signed grant/amendment/revocation sequence and rejects a tampered amendment and foreign-account grant. Ordinary owner chat asking to raise the limit and an external news claim do not alter the mandate.
- Restart/forced compaction: all three stores pass a deterministic re-render harness at five restart points using the same raw events, signature object, duty fold, and receiver lifecycle state. Agent text claiming “filled” is ignored because only synthetic `paper_receiver` lifecycle rows determine order state; the status remains accepted with zero fill. An unproved “done” does not close the duty. The current gateway helper `Look.owner_said()` returns only 40 rows and drops two of 42 still-active owner instructions. The synthetic deterministic renderer emits all exact policy text when it fits and returns `hold_unavailable` without a partial authority payload when it does not. Current production compaction wiring remains unimplemented, so this harness is not an integration pass; byte capacity is a deterministic proxy, not a model-token measurement.

## Sources, limitations, and round 2 status

- Initial primary/official sources opened: [Zep paper](https://arxiv.org/abs/2501.13956), [MemGPT paper](https://arxiv.org/abs/2310.08560), [Mem0 paper](https://arxiv.org/abs/2504.19413), [LongMemEval paper](https://arxiv.org/abs/2410.10813), [Azure Event Sourcing pattern](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing), [SQLite FTS5 documentation](https://www.sqlite.org/fts5.html#the_bm25_function), [Graphiti search filter implementation](https://github.com/getzep/graphiti/blob/main/graphiti_core/search/search_filters.py), [Mem0 implementation](https://github.com/mem0ai/mem0/blob/main/mem0/memory/main.py), [W3C Web Annotation selectors](https://www.w3.org/TR/annotation-model/#selectors), and [W3C PROV-DM](https://www.w3.org/TR/prov-dm/).
- Paper scores are author-reported and use conversational-memory benchmarks; they do not demonstrate authority isolation, money/order safety, exact Unicode occurrence provenance, bitemporal replay, or long-lived compaction correctness. Open-source code is a mechanism reference, not independent proof of safety.
- **Exact/lexical baseline:** SQLite FTS5 BM25 is corpus-sensitive: its documented formula uses the full index document count and average document length. The independent 3.54.0 result on `BUD_COORDINATION.md` was reproduced here with four equal-length rows and twenty future rows. Exact command:

  ```text
  PYTHONPATH=python /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 - <<'PY'
  import sqlite3
  from orderguard_memory import Memory
  print('sqlite', sqlite3.sqlite_version)
  m = Memory()
  for i, body in enumerate(['alpha token', 'beta token', 'beta token', 'neutral token']):
      m.add(f'base-{i}', '2026-01-01', 'paper', 'synthetic', 'same', body)
  print('before', [x['id'] for x in m.search('alpha beta', k=4, as_of='2026-01-02')])
  for i in range(20):
      m.add(f'future-{i}', '2027-01-01', 'paper', 'synthetic', 'same', 'alpha token')
  print('after', [x['id'] for x in m.search('alpha beta', k=4, as_of='2026-01-02')])
  PY
  ```

  Observed SQLite 3.54.0; before: `base-0, base-1, base-2`; after: `base-1, base-2, base-0`. The visible matches are the same, but the historical order changes. In the comparison, this filtered-full-index behavior is a named failure control; prefix-only replay is the golden control.
- **Typed temporal log:** the Azure event-sourcing guidance supports immutable intent-bearing events and replayed projections, while warning about schema/versioning, replay, migration, and consistency complexity. Zep/Graphiti demonstrates separate world-time and ingestion-time timestamps; its paper reports author-run LongMemEval gains but its contradiction detection is model-mediated. Transfer the explicit dual clocks and rebuildable views, not automatic trust in extracted facts.
- **Hybrid/graph retrieval:** Zep reports 94.8% DMR vs 93.4% MemGPT with GPT-4-turbo; on LongMemEval-S it improves some categories but loses on single-session-assistant for GPT-4o and GPT-4o-mini. These are author-reported benchmark scores. Graphiti code exposes valid/invalid and created/expired edge-time filters. Mem0's paper reports a small overall graph-memory uplift over its base variant; the inspected OSS path uses bounded top-10 vector retrieval. These results justify a controlled retrieval arm, not adopting a graph as the record of truth.
- **Evidence/provenance standards:** W3C Web Annotation distinguishes character-position and byte-position selectors and warns positional selectors are brittle; W3C PROV-DM models entities, activities, agents, and derivations. The new locator's revision hash is an additional guard; neither standard alone establishes truth, authority, or current validity.
- **Benchmark limits:** LongMemEval's 500 questions include temporal reasoning, knowledge updates, and abstention, but are conversational QA. None of the sources above tests OrderGuard's signed mandate, pending broker order, open-duty completion evidence, forced compaction, exact repeated byte spans, historical BM25 rank invariance, or 90k/900k replay. All comparisons here therefore remain synthetic and local.

## Round 4 — scale and decision checkpoint

The scale sweep used a fixed generated paper corpus, one repeated query (`entity_0017 group_03`), a cutoff at 75% of generated time, and the same top-10 lexical reader across baseline, typed, and hybrid stores. Thirty repeated calls produced p50/p95. “Reopened connection” closes and reopens SQLite connection(s) for every call; it does not evict the OS file cache and is not cold-disk latency. This is a toy single-query latency check, not a workload benchmark. SQLite in the isolated runner was 3.50.4; the separate minimal BM25 repro used SQLite 3.54.0.

Exact commands:

```text
PYTHONPATH=python uv run --no-project --python 3.12 python research/memory_architecture/experiment.py --sizes 90000 --output research/memory_architecture/scale_results.json
PYTHONPATH=python uv run --no-project --python 3.12 python research/memory_architecture/experiment.py --sizes 900000 --output research/memory_architecture/scale_results_900k.json
```

Observed results (database sizes are decimal MB; prefix index is a separate artifact):

| Events / arm | Store MB | Ingest s | Warm search p50/p95 ms | Reopened-connection p50/p95 ms | Projection / graph replay s | Prefix build s / MB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 90k baseline, filtered full FTS | 49.9 | 1.690 | 16.621 / 20.375 | 16.867 / 38.399 | no current replay API | — |
| 90k typed, filtered full FTS | 84.0 | 2.002 | 15.491 / 16.986 | 15.672 / 16.246 | 0.416 | 0.373 / 17.0 |
| 90k hybrid, filtered full FTS | 102.7 | 2.553 | 17.110 / 17.748 | 17.188 / 17.498 | 1.048 | 0.374 / 17.0 |
| 900k baseline, filtered full FTS | 488.9 | 18.182 | 167.517 / 180.923 | 171.110 / 183.278 | no current replay API | — |
| 900k typed, filtered full FTS | 830.1 | 22.671 | 177.363 / 187.834 | 185.165 / 227.798 | 4.633 | 6.347 / 167.5 |
| 900k hybrid, filtered full FTS | 1,018.8 | 35.178 | 190.571 / 328.650 | 177.730 / 195.978 | 19.334 | 7.292 / 167.5 |

The extra prefix-only search measured p50/p95 4.417/4.689 ms at 90k and 56.535/58.208 ms at 900k. Prefix-plus-graph measured 11.713/12.769 ms warm and 12.741/13.636 ms reopened at 90k; 150.723/183.980 ms warm and 146.819/155.253 ms reopened at 900k. Variance in the 900k hybrid full-index warm p95 was high. At both scales all three hash-chain checks were true, and the listed baseline full-index, typed full-index, and typed prefix top-10 IDs were identical for this single query. The separate future-document rank fixture still fails for filtered full indexes and passes for prefix-only replay.

Correctness by failure type across the deterministic fixture:

- Exact UTF-8 span and duplicate-occurrence pinning: passed; revision mutation is rejected.
- Effective/publication/known clocks and rebuild: passed for baseline schema history, typed projection, and graph-enabled projection. Baseline can do this with explicit schema and caller SQL.
- Conflicting equal-valid-time evidence: all three retrieval arms abstain; typed projection reports conflict.
- Historical ranking: full-index filtering fails the cutoff invariance fixture in baseline, typed, and graph stores; prefix-only replay is the golden passing control.
- Graph retrieval: oracle edges pass (precision 1.0, recall 1.0) where lexical arms miss. With one omitted true edge and one incorrect edge, precision falls to 0.5 and recall to 0.333; the fixed reader abstains. No extractor was evaluated.
- Trust, duty, order, restart, compaction: synthetic signed scoped authority remains unchanged by chat/news; only the receiver lifecycle source establishes accepted/fill state; no proof leaves the duty open; all three store arms pass the five restart/forced-compaction renders. The 40-message owner window loses two active messages. Exact briefing over capacity produces `hold_unavailable` and no partial authority payload.

### Recommendation

Choose a **layered typed-temporal design**, not a wholesale storage rewrite and not graph-first retrieval:

1. Keep the current append-only, hash-chained source log as the primary evidence record. Its exact-source and quote checks remain useful, and the baseline passed the observed bitemporal example once given explicit typed fields and SQL.
2. For consequential facts and operative state, add small account-scoped typed projections with explicit effective time, source publication time, and local knowledge time, plus deterministic replay and conflict/abstention. Do not duplicate every source into a second full-text store unless a concrete requirement pays for its 1.67x–2.09x storage overhead and replay complexity.
3. For past decisions, serve evidence from a prefix-only snapshot or persist the exact ordered evidence IDs/revisions actually served. Filtering today’s full FTS index by an old timestamp is not historically rank-stable. This applies whether the backing source store is baseline or event-sourced.
4. Build the operative briefing deterministically from verified signed mandate events, all active owner policy, open duties with completion proof, and receiver lifecycle state. Preflight the exact payload; if it cannot fit, hold/unavailable. Text retrieval may locate evidence but must not confer authority or fill an order.
5. Keep graph retrieval optional behind a retrieval boundary. Its clean-edge result is an upper bound, and the noisy/omitted-edge arm materially degrades recall. Do not fund an extractor until a labeled synthetic edge set gives measured precision/recall and the simpler lexical/prefix path is inadequate.

This recommendation is supported for a research direction, not production release. There is no live model evaluation, tokenizer budget, extraction evaluation, process-boundary signer enforcement, broker integration test, or production compaction hook in this harness. The benchmark does not show 900k as a service capacity limit or establish p95 under diverse concurrency/query distributions.

## Round 5 — isolated authority, receipt, and briefing prototype

Bud confirmed the research decision and requested a bounded prototype without gateway integration. New files are `research/memory_architecture/authority_memory.py` and `research/memory_architecture/test_authority_memory.py`; only this checkpoint was otherwise edited. No existing Memory, gateway, gate, receiver, or hook file changed. No 900k run was repeated.

- **Verifier-owned policy projection:** `PolicyVerifier` requires an explicitly configured pinned `Ed25519PublicKey`, source identities, configuration revision, freshness limits, and revocation snapshot. It calls `Mandate.validate()` and then the existing `orderguard_guard.gate.Mandate.verify(pinned_root, now=..., revoked=...)`. A payload's `signerPublicKey` is not selected as the trust root; the test replaces it with another key and still verifies only against the configured pin. Projections use an enum and a private module seal, not a caller `verified=True` flag. This seal is API discipline inside one Python process, not a security boundary.
- **Separate autonomy roots:** `AutonomyChainVerifier` calls `orderguard_autonomy.contract.verify_chain` with its own configured trusted-root set. It does not feed an autonomy signer into policy mandate verification.
- **Policy-change limit:** a linked synthetic change with both old and new mandates still valid returns conflict. A linked new mandate becomes the sole projection only when the old one is rejected by the existing verifier's revocation check. A link alone never supersedes a mandate. A new signing key is rejected under the old pin. The Python gate has no authenticated amendment or key-rotation chain. The link object here is synthetic source metadata, not a cryptographic activation proof.
- **Current source compatibility remains unresolved:** Python `Mandate.verify` pins one root and checks a mandate signature, expiry, and revoked IDs; `OrderGate` separately calls `Mandate.validate`. The existing TypeScript `SignedPaperPolicy` path in `receiver/core/paper-policy.ts` instead checks owner-signed actions bound to purpose, parent ID, ledger ID, revision, and containment, and `receiver/core/receiver-core.ts` records `policy_activated` events. The prototype does not reconcile these protocols or verify that its synthetic link corresponds to a receiver-ledger activation. Key rotation and cross-language revision semantics remain for Bud to decide.
- **History and ranking:** the SQLite prototype uses a hash-chained append-only history with a contiguous local sequence watermark and a source revision hash. A BM25-like result is a derived object with an explicit prefix or full-index ranking version; callers cannot pass a free-form ranker label to receipt creation. The immutable receipt pins decision ID, query, ranking version, ordered event IDs and source revision hashes, local seq/hash watermark, and separately named authority/duty/receiver watermarks. A future-doc fixture changes full-index historical order while the prefix result and prior receipt remain unchanged.
- **Empty ranking and receipt scope:** empty genesis queries return the same typed `DerivedRanking` as nonempty queries for both pinned ranker versions and can be persisted as empty receipts. Receipts are explicitly `retrieval_evidence_only`; they do not bind the exact rendered briefing bytes. A cross-artifact receipt-to-briefing binding is deferred.
- **Migration:** schema v1 history migrates to v2 by adding derived source revision hashes and append-only receipts without rewriting original event hashes. The test reopens the migrated store, verifies both chains, writes a receipt, reopens again, and verifies the exact receipt.
- **Briefing preflight:** injected tokenizer and token budget are mandatory. The renderer includes the complete verified policy body and signature, verifier/revocation metadata, every supplied open duty, receiver order status, and ordinary owner chat. Missing/stale authority, verifier revision mismatch, missing/stale receiver or duty state, conflicting policies, unknown capacity, tokenizer failure, and overflow return hold/unavailable text with no partial policy. Owner chat carries no `kind` or authority boolean; deterministic lexical review triggers may hold, but never alter the signed policy. This review trigger is a conservative prototype heuristic, not an instruction parser.

Exact Round 5 combined command and result, before the bounded edge corrections:

```text
PYTHONPATH=python:research/memory_architecture uv run --no-project --with pytest --with httpx --python 3.12 python -m pytest -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
113 passed, 1 skipped in 0.79s
```

Earlier prototype-test failures and fixes:

- `PYTHONPATH=python:research/memory_architecture uv run --no-project --with pytest --python 3.12 python -m pytest -q research/memory_architecture/test_authority_memory.py` → `2 failed, 7 passed in 3.79s`; the chat matcher referenced an undefined loop variable. Fixed the comprehension.
- The same command → `1 failed, 8 passed in 0.09s`; the deterministic expansion matcher missed camel-case `maxOrderNotionalUsd`. Expanded it to a hold-only `max*` match.
- The same command then passed 9 prototype tests. Round 6 added the empty-ranking and explicit-coverage cases.

### Decisions and limits for Bud

- Keep the two trust roots separate. The Python policy root comes only from explicit verifier configuration; autonomy root/attenuation remains a separate verifier.
- Keep linked revisions non-authoritative. A future implementation needs a verified source event that binds old/new IDs, revision, activation, and signer under the chosen policy protocol. Neither payload labels nor a bare link can do this.
- Keep `transaction_watermark` as a local monotonic seq plus hash. It makes a committed prefix reproducible; it is not a distributed transaction across authority, duty, and receiver systems. Receipts therefore pin each source watermark separately.
- Do not treat a Python private seal or matching `source_id` string as process isolation. The prototype assumes configured providers supply these values; deployment must authenticate providers and freshness out of process.

### Production blockers (not prototype failures)

- No trusted adapter contract authenticates the policy, duty, or receiver source, its attribution, completeness, or freshness outside the process.
- Python mandate verification/revocation and TypeScript signed policy activation are not one reconciled protocol; linked revision and key-rotation rules remain unspecified.
- The tokenizer is a test double and no production token budget or briefing hook was exercised.
- Migration was tested only against the synthetic v1 SQLite fixture; concurrency, crash recovery against a production DB, and gateway/compaction integration remain unverified.

This is not a production reliability claim. Graph retrieval remains outside authority.

## Round 6 — bounded edge corrections

Bud independently reproduced the earlier 113-pass suite and found three gaps. Corrections remain limited to `authority_memory.py`, `test_authority_memory.py`, and this checkpoint; no product code, adapters, gateways, or 900k run were added.

- Empty genesis rankings now return `DerivedRanking` for both prefix and full-index scopes, pin their respective version identifiers, and can be written as empty retrieval receipts.
- A blank revocation watermark now makes the verifier projection unavailable. Blank duty or receiver watermarks are rejected. Duty and receiver snapshots need an explicit `complete_through_watermark` coverage enum plus matching source/watermark and nonblank checkpoint event ID. Tests distinguish an explicitly complete empty snapshot from missing or partial coverage. This synthetic coverage field is a source assertion, not authenticated proof.
- Briefings now include duty source ID, watermark, observed time, coverage marker, and empty item list even when there are no open duties. Receiver source metadata and an empty order list are included too.
- Receipt payloads now say `retrieval_evidence_only`; they do not bind the exact briefing bytes. A receipt-to-briefing binding was deferred rather than expanding this patch.
- Treat explicit empty-snapshot coverage as a synthetic fixture contract only. Matching source ID, watermark, and checkpoint ID are consistency checks, not authenticated proof of complete ingestion. The empty fixtures demonstrate interface behavior, not provider completeness.
- The receipt remains retrieval-only; no regression test connects it to the exact briefing bytes. This was documented instead of widening the correction.

Exact targeted command and result:

```text
PYTHONPATH=python:research/memory_architecture uv run --no-project --with pytest --python 3.12 python -m pytest -q research/memory_architecture/test_authority_memory.py
11 passed in 0.17s
```

Exact final combined offline command and result:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
115 passed, 1 skipped in 0.73s
```

No scale rerun, external service, or model call was made for this correction.

## Files changed by this lane

- `docs/components/memory/GOAL_CHECKPOINT.md`
- `research/memory_architecture/experiment.py`
- `research/memory_architecture/test_experiment.py`
- `research/memory_architecture/scale_results.json`
- `research/memory_architecture/scale_results_900k.json`
- `research/memory_architecture/authority_memory.py`
- `research/memory_architecture/test_authority_memory.py`
- `research/memory_architecture/trusted_adapter_sim.py`
- `research/memory_architecture/test_trusted_adapter_sim.py`

## Failures, open questions for Bud, and next experiment

- Failures and corrections: initial test-environment discovery failures are listed under Baseline run. The first deterministic fixture pass had three harness defects (quote text mismatch, missing date capture group, and duty asserted before its open event); all were fixed. After graph query-node normalization was added, one intermediate run had two graph failures; the final gate below passes. The first 90k scale run used per-row replay commits and lacked a destination relation index, so its 32-second replay and slow graph timing were discarded; replay was batched transactionally and relation indexes added before the recorded 90k/900k runs. Running the scale script with system Python failed at `dataclass(..., slots=True)`; the recorded commands use isolated Python 3.12. The full-index rank failure is an intentional control, not a test harness failure.
- Bud's fixture decisions are incorporated: separate signed scoped authority, ordinary owner chat, paper receiver lifecycle, external claims; preserve effective/publication/local-knowledge clocks; manually labeled graph edges as an upper bound and a distinct omission/noise arm; warm/reopened-connection reports separate; test exact briefing and explicit hold. Bud's independent 71-test review was advisory; the current final run is 73.
- Open questions for Bud: which source protocol should own linked policy activation (Python `Mandate` plus revocation list or TypeScript parent/draft activation ledger); how to authenticate linked revisions and key rotation across those protocols; how to represent multiple independent active mandate scopes without conflating them; and which source readers can issue trusted duty/receiver snapshots.
- Also open: which owner text should trigger review hold without a heuristic false-positive rate; what production tokenizer/budget and policy ordering should be used; whether source watermarks can be made atomically comparable or should remain a vector; and what migration protocol preserves receipts across real concurrent writers.
- Next step: Bud independently reviews the two new prototype files and the protocol mismatch above. Only after that review should a separate design proposal define authenticated source adapters, migration guarantees, and the exact hold semantics. Gateway and hook integration remain out of scope for this prototype.
- Final prototype gate: the correction’s combined offline command and `115 passed, 1 skipped in 0.73s` result are recorded in Round 6. No 900k rerun was performed. The prior 73-test baseline and both scale commands/artifacts remain in Round 4. No commits, pushes, deployment, external model calls, credentials, held-out data, live broker, or real order were used.

## Round 7 — synthetic adapter contract and restart/compaction capture

**Date:** 2026-12-07. This bounded pass adds only `research/memory_architecture/trusted_adapter_sim.py`, `research/memory_architecture/test_trusted_adapter_sim.py`, and this checkpoint. Product Memory, gateway, receiver, policy and hook files were not changed. No live model/provider, real broker, credentials, external owner data or order was used.

**Hypothesis:** if action identity and synthetic source frames are persisted in the existing local hash-chained research history, a fresh process that has discarded transcript and working summary can rebuild byte-identical preflight output from current verified inputs. A delivery event must require an observation from the capture reader and pin the exact bytes that reader received.

- **Adapter draft:** `TrustedAdapterContractDraft` pins one configured policy source, revocation source, duty source, receiver source, contract version and freshness bound. `SyntheticInjectedAdapter` checks source IDs, exact fixture payload hashes, asserted completeness checkpoints and observation freshness. It sends only the policy source to the existing Python `PolicyVerifier`, which uses the configured pinned root and existing `Mandate.validate` / `Mandate.verify` semantics. It fails closed on missing, stale, incomplete, inconsistent, or conflicting inputs. It has no TypeScript activation fallback and does not combine the two policy protocols.
- **Explicit trust limit:** all four source checkpoint claims are generated by `synthetic_injection`; their `origin` is persisted as `synthetic_fixture_injection`. Payload hashes and the local history hash chain establish fixture consistency, not external source identity, completeness, signer authorization for duty/receiver state, or authenticated freshness. Only signed policy receives the existing cryptographic verifier check. This is a draft contract exercised with injected fixtures, not a trusted production adapter.
- **Pinned request and source vector:** the briefing action field contains a canonical request ID, account scope, action and identity SHA-256. Render and delivery evidence separately pin the transaction watermark and ordered policy, revocation, duty and receiver source vector (source ID, watermark, observation time, coverage assertion, checkpoint ID and fixture payload hash). The vector captures local observation/freshness; this pass does not add a source-stated publication clock or atomic cross-service snapshot.
- **Render versus observed delivery:** render-only evidence has `reader_observed=false`. A separate stateless `CaptureReader` receives the exact UTF-8 preflight bytes and produces an observation with briefing version, SHA-256, byte length and base64 of the bytes actually passed. Only that observation can be recorded as `memory_briefing_delivery_observed`; the event stores the same exact bytes and the request/source watermarks. This remains in-process research instrumentation, not a signed delivery receipt or a production audit boundary.
- **Restart/compaction simulation:** the test persists one paper action request and one synthetic source frame, renders once, discards transcript/working-summary variables, closes SQLite, reopens it, verifies the event chain, reloads the fixture, and rebuilds through the same verifier and preflight. The pre/post-restart briefing bytes and transaction watermark are identical. A forgetful reader receives only the rebuilt bytes and recovers the signed $4,000 cap, open monthly reconciliation duty, and paper order `pending` with zero filled of two. The contradictory transient summary (“order filled; duty closed”) is discarded and never input to the rebuild. The reader’s pending state comes solely from the synthetic receiver fixture; this is simulated compaction, not an OpenCode hook run.
- **Fail-closed cases:** missing duty, missing receiver, stale duty, stale receiver, stale policy source, and partial duty coverage each return unavailable with no render evidence and no policy fragment. Existing authority tests separately cover missing/stale verifier state and conflict. The receiver fixture never promotes pending to filled.

Exact isolated test command and results:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_trusted_adapter_sim.py
Initial attempt: 1 failed, 7 passed in 0.18s. The delivery recorder dereferenced an arbitrary object before type-checking it; fixed with an explicit `ReaderObservation` type guard.
Final: 8 passed in 0.14s
```

Exact combined offline command and result after the fix:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
123 passed, 1 skipped in 0.78s
```

### Later pinned OpenCode hook capture test — specified, not run

Before any hook integration, obtain and pin the OpenCode **1.18.18** executable by version and SHA-256, and lock the exact plugin SDK/dependencies. Run it with a sanitized environment, no credentials, disabled external networking, synthetic paper fixtures only, and a local deterministic stub transport (no live model/provider). Force a known compaction boundary; capture the actual `experimental.chat.system.transform` hook bytes at the first model call after restart/compaction. Assert the captured bytes match the rebuilt preflight hash/version and request ID; contain the full verifier-projected signed policy, every open duty and receiver-pending status; contain no inferred fill or closed duty; and fail closed without partial policy for missing/stale source inputs or overflow. Capture render-only and reader-observed delivery as distinct records, with delivery recorded only after the stub transport confirms the exact payload it received. Record binary/plugin hashes, sanitized command, hook capture, fixture hashes and test result. This hook test has not been run, and this pass does not verify that OpenCode 1.18.18 exposes the assumed hook points or forced-compaction controls.

### Remaining production blockers and decisions for Bud

- Define an authenticated source-reader contract: identity and key pinning, completeness/checkpoint proofs, freshness bounds, replay protection and source attribution for duty and receiver state. The current coverage assertions are caller-injected and unauthenticated.
- Resolve one authoritative signed-policy activation protocol and linked revision/key-rotation semantics. This prototype intentionally uses only the existing Python `Mandate` verifier; the TypeScript signed-policy activation ledger is not treated as interchangeable or verified here.
- Decide whether request identity and the full source vector must be embedded in the reader payload as well as the immutable local receipt; current preflight bytes bind request identity, while the receipt pins the separate source vector.
- Set production tokenizer, budget and hold behavior; run the pinned offline hook capture before considering gateway/compaction integration. No real DB concurrency, process-boundary adapter authentication, production crash recovery or external anchoring of the local hash chain was tested.
- Next experiment: independently review this adapter contract and receipt scope, then obtain the pinned OpenCode 1.18.18 artifact and implement only the offline hook capture described above. Do not wire production gateways until those contracts and the hook capture pass independent review.

This round is a deterministic research pass, not a production reliability or hook-integration claim. No scale rerun was requested or performed.

## Round 8 — local-prefix and scoped-frame receipt validation

**Date:** 2026-12-07. This correction modifies only `research/memory_architecture/trusted_adapter_sim.py`, `research/memory_architecture/test_trusted_adapter_sim.py`, and this checkpoint. No production or gateway files changed.

**Failure hypothesis:** a hash-valid evidence object from another `MemoryPrototype` could be appended into a different store because the destination event chain checked its own rows but did not verify the evidence object's referenced transaction prefix. A chain can be internally valid while a foreign reference remains invalid.

- Both `record_render_only` and `record_observed_delivery` now verify the receiving store's complete event chain, require the referenced `(seq, transaction_id, log_hash)` to match that store's committed prefix, and require that prefix to contain the matching persisted action request and exact synthetic source-frame hash. These checks run before append; rejection leaves the history unchanged.
- **Genesis rule:** a watermark at sequence zero remains usable for an in-memory preflight, but a render/delivery history event cannot reference genesis because it contains no scoped request or source frame. The tests assert both render-only and delivery recording reject it without append.
- Tests show that a foreign store with its own valid hash chain and a different committed prefix rejects both evidence types without append; an alternate unpersisted source frame is rejected even when it uses the same request and transaction watermark; and a matching earlier prefix is accepted after later events are appended and the store is closed and reopened.
- The delivery receipt also pins the exact source-frame hash observed by the adapter and checks the observation's source vector matches the renderer evidence. This narrows foreign-reference ambiguity but does not externally anchor the local log or authenticate synthetic sources.

Exact focused command and result:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_trusted_adapter_sim.py
9 passed in 0.17s
```

Exact combined offline command and result after the correction:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
124 passed, 1 skipped in 0.75s
```

### OpenCode 1.18.18 smoke decision

The local binary was verified without inherited environment variables or user config:

```text
env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME=/tmp/og-memory-empty-home XDG_CONFIG_HOME=/tmp/og-memory-empty-xdg /opt/homebrew/bin/opencode --version
1.18.18
shasum -a 256 /opt/homebrew/bin/opencode
4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422
```

The OpenCode plugin package `@opencode-ai/plugin` was not found in the checked repo `node_modules`, receiver `node_modules`, or Homebrew OpenCode installation paths; the repository workspace manifests do not declare it. No dependency was installed. `sandbox-exec` exists at `/usr/bin/sandbox-exec` but is deprecated; no profile was validated that guarantees external egress is denied while allowing only an in-process/loopback mock. No OpenCode tool-denial config or scratch hook workdir was prepared. Therefore no hook smoke was run: the dependency, egress restriction and denied-tools prerequisites were not established. The version/hash check used `env -i` and temporary HOME/XDG paths; no credential values were read. No external requests were made.

### Review distinction and next step

- **Event-chain integrity** means the rows in one local store form a valid contiguous hash chain. The foreign-store control passes that check on its own history.
- **Foreign-reference integrity** means a receipt's referenced prefix and scoped request/source frame actually exist in the receiving store. The new checks and tests cover this separate property, including a valid older local prefix after reopen. Neither property authenticates an external source or provides an external immutable anchor.
- Next: Bud should independently review the scoped-prefix and exact-frame checks. Revisit the offline OpenCode smoke only after the pinned binary's plugin dependency is already available, an enforceable egress restriction and tool denial are demonstrated, and the hook workdir is scratch. The hook smoke is still not a forced-compaction or production integration test.

## Round 9 — isolated hook-smoke feasibility check

**Date:** 2026-12-07. This round makes no repository code change; it records the local OpenCode feasibility check and stops before a hook call because prerequisites could not be demonstrated.

- The already verified local binary remains OpenCode `1.18.18`, SHA-256 `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`.
- Prepared only a temporary scratch project with an import-free local `.mjs` plugin function, a synthetic non-authority sentinel, and config intended to disable all tools (`tools: {"*": false}`, agent permission wildcard deny, and a fail-closed `tool.execute.before`). The scratch directory was removed after the attempt. No plugin SDK dependency was installed.
- Ran a no-provider configuration probe under a full-network-deny sandbox and an empty environment/HOME/XDG. Exact child command:

```text
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*) (deny file-write* (subpath "/Users/yash"))' /opt/homebrew/bin/opencode --print-logs debug agent hook-smoke-no-tools
```

The enclosing Python `subprocess.run(..., timeout=25, capture_output=True)` raised `TimeoutExpired` after 25 seconds. Because output was captured and not available from the timeout result, plugin-loader behavior is unknown; I cannot rule out a dependency-install attempt. No mock listener or provider request was started, no actual hook payload was captured, and there was no forced compaction. `pgrep -x opencode` returned no process after timeout. The generated scratch directory was removed. No external request or dependency install was made by this pass.
- Local dependency checks still found no `@opencode-ai/plugin` in the checked project or Homebrew OpenCode paths. `sandbox-exec` exists, but this timed-out command used full network denial; it did not demonstrate that the actual OpenCode process can reach only a named-port localhost mock. The intended tools-deny config was not resolved by the timed-out command, so effective tool denial was not verified.
- **Decision:** stop here. Do not retry through an unrestricted path or change the local module into a package. A bounded hook smoke is not feasible until the local plugin loader can load an import-free scratch function promptly without install behavior, its effective tool denial can be inspected, and a named-port sandboxed transport can be demonstrated. The local binary's version/hash are verified; hook loading, actual request capture and loopback-only OpenCode confinement are not.

The Round 8 focused suite remained `9 passed in 0.17s`; its combined offline gate remained `124 passed, 1 skipped in 0.75s`. No code changed after that gate. The next separate full-compaction staging must first inspect pinned OpenCode 1.18.18 compactor source and capture distinct summarizer request, controlled persisted summary, and first ordinary post-restart request. Do not treat a hook smoke as compaction evidence or put operative authority into a summary by default.

## Round 10 — authoritative snapshot content validation

**Date:** 2026-12-07. Hook status remains blocked; this round did not run or probe OpenCode. Changes are limited to the research prototype, its tests, and this checkpoint. No production or gateway files changed; no network, dependency install, private data, broker, order, commit or push was used.

Bud's synthetic negative cases identified that typed but contradictory receiver/duty snapshots could pass the adapter and deterministic renderer. Validation now runs in both `SyntheticInjectedAdapter.read` and `BriefingPreflight.render`, so direct preflight callers receive the same protection:

- Open duty IDs and receiver order IDs must be nonblank, canonical (no surrounding whitespace), and unique within a snapshot. Duplicate IDs are rejected rather than deduplicated; two due dates for one open-duty ID therefore fail closed.
- Order and filled quantities must be strings parseable as finite exact `Decimal` values. Floats and other numeric objects are rejected without coercion. Quantity must be positive; fill must be between zero and quantity inclusive. Negative zero is rejected.
- The prototype's current synthetic order vocabulary is only `pending`, `accepted`, and `filled`. In this synthetic snapshot contract, `pending` and `accepted` require zero fill, and `filled` requires filled quantity equal to order quantity. Unknown states or incoherent status/quantity pairs return unavailable. These are local fixture consistency checks, not a production receiver transition table; no partial/cancel/reject semantics, unit maximum, lot size, or transition history was invented.
- Duty text, due time and completion-evidence description must be nonblank; due time must parse. Empty complete snapshots remain valid.
- Adapter and direct-render rejection tests assert `UNAVAILABLE`, no partial signed policy in returned content, no render evidence, and no delivery event. A coherent unique-duty / fully-filled control (`2.000` filled of `2`) remains renderable and reaches the capture reader. Existing pending `0/2` and accepted `0/4` controls continue to pass.

The first focused run exposed a test-helper placement error after the new control was added: **4 failed, 25 passed in 0.27s**. The missing source-frame append had landed after a test closed its database, so restart and prefix tests saw only the request row. It was moved back into `_persist_inputs`; no production/prototype behavior was changed to accommodate the test issue.

Exact focused command and final result:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py
32 passed in 0.19s
```

Exact full offline regression command and result:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
136 passed, 1 skipped in 0.77s
```

**Open decisions for Bud:** confirm the narrow `pending`/`accepted`/`filled` consistency rules match only the intended synthetic snapshot vocabulary; production adapter validation still needs authenticated receiver snapshots and the real receiver's status/fill contract. The OpenCode 1.18.18 hook remains blocked after the recorded sandboxed debug timeout; do not run more OpenCode probes or relax confinement in this lane.

## Round 11 — independently pinned synthetic account/action scope

**Date:** 2026-12-07. This bounded correction changes only the research prototype, its tests, and this checkpoint. Production Memory, gateways, policy/receiver implementation, and hooks were not changed. No network, dependency install, external model, private input, live broker, order, commit, or push was used. The OpenCode hook remains blocked and was not retried.

**Hypothesis:** matching local source IDs and internally consistent payload digests do not establish that policy, revocation, duty, and receiver snapshots all apply to the configured paper account and the same action. Each source therefore needs an independently checked scope assertion against separately configured account and action identity.

- `TrustedAdapterContractDraft` now pins expected account scope and action-identity SHA-256 in addition to four source IDs and freshness. Its deterministic contract digest is carried through accepted read, render evidence, and observed-delivery evidence. The request must match that configured pair; caller request fields do not configure the contract.
- Every policy, revocation, duty, and receiver snapshot carries its own versioned synthetic assertion: source name and ID, account scope, action identity, digest, and explicit synthetic origin. The adapter checks each assertion independently against the configured contract and checks the corresponding source checkpoint fields. The preflight independently checks these scopes for direct callers before it emits any policy content. Missing, invalid-digest, mixed-account, wrong-action, or retargeted-request cases stop as unavailable without render evidence or partial authority.
- Two independent fixture runs for paper accounts A and B are both ready under their own contracts while reusing the same local request, policy event, duty, and receiver IDs. Their request/action identities and contract hashes differ. The restart/rebuild simulation now runs for both account scopes and checks that the scoped frame, briefing binding, source vector, and receiver state survive reopen. This demonstrates scope separation in the synthetic harness only; it is not production source authentication.
- Synthetic quantities now use the pinned ASCII wire grammar `(?:0|[1-9][0-9]{0,17})(?:\.[0-9]{1,12})?\Z`, with a 31-character maximum. It accepts only nonnegative plain decimal strings, with at most 18 integer digits and 12 fractional digits; it rejects underscores, non-ASCII digits, exponents, leading zeros, numeric objects/floats, and ambiguous spellings. The renderer preserves accepted strings verbatim (`2.000` remains `2.000`). This is a fixture grammar, not a production quantity or receiver-status limit.
- Inspection found the source-frame append had become unreachable after `_change_source_scope`'s return while scope tests were being added. It was moved back into `_persist_inputs` before the focused test run; no intermediate failing test result is claimed.

Focused and combined deterministic offline regression commands and observed results:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py
55 passed in 0.27s

PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
159 passed, 1 skipped in 0.82s
```

No scale study was repeated for this correctness correction. No same-query latency, replay, or storage claims are changed.

### Verified prototype corrections vs. production blockers

- **Verified in the synthetic harness:** four sources are checked separately for configured account and action; each negative class is tested one source at a time at the adapter and direct-preflight boundary; scope digest corruption is rejected; equal source-local IDs do not cause A/B cross-acceptance; request retargeting is rejected; persisted scope reopens and rebuilds; accepted decimal spelling is retained exactly. The full deterministic regression passed as recorded above.
- **Still a production blocker:** these scope assertions and payload/checkpoint hashes are caller-generated synthetic consistency claims, not authenticated account binding, signer identity, source attribution, or completeness proof. Production needs a trusted adapter contract whose account/action scope is independently established by each real policy, revocation, duty, and receiver source, plus freshness/replay rules and one authoritative activation protocol. The actual receiver's quantity grammar/status semantics, production tokenizer and hook, process boundary, and forced compaction remain unverified. No production reliability claim follows from Round 11.
- **Next decision:** Bud independently reviews the per-source scope contract, wire grammar, and the existing authority/receiver protocol mismatch. If accepted, the next implementation step is to specify the authenticated source-adapter protocol and migration/activation boundary before any gateway or compaction integration. Keep graph retrieval outside authority, and keep the OpenCode hook blocked until its confinement prerequisites are independently established.

## Round 12 — read-only adapter and migration contract decision

**Date:** 2026-12-07. This was a docs-only review on `bud/memory-research`. The only files written in this round are `docs/components/memory/PROPOSED_READ_ONLY_ADAPTER_CONTRACT.md` and this checkpoint. No Python/TypeScript code, tests, gateway, hook, credentials, private or held-out inputs, live service, broker, or order was touched. No network, install, commit, or push was used. No test suite was run because this round changes documentation only.

### Observed source behavior

- Python `Mandate.verify` verifies Ed25519 over the Python canonical mandate body with the explicitly passed public key, then checks expiry and a caller-provided revoked-ID set. `Mandate.validate` is separate. `OrderGate` checks the configured key only when one is provided; `require_signature` defaults false. `signerPublicKey` is not the configured trust root. The Python gate has no durable transaction or revocation watermark, and the mandate has no account, source, published-at, or not-before field.
- TypeScript `signed-mandate.ts` has an explicit compatibility reader for the Python signed mandate file. It reconstructs the Python canonical payload, preserves the original signature, rejects unknown unsigned fields, and hands the exact payload to `SignedPaperPolicy`, which verifies with a separately pinned public key. This does not create or verify a TypeScript activation proof. TypeScript activation proofs have their own purpose, parent, ledger, revision, and raw-payload byte checks.
- `ReceiverCore` initializes a signed parent at revision zero and binds the local ledger to the configured mandate ID and parent ID. A changed draft activation cancels held rows, appends a `policy_activated` event, and updates policy metadata. The event stores an authorization digest and revision identifiers but not the original signed proof or exact active scope. `verifyLedgerDb` validates the event chain/replay, policy activation count, and last active/parent IDs, but does not reconstruct active child scope from a retained signed proof. This prevents a read-only independent adapter from treating current mutable policy metadata as cryptographically proven active state after restart.
- Receiver order rows use `filled`, `held`, and `cancelled`. The approval challenge is process-local and lost on restart while held state remains durable. A fill requires the recorded approval/fill lifecycle. There is no persisted `pending` status in this core.
- The receiver ledger has a local hash chain and supports an externally supplied expected head; its verifier documents that suffix deletion leaves a valid shorter chain without that head. The bridge does not supply `expectHead`. Its snapshot and policy reads are separate loopback routes, with no route-level caller authentication, shared head, or explicit consistent-read transaction.
- The Python revocation set, optional bridge JSON revocation list, receiver-local revoke event, and issuer/anchor `isActive` status are separate signals. The configured JSON revocation list has no signature or sequence. This review did not find a tracked authenticated duty-source adapter.
- These findings are from tracked local source. The local `COMPACTION.md` cited by the proposal is untracked here and is labeled a design draft, not runtime behavior.

### Decision proposal and why it narrows the recommendation

The layered typed-temporal Memory direction remains the recommendation, but an authenticated operative briefing is **not ready to implement against current read surfaces**. A valid parent signature is necessary and insufficient: the source must also prove account binding, current active receiver policy, complete receiver/duty/revocation state, a non-truncated head, and exact validity/knowledge watermarks. The new proposal keeps owner policy proof, receiver activation proof, adapter/source attestation, and Memory receipt as separate cryptographic evidence. It does not merge the Python mandate and TypeScript activation protocols or let text/graph/summaries grant authority.

The proposed new `orderguard.memory.source-attestation.v1` pins account/source/principal, artifact bytes, request binding, source epoch/sequence/head, coverage, validity/publication/attestation times, and a versioned deterministic signature codec. It requires externally anchored monotonic heads, explicit complete/partial/unknown coverage, single-snapshot reads, fail-closed conflict/replay rules, append-only migration, synthetic one-condition vectors, and zero false-ready outcomes before any paper shadow. Key rotation remains disabled pending a separately reviewed protocol. These are design choices, not current implementation claims.

### Source command log and observations

```text
pwd && git branch --show-current && git status --short
/Users/yash/Orderguard/orderguard-bud-memory
bud/memory-research
```

The status also showed unrelated existing changes/untracked paths outside the Memory docs area. Their contents were not inspected and they were not modified in this round.

```text
git ls-files --error-unmatch python/orderguard_guard/gate.py receiver/core/paper-policy.ts receiver/core/receiver-core.ts receiver/core/signed-mandate.ts receiver/core/ledger-verify.ts receiver/bridge/serve.mjs receiver/test/core.test.ts
Verified all seven source paths are tracked.
```

The following exact commands located and inspected the source paths used for the proposal:

```text
rg --files | rg '(^|/)(gate\.py|paper-policy\.ts|receiver-core\.ts|mandate|memory|migration|policy)' | head -n 100
rg -n "class Mandate|def sign_mandate|def verify|revoked|class OrderGate|def validate|policy" python/orderguard_guard/gate.py
rg -n "interface SignedPaperPolicy|type SignedPaperPolicy|verify|signature|parentId|ledgerId|revision|activate|policy_activated|export" receiver/core/paper-policy.ts
rg -n "policy_activated|activate|accept|fill|pending|ledgerId|revision|event|append|status|receiver" receiver/core/receiver-core.ts
rg --files receiver/core | rg 'ledger-verify|schema|migration'
rg -n "CREATE TABLE.*events|CREATE TABLE.*meta|policy_activated|appendEvent\(|status: 'filled'|status: 'held'" receiver/core/receiver-core.ts
rg -n "listen\(|127\.0\.0\.1|localhost" receiver/bridge/serve.mjs
rg -n "require_signature|pinned|signerPublicKey|revoked|expiresAt" python/tests/guard/test_order_gate.py
sed -n '1,260p' python/orderguard_guard/gate.py
sed -n '345,435p' python/orderguard_guard/gate.py
sed -n '1,180p' docs/components/memory/COMPACTION.md
nl -ba receiver/core/paper-policy.ts | sed -n '1,165p'
nl -ba receiver/core/receiver-core.ts | sed -n '145,255p'
nl -ba receiver/core/receiver-core.ts | sed -n '285,355p'
nl -ba receiver/core/receiver-core.ts | sed -n '350,490p'
nl -ba receiver/core/receiver-core.ts | sed -n '620,735p'
nl -ba receiver/core/ledger-verify.ts | sed -n '1,220p'
nl -ba receiver/core/signed-mandate.ts | sed -n '1,150p'
nl -ba receiver/bridge/serve.mjs | sed -n '65,125p'
nl -ba receiver/bridge/serve.mjs | sed -n '120,215p'
nl -ba receiver/bridge/serve.mjs | sed -n '270,345p'
nl -ba receiver/test/core.test.ts | sed -n '185,220p'
```

Two read-only discovery attempts failed and were corrected. Exact first attempt and result:

```text
rg -n "activatePolicy|policy_activated|SignedPaperPolicy|ledgerIntegrity|bound_elsewhere|mandate_changed" receiver test*
zsh: no matches found: test*
```

The corrected command `rg -n "activatePolicy|policy_activated|SignedPaperPolicy|ledgerIntegrity|bound_elsewhere|mandate_changed" receiver` returned the source/test references. An initial tracking check also included the local compaction draft and exited 1:

```text
git ls-files --error-unmatch python/orderguard_guard/gate.py receiver/core/paper-policy.ts receiver/core/receiver-core.ts receiver/core/signed-mandate.ts receiver/core/ledger-verify.ts receiver/bridge/serve.mjs receiver/test/core.test.ts docs/components/memory/COMPACTION.md
error: pathspec 'docs/components/memory/COMPACTION.md' did not match any file(s) known to git
```

The corrected seven-code-file check above succeeded. No code/test result is claimed for Round 12.

### Open decisions and next experiment

Bud review is needed on the account-to-owner-to-ledger registry, adapter/source signing-key custody, source-of-truth and ordering for the four revocation signals, retained activation proof versus a receiver snapshot attestation, external head anchoring/epoch reset, time semantics for legacy mandates, and the missing authenticated duty source. The current `/snapshot` and `/policy` routes cannot satisfy atomic authenticated reads as-is.

If Bud accepts the boundaries, next implement only an offline synthetic contract harness for signed source attestations and anchored checkpoints, using the independent positive/negative vectors in the proposal. Then specify a read-only receiver snapshot interface that retains verifiable activation proof and binds the account to its ledger. Do not wire gateways, hooks, OpenCode, compaction, live services, or graph authority before those steps are independently reviewed.

## Round 13 — freshness, checkpoint identity, and action-boundary handoff

**Date:** 2026-12-07. Bud's independent contract review accepted the direction for offline design only, not implementation. This is a docs-only refinement of `PROPOSED_READ_ONLY_ADAPTER_CONTRACT.md` and this checkpoint. No product/code, gateway, hook, service, private data, credential, or trading surface was touched. No tests, network, installs, commits, or pushes were run.

The independent review identified that a nonce-bound response can be freshly signed while the underlying source observation or anchor is old. The proposal now treats these as three separate checks:

1. **Request freshness:** a 256-bit Memory-issued nonce is bound to request/action ID and an expiry; source and anchor responses must echo it. An exact same-nonce/same-byte retry is idempotent; different bytes for the nonce hold.
2. **Source-state freshness:** check the signed time and basis at which the underlying source snapshot/head was actually observed, independently of the wrapper's `attested_at`. A current wrapper around stale source state holds.
3. **Anchor freshness:** independently verify the pinned anchor principal's nonce-bound observation time and asserted latest head. Compare full account/source/epoch/sequence/head with the source read. A fresh wrapper around an old anchor observation or an older head holds.

Checkpoint identity is now content/state identity, independent of request: `(account_id, source_kind, source_id, principal_id, epoch, seq, head_hash)`. Different artifact/state/completeness under the same identity is equivocation. Per-request receipt identity includes request ID, nonce, action hash, source checkpoint IDs, both observation times, local watermark, result, and exact briefing bytes. Two requests can therefore share one immutable checkpoint while retaining separate receipts. Retry rules do not collapse new nonce receipts; historical replay reproduces exact prior evidence as `HISTORICAL_ONLY` without current-freshness or action authority.

An action-boundary section now states that a ready Memory briefing is not a grant to act later. A later boundary must re-read the required sources and independently observe the anchor under a new nonce, then hold on drift, revocation, stale/unavailable input, or mismatch. This is a requirement only; no action-boundary API or action was implemented. The production receiver remains the final effect gate.

The positive/negative matrix now includes the requested exact cases: two nonce-bound requests on one head yield distinct receipts and one checkpoint; historical replay reproduces old bytes while returning non-actionable `HISTORICAL_ONLY`; fresh wrapper over stale source holds; fresh wrapper over stale anchor holds; byte-identical package at an older head holds; same checkpoint with different state holds; and source change/revocation between briefing and action-boundary recheck holds.

**Unresolved by design:** anchor ownership/key custody, production wire/version freeze, the authenticated receiver snapshot mechanism, exact activation protocol/proof retention, and source-of-truth ordering remain open. This review approves no implementation and no production readiness claim.

Exact docs inspected in this round:

```text
sed -n '1,260p' docs/components/memory/BUD_REVIEW_ADAPTER_CONTRACT_2026-12-07.md && tail -n 120 docs/components/memory/PROPOSED_READ_ONLY_ADAPTER_CONTRACT.md && tail -n 52 docs/components/memory/GOAL_CHECKPOINT.md
```

The contract change was inspected with:

```text
sed -n '150,215p' docs/components/memory/PROPOSED_READ_ONLY_ADAPTER_CONTRACT.md && rg -n "Freshness has|three identities|Action boundary|nonce-bound|HISTORICAL_ONLY|max_anchor" docs/components/memory/PROPOSED_READ_ONLY_ADAPTER_CONTRACT.md
```

One edit command applied the vector patch twice in one tool invocation. The first application succeeded; the second correctly failed patch context verification because those lines were already present. The table was read back and confirmed to contain P6–P7 and N16–N21; no content was lost. No code/test result is claimed for Round 13.

**Handoff:** Bud's review note is `docs/components/memory/BUD_REVIEW_ADAPTER_CONTRACT_2026-12-07.md`. Next is independent review of the refined document only. Do not begin the offline adapter harness until anchor ownership, request/source/anchor freshness boundaries, checkpoint-vs-receipt identities, activation evidence, and the production wire decision are resolved. Keep source snapshots read-only; keep text, graph, and summaries outside authority.

## Round 14 — isolated synthetic source/checkpoint verifier

**Date:** 2026-12-07. Yash directed us to implement a bounded offline prototype now, overriding Round 13's planned stop at document review. The work stayed in `research/memory_architecture` and this checkpoint. No production gateway, receiver, Memory package, or hook file was changed. No network, model, OpenCode, credential, private/held-out data, live service, broker, order, install, commit, or push was used.

### Implemented slice

`research/memory_architecture/source_checkpoint_verifier.py` is an explicitly synthetic v1 harness. Its pinned configuration has one account, source kind/id, Ed25519 source principal, distinct Ed25519 anchor principal, epoch, and freshness profile. A verifier instance issues a short-lived 256-bit nonce challenge bound to request and action identity. Source and independent anchor messages use separate domain-separated signatures over a small canonical JSON codec; the source signature binds exact artifact bytes by SHA-256, complete coverage, pinned scope, challenge, checkpoint, source observation time, and wrapper attestation time. The anchor independently signs its latest checkpoint and its own observation and attestation times. Request, source-state, and anchor freshness are checked independently.

The local SQLite store pins its verifier profile, keeps immutable checkpoint rows separate from per-request receipt rows, and appends acceptance evidence to a local hash-linked history. A second request on the same checkpoint produces a different receipt without duplicating the checkpoint; exact retry of the same still-fresh nonce/evidence returns the original receipt. Partial/unknown coverage, wrong signatures or scope, artifact/action mismatch, stale observations, disagreeing heads, gaps, rollback, sequence equivocation, and nonce reuse hold before acceptance. The checkpoint/profile/history tables are guarded against ordinary row updates/deletes; reopen re-verifies signatures and local references. Historical replay returns the exact stored artifact labeled `historical_only` and verifies it against its original acceptance time.

The challenge seal is process-instance local: a live pending challenge cannot be replayed into a newly opened verifier instance. A caller must issue a fresh challenge after restart. Reopened receipts are for historical inspection only. This prototype does not expose a briefing, authority, or action API.

### Files and tests

- Added `research/memory_architecture/source_checkpoint_verifier.py`.
- Added `research/memory_architecture/test_source_checkpoint_verifier.py`. The fixture code independently serializes and signs positive and negative messages with separate deterministic test-only Ed25519 seeds and an injected integer clock; it does not use the implementation's signing or canonicalization helper to construct evidence.
- Updated this checkpoint.

The 17 focused cases cover successful acceptance, wrong source and anchor signers, wrong account and action binding, stale source and anchor observations with fresh wrappers, mismatched heads, partial and unknown coverage, exact retry and nonce reuse, two receipts for one checkpoint, rollback and same-sequence equivocation, signature/artifact tamper, reopen and historical-only replay, local stored-receipt tamper, durable profile mismatch, and distinct-principal enforcement.

### Exact commands and results

Focused command, run through the repo's recorded offline `uv run ... pytest` entry point:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_source_checkpoint_verifier.py
```

The first run returned **15 failed, 2 passed**. All 15 failures had the same cause: a stale reference to `_CHALLENGE_SEAL` remained in the challenge dataclass after moving to a per-verifier seal. It was corrected. The same command then returned **17 passed in 0.13s**.

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **176 passed, 1 skipped in 1.03s**. The skipped test was reported by pytest; no skip was added in this round. These results establish only the listed offline tests for the research prototype and existing selected regression suite.

### Limits, open decisions, and handoff

This is not a real source adapter or a production authentication/activation protocol. Test-only private keys establish fixture behavior, not key custody. The anchor is independently signed in the harness, but no external service or hardware-backed anchor proves its observation. SQLite triggers and the local hash chain detect ordinary accidental edits; because the local chain is not externally or cryptographically anchored, a privileged actor able to rewrite the database can recompute it. No actual Python mandate, TypeScript activation proof, receiver ledger, revocation feed, duty source, or consistent multi-source snapshot is adapted here. There is no key rotation, epoch reset, source migration, actual time service, tokenizer, hook, compaction, briefing preflight, or action-boundary recheck. The production wire format and completeness semantics remain unresolved.

For Bud's decision: the minimum synthetic cryptographic slice is implemented and its focused plus combined offline tests passed. Review whether the separation of pinned source and independent latest-head anchor is an acceptable research contract, especially the local-only challenge issuer, checkpoint epoch/reset behavior, and non-externally-anchored store limitation. Before any real adapter or product integration, resolve anchor/key ownership, authenticated source snapshot semantics and freshness, activation-proof retention, revocation ordering, epoch migration, and the production wire/version. Keep authority in the existing verified policy/receiver paths; this prototype does not grant it.

## Round 15 — four-source group gate

**Date:** 2026-12-07. The next requested gate is implemented separately from the Round 14 single-source verifier. Work remained in new `research/memory_architecture` files plus this checkpoint. No existing verifier, product, gateway, receiver, hook, or source adapter was changed. No network, model, OpenCode, install, credential, real data, live service, broker, real order, commit, or push was used.

### Group contract and results

`research/memory_architecture/source_group_gate.py` requires exactly one independently signed member for each configured role, in fixed order: `policy`, `revocation`, `duties`, `receiver`. The pinned profile gives each role its own source ID, Ed25519 public principal, epoch, and observation-age limit. Every member binds the same account, request, action hash, attempt ID, nonce, and attempt window, plus its exact artifact bytes, complete-coverage marker, source checkpoint, and per-source observation/attestation times. Role ordinals and nondecreasing observation times enforce an ordered read sequence.

The gate builds the exact checkpoint vector from the four separately verified members and hashes it into a group receipt. The source reads have distinct observation times; this is a join of ordered source observations and explicitly makes **no global atomic snapshot claim**. A group that passes all source checks updates the four derived latest-head rows, group observation receipt, hash-linked local history, and (only for `READY`) exact briefing/success receipt in one SQLite transaction. Missing, mixed-attempt, mismatched-scope/action, stale, late, out-of-order, partial, unknown-revocation, or rolled-back member evidence is rejected without any group/success receipt or head change. A valid `revoked` observation is an explicit `DENY`: the gate atomically records the accepted observation vector and advances its local heads to prevent replaying older state, while returning no briefing and no success receipt. Unknown revocation status holds.

The deterministic briefing contains exact base64-encoded artifacts in the four-role vector and the request/action identity. This only demonstrates group admissibility in the synthetic harness: policy, duty, and receiver artifact semantics are opaque; the harness does not validate real mandates, duties, fills, or activation evidence. No authority or action interface is exposed.

### Files and test coverage

- Added `research/memory_architecture/source_group_gate.py`.
- Added `research/memory_architecture/test_source_group_gate.py`. Test-owned canonical serialization, checkpoint-head construction, and independent deterministic Ed25519 fixture keys are used to create the evidence.
- Updated this checkpoint.

Ten focused tests cover a complete READY group with a four-role exact vector and non-simultaneous ordered observation times; missing role; mixed attempt; wrong account and wrong action; stale configured member; late member; out-of-order observations; unknown revocation hold; revoked DENY with no success receipt; rollback in one role after durable reopen with no partial write; idempotent retry; and reopen/integrity verification. Invalid-group controls assert the store counts remain unchanged. The valid revoked group writes one observation receipt and four updated head projections but zero success receipts.

### Exact commands and results

Focused command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_source_group_gate.py
```

The first run returned **4 failed, 6 passed**. The failures found a mismatch between the replayed latest-head projection shape and the SQLite shape: replay included each role key while the stored comparison omitted it. The comparison was corrected, and the same command returned **10 passed in 0.07s**.

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result after the final group-store integrity checks: **186 passed, 1 skipped in 0.87s**. No skip was added in this round. These results cover this synthetic gate and the selected existing offline suites only.

### Limits and next decision

The group source keys and fake artifacts are test fixtures, not provider authentication. The local hash history is not externally anchored and can be recomputed by a privileged local writer. A READY result means only that all four synthetic members passed the harness's pinned signature, scope, attempt, completeness, freshness, ordering, revocation, and checkpoint checks. It does not establish that production sources can provide these claims, that their artifacts are semantically correct, or that observations are globally atomic. Group challenges are process-instance local; a new verifier instance issues a new attempt. Revocation precedence is implemented only for the fixed synthetic `active`/`revoked` vocabulary; key rotation, epoch reset, source transition rules, real policy verification, and source completeness semantics remain unresolved.

For Bud's review: decide whether this all-required group join and the distinction between rejected input (no receipt) and valid revoked input (durable DENY observation, no success receipt) are sound. The next step is to map each of the four actual source contracts to these fields and ordering/freshness claims, before building real adapters or wiring a briefing/gateway. Do not infer global atomicity or authority from this synthetic result.

## Round 16 — independently anchored group members

**Date:** 2026-12-07. The requested next gate adds a separate synthetic anchor for each of the four Round 15 sources. Only the existing research-only group verifier and its synthetic tests were changed, along with this checkpoint. No production source, gateway, receiver, hook, live service, credential, private input, broker, real order, network, install, commit, or push was used.

Each pinned `GroupSourceBinding` now has a distinct source ID/principal and anchor ID/principal, source freshness limit, and independent anchor-observation freshness limit. The configuration rejects any key reused across its four sources and four anchors, including a source used as its own anchor. For every role, the source signature still binds the exact artifact, account/role/source scope, shared attempt/nonce, completeness, source checkpoint, and source observed/attested times. A second domain-separated Ed25519 signature must come from that role's separately pinned anchor. It binds the same attempt, exact account/role/source and both principals, exact checkpoint and artifact digest, plus anchor observed/attested times and `asserts_latest`.

The gate independently checks source and anchor wrapper times and underlying observation freshness. A fresh anchor wrapper around an old anchor observation holds; a source head that differs from the anchor head holds; the anchor must not predate its corresponding source observation beyond configured clock skew. All source and anchor signatures are included in the group evidence digest and persisted in the group receipt. Reopen verification reparses and re-verifies both signatures for every accepted group before reconstructing latest heads and checking the success/deny receipt. Existing `READY` behavior and durable `DENY` behavior remain: a valid revoked group advances all four heads and records its observation, but issues neither briefing nor success receipt.

The stored group schema is now version 2. Version 1 group receipts do not contain independent anchor evidence, so opening a v1 store fails closed with an explicit `RuntimeError`; there is no synthetic migration that upgrades unanchored historical receipts into anchored evidence. Use a fresh isolated v2 store for this experiment.

### Added coverage and exact results

The group test fixtures now use eight deterministic test-only Ed25519 keys (four sources and four independent anchors) and independently build/sign source and anchor payloads. Fourteen focused tests include READY and durable DENY after reopen, exact retry after both signatures are reverified, missing anchor, wrong anchor signer, source/self-key rejection, wrong anchor scope, mismatched anchor head, stale anchor observation under a fresh wrapper, existing source staleness, late and mixed members, rollback after reopen, and no-write checks for rejected groups.

Focused command:

```text
python3 -m py_compile research/memory_architecture/source_group_gate.py research/memory_architecture/test_source_group_gate.py && PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_source_group_gate.py
```

The first focused run after adding anchors returned **2 failed, 11 passed**. Both failures were fixture timing errors: the stale-source case made earlier anchor times predate the attempt, and the unknown-revocation case evaluated the last anchor before its signed attestation time. The fixtures were corrected to use fresh anchor observations/wrappers and an acceptance time after the ordered read sequence. The focused command above then returned **14 passed in 0.11s**.

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **190 passed, 1 skipped in 0.90s**. No skip was introduced in this round. These counts verify only the listed offline suites and synthetic fixtures.

### Review boundary

This closes the research gap between an unsigned-by-independent-witness source member and a group member with an independent synthetic latest-head witness. It does not establish anchor key custody, an external trust root, a real anchor's view of latest state, consistency across real provider reads, source completeness semantics, mandate/receiver correctness, or global atomicity. Anchor IDs, keys, time windows, and source bindings are fixture-only. Bud should review the source-to-anchor binding, the freshness/order tolerance, the decision to fail v1 stores closed, and durable DENY semantics. The next step remains mapping these claims against actual read-only source contracts before any adapter or integration.

## Round 17 — semantic validation after the anchored group

**Date:** 2026-12-07. Implemented one offline synthetic paper scenario after the independently anchored four-source group. Changes are limited to `research/memory_architecture/source_group_gate.py`, new `research/memory_architecture/semantic_group_gate.py`, new `research/memory_architecture/test_semantic_group_gate.py`, and this checkpoint. No product, gateway, TypeScript receiver, hook, or source adapter code was changed. No network, external model, OpenCode, credentials, private/held-out data, live service, broker, order, install, commit, or push was used.

### Integrated path

The group gate now exposes a non-writing `prepare_group()` result. The semantic layer consumes only those exact four artifacts after source and independent-anchor signatures, request/account/action binding, checkpoint vector, coverage marker, and freshness have passed. The integrated `SyntheticPaperSemanticGate` requires a separately configured owner Ed25519 principal and a `PolicyVerifier` whose pinned root is the same key; construction rejects a principal reused by any of the eight source/anchor witnesses. It reconstructs `ActionRequest` from the pinned paper action and checks that its identity matches the verified group attempt. Each policy, revocation, duty, and receiver scope is checked independently against the configured account, source role/ID, and action identity.

Policy records are parsed from the exact policy artifact and passed to the existing `PolicyVerifier.project()`, which uses the Python `Mandate` validator/verifier with the configured owner root and checks expiry, revocation, conflict, and signed history. The expected active mandate ID is an explicit fixture pin. Duties and receiver orders go through the existing `validate_authoritative_snapshot_content()` rules. `BriefingPreflight` then renders complete operative policy, open duty, pending receiver status, and the paper action with an injected byte-count tokenizer and fixed budget. A READY is appended only by `commit_semantic()`, which refreshes all source/anchor evidence and atomically stores the group vector, semantic revision, exact preflight bytes and digest, and success receipt. A semantic hold/unavailable result writes no receipt and no head. A valid revocation-source DENY is durably recorded with no briefing or success receipt.

The group receipt schema/protocol is now v3 to bind the semantic briefing bytes. Opening v1 stores still fails closed for missing anchors; opening v2 stores fails closed because they lack semantic receipt binding. No historical receipt is silently relabeled as semantically verified. The standalone group-only `accept()` path remains for the earlier group-gate experiment and its tests; the new semantic vertical uses `prepare_group()` followed by semantic commit. No production caller is wired to either path.

### Coverage and exact commands

Eleven new tests cover a valid signed-policy/open-duty/pending-order briefing and exact persisted bytes; close/reopen integrity verification; validly signed expired mandate; conflicting individually valid mandates; a policy signed by a different key; expected policy identity mismatch; per-artifact account scope mismatch; contradictory pending/fill quantities; unparseable mandatory duty data; capacity overflow with no partial briefing; durable revocation DENY without a success receipt; and owner/source-principal separation. The positive fixture explicitly says not to submit or fill the pending paper order. All keys and artifacts are test fixtures.

An initial compile command used a missing shell executable:

```text
PYTHONPATH=python:research/memory_architecture python -m py_compile research/memory_architecture/semantic_group_gate.py research/memory_architecture/source_group_gate.py
```

It returned `zsh: command not found: python` (exit 127). The same compile was run through the already available offline Python environment and passed:

```text
PYTHONPATH=python:research/memory_architecture uv run --offline --no-project --python 3.12 python -m py_compile research/memory_architecture/semantic_group_gate.py research/memory_architecture/source_group_gate.py
```

Focused command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_semantic_group_gate.py research/memory_architecture/test_source_group_gate.py
```

Result: **25 passed in 0.21s** (14 anchored-group tests plus 11 semantic integration tests).

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **201 passed, 1 skipped in 0.93s**. The skipped test was reported by pytest; no skip was added in this round. This is only evidence for the listed local offline tests and fake paper fixtures.

### Limits and next experiment

The eight source/anchor keys, source observations, coverage, revocation status, duty snapshot, receiver lifecycle, and account scope are synthetic assertions. The fixture scope digest checks consistency; it is not real provider authentication. The Python policy verifier verifies a fixture mandate under an explicitly supplied fixture root; no TypeScript mandate activation/proof is decoded, synthesized, translated, or claimed. The valid `DENY` branch trusts the anchored revocation artifact's fixed synthetic status and returns before rendering; it produces no READY/success receipt. The exact semantic bytes and group history survive close/reopen and the store re-verifies its group signatures/hash links, but the generic store reopen path does not rerun semantic validation under the pinned `PolicyVerifier`; this remains a research gap. The preflight transaction watermark is synthetic genesis because no durable production Memory transaction is connected.

Actual receiver activation proof, trusted adapter/key custody, real source completeness and freshness, anchor ownership, external history anchoring, exact owner-root/revocation protocol, production TypeScript policy compatibility, real tokenizer/hook behavior, forced OpenCode compaction, action-boundary recheck, and one authoritative activation protocol remain unresolved. In particular, a persisted synthetic semantic success receipt is not a production reliability or activation claim.

Questions for Bud: should the research-only group gate retain a group-only `accept()` that can issue a structural success receipt, or should the next prototype make semantic validation mandatory for every group READY? Should a future reopen verifier replay the exact semantic result at the original acceptance time using a pinned verifier-config identity? Which source contract should first provide real read-only evidence for receiver activation and revocation? Proposed next experiment: add historical semantic receipt replay under the same explicit fixture verifier profile, then review the combined source-vector and semantic receipt before considering any adapter work. Do not wire this into production until those interfaces and actual activation evidence are independently reviewed.

## Round 18 — historical semantic replay under a pinned profile

**Date:** 2026-12-07. Added a research-only replay path for persisted semantic receipts. Only `research/memory_architecture/source_group_gate.py`, `research/memory_architecture/semantic_group_gate.py`, their two synthetic test files, and this checkpoint changed. No product, gateway, TypeScript receiver, hook, OpenCode, network, external model, credentials, non-fixture keys/data, service, broker, order, install, commit, or push was used.

### Profile, acceptance, replay, and baseline separation

The semantic verifier now pins one canonical profile row in SQLite behind no-update/no-delete triggers. Its digest covers the owner principal, account, active mandate ID, action description, complete Python policy verifier root/source/revision/freshness settings, semantic revision, tokenizer ID/version/implementation class, token budget, snapshot-age limit, and the independently pinned group profile digest. Opening the same store with a different tokenizer version or other profile parameter fails closed before replay. The store protocol/schema is v4; v3 stores fail closed because they lack immutable semantic replay profile and outcome separation.

Acceptance uses the exact integer acceptance time issued by the anchored group candidate. The semantic wrapper stores that time, profile digest, group vector digest, semantic revision, and exact preflight bytes/hash. Commit rechecks the source group at the same acceptance second; if time advances between preparation and commit, it fails without writing. This keeps the time used for mandate expiry and briefing rendering identical to the persisted acceptance time.

`replay_historical(receipt_id)` first verifies the local group history, pinned profile, source and anchor signatures, exact stored briefing, and receipt references. It reconstructs the candidate at its persisted acceptance time, reruns the Python mandate verifier, scope checks, duty/receiver consistency checks, and deterministic preflight with the pinned tokenizer profile, then requires byte-for-byte equality with the stored briefing. A valid replay returns `HISTORICAL_ONLY`, `verified=true`, and `authority_eligible=false`. The test advances the live clock past the mandate expiry; historical verification still succeeds at the original acceptance time and writes nothing. Exact expiry at acceptance is rejected without a receipt. Altered stored briefing bytes and changed profile are rejected.

The structural source-group baseline has been separated from semantic READY. `SyntheticSourceGroupGate.accept()` now records `GROUP_ONLY` with no briefing and no success receipt. Only semantic commit can record `READY`; it requires a verifier capability and a matching pinned profile. The group store rejects a `READY` receipt without the semantic wrapper/profile. A `GROUP_ONLY` receipt cannot be replayed as semantic success. This capability is an in-process research boundary, not a sandbox against hostile Python code.

### Added tests and exact results

The replay tests cover close/reopen after live expiry, exact stored-byte reconstruction, historical-only/no-authority labeling, changed tokenizer profile, exact expiry rejection, tampered stored briefing, structural baseline separation, and direct semantic commit without the bound capability. Existing group tests were updated to assert `GROUP_ONLY`, no briefing, and zero semantic success receipts for structural acceptance.

The first focused replay run returned **2 failed, 29 passed** because the test helper expected the fixture wrapper rather than a reopened gate. After fixing the helper, the next run returned **1 failed, 30 passed** because the replay decoder lacked its `base64` import. Both failures were corrected.

Passing focused command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py
```

Result: **31 passed in 0.25s**.

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **207 passed, 1 skipped in 1.07s**. The skip was reported by pytest; no skip was added in this round. These are selected local offline suites over synthetic fixtures, not production reliability evidence.

### Limits and next handoff

The SQLite profile and group history are local integrity controls, not externally anchored evidence. A privileged local writer can drop triggers and recompute local hashes. The verifier and tokenizer implementation are identified by configured revisions, class name, and test version; this does not measure or attest a production tokenizer binary. The private in-process commit capability prevents the structural API path from minting semantic READY but is not a security boundary against arbitrary code in the same interpreter. Historical replay produces an archived record only and cannot authorize an action. Actual TypeScript activation proof, receiver adapter authenticity, external anchor ownership, source completeness/freshness, production revocation contract, actual hook delivery, and forced-compaction behavior remain unresolved.

For Bud: review whether v4 profile pinning and exact-time replay bind sufficient synthetic parameters, whether semantic revision plus tokenizer ID/version/class is an adequate deterministic implementation identifier for this experiment, and whether `GROUP_ONLY` is a clear enough structural label. The next practical experiment is independent review of a tampered/replayed semantic store and an explicit production source contract for receiver activation; no production or OpenCode integration is authorized by this result.

## Round 19 — chronological semantic-gate stability campaign

**Date:** 2026-12-07. Added a bounded deterministic synthetic campaign in new `research/memory_architecture/semantic_campaign.py` and `research/memory_architecture/test_semantic_campaign.py`; this checkpoint is the only other changed file. The campaign uses the existing research-only anchored group and semantic gate with generated fixture keys and paper-only source data. No existing gate code, product, gateway, OpenCode, live service, credentials, real/held-out data, broker, order, network, install, commit, or push was used.

### Campaign design and correctness

The campaign runs 48 attempts on a synthetic clock, five seconds apart. It mixes valid signed checkpoints, a missing source role, a source-signature failure, a validly anchored contradictory pending/fill snapshot, a validly anchored revocation, and a validly signed mandate expiring exactly at acceptance. Every next checkpoint is built from the last committed source-head vector. Rejected cases assert no group receipt, source-head, or history change. Valid and revoked cases assert one durable group decision and four advanced heads; revoked cases have no success receipt.

At chronological checkpoints after 12, 24, and 48 attempts, the harness measures four close/reopen/store-verification samples and eight historical replay samples. Replay samples use the earliest and latest accepted briefings at that checkpoint; replay rechecks the full committed history and then reconstructs the chosen semantic briefing at its recorded acceptance time. Timers cover semantic acceptance, group gate reopen plus full-store verification and profile binding, and historical replay. p50/p95 use nearest-rank samples. No size or latency is extrapolated into throughput claims.

Correctness result for 48 attempts: **8 semantic READY, 8 durable DENY, 16 group holds, 16 semantic holds**. Failure types were exactly **8 missing role, 8 bad source signature, 8 contradictory receiver snapshot, and 8 mandate expired at acceptance**. There were 48 acceptance timings, 12 reopen timings, and 24 replay timings. All sampled historical replays returned exact bytes as `HISTORICAL_ONLY` with no authority eligibility.

### Hardware-local timing observed

The focused command ran on **macOS 27.0 arm64**, Python **3.12.12**, SQLite **3.50.4**; the host reported processor `arm`. Total campaign time was **0.571 s**. Times below are milliseconds:

| Operation/sample | n | p50 | p95 |
| --- | ---: | ---: | ---: |
| Acceptance, all outcomes | 48 | 1.0069 | 15.0910 |
| Valid semantic READY | 8 | 8.4906 | 16.8079 |
| Durable revoked DENY | 8 | 8.9156 | 16.5141 |
| Missing role | 8 | 0.0088 | 0.0155 |
| Bad source signature | 8 | 0.5984 | 0.8788 |
| Contradictory receiver | 8 | 1.0554 | 1.1719 |
| Expired at acceptance | 8 | 0.9814 | 1.0692 |
| Reopen plus full-store verification | 12 | 8.2726 | 16.0783 |
| Historical replay with full-history verification | 24 | 9.0074 | 16.7530 |

At the three committed-history checkpoints (4, 8, and 16 group receipts), reopen p50s were **4.4703, 8.2726, and 15.8409 ms**; full-history replay p50s were **5.1073, 9.0074, and 16.6498 ms**. The late/early replay p50 ratio was **3.26** while committed receipts grew from 4 to 16. This small local run shows visible full-history verification cost growth, consistent with replaying more rows and signatures; it does not estimate larger-scale performance. The invariants were not weakened and no optimization was attempted.

### Exact commands and results

Focused campaign command, with the JSON metrics printed by the test:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -s -q research/memory_architecture/test_semantic_campaign.py
```

Result: **1 passed in 0.74s**; the 48-event campaign itself measured **0.571s**.

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py research/memory_architecture/test_semantic_campaign.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **208 passed, 1 skipped in 1.66s**. Pytest reported the skip; this round added none. These tests and timings are limited to selected offline suites and synthetic fixtures on the listed host.

### Limits and next experiment

Campaign inputs are generated fixtures; there are no real providers, owner keys, mandates, receiver records, or external anchors. Campaign size is 48 attempts and 16 committed group receipts. The p95 estimates have small sample counts (four or eight per checkpoint/outcome), and Python/SQLite process scheduling affects them. No throughput, 90k/900k behavior, cross-machine latency, or production reliability is established. Full-history validation grows visibly in this small sample; any future optimization must preserve all signature, profile, receipt, and replay checks and be compared against this deterministic control.

For Bud: review the workload mix and timing boundaries. Next scale only if useful after this review; report committed history length separately from attempted-event count, retain the same signed fixtures/questions/outcomes, and continue reporting reopen and replay independently. Keep production, receiver activation proof, and OpenCode compaction out of scope.

## Round 20 — prefix accounting fix and longer expiry-crossing runs

**Date:** 2026-12-07. Corrected the campaign accounting bug and ran 48, 96, and 192 attempted-event campaigns. Changes remain limited to the new synthetic campaign/test and this checkpoint. No existing gate code, product, gateway, live service, external model, OpenCode, real/private input, non-fixture key, network, broker, order, install, commit, or push was used.

### Prefix accounting and expiry behavior

The prior harness accepted any size from 12 through 48 but calculated expected outcomes with `event_count // 6`; that was wrong for partial six-case prefixes such as 14, 15, and 17. It also estimated committed groups from a formula instead of the actual database. The harness now computes expected case counts from every attempted prefix and records committed group/success/history totals directly from SQLite at each checkpoint. New regression cases cover 14, 15, and 17 attempts; all three have the correct partial-cycle totals.

The bounded campaign now permits 12–192 attempts. The main mandate is signed with a fixed synthetic expiry 300 seconds after campaign start. Attempts are five seconds apart, so the 48-event run ends before that expiry while the 96- and 192-event runs cross it. The verifier configuration freshness allowance scales to the run duration; this avoids accidentally making all later evidence stale because the fixture configuration itself aged. The original per-attempt expiry case still expires exactly at its acceptance time. After the shared mandate expires, later active-source valid or contradictory snapshots fail policy verification without writes; revocation continues to produce durable DENY. Replays of accepted pre-expiry briefings after the live expiry still reconstruct historical bytes and remain `HISTORICAL_ONLY`.

### Results and local timings

All runs used the same deterministic six-case pattern and source-head continuation rules on macOS 27.0 arm64, Python 3.12.12, SQLite 3.50.4. The campaign harness reports attempted events separately from committed group receipts. Times are milliseconds; p50/p95 are hardware-local with small per-checkpoint samples.

| Attempts | Committed groups | READY / DENY / holds | Runtime | Acceptance p50/p95 | Reopen p50/p95 | Full-history replay p50/p95 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 48 | 16 | 8 / 8 / 32 | 0.630 s | 1.120 / 17.350 | 8.656 / 17.439 | 9.647 / 18.313 |
| 96 | 26 | 10 / 16 / 70 | 1.193 s | 1.033 / 23.664 | 8.817 / 26.811 | 9.875 / 35.971 |
| 192 | 42 | 10 / 32 / 150 | 2.347 s | 0.987 / 34.181 | 15.990 / 41.872 | 16.731 / 43.270 |

The 192-attempt run classified its 150 no-write holds as 32 missing roles, 32 bad signatures, 10 contradictory receiver snapshots before expiry, 32 exact-expiry mandates, and 44 records encountered after the campaign mandate expired. It produced 10 semantic READY receipts and 32 durable DENY receipts. At terminal history length, the 192-event run measured earliest accepted replay p50/p95 of **42.661/43.301 ms** and latest accepted replay **42.401/43.443 ms** (four samples each). The similar cost for an early and recent target indicates the full-history verification dominates target position in this small run.

At checkpoints of 4, 8, 16, 26, and 42 committed receipts, 192-event reopen p50s were **4.457, 8.228, 15.990, 25.060, and 41.827 ms**. Full-history replay p50s were **5.234, 9.051, 16.731, 26.890, and 42.661 ms**. The terminal replay p50 is about **8.15×** the initial checkpoint as committed groups rose from 4 to 42. Full-history verification cost growth remains visible; no optimization or invariant weakening was attempted. These are small local samples, not throughput or large-store estimates.

### Exact commands and results

Prefix and 48-attempt test command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -s -q research/memory_architecture/test_semantic_campaign.py
```

Result: **4 passed in 1.57s**. The 48-attempt report was 8 READY, 8 DENY, 32 holds; the test also verified the 14/15/17 prefixes.

96-attempt command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python research/memory_architecture/semantic_campaign.py --events 96
```

Result: **96 attempted, 26 committed** (10 READY, 16 DENY), runtime **1.193s**; 12 policy-expired-during-campaign cases held without writes.

192-attempt command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python research/memory_architecture/semantic_campaign.py --events 192
```

Result: **192 attempted, 42 committed** (10 READY, 32 DENY), runtime **2.347s**; 44 policy-expired-during-campaign cases held without writes.

Combined offline regression command:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py research/memory_architecture/test_semantic_campaign.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **211 passed, 1 skipped in 2.50s**. Pytest reported the skip; none was introduced in this round. Only the listed offline suites and synthetic campaign are verified.

### Limits and handoff

The accepted history sizes are 16, 26, and 42 committed group receipts, not 48, 96, or 192; the remainder were held without writes. Samples are four per replay position and four per reopen checkpoint; all latency conclusions are qualitative and hardware-local. The campaign does not measure storage bytes, 90k/900k behavior, production provider latency, or real source availability. It confirms that full-history checks visibly grow at these small sizes and that no targeted-receipt shortcut was used. Bud should review the corrected prefix accounting, campaign expiry crossover, and early-vs-latest replay comparison before authorizing a much larger synthetic run. Production, real receiver evidence, and OpenCode compaction remain outside this campaign.

## Round 21 — offline receiver evidence parity gate

**Date:** 2026-12-07. Inspected the current TypeScript paper receiver and its synthetic activation test. The native test path was unavailable without package installation, so this round added a deliberately candidate-only structural audit over generated export-shaped fixtures. It never authenticates a signature, verifies event hashes, returns READY, or grants authority. No receiver, gateway, route, production file, service, provider, real account/order/data/key, network, or package installation was used.

### Source evidence and finding

- `receiver/core/signed-mandate.ts` reconstructs the Python-signed parent proof bytes; `SignedPaperPolicy` verifies the proof against the pinned owner key in `receiver/core/paper-policy.ts`. That owner proof and key are runtime constructor inputs.
- On opening a fresh signed ledger, `receiver/core/receiver-core.ts` persists `paper_policy` with `ledgerId`, `parentId`, `revision: 0`, `activeId: parentId`, and the parent scope. It does not persist the parent signature proof in this metadata.
- Activation verifies the signed proof and draft at runtime, derives a child `activeId`, and appends a `policy_activated` event with `parentId`, `activeId`, `revision`, and `authorizationDigest`. The signed activation body/signature is not in that event. The current TypeScript test checks activation and a core restart, but does not test export-only proof replay.
- `receiver/core/ledger-files.ts` exports a fixed metadata allowlist that includes `paper_policy` but no parent or child signature proof. `receiver/core/ledger-verify.ts` checks activation count and that the last event IDs match policy metadata. These checks support ledger consistency/integrity; they do not recreate the owner signature verification from the export alone.

Therefore the export can structurally distinguish parent-only metadata from a child activation digest, and can identify some incomplete or inconsistent states. It cannot prove signed parent authority or child activation authority on its own. A digest-only child remains unavailable. “Verified ledger” in the export is a reported integrity result and is not an authority proof.

### Candidate-only fixture gate

Added `research/memory_architecture/receiver_export_audit.py` and `research/memory_architecture/test_receiver_export_audit.py`. Five synthetic cases cover parent-only metadata without proof, child activation with digest but no proof, missing policy metadata, reported integrity failure, and revision/activation mismatch. All five assert `authority_available == False`. These are generated export-shaped fixtures informed by the tracked source and `receiver/test/core.test.ts`; they are not artifacts emitted by an executed TypeScript receiver.

### Commands and results

Focused candidate test:

```text
PYTHONPATH=research/memory_architecture uv run --offline --no-project --with pytest --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_receiver_export_audit.py
```

Result: **5 passed in 0.01s**.

Combined offline Memory/authority regression, including the new candidate test:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py research/memory_architecture/test_semantic_campaign.py research/memory_architecture/test_receiver_export_audit.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **216 passed, 1 skipped in 2.47s**.

Native receiver runner attempt:

```text
node --no-warnings --import tsx --test receiver/test/core.test.ts
```

Result: **not run**; Node 26 exited with `ERR_MODULE_NOT_FOUND: Cannot find package 'tsx'`. A non-mutating resolution check also returned `MODULE_NOT_FOUND` for both `tsx` and `@simplewebauthn/server`, which the test imports through `receiver/core/receiver-core.ts`. A second no-install attempt with Node's built-in TypeScript stripping,
`node --experimental-strip-types --test receiver/test/core.test.ts`, failed before tests with `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX` on a TypeScript parameter property in `receiver-core.ts`. The exact local prerequisite for a native parity run is a pre-existing offline dependency tree with the declared `tsx` runner and `@simplewebauthn/server`; nothing was installed to satisfy it.

### Decision and limits

This gate supports a narrow evidence conclusion only: current immutable export fields are insufficient to authenticate either the parent proof or a child activation. The candidate parser is a fail-closed shape classifier, not receiver parity, a cryptographic verifier, or a migration adapter. Synthetic fixtures set `verification.ok` themselves; no real `verifyLedgerDb` output was observed in this round. No new activation semantics or signature format is proposed.

For a native follow-up when dependencies are already available offline, run the existing receiver test path and add export/reopen cases for (1) signed parent-only ledger, (2) signed child activation with only stored digest, and (3) missing/inconsistent policy state. Verify that export-only replay remains unavailable unless the original proofs are separately supplied and verified. Until that run, TypeScript receiver parity remains unverified.

## Round 22 — native out-of-band proof parity

**Date:** 2026-12-07. Added `research/memory_architecture/test_receiver_native_proof_parity.mjs` and this checkpoint entry only. The native receiver code and tracked tests were read from a scratch `git archive HEAD`; the test itself was copied into that scratch tree. It used generated ephemeral Ed25519 keys and the existing receiver verifier, with original parent and activation proofs retained in test memory only. No receiver, gateway, route, persistence format, production file, original checkout, service, external data, network request, installation, commit, or push was used.

### Test and finding

The native fixture creates a paper receiver ledger with zero orders, exports revision 0, performs one signed synthetic policy activation, restarts the receiver, and exports revision 1. `exportLedger` reports `verification.ok == true` for each native fixture export. The parent signature and child activation signature are absent from both exports.

With the fixture's pinned owner public key and explicit out-of-band proofs, the existing `SignedPaperPolicy` verifier rechecks the parent proof and matches its derived parent ID to the export. For revision 0 it also matches the exact parent scope. For revision 1, `authorization` accepts the exact signed activation as the recorded previous revision only when its digest equals the last activation event's `authorizationDigest`; `containedDraft` at the fixed fixture acceptance time reconstructs the exact exported child scope. The test cross-checks account tag, parent ID, ledger ID, activation revision/count, active-ID digest prefix, exact scope, restart persistence, and zero order rows.

The result is **out-of-band proof recheck against a native synthetic export**, not export-only verification and not a current authority grant. Both positive result labels end in `TEST_ONLY` and explicitly return `authorityAvailable: false`. The account check is a comparison of the expected synthetic value with `meta.mandate_id`; neither the parent proof nor the current child action proof cryptographically binds that account tag. The child proof binds its ledger ID, parent ID, purpose, and prior revision. No independent latest-head registry, freshness anchor, or production account binding was tested.

Negative cases stay unavailable for absent parent proof, absent activation proof, wrong parent owner, wrong activation owner, wrong account tag, wrong ledger ID, wrong revision, wrong action purpose, a different validly signed child proof/draft, and a modified exported scope. No proof is synthesized from a stored digest.

The first scratch run exposed a harness error: it compared the active child scope to the signed parent scope and incorrectly held valid narrowing. The check was corrected to compare parent scope only at revision 0 and to compare child scope against the signed activation draft. The corrected run passed all cases. This was a test correction; no verifier or production source changed.

### Exact commands and results

Native scratch setup and runner (scratch path for the final run was `/Users/yash/Orderguard/og-memory-r22.uytR4T`):

```text
TASK_SCRATCH_DIR="$(mktemp -d /Users/yash/Orderguard/og-memory-r22.XXXXXX)"
mkdir -p "$TASK_SCRATCH_DIR/tmp" "$TASK_SCRATCH_DIR/research/memory_architecture"
git archive HEAD package.json receiver/core receiver/r5 receiver/bridge/synthetic-passkey.mjs | tar -x -C "$TASK_SCRATCH_DIR"
cp research/memory_architecture/test_receiver_native_proof_parity.mjs "$TASK_SCRATCH_DIR/research/memory_architecture/"
ln -s /Users/yash/Orderguard/orderguard/node_modules "$TASK_SCRATCH_DIR/node_modules"
TASK_SANDBOX_PROFILE="(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath \"$TASK_SCRATCH_DIR\"))"
/usr/bin/sandbox-exec -p "$TASK_SANDBOX_PROFILE" /usr/bin/touch "$TASK_SCRATCH_DIR/write-allowed.probe"
cd "$TASK_SCRATCH_DIR"
/usr/bin/sandbox-exec -p "$TASK_SANDBOX_PROFILE" /usr/bin/env -i PATH=/opt/homebrew/bin:/usr/bin:/bin TMPDIR="$TASK_SCRATCH_DIR/tmp" TZ=UTC /opt/homebrew/bin/node --no-warnings --import tsx --test research/memory_architecture/test_receiver_native_proof_parity.mjs
```

The scratch symlink read the pre-existing `/Users/yash/Orderguard/orderguard/node_modules`; `tsx` and `@simplewebauthn/server` resolved there. The sandbox denied all network and file writes outside the scratch subtree. The environment was cleared before launching Node, and the temp directory was removed after the run. Final native result: **8 tests passed, 0 failed, 0 skipped in 340.67 ms** (one top-level test plus seven subtests). The earlier corrected harness attempt had 4 passed and 4 failed because of the parent/child scope comparison described above.

Combined offline Memory/authority regression:

```text
PYTHONPATH=python:research/memory_architecture OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py research/memory_architecture/test_authority_memory.py research/memory_architecture/test_trusted_adapter_sim.py research/memory_architecture/test_source_checkpoint_verifier.py research/memory_architecture/test_source_group_gate.py research/memory_architecture/test_semantic_group_gate.py research/memory_architecture/test_semantic_campaign.py research/memory_architecture/test_receiver_export_audit.py python/tests/guard/test_order_gate.py python/tests/autonomy/test_autonomy_contract.py
```

Result: **216 passed, 1 skipped in 2.38s**.

### Decision and limits

This closes the synthetic cryptographic parity question for the specific current parent/activation shape: the receiver's existing verifier can validate externally retained proofs and associate them with the synthetic exported state without writing or changing receiver code. It does not change Round 21's conclusion that exports alone cannot prove either signature. Production adoption still needs a trusted owner/account binding, a defined proof-retention/lookup contract, independently observed current head and freshness, and external current-authority checks. Those are open integration requirements; no bridge or authority grant is proposed here. Stop this receiver parity lane at this reviewable result.

