# The backup matches. How old is the checkpoint it matches?

The newer paper backup and its independently *stored* local revocation checkpoint match exactly at event 2. The old backup was internally intact at event 1, but demonstrably behind that same checkpoint. The prior experiment opened the backups. This small viewer **does not open or restore any database**: it reads and verifies only the frozen [native drill result](../w1_native_restore_pair/observed/result.json) and the [parent’s checkpoint](../w1_native_restore_pair/observed/custody/acknowledged-frontier.json). It separates three questions:

1. Did the verifier find internal problems in the backup? The retained result says no for both.
2. Does the backup match this specific locally acknowledged event and scope? The newer one does. The earlier one omits the revocation.
3. Is this checkpoint recent enough for an operator's purpose? The original record contains **no measured checkpoint time**. Its real age cannot be computed. Even a valid recent checkpoint cannot establish nothing happened later.

**Aged negative.** Hold the exact same matching backup and checkpoint bytes fixed. Under a clearly fictional monotonic clock the checkpoint was observed at second 100. An inspection at second 160 meets an illustrative 15-minute maximum; inspection at second 1,900 does not. This dates the assumed observation of the checkpoint, not a customer receipt, the backup file, or an external system. The older clock reading does not invalidate the database; obtain a **newer trusted checkpoint for the same scope** and compare before deciding whether to resume. No outcome here grants permission to resume.

```sh
python3 -B health.py                        # real stored evidence: age is unknown
python3 -B health.py --scenario aged        # identical matching bytes; synthetic age 30 minutes
python3 -B health.py --backup old --scenario within-policy
python3 -B health.py --scenario clock-skew --json
python3 -B health.py --self-test
```

Clock domain must be identical and covered; a different clock boot, absent timestamp, or inspection preceding observation produces an unknown age, not zero. The example assumes exact ticks and no drift calibration. It neither estimates nor promises real-time freshness. The parent saved the local writer's synchronous reply and verified head outside the backup. That's separation within **one test trust domain**, not an independently authenticated or off-host acknowledgment service. The observed fixture's digest is a scope/integrity check; a digest by itself is not external authority. No orders, IO services, notifications, new backups or writes are involved.
