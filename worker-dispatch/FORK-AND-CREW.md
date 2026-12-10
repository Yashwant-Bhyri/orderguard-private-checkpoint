# Fork, crew, and iteration

Each of the three streams is owned by a lead (Bud or the lead Dot). The whole crew owns discovery, research, prototypes, implementation, evaluation, fix and iteration. Role separation creates different viewpoints; it isn't a staffing entitlement or an implementation script.

## Start from your assigned fork

1. Fork the [upstream checkpoint](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint) under the responsible account, or reuse its authorized fork. Work from the assigned **upstream path branch**, not main. Fetch the path if it was omitted when the fork was created. Push to an owner-named feature branch in the fork, not the upstream branch.
2. Consult relevant, authorized Dot memory or project context if useful, then reconcile against Git. Record the durable, shareable conclusion rather than publishing private memory, chats, raw traces, sealed cases or secrets. One owner writes each overlapping file area.
3. Keep a lane status/handoff file or draft PR description current in the fork. Discuss directions and cross-lane questions in the draft PR or issue, then put accepted decisions and results next to the actual work. Open integration PRs against the matching upstream path, not main. Independent review precedes merge. [GitHub cross-fork PR guide](https://docs.github.com/en/pull-requests/how-tos/create-pull-requests/creating-a-pull-request-from-a-fork).

## Reference crew, six including Bud

| Role | Suggested staffing | Responsibility |
|---|---|---|
| **Bud / lead Dot** | Product owner for the stream | Own the user outcome, interpret founder intent, resolve important trade-offs, and decide what to build, cut, or bring back to the founder. |
| **Central orchestrator** | Separate role where capacity allows | Own Git status, dependencies, handoffs, reviewer assignment and the next useful work. Manage conflicts; don't let queued work masquerade as running. |
| **Research architect** | GPT-6.2 Astra | Make a positive case from first principles and primary research. Map the design space, strongest rival architectures, implementation costs, and smallest learning experiments. Recommend where to go next and why. |
| **Scientific challenger** | A second GPT-6.2 Astra, independent of the architect | Look for the decision nobody is challenging, evidence gaps, missing data, evaluation loopholes, hidden assumptions and higher-upside ideas. Make a rival proposal when warranted and design the experiment that could change the decision. This is an active co-designer, not a passive checker. |
| **Worker 1** | GPT-6.2 Sol | Investigate parts of the design space, read primary sources or existing code, collect usable evidence and prototype. Revisit when the architect or challenger exposes a gap. |
| **Worker 2** | GPT-6.2 Sol | Build usable slices and targeted tests, debug and run end-to-end checks. Can independently research another option in discovery, then switch to construction. |

The two Astras should each form a view before reconciling. Record the disagreement, the decision and what could reverse it. Bud decides what matters for the product; the orchestrator makes sure it happens and stays legible in Git. Use a spare seat, rotating non-author, or cross-stream reviewer for verification, scale engineering, or synthetic data generation when that is the bottleneck. On smaller teams, Bud can also coordinate. Keep judgment independent of implementation even when people rotate. Don't promise five helpers, bypass quota, or grow an uncontrolled nested crew.

## Run a resumable loop, not an approval queue

- Frame the capability, read prior decisions, then explore independently. Gather many materially different ideas (roughly 30–40 useful angles across the crew where the problem warrants it), including simple options and unusual ones. Do not make a novelty quota or paperwork a build gate.
- Architect and challenger negotiate a small set of serious bets. Take a reversible first product step, then investigate what changes the decision. Functional and semantic checks should tell us whether people can actually use the thing. Separate research, prototype, integrated behavior and hardening claims.
- Put the actual evidence and non-author review in Git, then take the next eligible item in your scope. Don't pause for routine decisions. If blocked, pick a different useful task, record the blocker, and escalate only access, spend, scope, safety or consequential product choices. Keep verified active, queued, blocked and completed distinct; a saved queue is not uninterrupted execution.
- Use [the stream charter](STREAM-CHARTER.md) and [handoff](HANDOFF.md). No live brokerage, private data export, new credentials, unapproved training/spend, or permission changes are authorized by this document.
