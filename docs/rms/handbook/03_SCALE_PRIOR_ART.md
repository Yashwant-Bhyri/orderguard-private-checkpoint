# Scale patterns worth borrowing for OrderGuard

**Decision:** partition evidence for throughput; serialize decisions that spend the same authority. Start with the existing local store and paper receiver. Neither a faster queue, a lakehouse nor a larger model can fix a shared cap checked against stale state. This is a design and development-evidence note, not an RMS or exchange-capacity certificate.

## Six patterns, their limits, and what to build first

1. **Partition around access patterns, not merely around agents.** DynamoDB's design guidance asks builders to distribute activity across partition keys **and indexes**. For OrderGuard, store or index immutable occurrences by tenant/book/source and an exact ordered position; keep scope, revision and byte span even if the bytes are deduplicated underneath. Route all debits against the *same binding constraint* to a common commit authority. A desk-level cap shared by four books cannot be four independently spendable book limits. If one proposal touches book, desk and portfolio limits, test and update all affected constraints in one transaction, not three successive RPCs. Intentional contention on a shared cap is a correctness property; only split it later with conservatively allocated non-overlapping budgets whose transfer/recovery is itself atomic. [AWS: partition-key design](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-design.html)

2. **Record request identity and the mutation together.** AWS recommends a caller-chosen request token, transactional recording with the effect, and distinguishing a genuinely new intent from a retry. Even DynamoDB's native transactional token has a documented ten-minute window. Our paper contract should retain `(authenticated principal, tenant, authority scope, command kind, request ID)`, normalized intent digest, old decision receipt and recovery status. Same key and same intent reopens the historical result; same key with changed intent is a conflict; equal content with a deliberately new key is not automatically a duplicate. A historical receipt is *not* current permission to execute again. Write the reservation, idempotency result and dispatch intent atomically; verify a separate correlated receiver acknowledgment. A local DB cannot guarantee one external effect without a compatible receiver and reconciliation. [AWS Builders’ Library: safe retries](https://aws.amazon.com/builders-library/making-retries-safe-with-idempotent-APIs/) · [DynamoDB transaction-token contract](https://docs.aws.amazon.com/amazondynamodb/latest/APIReference/API_TransactWriteItems.html)

3. **Use snapshots to accelerate history, not replace it.** Microsoft's event-sourcing guidance separates immutable events from derived views, and describes conditional append when another writer changed a stream. Delta's protocol attaches checkpoints to versions and can persist a consumer's application/version alongside its table update. Borrow the contracts, not the products: an immutable scoped journal, a projector checkpoint containing source positions and schema digest, and a snapshot that can be discarded and rebuilt. Publish the checkpoint only with an internally complete snapshot. Query by effective time **and** knowledge/commit cut. Checkpoint+suffix must reconstruct the same facts, IDs, hashes, unanswered fields and ambiguity as full replay at that cut. Derived rows may lag or omit another book’s reservations. Never approve from a dashboard, embedding, lake snapshot, or cached scalar balance. A consistent historical read does not assert freshness at commit. [Microsoft: Event Sourcing](https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing) · [Delta Lake transaction log protocol: checkpoints and transaction identifiers](https://github.com/delta-io/delta/blob/master/PROTOCOL.md)

4. **Track continuity separately from liveness and age.** Nasdaq's MoldUDP64 transport puts a session and first message sequence in each downstream packet; a heartbeat with zero messages indicates the next expected sequence. That is a useful *analogy*, not a requirement to adopt the feed. Track the largest **contiguous durably reconciled** position per source/session, not the largest observed number. A fresh mark at 102 cannot close an unresolved control gap at 101; a prompt heartbeat proves neither permission nor business truth. At admission, check source heads, mark age, current signed generation and reservation version together. If missing information could affect this cap, hold new risk there until continuity is restored; unrelated proven-independent scopes can proceed. Restart/reset must identify the new source session rather than silently accepting a reused sequence. [Nasdaq: MoldUDP64 specification, downstream and heartbeat packets](https://nasdaqtrader.com/content/technicalsupport/specifications/dataproducts/moldudp64.pdf)

