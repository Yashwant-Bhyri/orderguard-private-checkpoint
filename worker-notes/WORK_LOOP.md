# Path 2 work loop

**North star:** prove that a read-only purpose reviewer helps an operator pick a better next step at acceptable interruption cost, then make that capability work through the native paper journey. A green fixture or an attractive answer is not that proof. See the [founder requirements](../worker-dispatch/PATH-2-SYSTEM-ONE.md) and [exit gates](../worker-dispatch/SCALE-AND-EXIT-GATES.md).

## Resume, dispatch, verify, repeat

1. On each scheduled session, fetch the exact head of the approved feature branch, open draft PR #3, and read [the resume](RESUME.md) and [queue](QUEUE.json). Confirm the branch and base; never write to the base or main. Do not start a second publisher or assume the last session's checkout survived.
2. Invoke a central orchestrator. Reconcile each recorded running claim against observed agent status and evidence. Use named role owners, discrete artifacts and a clear check. Do not count a Git status line as liveness; do not replay work just because its claim is old. Resolve a lost claim before redispatching it.
3. Run `python scripts/path2_queue.py`. It separates eligible work, unresolved live claims, prerequisite/explicit blocks and completed work. Repeat `--active TASK_ID` only for positively observed assignments. Fill independent slots with the best runnable research and implementation work, not busywork. If a dependency is serial, assign a useful independent branch of work or document why it must wait.
4. When an artifact arrives, check its declared scope and evidence. Route correctness and evaluation claims to someone other than the author. Update the queue and PR status, rerun the eligibility check, and dispatch newly eligible work in the same session when practical. Record a specific reason and next owner when a task cannot move.
5. Before handoff, record verified results, remaining uncertainty, current actor states, and the next exact action. Publish screened changes only to the approved branch. Use the PR's timestamped map for observed status and the PR/commits for material engineering discussions. If there is a test failure, include the scope and a next step, not a green claim.

The 30-minute scheduler wakes a bounded session; it does not keep an orchestrator process or subagents running continuously. The checker is an advisory gate for dispatch, not a liveness monitor or a substitute for checking artifacts. Worker handoff is incomplete until the next eligible dependency is either dispatched or explicitly recorded as blocked or queued for a verified reason.
