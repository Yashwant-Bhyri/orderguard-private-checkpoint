# W1: can one stalled scope starve a different scope?

**Result:** under the same intentionally skewed schedule, a shared queue returned **0/24** independent, pre-release cold reads before the hot stall ended (four repeats of six). Two statically separated queues returned **22/24** before release, not 24. That is evidence of improved isolation **in this witness**, not guaranteed latency or a reason to split shared authority.

## Experiment

The installed [W1 proof CLI](../w1_proof_receipt/README.md) was exercised unchanged over stdin/stdout; SHA-256 `5969aa97a940084a41c8d80a9a9a86cd39ff28695cec6aa90d99efe59d1d975e`. Its public protocol has no per-scope stall/queue hook. **The queues and stall are therefore at a synthetic dispatcher immediately before CLI invocation, not in the candidate database, RMS or an exchange.** The candidate itself genuinely served the reads against one temp SQLite database per run.

One source and one accepted UTF-8 field were committed for each of two synthetic scopes (4 preload writes, **not** timed). They reused entity, occurrence, field and revision names, but had distinct tenant keys and bytes. Every timed operation was read-only: current exact field, exact source bytes, or an expected rejection for a future cut. The oracle was written to disk before the run. A dispatched future-cut rejection is a valid measured response, distinct from an unsuccessful enqueue, missing response, or transport failure.

Both queue variants used the same total waiting capacity (4), number of worker threads (2), warm persistent CLI processes (2), and exact schedule of 23 offered items over 480 ms: 14 hot, 9 cold. Each run used a fresh DB. Shared: two workers pull a single FIFO of depth four. Isolated: each scope has one worker and two waiting slots. In the fault variant only a dequeued **hot** request waits until monotonic time 320 ms before invoking its CLI. The producer offers independently of service and never retries a full queue. Traces distinguish scheduled vs actual offer, full queue, worker dequeue, actual invocation, decoded response and response time. The same frozen finite input was used for every run; two fresh matrices, each containing two repeats of clean/stalled × shared/isolated, with order reversed on repeat two.

## Failures matter

| Across four stalled runs per topology | Single shared queue | Isolated queues |
|---|---:|---:|
| Independent cold offers scheduled before release | 24 | 24 |
| Returned before release | 0 | 22 |
| Not enqueued before release | 20 | 2 |
| Enqueued before release but completed afterward | 4 | 0 |
| Hot offers refused across the four full windows | 28 | 36 |

Isolation protects cold access by reserving scarce capacity, not by making hot service faster. This reservation also refused more hot offers. Across **all** 16 runs, 368 timed offers yielded 281 actual candidate replies plus 87 explicitly unsuccessful enqueues; no unexplained missing ID. One of the eight **clean** runs refused an offer. It is not legitimate to omit either exception as noise. In the isolated-stall outlier the cold producer offered the items due at 116, 154 and 192 ms at approximately 203.83, 203.86 and 203.87 ms. The two-slot queue rejected the latter two. This shows how a delayed producer can bunch previously regular arrivals; we did not establish why the host was delayed.

Two predeclared stronger expectations failed, and the original reports intentionally retain their failing status: [first matrix](observed/report.json) failed universal cold protection; [unchanged repeat](unchanged-retry/report.json) failed universal clean admission. **Independent reconciliation passed** for accepted payloads, refusal accounting, order of each request's timestamps and unchanged plan hash; it did not override those failures. The [independent reference](audit.py) predicts 0/6 vs 6/6 on the exact ideal timetable with 1 ms service and no scheduler delay. It is a discrete mathematical workload with different timing assumptions, not a fit to the data or a third product implementation. [Actual comparisons and reference results](reconciliation.json).

## Safety and next gate

The two queried source occurrences here are disjoint at an immutable cut; neither writes a reservation. **A tenant or book label alone is not evidence of disjoint decision authority.** The dispatcher eligibility illustration refuses missing dependencies or intersecting dependency sets. It is not an implementation of authorization, automatic dependency discovery, or atomic admission: callers are trusted to supply the complete domains. If A and B share a portfolio cap, signed generation, revocation stream or other operative state, lookup partitioning cannot grant separate permission to spend. Route authorization to one shared conditional commit (or equivalently proven atomic multi-constraint transaction) after validating current heads. See [the shared-cap counterexample](../../../docs/rms/handbook/03_SCALE_PRIOR_ART.md). If a dependency cannot be established, hold rather than assume independence.

A next test should exercise a real dispatcher/fault hook on a separate controlled runner; distinguish producer scheduling delays from worker starvation, repeat with independent processes/CPU reservations and reserved versus borrowable capacity. Keep bounded admission and exact refusal accounting, plus per-scope legitimate goodput and latency. No latency SLO, fairness bound, shared-cap safety gate, 90k/900k capacity claim, model test or product release follows from this witness.

## Reproduce

Python 3 standard library, local machine; no network, model, GPU, secrets, held-out data or external service. From this directory:

```sh
python3 -B audit.py observed unchanged-retry
python3 -B probe.py --out /tmp/w1-hot-scope-new
python3 -B audit.py /tmp/w1-hot-scope-new
```

Use an output directory that does not already exist. The probe deliberately exits nonzero if a strong timing hypothesis fails; inspect the recorded dispositions and do not retry until a desired result appears. The audit independently reads the stored evidence and exits nonzero for trace/accounting inconsistencies, not merely for a failed performance hypothesis.
