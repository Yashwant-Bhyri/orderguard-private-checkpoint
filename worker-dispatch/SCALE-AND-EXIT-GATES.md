# Depth, scale and exit gates

This is the engineering ambition, not a set of claims that the current checkout meets it. Use [the founder PRD](../docs/prd/canonical/README.md) for the product and [readiness evidence](../docs/rms/18_READINESS_SCORE.md) for the current state. The work is not one-shot: each round should deliver an observable capability, a serious learning result, or a precise blocker. Begin with the smallest slice that teaches something, then extend breadth and scale. Independent review is required for claims that affect safety or readiness.

| Stage | Work expected |
|---|---|
| **Discovery** | Map roughly 30–40 distinct hypotheses across the crew where warranted, including first-principles, adjacent systems, primary sources, and one non-obvious candidate. Ask what level of intelligence each job needs. Compare a few meaningful alternatives and record what would falsify each. This is breadth, not a paperwork or novelty quota. |
| **Working slice** | Build one useful real path on a small synthetic case. Exercise it through the intended entry point, show one positive and one meaningful failure or clean control, and keep the changed product decision visible. Hard safety invariants remain intact; don't harden a whole stack to prove a prototype. |
| **Integrated MVP = 100** | Make the intended capabilities work together across representative workflows, not just the first example. Ship readable operator journeys and demonstrate correctness across corrections, competing work, restarts, and failure cases that can change a result. Run the 181-day story and mixed-load tiers where relevant; check each stream with a different reviewer. |
| **Production-grade = 150** | After integrated utility exists, deepen each component in isolation against strong alternatives, then reverify together. Test sustained load, hot tenants and contention, reliability and recoverability, drift and unseen workloads, deployment and rollback, alerts, cost and human review. Set and prove actual workload/service budgets before any scale claim. No live release is authorized by this target. |

## Path 1: Memory, evidence and context intelligence

**First:** demonstrate one useful historical/current view and exact evidence at the point where it reaches a model or operator. Show what was retained, discovered, and delivered, and distinguish a complete dependency set from a plausible-looking partial one.

**MVP-depth reference:** use the [Memory certification workload](../docs/rms/01_MEMORY_CERTIFICATION.md): one **181-day** fictional tenant, about **90,500 background occurrences plus planted events**, and separate **90k and 900k** stored-event preloads for mixed-load tests. Exercise late and chained corrections, scoped sources, reads amid writes, compaction/restart, and an unaffected case. At the 900k tier the existing spec proposes 200 background events/s, 50 proposals/s and 20 reads/s sustained for 10 minutes, then a 120s burst of 500/100/40. These are offered loads, not proven throughput. Candidate SLOs in that spec are p95 ≤100 ms for local briefing and ≤250 ms for evidence/lexical reads during the 900k mixed steady run. Report exact-proof latency, backlog, completeness, storage, and resource cost separately.

**Elite direction:** years of evidence across tenants, tens of millions of versioned occurrences as an exploratory next tier if the measurements justify it, with bounded context, exact provenance, selective correction/recall, access isolation and reproducible old decisions after migration or restart. Compare model-led retrieval, learned ranking, symbolic/hybrid context, and simpler approaches on whether the *whole required chain reaches the model* and whether users can trace what changed. Measure failures by horizon, source, contention and scope, not only search latency. Size peak throughput and retention from actual workload needs before selecting architecture; these targets aren't claims of support.

## Path 2: System One and decision intelligence

**First:** run real model judgment on a fictional case and a closely matched counterpart. Surface rival interpretations, counterevidence, confidence, a question or abstention, and how it would affect an operator. Keep arithmetic, evidence admissibility and execution authority with software.

**MVP-depth reference:** build an independently held-out family of **120–180-day**, multi-file histories with corrections, purpose drift, benign changes, competing owner goals, missing or conflicting evidence, and clean controls. Hold out whole scenario roots, not paraphrases of training examples. Evaluate at equal evidence and comparable budget; use blinded human reviewers for relevance and usefulness where available. Report consequential misses, needless escalations, unsupported claims, valid abstentions, decision changes, coverage, latency and cost. Preserve disagreements; don't grade insight by fixed wording. Short fixture counts are diagnostic only.

**Elite direction:** robust judgment across unfamiliar domains and horizons at bounded reviewer cost. Explore frontier models, smaller decision models, learned routing/detection, neural or symbolic hybrids and, when an error study earns it, a specialist model. Require independent comparisons, measured performance under shift, and honest failure modes before replacing an incumbent. No model may authorize or execute a paper or live action.

## Path 3: RMS, execution and product assembly

**First:** one supported paper journey through the real user entry point, distinguishing uncertain delivery, review, reservation, and confirmed outcome across a restart. The first story does not define the product.

**MVP-depth reference:** join authority, exposure and shared capacity, exact receiver evidence, clocks/duties, holds, operator reviews, reporting and restart behavior. Demonstrate competing proposals and an independent book that continues, receipt gaps and corrections, and honest review status. Use the 90k/900k workload above as an integration check where relevant. The existing local proposal is p99 ≤50 ms steady/≤100 ms surge for admission/reservation including queues, with no model provider time on that path; calibrate before claiming an SLO.

**Elite direction:** reliable operation on a multi-tenant paper workload with tested headroom, sustained and burst contention, measured tail latencies, restore and rollback drills, and useful observability. Prototype broad concurrency in steps rather than promising a worker count; include hot-scope pressure and independent scopes that can still progress. Engineering proof must cover no duplicate effects, no unsupported authority, consistent economic accounting, scoped isolation and explicit unknown outcomes. Capacity planning, backups/failover, migration, and cost controls come from observed workload and risk.

For each stage, publish what actually ran, exact workload/version, meaningful success and failure examples, known gaps, measured limits vs. aspirational targets, and the next decision in [the Git checkpoint](RESUME-PROTOCOL.md).
