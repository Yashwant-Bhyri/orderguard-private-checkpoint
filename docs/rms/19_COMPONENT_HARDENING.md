# Component-by-component production hardening

A useful end-to-end MVP is not the finish line for any component. At 100/100, all declared MVP functions must work together; 150 denotes separately verified production hardening. Every C02–C16 component gets a dedicated isolation pass and must then pass again in the assembled system. Begin useful research or risk work sooner where it prevents an expensive redesign, but do not suspend the MVP to polish disconnected prototypes. This plan sets acceptance criteria, not a production certification or authorization to use a live venue.

## The handoff for each component

1. **Research:** state the user problem and failure cost. Compare the strongest relevant primary research, open implementations and a simple baseline. Predeclare relevant workloads, quality metrics, acceptance thresholds, cost limits and failure cases before comparing results.
2. **Prototype:** compare the baseline and serious candidate approaches on the same inputs, including a case where a promising design fails. Capture trade-offs and the reason for choosing a design. "State of the art" means supported by the comparison on our workload, not just latest or most complex.
3. **Build in isolation:** give one builder a stable interface and a distinct workspace. Check performance, concurrency, resource bounds, migrations, restart and negative controls at the component boundary. Keep custody and benchmark roots separate. Keep the operating limits explicit.
4. **Verify independently, then rejoin:** a reviewer who did not build it reproduces the result and challenges the claims. Run full-system regression and fault tests at the same boundary, then prepare observability, rollback and release evidence. A narrow test, unseen failure, or missing integration must be marked as such, not converted into readiness points.

In every founder update say which component moved, who researched/built/verified it, what it now enables, and the next missing proof. Report isolated and assembled results separately. Use the current [readiness score](18_READINESS_SCORE.md) and [Memory certification plan](01_MEMORY_CERTIFICATION.md), not a second scoring scheme.

## Dedicated isolation questions

These specify the proof that a future component build has to produce. They are not completed work.

| Component | Hardening focus and representative isolated proof |
|---|---|
| C02 Owner's authority | Show enforcement of signed scope, current authority and caps in the decisive transaction; stale, revoked and wrong-scope controls must not commit. |
| C03 Understanding the owner | Distinguish standing rules from casual remarks, tentative goals and ambiguous changes against independent long-horizon owner examples; no inferred authority. |
| C04 Order path | Verify trusted inputs, concurrent commitments, ambiguous replies, restart and retries. Measure throughput and tail latency under contention without duplicate effects. |
| C05 What actually happened | Reconcile independently sourced duplicate, partial, out-of-order and corrected receipts. Keep unknown outcomes and held capacity distinct from verified terminal state. |
| C06 Memory | Compare exact historical replay and retrieval alternatives at scale. Measure provenance, selective correction, real harness compaction/restart, and mixed read/write tail latency. |
| C07 Numbers and proof | Trace material numbers to exact evidence, units and executable calculations. Deliberately perturb a source, period or field and verify only justified values change. |
| C08 Claims and untrusted input | Compare provenance and evidence checks on unsupported, stale, contradictory and correctly sourced inputs. Untrusted content must not become authority. |
| C09 Time and deadlines | Prove catch-up and correct original deadlines after downtime, duplicate clocks and late evidence. Bound false early closure and missed obligations. |
| C10 Telling the owner | Separate draft accuracy, exact-message acknowledgment and actual owner action. Test delayed/missing receipt, duplicate messages and scoped disclosure. |
| C11 Purpose drift | Compare local and long-horizon detectors against an unchanged baseline, harmless behavior, authorized changes and slow drift. Measure detection lag and false holds. |
| C12 Many agents and shared exposure | Prove simultaneous distinct intents cannot overspend a shared cap, and unrelated scope continues. Then test stale owner membership, aggregate exposure, load and correlated decisions. |
| C13 Holds and human review | Prove the right reviewer can resolve only the affected hold under current authority; withstand stale approvals, duplicate actions and unavailable evidence. |
| C14 Engine and recovery | Prove durable workflow replay, idempotency, operational observability, bounded backpressure and rollback; measure recovery time and data loss under fault injection. |
| C15 System One models | Compare rules/retrieval, current model baselines and candidates on independent long-horizon evaluation. Measure incremental utility, unsafe approvals, false holds and cost. No model gains execution authority. |
| C16 Evaluation and evidence | Independently reproduce judgment, audit dataset separation and leakage, and prove the checks can detect intentionally wrong decisions, not just replay the expected answer. |
