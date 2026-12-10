# Required context delivery: scoped local invalidation

The board need not notify every agent when source evidence changes. A consumer that **already depended on an exact receipt** needs a durable invalidation, independently of ranking, optional suggestions, or whether the consumer happens to be running. This first host-only slice is a bounded revalidation request and durable polling inbox, not a stock integration or autonomous dispatcher.

1. A local host authorizes an exact subscription file (and retains its SHA-256 independently). The archived receipt controls the decision roots; the pinned layout controls the only physical writer, selected book/generation, and authorized publication frontiers. The prior exact receipt must reopen from that shard and its producer-declared required closure must reconstruct at its previously enrolled frontier. A different separately enrolled consumer in the **same** book can depend on different roots.
2. `observe` verifies the current publication and source frontier under one scoped read-only SQLite snapshot. Optional retrieval never runs. It compares the same required closure at the host-provided effective tick: occurrence identities, source spans and bytes, and explicit prerequisites. Correction, withdrawal, newly different required evidence, or a clock boundary that removes required evidence can make the old receipt invalid. An unrelated or merely optional edit, or a different receipt hash because the cut advanced, does not. Unknown or unaligned publication and corrupt or unsupported proof withhold the observation; they never become “empty required evidence” or an inferred change.
3. An invalidation is durably enqueued per consumer, old receipt, authorized layout/shard and observed frontier. Repeated observations of that tuple retain the first event and its effective clock. Accepted observations cannot move the committed or effective dimension backwards. A read or restart does not acknowledge the event. The host must explicitly acknowledge the exact ID (an exact retry is harmless); this records only acknowledgment, **not** receipt reuse, action authority, successful context incorporation, or model understanding. Refresh is another real receipt and separate registration; old acknowledged history is not deleted or reminted.

The distinction between committed and effective time follows the independently reproducible [full-replay oracle](../memory_dependency_replay/README.md). This implementation calls the actual [route](../decision_memory_routes/routes.py) prefix, required closure, and source rendering, not the replay oracle or a second production algorithm. It compares only resolved, archived #17 source-backed receipts; the oracle's empty query envelope and broader query-class invalidation are not claimed here.

## Local host entry point

Use a dedicated private inbox directory on the enrolled host. Store the subscription pin separately from the subscription bytes. Example subscription (replace capitalized hashes with actual SHA-256 values):

```json
{"schema":"og.memory-required-context.subscription/v1","consumer":"reader-a","shard":"nursery","layout_sha256":"HOST_LAYOUT_PIN","prior_receipt_sha256":"EXACT_PRIOR_RECEIPT"}
```

```sh
python -B -m research.memory_required_context.cli observe \
  --subscription SUBSCRIPTION.json --subscription-sha256 SUBSCRIPTION_PIN --inbox PRIVATE/reader-a.sqlite \
  --layout layout.json --effective-tick 9

python -B -m research.memory_required_context.cli inbox \
  --subscription SUBSCRIPTION.json --subscription-sha256 SUBSCRIPTION_PIN --inbox PRIVATE/reader-a.sqlite

python -B -m research.memory_required_context.cli ack \
  --subscription SUBSCRIPTION.json --subscription-sha256 SUBSCRIPTION_PIN --inbox PRIVATE/reader-a.sqlite \
  --event-id EXACT_EVENT_ID
```

A fresh inbox poll has no events and creates nothing. `REQUIRED_UNCHANGED` describes the observed cut only; it is not a lease or permission to use cached proof. Lag, malformed input, and backward observations fail closed (exit 2). Valid local events have `PENDING` or `ACKNOWLEDGED` delivery state with the exact frontier and effective tick; output includes no source bodies, quotes, or replacement packet. An inbox is physically independent of the scoped writer and publication files and is bound to one exact subscription hash. A different enrollment cannot poll or acknowledge an already bound inbox. The CLI is trusted host control, not a model tool or multi-user authorization.

Bounded to the existing 4,096-event verified book prefix and up to 64 explicitly enrolled publication frontiers. This uses a prefix replay per observation, not scale proof or an incremental index. The inbox assumes a cooperating local filesystem and trusted host ownership/clock; it is not tamper- or rollback-resistant against an administrator and has no distributed delivery, cross-database atomicity, fair scheduling, automatic consumer interruption, or proof of consumption. Explicit publication, production storage, permissions, stock MCP, checker, and execution defaults are unchanged.

## Outcome check

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  /path/to/pinned/python -B -m research.memory_required_context.verify
```

The CLI check installs a fixture under a disposable directory. A real producer correction leaves the old publication unaligned and queues nothing. Publishing the new frontier queues the one dependent's notice while an actual same-book optional-only consumer gets none. Fresh processes reread, retry, and acknowledge the exact event without authorizing reuse. At the same committed frontier, moving the effective clock across an independent prerequisite's expiry queues that consumer's notice. A rewind, wrong consumer, and wrong event ID are refused; writer and publication bytes are unchanged.
