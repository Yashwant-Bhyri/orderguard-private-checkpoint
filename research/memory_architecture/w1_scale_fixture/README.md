# W1 Memory fixture pilot (not the Memory system)

**Outcome:** PASS for this deterministic development-fixture checker. Product Memory, the RMS, real runtime hooks, receiver authentication, concurrent execution and mixed-load capacity: **not tested**.

## What ran

Two fully synthetic paper tenants, one active book each, one extra book with the same evidence bytes, one shared instrument, and intentionally colliding upstream IDs. 79 simulated days, one sampled background event per active book per day, distinct background content per seed. Seed A's correction fixture has 189 rows (158 noise); the matched no-correction control has 188. B and C are *development seeds* too, not held-out sets. This is a sampled chronology, not the 181-day/32-tenant/1,024-identity certification fixture. Read the full plan in [Memory certification](../../../docs/rms/01_MEMORY_CERTIFICATION.md).

The tests ask two product questions. (1) What value applied on D046, what could we have known at a past commit cutoff, and what was actually reported? Correcting 25 to 15 leaves the earlier issued report at 25; observing a correction before committing it does not change the online answer. A same-byte record in another book and a different private value in the second tenant remain isolated in this offline reference path. (2) How much exposure is unavailable while actions overlap? In the focal book, three of four paper reservations can fit. A 40-unit partial moves USD 4,000 from pending to held; requesting cancel does not release exposure, and retrying the partial is not a second fill. Only terminal cancellation makes room for the next order. These are oracle expectations, not observed behavior of the OrderGuard application.

## Evidence and reproduction

Requires Python 3 with its standard SQLite module; no install, GPU, model, credentials or network. From this directory:

    python3 -B verify.py run_A
    python3 -B -m unittest -v
    python3 -B reproduce.py

The frozen representative bundle is in [run_A/](run_A/). The commands do not overwrite it. To explicitly generate elsewhere: python3 -B generate.py ./my-new-run --seed og-memory-cert-v1/A. The runner uses new temporary directories under this directory and deletes only its own temporary runs. The time of report generation changes, but equivalent input and manifest hashes agree on the same generator version and Python runtime. Exact first input SHA-256: f415ca972bbef6ee0be7ebedf852a16da678a7aa3189190a814bbce176350152.

- [generate.py](generate.py): deterministic event writer and manifest, segregated from the oracle. UTC valid time, publisher time, observed time, commit time and unique fixture sequence distinguish the relevant boundaries. Same-second proposal order is frozen, not a true concurrency test.
- [oracle.json](oracle.json): independently hand-calculated observations. [verify.py](verify.py) interprets fixture facts without importing the writer; it checks per-watermark economics and receipt deduplication, half-open valid intervals, scoped as-of answers, report issuance vs delivery, equal-time order and planted retry coverage. It is a **specimen reader**; don't use it as a product adapter or its own release oracle. File hashes check reproducibility, not authentication.
- [run-matrix.json](run-matrix.json): A/B/C × focal correction/no-correction × two clean Python processes = 12 replays of six distinct fixtures, with 39 groups and six independently coded SQLite temporal queries per replay. Repeated groups are not new scenarios. The A twin removes only the focal correction; the distractor still receives its correction. The matrix includes hashes of each timeline, manifest and oracle.
- [checks.txt](checks.txt) and [test_pilot.py](test_pilot.py): 15 passing tests, including rehashed semantic corruption, coverage removal, incorrect book, duplicate fill, archival rewrite, reordered ties, unknown fixture event and changed archived expectations. Rejecting a bad row as invalid is not a durable dead-letter service.
- [run-matrix-v0.json](run-matrix-v0.json) preserves the initial 36-group run. An independent reviewer removed the focal duplicate partial and renumbered the watermarks: all 36 old groups still passed on the 188-row mutated case because balances never changed. Before-fix checker SHA-256: cd8b2a31380cc0a5c8558656c39b4afc3e548d865bdc978c106a8ef630fc05f2. Current regression removes the row, regenerates the digest and count and checks that the coverage rule rejects it. A third-scope extra delivery also fails. The writer, representative A timeline and original expected observations did not change in this fix.

## Limits and next independent gate

Only synthetic case fidelity and the sensitivity of this narrow verifier were demonstrated. A specimen that reproduces hand-written answers is **not** a tested Memory candidate. The pilot has no confidence estimate for live traffic or novel scenarios. It does not model signed authority, dependency reopening/plan invalidation, ACID race recovery, checkpoints/compaction, durable dead-letter repair or cross-tenant isolation by the application. No baseline throughput, p99, force-compaction or production-readiness claim follows.

1. Before using this as an adapter gate, specify the candidate-output contract (separate scope, valid time, commit watermark, exact evidence version, status and reason) and challenge-removal coverage for every required planted situation, not only repeat partials.
2. Once a design is selected, replay the **actual candidate** with no import of the writer’s resolver or examiner; compare output, not this fixture interpreter. A correct fixture and a failing candidate are different results.
3. Separately test the complete trace in isolated paper processes with real storage/restart hooks, delayed/dead-letter recovery, multiple legal commit orders, invalidations, authority and revocation. Only then move to separately defined open-loop 90k/900k mixed load and measured tail latency, backlog, isolation, and independent semantic review. Do not open protected holdouts for exploratory tuning.