5. **Gate on dependencies, not every slow consumer.** LMAX illustrates a sequenced, in-process multicast pipeline whose journal and replication consumers can gate dependent business logic. Its producer must not overwrite records before the gating consumers have advanced. For OrderGuard, persist authority/revocation and expose a durable source position first; let optional search enrichment and UI consume independently. Batch optional I/O with explicit byte/count/time bounds. Never let a stalled embedding worker block recording revocations, nor let a remote reservation proceed on a stale view because its independent queue is empty. A ring buffer is neither durable storage, cross-process ordering, nor a broker receipt. Begin with boring bounded queues; evaluate a specialized ring only if profiles identify that handoff as the bottleneck. [LMAX: Disruptor user guide, consumer dependencies and gating](https://lmax-exchange.github.io/disruptor/user-guide/)

6. **Measure useful responses to offered work, including the work that times out.** AWS distinguishes goodput from mere throughput during overload and recommends fixed-capacity overload tests. Give source control/receiver reconciliation protected capacity. Before taking new risk, a full admission queue should return an explicit overload/hold result without reserving; optional enrichment may wait. Never silently drop a revocation, release an unresolved reservation on timeout, or count an overload refusal as a timely legitimate approval. Bound queue bytes and age, not only item count. Track backlog at the *end of the load window* and its subsequent drain; an empty queue after all processing finishes hides starvation during the window. [AWS Builders’ Library: using load shedding to avoid overload](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/)

**Rejected shortcut:** one autonomous actor per agent with an eventually consistent global budget cache, plus a periodic reconciler. It has attractive parallelism and can produce perfectly valid local receipts for mutually incompatible approvals. Reconciliation discovers the wrong release **after** the external effect. Separate evidence/research workers freely; bind the operative decision to every relevant shared invariant before releasing an actionable command.

## What we actually measured, and what it does not say

| Lane | Observed evidence | Scope limit |
|---|---|---|
| [Instrumentation-only synthetic worker](../../../research/memory_architecture/w1_load_preflight/smoke-results.json) | 2,048 records were preloaded, **not offered traffic**. A two-second window offered 100 background events, 20 synthetic proposals and 10 reads. Clean replays reconciled all 130. A 600-ms stall raised peak waiting from 3 to 41. A false acknowledgment produced 130 replies but only 129 reopened receipts; the checker named the missing read. | Toy store and rule. Not a measured OrderGuard admission. |
| [Timed experimental proof CLI](../../../research/memory_architecture/w1_load_preflight/proof_candidate_stream/observed/report.json) and [clustered arrivals](../../../research/memory_architecture/w1_load_preflight/proof_candidate_stream/burst-observed/report.json) | **Different** preload: 16 mutations across 8 synthetic scopes. Each of four fresh runs processed the same 100 timed requests: 70 expected successes, 30 expected rejections, 20 new writes, and 16 additional historical/current checks after reopen. Uniform vs ten-at-once at 40/s nominal average raised peak client outstanding from 1 to 10, with identical response hashes. | Actual experimental candidate process, not the product RMS/receiver; client outstanding includes pipe transit, not server queue depth. Small, warm, synthetic development runs; insufficient for a tail-latency SLO. |
| [End-of-window negative control](../../../research/memory_architecture/w1_load_preflight/tail-drain-result.json) | 65 offered, **0** acknowledged within the one-second window, all 65 eventually persisted; final reply 522.33 ms past cutoff. | Synthetic stalled consumer. Measures whether the instrument can tell timely service from eventual completeness. |

## Tiny executable counterexample: four books, one shared cap

With the same *shape* of 2,048 unrelated preload rows and 100 offered new requests, will per-book writes preserve one shared invariant? The following deterministic, offline experiment interleaves four reads before any write, a schedule allowed by the unsafe design. It compares an intentionally stale per-book decision with a shared conditional update. Twenty-five independent synthetic groups start at 70 units against a cap of 100. Four books each ask for 9. Units are arbitrary. No receiver, provider, production database, held-out data, network, trading logic, latency claim or thread-scheduler inference.

```python
import sqlite3

for mode in ("per_book_stale", "shared_conditional"):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE unrelated(id INTEGER PRIMARY KEY);
        CREATE TABLE pools(id INTEGER PRIMARY KEY, used INTEGER, cap INTEGER);
        CREATE TABLE writes(pool INTEGER, book INTEGER, units INTEGER,
                            PRIMARY KEY(pool,book));
    """)
    db.executemany("INSERT INTO unrelated VALUES(?)", [(i,) for i in range(2048)])
    db.executemany("INSERT INTO pools VALUES(?,70,100)", [(i,) for i in range(25)])
    db.commit()
    grants = 0
    for g in range(25):
        seen = [db.execute("SELECT used FROM pools WHERE id=?", (g,)).fetchone()[0]
                for _ in range(4)]  # every book saw the same pre-commit state
        for book, old in enumerate(seen):
            with db:
                if mode == "per_book_stale":
                    ok = old + 9 <= 100
                    if ok:
                        db.execute("UPDATE pools SET used=used+9 WHERE id=?", (g,))
                else:
                    ok = db.execute("UPDATE pools SET used=used+9 "
                                    "WHERE id=? AND used+9<=cap", (g,)).rowcount == 1
                if ok:
                    db.execute("INSERT INTO writes VALUES(?,?,9)", (g, book))
                    grants += 1
    peak, breaches = db.execute("SELECT max(used), sum(used>cap) FROM pools").fetchone()
    assert db.execute("SELECT count(*) FROM writes").fetchone()[0] == grants
    print(mode, "offered", 100, "granted", grants, "peak", peak, "breached pools", breaches)
    db.close()
```

**Observed on this checkout (Python standard SQLite, exact snippet above):** stale per-book checks granted 100/100, peaked at 106, and breached 25/25 shared caps. The shared conditional update granted 75/100, peaked at 97, and breached 0/25. This is an enforced deterministic interleaving, not a measurement of how often production writers race.

The acceptance oracle, fixed from the arithmetic: the conditional design permits exactly three debits per pool (97 total), with the fourth refused, irrespective of which books got there first. The deliberately stale comparator grants all four (106). The 2,048 unrelated rows cannot resolve this contention, and this example intentionally makes no measurement of their effect on performance. An implementation that partitions solely by book must fail this experiment before larger fixtures are useful.

## Engineering handoff and progression

- **Per-PR offline CI:** immutable seeds and candidate versions, scope-collision witness, changed digest detected, nonterminal reservation counted, retry and reused-ID mismatch, late revocation before the commit, stale-read race, and restart with unfinished receiver reconciliation. Expect one bad design to fail for the *predicted reason*; a passing green suite that no longer detects the bad design is itself a failure.
- **Next local paper-path experiment (not yet demonstrated here):** replicate four-over-one-cap against genuine admission/reservation hooks with overlapping workers, unique scoped IDs, a control book outside that cap, and restart mid-flight. Freeze the expected admissible combinations, not a preferred winner. Verify net exposure and receipts after reopen independently. Keep an exact ordered replay **and** a race where any valid order is acceptable.
- **Scheduled scale lane, after correctness:** 90k/900k refer to actual starting store sizes, not successful timed writes. Freeze the planned open-loop schedule, offered/entered/completed/committed/held/refused counts, late or missing IDs, queue wait/service/total latency by outcome, source lag, useful on-time completions, and drain after cutoff. Report skew, load shape, resource costs, sample counts and differences across independent runs; do not pool all outcomes into one p99. Rehearse deliberately stalled and dropped-receipt controls. Apply the [existing certification protocol](../01_MEMORY_CERTIFICATION.md) to the nominated runtime; passing the smoke cannot advance the product gate by itself.
- **No vendor commitment:** take SQLite/transactional primitives and a separate read projection as the initial comparison. Consider distributed storage or an alternative writer only when the local constrained path fails a measured target after correctness passes. If the bottleneck is one genuinely shared cap, moving the same stale check to faster infrastructure is not the remedy.
