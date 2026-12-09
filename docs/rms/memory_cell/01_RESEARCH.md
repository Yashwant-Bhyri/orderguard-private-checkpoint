# W1 Memory literature checkpoint: what changes the build?
Reviewed 2026-12-09. This is a source review, not product certification. Work is confined to synthetic offline evaluation. No model run, private dataset, provider or broker is needed for this pass.

## Pass 1: shortlist and disproof criteria

The known failure in `research/memory_architecture/rms_baseline_probe.py` is not merely poor retrieval. A later projection can change the answer to the *same* historical query and can assign the correction's source to a field that the correction never supplied. A better nearest-neighbor index cannot repair either defect. Pin the read basis and evidence per field before changing retrieval.

| Evidence family | What actually exists | Transfer to OrderGuard | What it does **not** establish |
|---|---|---|---|
| Bitemporal records | [XTDB time semantics](https://docs.xtdb.com/about/time-in-xtdb.html), [stable query basis](https://docs.xtdb.com/about/txs-in-xtdb.html), [implementation](https://github.com/xtdb/xtdb). Valid time describes when a record applies; system time can answer from an earlier database view. A read basis separates visible transactions from the clock. | Reuse the distinction, not necessarily the database. Record source effective interval, received time, and the captured commit watermark. Keep a report's delivered bytes and receipt independent of retroactive interpretation. | A transaction cut alone cannot show *which* bytes were sent, which inputs never arrived, or whether the input was authorized. |
| Incremental queries | [DBSP paper](https://arxiv.org/abs/2203.16684), [Feldera project](https://github.com/feldera/feldera). DBSP formalizes how a change to a stream changes query results, including aggregates. Feldera implements incremental SQL views over insertions, updates and deletions. | Track scoped query/key predicates, not merely edges to previously read records: a previously absent matching row changes a negative answer. Compare deltas against an independent reducer over the captured input prefix. | Correct relational deltas do not prove semantic coverage, upstream source completeness, signature authority or safe use of lagging projections. Not a throughput claim for our workload. |
| Long-term retrieval evaluation | [LongMemEval paper](https://arxiv.org/abs/2410.10813), [authors' code and data format](https://github.com/xiaowu0162/LongMemEval). It separates indexing, retrieval and reading and tests updates, time and abstention; its schema provides evidence-session IDs and turn-level labels. | Separate candidate-evidence recall from correct belief/status and exact byte-level attribution; compare budget-matched lexical, typed and optional hybrid retrieval with an evidence-provided ceiling. | Conversational QA is not proof of full source coverage, current authority, transaction consistency or tenanted isolation. An oracle-evidence score measures reading, not retrieval. |
| Real context compaction | [OpenCode compaction docs](https://opencode.ai/docs/compaction/) distinguish summarization, retained recent material, and provider-specific native compaction. | Compare the same operating mode in both arms; record actual model-boundary input after compaction. Tag newly injected snapshot separately from pre-existing recent material; verify a genuine restart as a different event. | Documentation for a current release is not proof of the local binary's hooks or a run. A manually emptied mock context is not a genuine runtime compaction. |

Pass 2 will challenge whether temporal filters actually freeze lexical rankings; whether source selectors preserve byte offsets; and whether realistic compaction can be conflated with summary-only evaluation. Compare full replay to incremental only after these targets are frozen.

## Pass 2: counterexamples, cost and revised decisions

**There is already a prefix baseline.** At Git base `28714a04`, see `research/memory_architecture/experiment.py` (`search_full`, `PrefixIndex`) and `authority_memory.py` (`rank`, receipts). A research prefix oracle/captured ordered evidence exists; do not declare it new or confuse a ranking receipt with a delivered report receipt. Verify the tenant/account as well as the time scope of the scoring corpus. If the baseline fails replay, distinguish corrupted source state, changing projection, changing retrieval order, and changing rendering; each needs a different fix.

### Two reproducible challenges

1. **Scores and returned text can have different isolation.** SQLite's [FTS5 scoring definition](https://sqlite.org/fts5.html#the_bm25_function) uses whole-table document counts. An account/time WHERE clause on returned rows need not freeze the score. I ran the following fresh, generated test locally (Python 3.9.6; SQLite 3.54.0; in-memory). Identical visible A records and query throughout. Column names in this microtest are local, not a proposed public schema.

```python
import sqlite3

def rank(rows, isolate=False):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE VIRTUAL TABLE f USING fts5(scope UNINDEXED, seq UNINDEXED, text)")
    visible = [r for r in rows if r[1] == "A" and r[2] <= 12] if isolate else rows
    db.executemany("INSERT INTO f(rowid,scope,seq,text) VALUES(?,?,?,?)", visible)
    q = """SELECT rowid FROM f WHERE f MATCH 'alpha OR beta'
           AND scope='A' AND seq<=12 ORDER BY bm25(f),rowid"""
    return [row[0] for row in db.execute(q)]

a = [(1,"A",1,"alpha"), (2,"A",2,"beta")]
b = [(i,"B",i,"beta") for i in range(3,13)]
future = [(i,"B",i,"alpha") for i in range(13,45)]
twin = [(i,t,s,"alpha") for i,t,s,_ in b]
for rows in (a+b, a+b+future, a+twin):
    print(rank(rows), rank(rows, isolate=True))
```

**Observed ordered row IDs** (filtered global / physically scope-and-cut-local): before `[1,2]/[1,2]`; after future rows `[2,1]/[1,2]`; changed private B text at the *same* cut `[2,1]/[1,2]`. No future row or other tenant's text was returned. The flip alone falsifies historical/non-interference ranking for this deliberately naive design, not every OrderGuard read path. The physical rebuild is a **correctness oracle**, not a recommendation to clone a 900k-row index on every read. A score-statistics cache would need a visibility/authorization scope, watermark and scorer/tokenizer version; test exact ranking against the oracle before optimizing. Always persist presented IDs/order, including ties.

**Existing repository tests independently rerun** from the Bud fork: historical FTS check and ordered receipt/restart check, **2 passed in 4.32s**. The worktree venv and the system pytest launcher lacked pytest; this used only existing offline uv cache, no external API. Reproduction:

```sh
UV_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python uv run --no-project \
  --with pytest --with httpx --with cryptography --python 3.12 python -m pytest -q \
  -p no:cacheprovider \
  research/memory_architecture/test_experiment.py::test_future_only_documents_change_filtered_rank_but_not_prefix_rank \
  research/memory_architecture/test_authority_memory.py::test_history_watermark_and_ordered_receipt_freeze_what_a_decision_saw
```

2. **Correct string isn't necessarily the correct evidence.** The [W3C Web Annotation specification](https://www.w3.org/TR/annotation-model/#data-position-selector) distinguishes code-point positions and byte positions; a quote selector also supports disambiguating context. In UTF-8 `收据🧾: reserve; 收据🧾: reserve`, local Python found the identical quotes at byte intervals `[12,19)` and `[33,40)`, but character intervals `[5,12)` and `[19,26)`. Neither quote existence nor code-point offsets alone pin the second occurrence. A duplicated document in another account adds a second ambiguity. Reserve an exact synthetic test: only the intended occurrence + revision + encoding + byte span can support the claim; decomposed/composed Unicode and a changed parser version are separate variants. A hash of a normalized extraction is not the original byte range; record the mapping or explicitly decline exact-byte provenance.

### Challenge to a graph-first or long-context-first build

* **Where graph research actually wins and loses:** [Zep paper, Tables 2–3](https://arxiv.org/html/2501.13956v1), an author evaluation, reports 63.8% vs 55.4% for GPT-4o-mini on LongMemEval-S (Zep vs full context), yet *knowledge update* was 74.4% vs 76.9%. Multi-session was 47.4% vs 40.6%. The compared input lengths were ~1.6k vs ~115k, not equal-budget lexical/temporal SQL. This motivates, but cannot settle, our exact-retrieval comparison. The [Graphiti implementation](https://github.com/getzep/graphiti) describes tenancy, access control and operations as surrounding service responsibilities. Do not outsource those to a graph scoring function.
* **Counterevidence to “just apply latest-wins”:** [Reliable Post-Retrieval Assembly](https://arxiv.org/abs/2606.01435) compares the same reader and retrieved top-10 on synthetic serial-numbered updates. The decomposed pipeline gained 10.8 percentage points on average for single-hop, but swapping *only* the final executor accounted for 2 points on average. A separate 45-item knowledge-update check did not distinguish the pipelines statistically. [MemoryAgentBench](https://github.com/HUST-AI-HYZ/MemoryAgentBench) supplies an incremental interaction framework. Here, a high serial or recent filing is never by itself authority; contradictory independent claims, late corrections, and signed policy revisions require different rules. Evaluate extraction, not just the max-version operation.
* **What long horizons test:** [BEAM paper](https://arxiv.org/abs/2510.27246) constructs 100 conversations, 2,000 validated questions and generated dialogues up to 10M tokens. Use distance, recurrence and information density as stress axes. Ten million conversational tokens say nothing about 900k mixed writes, watermark lag or pending-order safety. The [LongMemEval oracle set](https://github.com/xiaowu0162/LongMemEval) presents **evidence sessions**, not necessarily just the operative quotations; record both all-required-evidence recall and “right answer from wrong source.” Keep public benchmark scores as a development comparison only; they cannot certify blind OrderGuard roots.
* **Compaction is not one treatment:** current [OpenCode docs](https://opencode.ai/docs/compaction/) describe summary-plus-retained-recent messages; provider-native compaction may instead return an opaque item. On the installed, pinned runtime first classify the mode and observe it; do not infer its behavior from the website. Keep the runtime's real retention configuration identical between arms. Put the critical fact *outside* the retained tail; rotate a positive control inside the tail. Log item/message IDs, byte hashes, cut and exact inspectable injected payload at the ordinary **next** model boundary. If provider inner representation is opaque, claim only visibility of the outbound wrapper, not its decrypted contents. A dropped-transcript test is the separate synthetic ablation, not native-hook evidence. No such native run was performed here.

### Paired tests to run in the owned synthetic harness (not run in this review)

| Pair | Single intervention, separately paired clean control | Independent observation and consequence |
|---|---|---|
| T1 Historical correction | Identical source receipt, delay only extractor/commit on one arm. Query same effective instant on each side of the captured cut, then inspect an already-delivered report. | Replay the visible raw prefix, compare each field's exact occurrence/span. Old answer and delivery must not move; newly computed current answer changes only the corrected field. Stale coverage must be explicit, not a fabricated “known”. |
| T2 Incremental blind spot | Start with an empty matching set for an obligation predicate. Insert a new matching row vs nonmatch; separately retract exactly one of many supporting occurrences, and update a row *into* the matching range. | Compare full-prefix replay with incremental invalidations. Check missing and unnecessary wakes separately. Crash before publishing the new view frontier: no false negative while lagging. If no precise dependency rule exists for a learned extraction, flag a scoped rescan/hold, not a proof of independence. |
| T3 Semantic discovery versus proof | Same signed ledger, source visibility, cut, reader, prompt, rank tie-break, top-k and evidence-token budget. Interleave paraphrased obligations, two-hop aliases, exact numeric updates, repeated quotes, unanswerable twins. Compare lexical → typed+lexical → estimated graph/hybrid; compare handcrafted oracle edges separately. Inject a missing edge and a false edge as *separate* perturbations. | Score all-required-evidence recall@10, valid quote/field/status, supported answers, abstention, both false holds and unsafe releases. Break down by root and stratum, not turn; report paired uncertainty and latency, storage, extraction+refresh costs. Distinguish a graph recovering omitted evidence from graph-only evidence a human cannot verify. |
| T4 Compaction | Same older unresolved duty and a separately held-control duty, same runtime compaction and retained tail; vary only injecting the exact snapshot. Cross chronological cuts and restart independently. | Per ordinary post-compaction request: present/not-present in actual input, correct citation, duty open/closed, and whether relevant evidence fit. Record render, input-boundary capture and subsequent behavior separately. If no real runtime witness, report blocked for that test. |

**Decision rule, before blind evaluation:** SQL + immutable occurrence log + exact receipts is the machine-gate baseline, not a claim of adequate semantic utility. If the reader fails with independently supplied evidence, fix interpretation/assembly before changing retrieval. If the gold reader succeeds but the typed/budget-matched finder misses decisive evidence on held-out multihop/paraphrase cases, admit a graph or semantic extractor as a read-only candidate source. Require a positive supported-answer delta with a paired interval excluding zero on predeclared independent roots, no new critical violations *in any test*, and measured p95/storage under the existing [local gates](../01_MEMORY_CERTIFICATION.md). Do not tune on reserved packs; an inconclusive result at small n means collect independent roots, not architecture victory. If the graph wins only with oracle edges or cannot return verifiable original spans, reject promotion. SQL joins on known relations must be a comparator; graph is not a synonym for “supports relationships.”

**What still falsifies us:** missed dependencies on new facts; too-broad invalidation under account hotspots; retrieval isolation under changing scope or tokenization; ranking/byte changes after extractor or renderer upgrades; native compaction evidence and performance at mixed 90k/900k are unproven here. Current four-family screen is a checkpoint, not exhaustive market coverage. Reopen research when T1–T4 produce a categorized residual; prioritize sources addressing that residual instead of adding components by novelty.
