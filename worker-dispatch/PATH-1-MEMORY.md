# Path 1: Memory and evidence

**Own the evidence experience end to end.** A person should be able to ask what an agent knew when it decided, what the fact actually depends on, and what a later correction changed. A model should get enough grounded context to reason without treating an old summary as current or a plausible claim as fact. Challenge the framing if another form of memory makes those jobs easier.

Read [the shared context](CONTEXT.md), [Memory certification](../docs/rms/01_MEMORY_CERTIFICATION.md), [decision lineage](../docs/rms/15_DECISION_LINEAGE.md), and the code under `python/orderguard_memory/`. Own that package, its tests, lane-local research, and the first usable Memory read/view. Don't edit economic authority or another lane's evaluator. Propose shared interface changes with a concrete example instead of prescribing the final architecture.

### Discovery prompts (36 starting angles)

1. Representation: exact spans; source occurrences; typed claims; append-only events; scoped snapshots; derived provenance graphs.
2. Time: effective time; known-at time; report time; late arrivals; retroactive corrections; source supersession.
3. Retrieval: lexical search; semantic search; structured SQL; hybrid retrieval; graph expansion; model-led evidence planning.
4. Compaction: rolling summaries; evidence pins; hierarchical summaries; learned relevance; reconstructable views; source-aware token budgets.
5. Changes: dependency inversion; subscriptions; selective invalidation; full recomputation baseline; push versus pull; contradictory sources.
6. Runtime: short read scopes; concurrency and backpressure; cache invalidation; incremental materialization; operator explain view; cost and latency.

### Thin first build, not a storage mandate

Pick the shortest path to one understandable historical view and one corrected current view. Reuse Bud's measured short-read approach unless an alternative is demonstrably better. Keep original bytes and links that explain why the answer changed; demonstrate one unrelated view that stays unchanged. Include a case where a source is missing or can't support a field. Test through the path an operator or model would actually use, not only a benchmark entry point.

Possible first candidates: short snapshot plus a detached evidence packet, a versioned read view with lazy source references, or a model-planned evidence retrieval pass over trusted structured data. They are candidates, not requirements. Compare against the simple read path. Carry whichever version proves useful into the paper story, and add broader load, compaction proof or storage changes only when the real slice exposes that need. If the native adapter is blocked, produce an auditable sample and a repeatable correction comparison, then advance another eligible item. Use [the Git handoff](HANDOFF.md).
