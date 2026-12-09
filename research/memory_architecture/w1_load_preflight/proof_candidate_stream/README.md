# Slice 2: exercise the real experimental W1 candidate via its published CLI

The old SQLite load preflight is *not* the candidate. These are separately measured results for [the existing W1 proof CLI](../../w1_proof_receipt/README.md), unmodified, with a synthetic per-request expected response defined before the first measured run. The experiment is not a test of the full application or RMS.

## What happened

Two independent fresh temporary candidate databases. For each run, 8 synthetic tenant scopes shared identically named occurrences, books, fields and entities. The candidate first committed 16 preload mutations: 8 source events, 8 field acceptances. These are separate from timed work. A continuously draining reader then collected the CLI responses to a fixed 2.5-second schedule (40 requests/s), without blocking the next offer on the previous response.

Each run offered and received **100 timed operations**: 10 source writes, 10 field writes, 40 historical/current reads, 30 raw-document checks, 10 origin checks. Each had **70 expected successes and 30 expected rejections**, fully matched by payload. After 10 date/field amendment cycles and invalid requests, the candidate database carried exactly 36 contiguous commits (16 preloaded + 20 new). A third fresh CLI process reopened the database and returned the expected 16 historic/current reads, including in the untouched scopes. The two runs produced the same result hashes. An offline mutation changed the digest of one reported historical field; the validator named only its affected request.

This actually exercises the public stdin/stdout CLI, its SQLite transactions, its scope/cut handling, and its byte-span/digest proofs. It does **not** validate authenticated caller identity, real recovery after an unclean exit, exchange admission, production authorization, legal risk, end-user delivery or 90k/900k workloads. Runtime was not close to saturation: **only one outstanding offer at peak in either trial**. A 40/s timed response is not a measured capacity limit. Output observation includes process/pipe and producer timer delays (offer lateness p95 ~5 ms here). Only 10 samples for several operations; do not use p99 for SLO conclusions.

## Files and independent replay

- [Frozen plan](observed/frozen-plan.json): ordered generated requests and full expected responses with byte spans and cutoffs, snapshotted before first run.
- [Run report](observed/report.json): source hashes, exact counts and time percentiles per op. [Run 1 observations](observed/observations-1.json) and [run 2 observations](observed/observations-2.json): actual decoded replies and per-offer relative timestamps, including reopen responses. CLI protocol has no echoed request ID; response matching is ordinal and verified against complete expected payloads.
- [Audit](audit.py): reads the artifacts without importing the candidate or test harness. Recomputes hashes, schedule/response correspondence, historical-cut visibility and UTF-8 byte proofs directly from the offered sources. Does not convert this development fixture into independent validation data.

From this directory, Python 3.9+ standard library only:

```sh
python3 -B audit.py observed
python3 -B probe.py --out /tmp/orderguard-w1-proof-run-new
python3 -B audit.py /tmp/orderguard-w1-proof-run-new
```

Use a previously nonexistent output directory. No provider, model, third-party tooling, held-out data, mutable product database or credentials. The candidate SHA-256 for these results is available in the report and matches the proof candidate README.
