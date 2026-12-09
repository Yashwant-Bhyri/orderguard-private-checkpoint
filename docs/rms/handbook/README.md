# OrderGuard engineering handbook

Living, internal record for builders, reviewers, and operators. Start with the [hand guide](00_HAND_GUIDE.md). Read the [decision and risk log](04_DECISION_LOG.md) to understand why the system looks the way it does, which assumptions still hold, and what evidence would overturn them.

| Chapter | What it is for |
|---|---|
| [00 · Hand guide](00_HAND_GUIDE.md) | How to run a review, decide whether to advance, and respond to incomplete or conflicting evidence. |
| [01 · Observability, evaluations, benchmarks](01_OBSERVABILITY_EVAL_BENCH.md) | Instrument what happened without falsely certifying the verdict, speed or user utility. |
| [02 · Safety and alignment](02_SAFETY_ALIGNMENT.md) | Authority, scope, containment, review, and the evidence required for a model improvement or release. |
| [03 · Scaling prior art](03_SCALE_PRIOR_ART.md) | Transfer concrete patterns from real data and event systems; decide which assumptions don't transfer. |
| [04 · Decision and risk log](04_DECISION_LOG.md) | Append dated architecture decisions, risks, counterevidence, and follow-ups. |
| [10 · Did the model run or answer?](10_MODEL_RUN_EVIDENCE.md) | Tell GPU admission, device computation, failed generation, a returned answer and an independently judged answer apart. |
| [Reviewed assembly plan](../08_REVISED_HARNESS_BUILD_PLAN.md) | Current dependency gates; this handbook does not override them. |

Maintenance contract: each meaningful work packet ends with evidence and a decision or risk log entry if it changed the plan or exposed a gap. The lead reviews before marking the work done. Preserve red results; append a superseding entry rather than rewriting history. Never include secrets, unrelated customer data, private model reasoning, or a live transaction. Reread the relevant source if the tool/implementation has changed. Lead: Bud. Separate owners maintain the observability, safety and scale chapters.
