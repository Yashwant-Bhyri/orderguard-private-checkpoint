# Path 1 discovery: evidence at the point of use

**User job:** Reopen a prior review, inspect exactly what could have supported it at its recorded cut, and tell whether an arrived correction changes the evidence for that same effective moment. If the current evidence is missing, show the old proof as historical and do not revive it as current. A comparison of eligible evidence is not the historical request the model actually received.

Baseline: the core pinned-bundle reader already resolves exact declared dependencies and the research diff already tells the correction story. On upstream `43dee8e481fe3ac381d5999afc96180c6b070e8f`, the bundle's local test runner passed 15 cases and the research diff replayed all three scenarios. The default real MCP tool list had 14 tools and no Memory comparison. The product gap is real access to the existing capability, not another synthetic correction engine.

## Design space (first-pass hypotheses, not results)

| # | Hypothesis and evidence that would change it |
|---|---|
| 1 | Exact UTF-8 source spans are auditable; reject the locator if it cannot pick the intended occurrence of a repeated quote. |
| 2 | Occurrences, not just content hashes, preserve provenance; test identical bytes from different scoped speakers. |
| 3 | Stable typed claim keys beat strings for known requirements; test same-name entities with different meanings. |
| 4 | Immutable occurrence events simplify replay; measure whether replay after a long restart misses the budget. |
| 5 | Scoped detached snapshots keep assembly reproducible; reject if the selected cut changes while one response is assembled. |
| 6 | A flat SQL predicate is enough for the first exact read; require a graph alternative to deliver more required proof at equal budget. |
| 7 | Separate effective and known time; late backdating must not change an earlier known cut. |
| 8 | Track report/delivery time separately; the issued report may have seen less than the eligible historical catalog. |
| 9 | Use monotone source cuts, not arrival timestamps alone; compare concurrent events with equal timestamps. |
| 10 | Explicit correction links outperform last-write wins; an equal-time rival is a conflict, not a silently chosen winner. |
| 11 | Validity withdrawal is distinct from missing input; test no-longer-applicable versus never observed. |
| 12 | Scoped watermark coverage distinguishes verified absence from unavailability; compare a closed empty interval with a missing suffix. |
| 13 | Literal/lexical retrieval is a credible lookup baseline; require a paraphrase with no shared literal to show its limit. |
| 14 | Rank only the as-of eligible corpus; append future distractors and verify earlier top-k stays unchanged. |
| 15 | Dense retrieval may recover paraphrases; watch it miss exact identifiers, negation or qualifiers. |
| 16 | Hybrid reciprocal rank fusion may improve candidate coverage; measure full-chain recall rather than best single hit. |
| 17 | Typed dependency expansion over scoped results may improve multi-source completeness; measure drift into distractors. |
| 18 | Model-led planning may select useful obligations; freeze the evidence budget and check abstention and proof coverage against simpler baselines. |
| 19 | A smaller reranker may suffice after candidate generation; compare to a frontier judge on held-out ambiguous cases, not matched terms. |
| 20 | Neither relevance nor quote fidelity establishes support; test a correct span used with the opposite speaker or polarity. |
| 21 | A manifest can represent delivered evidence, not just retrieval; omit the only decisive span after selection and compare those signals. |
| 22 | A caller-declared proof set may omit a necessary field; avoid global completeness and test a separately generated obligation set. |
| 23 | Required pins should survive summary compression; use same-history tasks with a pinned and an unpinned compaction arm. |
| 24 | Budget mandatory proof before optional context; prefer an explicit gap to silent truncation at an exact byte boundary. |
| 25 | Lazy references reduce payload size but create a second access step; compare completed proof deliveries, including abandonment. |
| 26 | Reconstruct a view from immutable source, but freeze the historical delivery separately; compare both after a backfill. |
| 27 | Diff proof identities, not just visible values; same answer after reattestation should still show what changed. |
| 28 | Use reverse dependencies to reopen affected reviews; reconcile against full recomputation with unrelated controls. |
| 29 | Predicate fingerprints or Merkle folders may catch phantom additions; add a new matching member without modifying an old one. |
| 30 | Over-broad invalidation may swamp review; compare scoped and coarse invalidation at equal missed-recall counts. |
| 31 | Push invalidation may surface changes sooner; drop a notification and compare read-time source-head checks. |
| 32 | Short read then detached rendering may reduce contention; measure correction commit versus held read separately from semantic quality. |
| 33 | Scope/version/policy-bound cache keys may make caching safe; restart after a source or access change and reject stale cache. |
| 34 | Independent book queues may protect unaffected work; apply hot-scope contention and measure its sibling's latency. |
| 35 | An obligation-first comparison may teach more than a raw text diff; measure which view helps reviewers identify unsupported assertions. |
| 36 | Structured operator output may beat fluent retelling on exactness but not usability; try the same timed explanation task with both. |

## Serious bets

- **First slice: bounded, detached two-cut comparison in the existing MCP server.** Reuse the pinned exact reader with one shared effective tick and independent knowledge cuts. Return exact proof or the reason it could not be read. Compare dependency identities, not just printed values. The first comparator is the existing single-cut read called twice. Reject the product slice if real-client use requires arbitrary stores, hides an unresolved later read, or cannot distinguish a stable control. It is not the regular live Memory adapter, a statement of what reached a historic model, or an authority grant.
- **Rival: capture a declared-obligation receipt at the last controlled boundary.** The strongest objection is that two accurate reconstructed views still do not answer what reached a historical consumer. Hold the two-cut slice to honest labels. Test the rival by dropping proof *after* selection while retaining its reference, then compare retrieval success against exact received proof. If the observed receipt adds no useful distinction, do not add it to the runtime.
- **Rival: model-led or hybrid evidence planning.** Typed lookup and closure need no model when the host has already named the obligation. Intent, missing unstated obligations and cross-document relevance are different jobs. Compare lexical, hybrid and model-planned discovery on held-out synthetic histories at the same evidence budget. Score delivered whole-chain coverage, consequential errors and useful abstention. No external model call is authorized.
- **Unconventional follow-up: Merkle predicate pins.** Pin the set admitted by a source predicate instead of only the cited rows. A new member can change the dependency even if every cited row remains unchanged. Compare to a full recompute oracle and incremental SQL predicate checks; decline the extra index unless recall or operational cost materially improves.

Primary references: [SQLite isolation](https://www.sqlite.org/isolation.html) distinguishes separate read snapshots and writer contention; [W3C PROV](https://www.w3.org/TR/prov-dm/) distinguishes entities, use, and derivation; [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) defines the phantom predicate problem; [LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html) separates updates, temporal questions and abstention; [Git objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects) demonstrates addressable trees. These inform experiments, not OrderGuard performance or certification claims.
