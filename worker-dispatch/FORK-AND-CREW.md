# Fork, crew, and iteration

Each of the three paths is owned by a **lead Dot or worker lead**. It owns the outcome, including research, ideas, hypotheses, prototypes, implementation, testing, revision, and handoff. It decides how to organize its crew. The role map below is a good starting point, not a concurrency requirement or proof that a model, tool, or seat is available.

## Start in your own fork

1. Open the [upstream checkpoint](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint). Use an existing authorized fork or create a GitHub fork under the account responsible for this work. Don't create a second fork for the same owner, share accounts, or request broader access just to start. A public fork is public.
2. Pin the upstream path you were assigned: `workspace/path-1-memory`, `workspace/path-2-system-one`, or `workspace/path-3-paper-mvp`. Use that branch, not `main`. If the fork only has main, fetch the assigned branch from upstream and branch from it. Name your working branch for the lane and owner; run local or cloud tasks against that fork. Within a crew, use distinct branches or worktrees for overlapping changes. Keep one accountable writer per file area.
3. Use your own relevant, authorized Dot memory/project context to recover decisions and avoid repeating work. Reconcile it with the Git handoff before acting. A memory can orient you, but **Git is the shared and restartable record**. Do not publish raw chats, private memory, private traces, keys, or sealed cases in a public fork or PR. Record a short shareable decision and its source/evidence instead.
4. Push the work to your own fork. When a slice is reviewable, open a draft PR from your fork into the **matching upstream path branch**, not `main`, with a filled [handoff](HANDOFF.md). The project lead merges or adjusts the boundary after independent review. Fork visibility is not permission for secrets or for triggering unrelated workflows. See [GitHub's cross-fork PR guide](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request-from-a-fork).

## An adaptable crew of six, including the lead

| Seat | Suggested model | What this person or agent owns |
|---|---|---|
| Lead Dot / orchestrator | Lead's available model | Pin the goal and baseline, assign nonoverlapping questions, reconcile results, and keep the next useful item runnable. Own the path's decisions and handoff, not every line of code. |
| Technical director | GPT-6.2 Astra | Challenge the most consequential assumptions, choose the research direction with the lead, inspect trade-offs and dissent, and challenge decisions before they become expensive. Offer a reasoned recommendation, not automatic sign-off. |
| Worker 1: research scout | GPT-6.2 Sol | Read original research and implementations, find counterexamples, assess what transfers, and propose a small falsification test. Compare with a simple alternative; don't just collect citations. |
| Worker 2: prototype/build | GPT-6.2 Sol | Turn a promising hypothesis into a thin runnable slice, test it through the intended user path, and iterate on observed issues. Avoid broad hardening before it serves the task. |
| Independent verifier | GPT-6.2 Sol; use Astra instead where the critical review warrants it and access permits | Check a frozen expected result, reproduce the concrete claim and inspect a meaningful failure or unaffected control. Never implement and sign off the same claim. For System One, check evidence and methodology; independent human judgment should assess nuance when available. |
| Ideas lead (MVP contributor) | A strong available GPT-6.2 model | Start from first principles, produce genuinely different ideas, look at parallel fields and challenge what the team is taking for granted. Pick the high-upside option that deserves one small experiment, and follow it through to the result. |

Treat “five helpers” as a possible capacity, not a booking. Size the crew by independent work actually ready, tool/model availability, and review bandwidth. One person can wear multiple hats between slices, but the author and final verifier of a claim remain separate. Don't recursively spawn more crews or invent seats. Lead choices and adaptations belong in Git; do not wait for the founder to route routine decisions.

## Keep going in evidence-led rounds

- Start by reading the [product map](CONTEXT.md), applicable founder decisions, the current branch, and the last reviewable result. The scout independently reads sources, the ideas lead challenges the framing, and the director sharpens the questions. As a crew, explore 30–40 genuinely distinct angles, not 30–40 repeated tasks per agent.
- Compare notes only after independent exploration; convert the most useful disagreements into a small experiment and try one or two approaches. State the null, the concrete outcome that would change the build, and what did not transfer. Build a usable slice while discovery for later slices continues when safe and reversible.
- Builder commits the slice and tests; verifier independently assesses the material claim before it moves upstream. A synthetic fixture must remain labeled synthetic. For System One, deterministic checks verify citations, cuts, scope, and no authority; they are not a semantic grade. Preserve multiple defensible readings and useful abstentions.
- Record the hypothesis, branch/commit, actually run evidence, limits, review outcome, and next eligible item. On restart, read that first, then continue. When blocked, take another in-scope item with a clear owner; stop only when none is eligible or authority, cost, or scope would change. This is a resumable loop, not authorization for uncontrolled continuous execution, new schedules, paid services, live brokerage, or changes to upstream permissions.
