# GitHub working record and resume protocol

GitHub is the shared project memory. Write substantive proposals and disagreements in the assigned lane's fork, PR or issue thread; don't leave a material conclusion only in a Dot conversation. Public visibility does not authorize copying private conversations, hidden model chain-of-thought, credentials, proprietary raw logs, or sealed answers. **Record explainable decision summaries and scrubbed observable evidence, not private reasoning or wholesale transcripts.** Include the best counterargument and what would change the decision. This is enough for another worker to continue and verify the claim.

## One lane, one current resume file

Keep `worker-notes/RESUME.md` on the fork, updated at task start, before a costly or long run, after meaningful evidence or a change of direction, and at handoff/stop. Commit and push bounded checkpoints when authorized. If interrupted unexpectedly, the previous committed checkpoint still describes the next safe step. For longer discussions, use a related GitHub PR/issue and link it here. The lead can assign a worker to maintain notes and pass on cues; builders and reviewers confirm the facts in their own handoffs.

```markdown
# Resume: <path / owner / timestamp in UTC>
- Goal and current milestone:
- Fork and branch; upstream ref; last good commit; draft PR or issue:
- Roster: verified active / queued / blocked / done, model or route only if known:
- User-facing change and evidence of why it matters:
- Decisions: alternatives, rationale, dissent, what would reverse the decision:
- Experiments: synthetic inputs/fixture version, reproducible command or procedure,
  result, artifact link/hash, limits, and independent reviewer:
- Work left: known failure, unverified assumption, blocked access, or running job:
- Next exact action and owner; independent fallback if blocked:
- Stop condition, open approvals and potential duplicate work:
```

Before a new session acts: fetch the fork, read the latest resume and linked PR/issues, confirm active work and exact baseline, and reconcile current evidence with prior memory. Don't rerun a side effect merely to find its status. If the on-screen result differs from an older handoff, verify and record why. Lead updates should start with the user situation and the decision/result, not internal IDs or unverified activity counts.
