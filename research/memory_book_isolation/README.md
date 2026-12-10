# Can a second book progress while the first publisher owns its writer lock?

One local, barrier-driven development journey combines the companion independently resolved book shards, #19's durable publication protocol, source-owned Memory intake, and two actual stdio MCP readers. Both books use the same internal source and decision names to make scope mistakes observable. Their writer, publication pointer and lock files are physically separate and are selected through the pinned layout, not by the model.

| Phase | Book A | Book B |
|---|---|---|
| Initial reads | Exact 25 | Exact 90 |
| A commits correction, publisher enters pre-replace barrier | Lag, no packet | Exact 90 |
| Separate B process commits correction and decision, then publishes | Still lag, no packet, and same-A SQLite writer contender receives `SQLITE_BUSY` | Exact corrected 70 through actual MCP |
| A killed without originally releasing barrier; readers and A publisher restart | Lag, no packet | Same exact corrected 70 |
| A retry publishes the correction without a new decision binding | Stale prerequisite, no excerpts | Same exact corrected 70 |
| A binds, before its new pointer | Lag, no packet | Same exact corrected 70 |
| A corrected decision is published | Exact corrected 15 | Same exact corrected 70 |

**Causality, not timing:** the A publisher child waits for the explicit `replace` command on its input pipe inside the actual publisher's visit to the pre-replacement callback. The B process reports a real typed source commit and a publisher acknowledgement while A is still blocked. Its acknowledged pointer bytes are checked; then a separate connection proves A's own writer lock still busy. Both live MCP readers respond before A is killed. No sleeps, elapsed-time threshold, or latency inference stands in for this order.

The test checks all four original/corrected receipts reopen exactly in their own book. Each foreign receipt stays unavailable under either a local-book or foreign-book request on the wrong file. The alternate book has no writer rows in either file. While the affected book is lagged and the separate book has good evidence, an actual call trying to pass the alternate shard as a model argument is rejected. No caller can elect an evidence book other than the one pinned by its host. The kernel fixture verifies that the native reader profile denies writer-file writes and loopback networking.

The run made fourteen actual evidence reads and one deliberately rejected book-override call across four actual reader processes, and six publisher invocations. No production defaults, source signature/authorization, automatic tenant split/migration, global consistency, power-loss durability, product permission, throughput or SLO claim follows. Same-file writers still serialize; the demonstrated progress is scoped to **different book files**, not a guarantee that unrelated work on the same file will proceed.

## Reproduce

Use an assembled checkout with the companion `research/memory_book_shards` resolver and #19's existing Memory surfaces. On the approved macOS host use the already installed compatible MCP Python environment:

```sh
out=$(mktemp)
python3 -B -m research.memory_book_isolation.runner > "$out"
cmp research/memory_book_isolation/observed.json "$out"
```

Reader, publisher and contender processes are kernel network denied. Publisher/fixture processes can write only to the disposable work directory; reader processes cannot write. The receipt omits temporary paths, file identities, process IDs and wall times.
