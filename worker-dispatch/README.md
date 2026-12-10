# OrderGuard worker dispatch

OrderGuard sits between an autonomous agent and the consequences of its actions. It should remember what was known, help a human understand what it means, and establish what actually happened without letting an interpretation become authority. The current assignment is to make that useful in one paper-only product journey, then learn where it needs to get stronger.

Start with the [founder PRD export](../docs/prd/canonical/README.md), [product capability charter](STREAM-CHARTER.md), [product map and handoff](CONTEXT.md), and [two-Astra fork-and-crew guide](FORK-AND-CREW.md). Use the [scale/exit gates](SCALE-AND-EXIT-GATES.md), [Git resume protocol](RESUME-PROTOCOL.md), and [copyable launch prompt](LAUNCH-PROMPT.md). Fork upstream under the owner responsible for the path, start from your assigned branch, and read your path before touching code.

| Path | Branch | Outcome you own |
|---|---|---|
| [1. Memory, evidence and context intelligence](PATH-1-MEMORY.md) | `workspace/path-1-memory` | A living, trustworthy record, with intelligence about finding and forming context. |
| [2. System One and decision intelligence](PATH-2-SYSTEM-ONE.md) | `workspace/path-2-system-one` | Judgment about intent, relevance, drift, and what to do with uncertainty. |
| [3. RMS, execution and product assembly](PATH-3-PAPER-MVP.md) | `workspace/path-3-paper-mvp` | The usable paper product, from scoped authority to action, recovery, and operator control. |

## How to work

You own the whole loop: **frame the problem → explore → research → prototype → build → test → revise**. The briefs state outcomes, evidence, and safety boundaries. They are not an implementation mandate. Challenge prior decisions, name better paths, and take the smallest reversible step that teaches you something. Use primary research or original implementations where relevant; do not confuse a promising paper, benchmark, or model output with proof that it transfers here.

In your first discovery round, map **at least 30 distinct angles; aim for 40**. Use the prompts in your lane as starting points, not quotas for categories or a list to obey. Include lateral ideas, a simpler baseline, reasons our framing might be wrong, and prior founder ideas worth reviving. For each angle, capture a one-line hypothesis or trade-off. Narrow to 3–5 serious candidates with a reason and a falsifier. Prototype the best one or two, then build a thin usable slice. This is a breadth check, not 40 research reports or a reason to delay the first working prototype.

**Build first, harden where evidence demands it.** Keep essential boundaries from day one: paper/synthetic only, original authority and permission checks stay intact, no duplicate submissions, no invented facts, no executable model authority. Beyond that, don't select a new storage engine, perfect schemas, tune scale, broaden privileges, or build a general platform before a real workflow or observed failure justifies it. Use small tests to learn; put heavy hardening behind the usable slice and measured risks.

## Git is the coordination record

- Work off your assigned branch; use small commits and a draft PR for work that needs integration. Put the actual result and what changed in Git, not only in chat. Branch-local handoff: use [the template](HANDOFF.md). Keep one writer per overlapping file area until the lead agrees on a boundary change.
- No permission to publish credentials, real account records, private conversations, raw agent traces, or sealed evaluation cases/labels. Use synthetic and screened artifacts. Never copy a dirty local tree wholesale. Use a concise, deliberately shareable findings summary when a private source cannot be included.
- Before moving to the next slice, record what actually ran, the result and evidence link, its limits, and the next eligible task. If a task is blocked, move to another eligible task in your lane and leave a precise blocker. Don't ask the founder for routine choices. Escalate collisions, unsafe consequences, new spend/access, or changes to the shared product promise. Authored work still needs independent review before merge; do not imply continuous work when nothing is running.
- Treat tentative designs as tentative. A local prototype is not a product pass. A recorded fixture proof is not a rerun, a paper record is not venue execution, and a successful benchmark cannot establish a missing interface.

## Where the three meet

Use the [product harness direction and shared proof gates](PRODUCT-HARNESS.md) to link all three streams to the installable runtime and the founder PRD.

Use the same small fictional paper story (see [context](CONTEXT.md)), plus separate lane-specific experiments. Path 3 can begin with a sample packet; Path 2 can begin with a frozen Memory example; Path 1 need not wait for model choices. The lead reconciles interface proposals and owns the integrated verdict. Use an early working journey to learn and integrate, not to narrow the product to that story. The milestone is the intended MVP capabilities working together, not three unrelated demos. A blocked model run does not block a paper recovery prototype, and a successful paper prototype does not prove System One's judgment.
