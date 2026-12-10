# Independent reopened-job replay: older historical classification mismatch

Exact author CLI `fae6494a6060739bab952502fe0b76da95670df9`, base `6d0b72c02a1a2294786924119fbf4eb975e3789d`. The [reviewer oracle](PREREGISTRATION.md) uses its own source occurrences, scope, receipt IDs, completions and durable inboxes. All five author blobs matched the pinned Git objects; no author fixture or verification command was run.

## Result: not accepted against the frozen independent oracle

Both actual presentations of the authentic exact C1 returned `WITHHELD_UNVERIFIED` instead of the required `HISTORICAL_PENDING`. C1 was independently proven present in the stock inventory with its exact enrolled writer cut and `PENDING` delivery state. The stock source procedure had revised the required source without rebinding the older root, so C1's exact reason was `SUPERSEDED_REQUIRED_DEPENDENCY`. This is not malformed data or an unverified head. Each presentation consulted the actual inbox once but did not reopen, read a fresh current proof, mutate an inbox, or write the job store.

Pinned [state event guard](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/fae6494a6060739bab952502fe0b76da95670df9/research/p3_review_job_state/state.py#L142-L148) requires `REQUIRED_EVIDENCE_CHANGED` for every matched cue, before the [historical classification](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/fae6494a6060739bab952502fe0b76da95670df9/research/p3_review_job_state/state.py#L161-L166). Thus this narrower implementation refuses the authenticated pending C1 in the reviewer fixture. Zero-reopen safety held; the expected operator classification did not. This does not contradict the author's narrower historical test and no source was modified.

| Case | Independent observation |
|---|---|
| Exact C2 head A with explicit immutable completion | `DUPLICATE_COMPLETED`, no job or ACK. |
| C2 sequence and structurally valid other head B, not independently enrolled | `WITHHELD_UNVERIFIED`, not duplicate, no stock or job read/write. |
| Exact C3 current proof with a distinct required occurrence and independently checked C2 head in its fully validated prefix | `REOPENED_PENDING` once for the existing review; no second job. |
| Exact C3 repeat | `DUPLICATE_PENDING` plus byte-identical job state. |

The [actual scrubbed capture](observed.json) records six authentic state CLI presentations, seven fresh independent job-state readbacks and four separate stock inbox inventories. Audited presentations performed five inventory calls, two fresh stock reads, ten read-only SQLite opens, and one SQLite writable open on the allowlisted disposable job database (plus its confined SQLite sidecars). All five no-op presentations left job DB bytes and identity unchanged. Both completion receipts, the unrelated sibling, the exact pending inboxes and all non-job fixture data remained unchanged. Notices in the capture have stable aliases only after exact verification.

## Reproduce

From the exact base plus author and reviewer directories on macOS with the established fixture Python/MCP environment:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.p3_review_job_state_journey.runner > "$out"
cmp "$out" research/p3_review_job_state_journey/observed.json
```

The runner preserves the historical classification mismatch in the receipt rather than converting it into a passing variant. Read verification and local job transaction are sequential, not an atomic cross-store/native check. No inbox ACK, observer publication, notification, network, provider, transport, external delivery, action permission, native host integration or default change.
