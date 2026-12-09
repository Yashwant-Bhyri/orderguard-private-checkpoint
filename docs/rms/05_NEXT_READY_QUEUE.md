# OrderGuard next-ready queue

Operating snapshot 9 December 2026. Run only in the isolated research fork. This is a work queue for builders and reviewers, not runtime order execution or a promise that a worker is always on.

## Dispatch rules

1. Read the latest founder decision, this queue and the two leads' evidence. A lane's completed task is only complete if exit evidence exists. One owner writes a named path; one independent reviewer owns the verdict. Maintain at most one writer per path and do not take a job already claimed in the current round.
2. A worker finishes a task, writes its verified artifact and either automatically picks the next **eligible job in the same assigned packet**, or records exactly what blocked it and continues an independent eligible job. No ping required between those preassigned jobs. An external access change, unsafe ambiguity, wider permission, budget use or new product direction is not eligible without the project lead's authorization.
3. Persistent handoff: task and parent version, owner/scope and grounding, start/end, outcome and counts, reproduction command, artifact and SHA, limits, next eligible ID, waiting reason. A resumed session reads those fields and does not repeat a completed side effect. Team-level progress can be in parallel; product integration requires upstream gates.
4. Stop at the packet's time/compute bound, after every relevant job is either verified or blocked, or on a scope/permission mismatch. Report completed/not completed, who actually remains active, next wake, and any founder ask. Never use status pings to impersonate background work. Daily founder checkpoints are visible; scheduled returns do not imply continuous running.
5. No live data or trading, remote GPU/production service, secret access, paid/model routes, background daemon installation, or changes to Claude's original. Synthetic offline tests only in the current queue. Research staff may browse authorized primary sources; do not expose private project inputs.

## Ready now, according to evidence

| ID | Owner | Dependency | Current disposition and exit |
|---|---|---|---|
| M-PROOF-01 | Astra receipt builder + separate Astra assessor | Memory lead decision | Isolated prototype passed 25/25 independent synthetic checks, including a restart; no product integration. Exit scoped candidate, independent comparison to frozen expectations, restart result and a seeded wrong-output rejection. |
| M-HOOK-01 | Existing Codex Memory Goal; owns synthetic preflight only | None beyond the approved capture interface | Learn whether the installed runtime can reach the real hook and compaction entry point under no-egress isolation with an empty fixture. Record version/confirmed entry point/actual observation or precise blocker. Never confuse a fake compaction event with runtime evidence. |
| M-HOOK-02 | Same Goal, next in packet if M-HOOK-01 exits | M-HOOK-01 | If a controlled local path already works, capture three different artifacts: summarizer input, persisted summary, actual following model request. Otherwise save test contract, still unverified; no provider fallback or install. |
| M-FIXTURE-01 | Same Goal, independent fallback if either hook job is blocked | Frozen test fixture | Audit/check stability of the already generated replay data without changing either grader/generator. Write a small read-only use/check definition binding runtime input to fixture ordered source IDs, with one negative control and limitations. Do not overlap receipt candidate or assessor files. |
| M-ATTACH-01 | Next Astra builder, after review | Independently reviewed M-PROOF-01 and real harness preflight | Bind receipt interface to observed lifecycle in an isolated test adapter, compare with forgetting/restart tests. Gate still closed. |
| R-RETRY-01 | Separate Astra paper-risk lane | Frozen paper case and original controller result | Isolated reference passed retry/reopen controls and automatically continued to R-RECON-01. Production unchanged. |
| R-RECON-01 | Paper-risk lane, next eligible after rule/receipt contract | R-RETRY-01 and approved interpretation | Isolated reference completed; seven checks passed across its packet. Independent assessment and crash-boundary checks remain. No venue connection. |
| M-LOAD-01 | Scale reviewer | Candidate adapter/harness verified first | Benchmark mixed 90k/900k preloads separately from offered rate. Test positive path and faults; all source/replay/actual compaction gates remain independent. |

A worker unable to run its packet now records why and leaves state ready for the next session. Founder asks are raised only if a real decision is necessary. No automatic third lane or launch when none is eligible.

## Evidence and handbook handoff

Before closing a material work packet, update the [living handbook](handbook/README.md) with an append-only decision/risk entry for a new verified result, changed trajectory, consequential design disagreement, or measured blocker. Use the [hand guide](handbook/00_HAND_GUIDE.md) and separate readiness, live worker count and resource limits. Never treat missing telemetry as zero. If blocked by resource/authority, continue an independent eligible task with explicit evidence; do not widen access or postpone all work. A nested collaborator may be proposed for disjoint research or review only when a worker seat is free; it does not enlarge the pool or acquire new permissions.
