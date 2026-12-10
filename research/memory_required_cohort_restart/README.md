# Local recovery across one partially written context cohort

This bounded research test targets the cohort observer, not the already-tested individual recipient restart. It creates real local SQLite source scopes, enrolls exact archived receipts, and publishes one actual same-book correction. One reader depended on that source directly and another through a prior decision. A third observer had seen that source solely as an optional suggestion, and another book has the same claim/arrival IDs with its own independent source.

1. An ordinary stock cohort observation opens both books and establishes four unchanged, empty inboxes at the earlier frontier.
2. A disposable stock cohort child observes the corrected publication at the same effective tick. A process-local profile hook stops it on the first successful `record_observation` return, after the unchanged writer's SQLite commit and connection close. The marker goes through a dedicated pipe, never its stdout. Before termination, a separate stock inbox CLI and read-only SQLite queries show one exact unacknowledged event, with all remaining inboxes and cursors still at baseline.
3. The harness sends actual SIGKILL and reaps the child. It produced no stdout or stderr, so there was no cohort success response. A separate stock inbox process still sees the exact first event. No later reader has advanced.
4. A new **unmodified** cohort process observes the original enrolled target, same cut and same clock. It keeps the first event pending, queues the second just once, and returns unchanged for both controls. A further stock retry leaves both pending and distinct, with no optional/foreign notices. No acknowledge or automatic retry is invoked by the interrupted cohort. Exact prior archive receipts and post-correction source and publication bytes stay unchanged through all observation/recovery steps.

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  python -B -m research.memory_required_cohort_restart.verify
```

Use the repository fixture Python in a disposable local environment and compare output to [observed.json](observed.json). Exact event IDs are jointly pinned by the logical frontier, prior receipt, scope/consumer and layout, whose physical inode identity changes on each newly generated fixture. Each run independently rebuilds and compares its **exact IDs**, omits those machine-dependent IDs from the portable receipt, and records the stable verified frontier, cut and status fields.

The read-only stock control is the private inbox CLI plus raw SQLite in query-only mode. The fault probe has no fake store, fake commit, or replacement for cohort logic. To exercise the fault boundary with a separately created fixture, launch `research.memory_required_cohort_restart.barrier --barrier-fd FD --expect-consumer FIRST -- ...` with a separate writable pipe passed to the child, stock observe flags after `--`, and read the exact `committed\n` marker. Independently witness the actual committed first event before sending SIGKILL. Do not run this against real stores.

This proves a fresh manual local process can complete that one verified scope/cut after the prior process disappeared. It does **not** claim an automated recovery scheduler, cross-inbox atomicity, physical power-loss durability, user delivery, evidence reuse, execution authorization, or any default/production change.
