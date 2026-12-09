# Hand guide: from an idea to a reliable release

**Current scope: internal synthetic research, no live venue, trade, deployment, or production approval.** Start from the [reviewed build plan](../08_REVISED_HARNESS_BUILD_PLAN.md); the stages below cannot override its acceptance gates.

## Before the first test

1. Write the user outcome and the failure that would undo it: a legitimate action still proceeds, a broken trust assumption doesn't authorize action, and the reason can be reconstructed later. Predict what should happen on both a clear positive and a matched negative. Record dependencies, named ownership, version and role, stop conditions and which behaviors are not covered.
2. Choose the boundary you will observe: generated data, artifact under test, actual public entry point, committed state, isolated paper outcome, model-assisted behavior, or deployed behavior. Score them separately. The author freezes the fixture; a distinct assessor freezes the answer; the implementation cannot derive its labels from its own output.
3. Freeze immutable code/executable, schema, fixture and oracle IDs; record machine resources, dependency versions, clock, cache warmup, offers and load budget. Record enough to reproduce without relying on hidden process state or a model explanation. No real accounts, raw sensitive payloads, booking, orders or credentials in reproducibility packs.

## Run and read the result

- Record every attempted decision, held/refused/allowed disposition, expected versus actual lifecycle and effect ID. Confirm commit by reading the scoped store or authoritative receipt; a returned response, preflight, printed row or exact archive is limited evidence. Preserve unknowns and out-of-scope assertions. Keep latency and clocks out of replay equality unless they are explicit test inputs.
- Run independent replay plus a deliberate test corruption; a green checker that missed an omitted challenge is itself a failure. Compare each positive case against its outcome, not just aggregate refusal rate. In races use two actual processes with a shared durable binding and an independent exact oracle; test interrupted states and lost acknowledgments separately.
- Compare offered, admitted, committed, acknowledged and reconciled counts. Count queued/dropped/timeouts; don't omit them to improve percentiles. A large preload is not a sustained workload and storage bytes are not available memory. State number of runs and actual resource use.
- If there is a blocker: preserve the red result and affected scope; run the next independent eligible test instead of silently changing a convention or asking the founder to pick a tool. Escalate only when an intended capability, trust boundary, spend or scope actually needs judgment. Post one plain-language recap if the result changes the plan.

## Symptom response

| Symptom | Immediate safe action | Evidence before resuming |
|---|---|---|
| Unknown result, missing or contradictory authenticated receipt | Hold new risk in the smallest *dependency-closed* scope whose headroom can't be proven. Keep necessary reservations; don't create a fresh order to make uncertainty disappear. Disjoint scopes may proceed only if proven independent. | Correlated, scoped receipt or reconciled authoritative snapshot, comparison of old/new reserve, versioned decision replay. Check both release exactly once and clean continuation. |
| Authority, quote or Memory read becomes stale between analysis and reservation | Discard eligibility for *new* action; reconcile and run a fresh decision under the current verified binding. Preserve any prior delivery for audit. | Match exact source, account, generation and pending-state commit under one verified predicate. Distinguish historic policy from currently operative policy. |
| Alert: growing backlog or component lag | Limit intake/route to safe deferral, prioritize reconciliations and bounded bookkeeping, preserve the history. Do not drop accounting events or convert timeouts into denials. | Offered vs admitted vs persisted, timed head age, positive and negative controls, recovery and drain, nonzero exit visibility and no missing acknowledged operations. |
| Model cites wrong evidence, or all clean cases are held | Separate deterministic enforcement from advisory model behavior. Keep model route in shadow; compare fixed evidence and exact expected outcomes. | Independent labels and citations, abstention calibration, positive delivery rates, controlled before/after comparisons. No training on unreviewed outputs. |
| Resource or environment shortage | Run an isolated small test or offline design work. Save the constraint; don't reduce safety checks, silently switch paid routes, delete files, or run GPU work without existing policy and available quota. | Original scope/fixture release condition still measurable, a bounded alternative was tested, explicit new decision if a larger environment is actually needed. |

## Promotion and learning

Close a round with **status** (working, blocked, or stopped), **evidence**, **specific product consequence**, **owner/checkpoint**, and **founder ask** if any. Update the decision log and Fieldnotes when appropriate. To promote, require release-changing operations to have independent evidence, false-hold/true-allow quality, tested rollback/recovery and exact feature/adapter scope. Production and paid/vendor integration need a separate authorized plan. Use sanitized, permissioned observed traces for future model or RL work only after admissibility, provenance, known-date, independent adjudication and holdout separation. Prompt caching and batch speedups must preserve the identical authoritative state and deterministic decisions or stay advisory.

Tooling note (Mac baseline checked Dec 9): connected isolated fork; 16 GB RAM, about 16 GiB available disk, 8 logical CPUs. Local Python 3.9.6/SQLite for stdlib diagnostics, cached Python 3.12 environment for pytest/NumPy/cryptography, and Node 26 plus cached native test dependencies; record interpreter/SQLite for each test. This is usable for fit-sized tests, not authorization to download model weights or claim a large-run memory envelope. Use worker scope and time budgets, keep a modest artifact footprint, and avoid saturating the user's laptop.
