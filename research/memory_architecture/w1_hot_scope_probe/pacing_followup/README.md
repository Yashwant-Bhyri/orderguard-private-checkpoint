# Catch up, defer, or miss the slot?

**Actual-time pacing avoided one independent cold-queue refusal per trial, but did not improve on-time service.** After replaying the previously observed producer delay, catch-up returned 13 of 23 planned reads by the 480 ms cutoff. Spacing attempts from their actual timestamps returned 10 by then, with 14 eventual replies if four offers were permitted after the cutoff. If the window was hard, those four were scheduler misses, not offers. Across two fresh repeats of each policy the count outcomes were identical; timings were not.

## Paired design and denominators

All trials used the same 23 predeclared IDs, payloads, expected responses and due times (14 hot, 9 cold). All operations were immutable reads at one fixed committed cut or probes expecting a future cut rejection. Four preload writes/two warmups are outside the denominator. Two scope-isolated queues (two waiting slots each), one warm real W1 proof CLI process per scope, one temporary DB per trial. The hot adapter, not the database, delays dispatch until 320 ms. All variants keep the schedule and limit identical; only the producer policy changes. Scope disjointness is part of this fixture; do not use this design to issue independent debits against shared state.

**Four variants.** (1) The [prior probe](../probe.py) actually runs unmodified with the prior two-queue/hot-stall configuration, with no imposed producer trace. (2) For catch-up and both pacing variants, admit no earlier than the ID's *recorded actual* producer time in [the earlier outlier](../observed/trace-2-isolated-stall.json). Several different nominal slots arrived around 203.8 ms in that trace. We replay only those offer-time lower bounds, **not** the old OS/worker scheduling delays, responses, or queue results. Catch-up submits back-to-back overdue attempts. (3) Paced-drain also waits the original planned spacing relative to the **previous actual queue attempt**, including unsuccessful attempts, before offering; it may run past the nominal window. (4) Paced-window applies the same rule, but if a slot cannot be offered by 480 ms it is recorded as a scheduler miss and **never enqueued**. The source clock is monotonic; actual oversleep remains measured. Two repeats, reverse variant order on repeat two, eight fresh databases.

We wrote the [preregistered plan](observed/preregistered.json) before any measured run. Mutually exclusive per-ID outcomes: scheduler miss / offered but queue full / transport error / candidate rejected / candidate succeeded. Here every candidate rejection was the expected future-cut answer. A late offer (over 15 ms past its nominal time) is a **diagnostic**, not another loss category. A reply after the window is eventual, not timely. Count all 23 even if the scheduler never offered them.

| Each of the two repeats | Planned | Actually offered | Scheduler misses | Queue full (cold subset) | Candidate success | Expected candidate rejection | Replies by cutoff | Eventual replies |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Unmodified prior baseline, no induced producer delay | 23 | 23 | 0 | 9 (0) | 13 | 1 | 14 | 14 |
| Catch-up with replayed delay | 23 | 23 | 0 | 10 (1) | 12 | 1 | 13 | 13 |
| Pace actual attempts, drain | 23 | 23 | 0 | 9 (0) | 13 | 1 | 10 | 14 |
| Pace actual attempts, hard window | 23 | 19 | 4 | 9 (0) | 9 | 1 | 10 | 10 |

Zero transport errors. The hard-window scheduler misses included **two cold slots per repeat**, so “zero cold queue drops” alone misrepresents its behavior. First/second catch-up trials compressed 9/10 actual intervals by more than 1 ms versus nominal; paced variants compressed none. Paced-drain's last actual offer was 573.380 / 579.384 ms vs 459.912 / 459.012 ms for catch-up: absorbing delay preserved spacing by extending the workload. In both repeats each replay variant returned only 5 of 6 nominally early cold reads before hot release, including the pacing variants that shed none of them.

## Reproduce and inspect

From this folder, using local Python 3 and SQLite:

```sh
python3 -B audit.py observed
python3 -B run.py --out /tmp/og-w1-pacing-new
python3 -B audit.py /tmp/og-w1-pacing-new
```

Use a nonexistent output directory. An independent [audit](audit.py) imports neither the candidate nor the producer: it checks the immutable input IDs and exact responses, actual offer pacing recurrence, timestamps, classifications, window boundaries and raw content digests, and reconstructs all per-scope denominators. [Machine reconciliation](reconciliation.json) includes per-run hashes. The eight individual traces under [observed/](observed/) preserve individual IDs, actual timestamps, failed admissions and replies. Every trial used synthetic data only; no external service, GPU, production controller, or protected data.

## Product implication

Give **each class** an explicit missed-slot contract. Defer optional work only where delayed delivery is acceptable and the TTL still holds; preserve the old timestamp when reporting age. Where a deadline is hard, report non-offers as such. Do not silently expire authority/receiver evidence, reconstruct truth from a subset, or assume “no queue refusals” means all due work was served. This is an intentionally small scheduling witness on one host. It neither proves the product has this dispatcher nor measures real capacity, tail guarantees, prevalence of this delay, or how to manage shared authority.
