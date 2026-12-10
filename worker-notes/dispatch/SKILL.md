---
name: orderguard-path1-dispatch
description: Resume OrderGuard Path 1 from Git, turn validated worker handoffs into new assignments, and verify actual starts without duplicating work.
---

1. Read the current draft PR, `worker-notes/RESUME.md`, and `queue.json`; pin the current feature head and reconcile new candidate commits/test receipts with their owners. An author's finished candidate unlocks non-author review; it is not a passed gate.
2. Ask the orchestrator for concrete work orders, prerequisites, one writer per area, and the next testable result. Inspect actual worker states. Write a temporary JSON object mapping role names to `busy`, `idle`, or `unknown`; never infer `idle` from silence or `busy` from a plan.
3. Run the executable gate from the checkout:
   `python -B worker-notes/dispatch/decide.py worker-notes/dispatch/queue.json <observed-json>`.
4. For a `reconcile` result, inspect the saved owner, candidate, and direct status. Do not resend merely because a wake or completion was duplicated. For a `dispatch` result, recheck the feature head and role and persist a `reserved` row with exact candidate/base SHA in Git before issuing the actual worker assignment. Verify the ref and role again. The lead owns the invocation; the orchestrator owns sequencing and follow-through. Change the reservation to `active` only after confirming the start. On another wake, a leftover reservation means reconcile the prior attempt, not issue another one. If the previous attempt was confirmed not to have started, record that and release the reservation explicitly.
5. At a verified handoff, record exact candidate/evidence, change only the relevant queue rows, update the PR/resume and the crew board, and evaluate the next available task immediately. Use the recurring check as a backstop. If status or tool access is unavailable, show it as unknown or blocked, and pick another eligible independent task.
6. No base/main writes, no live trading, no external model/provider spend, no public private material. Scope changes, ambiguous authority, and consequential blockers go back to the owner.
