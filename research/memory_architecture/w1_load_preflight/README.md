# W1 Memory load preflight (offline instrumentation only)

**Question:** Does a small harness distinguish pre-existing data, timed offers, eventual acknowledgments, durable outcomes and a queue backlog? **Yes** for this synthetic fixture. **Not measured:** actual OrderGuard Memory or RMS performance, release safety, 90k/900k tiers, model quality or real transactions.

## Reproduce

From this directory on a computer with Python 3 and SQLite (standard library):

```sh
python3 -B -m unittest -v test_preflight.py
python3 -B preflight.py --preload 2048 --seconds 2 --output /tmp/og-w1-local-smoke.json
```

[Observed result](smoke-results.json) includes fixture, plan, executable and outcome SHA-256 digests; runtime and SQLite versions; measured nearest-rank latencies grouped by operation and synthetic disposition. Deterministic hashes, ID sets, point-in-time scope counts and dispositions should reproduce. Clock timings and backlog peaks are measurements and should **not** be expected to match exactly. The checker exits nonzero when an ordinary run fails reconciliation, the forced stall fails to raise the waiting queue over the clean runs or the missing receipt escapes detection. A severely loaded host may make a queue comparison inconclusive.

## What ran

- One Python process, independent producer / SQLite writer threads, fresh temporary WAL database per trial, synchronous FULL. **2,048 rows were committed before timing**. An unbounded FIFO and monotonic precomputed arrival schedule keep offers independent of completions. Ties order background, then proposal, then read. Record deadline-to-ack including scheduler lateness; enqueue-to-start queue wait and actual service time are separate. Temporary local disk, no cache flush or power-loss test. Reopen means a fresh connection, not cold storage.
- Each 2-second window schedules 100 background events, 20 proposals, and 10 tenant-scoped reads. Half the scheduled work targets T00; remaining work rotates through a 31-tenant distractor pool. Synthetic writes are namespaced; reads count committed scoped rows as of their FIFO position. Each operation also commits an instrumentation receipt. The three input classes for proposals are missing proof, amount above a fixed cap, and amount below it. These **are not OrderGuard verdicts**, admissions or reservations. No real/stored owner data, external calls, model or order.
- Healthy trials: 130 offered, 130 acknowledged, 130 receipts persisted, 2,148 source rows after reopening. Fixture dispositions per trial: 100 background commits, 10 reads, 7 holds, 7 refusals, 6 accepts. Two independent databases gave the same input and reopened-outcome hashes. The stall run kept the same schedule and expected decisions but held the consumer for 600 ms. Look at peak waiting and scheduled-to-ack against the two clean trials, rather than treating the 2-second latency percentiles as stable estimates.
- Broken acknowledgment: deliberately roll back the read/0 receipt but falsely acknowledge it. All 130 replies arrive, so a counter-only test would pass. The reopened database contains only 129 receipts. The checker names read/0 and fails that trial as expected. An additional unit-test mutation returns the wrong tenant's count while persisting every acknowledgment; parity alone passes, the independent expected value fails.
- Input membership, ordered one-for-one acknowledgments, each result after reopening, preload and background source row preservation, and externally computed deterministic scoped counts must all match. Within this fixture the oracle uses Python counters, while the executor calculates scoped counts in SQL. This is only partial independence: both share the plan and fixture generator. Source rows, not the convenience receipt journal, are the simulated event store. No hard process-kill or fsync/power-failure certification.

## Where it fits

This is a loose preflight of the **instrumentation**, not an execution of [the proposed Memory acceptance protocol](../../../docs/rms/01_MEMORY_CERTIFICATION.md) or [the separate fixture pilot](../w1_scale_fixture/README.md). There are no signed semantic controls, full-life-cycle replay, production adapters, real actor/process boundaries, large corpora, long steady windows or attribution of CPU/RSS. Single-host 2-second samples (only ten reads each) do not establish a latency target, saturation point or exchange capacity. Do not extrapolate.

The next useful adapter must replace the fixture operations with the actual local Memory source/briefing and synthetic RMS entry points. Keep the same offered-time, receipt and independent-scoped-state accounting, but do not interpret a transport response as a business commit. Require traceable committed watermarks plus independent paper receiver/ledger reconciliation before running large tiers.
