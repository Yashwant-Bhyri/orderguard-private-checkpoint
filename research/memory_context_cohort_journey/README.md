# Scoped Memory cohort: a correction and an expiry

The gate uses two published synthetic books and **256 distinct prior decision receipts**. The east cohort includes 64 workers who require the corrected source (directly or transitively), 32 who merely retrieved the same source as optional context, and 32 whose separate required proof expires at the next effective tick. The west cohort includes 128 workers who depend on the same claim key in a different book. The harness independently assigns those roles before launching the real cohort CLI.

An unpublished east edit leaves all 128 east observations unavailable but does not stop west. Publishing the correction queues exactly 64 east notices; incrementing the effective clock without a new commit queues exactly 32 more. Optional and foreign-book readers never receive a notice. A fresh recipient reads and acknowledges one exact event through the original inbox CLI. Same-frontier and same-clock retries preserve the original event IDs and pending or acknowledged state. Eight single-worker observations from independent inboxes match the batch event/status for the same pinned subscriptions. Producer and publication bytes do not change during the observer and clock-only stages.

Run once from the assembled checkout on macOS with `/usr/bin/sandbox-exec` and the same dependency environment used by the operator journey:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_context_cohort_journey.runner > "$out"
cmp research/memory_context_cohort_journey/observed.json "$out"
```

The acceptance runner uses synthetic SQLite, actual CLI invocations, a private fixture directory and macOS no-network processes. Its profiling wrapper runs the original CLI and observes actual calls to the verified source-prefix operation and actual SQLite source `BEGIN` statements. It does not replace the source operation. Across the six batch observations, there are two source snapshot transactions per invocation, one per book; both ready books do one prefix scan each, and the lagging book does none. Per-subscriber archive validation and inbox writes still occur. This is a bounded read-sharing and targeting proof, not a latency, throughput, push scheduling, classifier quality, or production scale result.
