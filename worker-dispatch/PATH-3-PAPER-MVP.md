# Path 3: Paper MVP and operator recovery

**Own one usable paper journey end to end.** An operator should be able to submit a paper proposal, lose the reply, restart, and get a truthful view of the original order without submitting it again. This is where Memory, judgment and actual receiver evidence become one product instead of parallel demos.

Read [the shared context](CONTEXT.md), [runtime trace](../docs/rms/16_RUNTIME_TRACE_AND_DIRECTORY.md), [recovery contract](../docs/rms/10_PAPER_RECOVERY_CONTRACT.md), and existing paper witnesses. Start with the normal Python MCP → persistent TypeScript L8 path. That route is a hypothesis grounded in the current code. If a better route preserves existing users, authority and restart behavior, compare it with a concrete prototype before proposing the switch. Own the paper caller, scoped receiver read and operator story; do not rewrite Memory, System One or the R5 stack as a prerequisite.

### Discovery prompts (36 starting angles)

1. User flow: order timeline; operator CLI; MCP status view; held-review explanation; missing-reply UX; “what changed?” summary.
2. Identity: existing capture seam; durable intent record; stable original key; local versus receiver identity; scope/epoch binding; separate receipt and delivery.
3. Storage: caller journal; receiver-owned record; append-only events; transactional outbox pattern; read model; persistence preflight.
4. Recovery: reopen without relay; exact read-only lookup; unknown-state lifecycle; unresolved capacity; partial outcomes; correction linkage.
5. Integration: packet stub versus live read; optional advisory output; existing typed API; narrow v2 opt-in; view composition; no-change compatibility.
6. Verification: process restart; recorded call count; independent control book; missing or incompatible evidence; reproducible operator walkthrough; measured hardening after the slice.

### Thin first build, not a general-purpose rewrite

Start with a disposable paper account and one original intent. Reuse the existing capture seam and receiver evidence work where sound. Prove original intent survives a genuinely separate caller process, the original is sent only once, and an unavailable or mismatched read produces an honest unknown rather than a rejection or fill. When the matching receiver record becomes available, show what it actually establishes. Make “needs review,” “capacity reserved,” “unknown,” and “confirmed paper effect” distinct. Never free affected capacity on missing evidence, and show an unrelated control account still able to proceed.

A sample packet is enough to start. Bring in Path 1 evidence and Path 2 advice after each is useful on its own; neither may mutate economics or establish a fill. After the first real paper path works, prioritize hardening from observed failure and exposure, not a generic checklist. If exact lookup is blocked, finish an honest unknown timeline through the supported entry point, document exactly what receipt is missing, and do not count the slice as complete. No venue connection, real money, credential use, automatic approval or broader default rollout. Use [the Git handoff](HANDOFF.md).
