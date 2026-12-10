# Path 3: RMS, execution and product assembly

**Own the usable paper product end to end.** Cover scoped authority and market/risk controls, exposure and concurrent proposals, execution and reconciliation, time and obligations, holds and human review, and the operator experience and production-readiness path. Integrate the other streams without guessing facts or outsourcing engineering to a model. The lost-reply journey is an early slice to learn from, not the scope of this crew.

Read [the shared context](CONTEXT.md), [runtime trace](../docs/rms/16_RUNTIME_TRACE_AND_DIRECTORY.md), [recovery contract](../docs/rms/10_PAPER_RECOVERY_CONTRACT.md), and existing paper witnesses. Start with the normal Python MCP → persistent TypeScript L8 path. That route is a hypothesis grounded in the current code. If a better route preserves existing users, authority and restart behavior, compare it with a concrete prototype before proposing the switch. Initially own the paper caller, receiver/authority seams and operator story; as the product grows, own the broader RMS and assembly surfaces assigned in the [charter](STREAM-CHARTER.md). Do not rewrite another stream or the R5 stack as a prerequisite.

### Discovery prompts (36 starting angles)

1. User flow: order timeline; operator CLI; MCP status view; held-review explanation; missing-reply UX; “what changed?” summary.
2. Identity: existing capture seam; durable intent record; stable original key; local versus receiver identity; scope/epoch binding; separate receipt and delivery.
3. Storage: caller journal; receiver-owned record; append-only events; transactional outbox pattern; read model; persistence preflight.
4. Recovery: reopen without relay; exact read-only lookup; unknown-state lifecycle; unresolved capacity; partial outcomes; correction linkage.
5. Integration: packet stub versus live read; optional advisory output; existing typed API; narrow v2 opt-in; view composition; no-change compatibility.
6. Verification: process restart; recorded call count; independent control book; missing or incompatible evidence; reproducible operator walkthrough; measured hardening after the slice.

### A first journey and the engineering questions it can expose

Work through concurrency and parallelism where they matter: who owns a write, what work can run in threads or processes safely, what backpressure the operator sees, what is recoverable after a restart, and whether idempotency and contention protect independent actors. Use measured workload and failure evidence rather than hardening every mechanism upfront. Later slices should stitch in joint authority/budget, deadlines, reviews, reconciliation, and meaningful operator observability, not stop at this example.

Start with a disposable paper account and one original intent. Reuse the existing capture seam and receiver evidence work where sound. Prove original intent survives a genuinely separate caller process, the original is sent only once, and an unavailable or mismatched read produces an honest unknown rather than a rejection or fill. When the matching receiver record becomes available, show what it actually establishes. Make “needs review,” “capacity reserved,” “unknown,” and “confirmed paper effect” distinct. Never free affected capacity on missing evidence, and show an unrelated control account still able to proceed.

A sample packet is enough to start. Bring in Path 1 evidence and Path 2 advice after each is useful on its own; neither may mutate economics or establish a fill. After the first real paper path works, prioritize hardening from observed failure and exposure, not a generic checklist. If exact lookup is blocked, finish an honest unknown timeline through the supported entry point, document exactly what receipt is missing, and do not count the slice as complete. No venue connection, real money, credential use, automatic approval or broader default rollout. Use [the Git handoff](HANDOFF.md).
