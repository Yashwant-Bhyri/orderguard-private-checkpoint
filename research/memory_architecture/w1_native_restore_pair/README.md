# Physical paper-restore pair

The earlier drill had only an archived verification for the stale ledger. This one retained **both real SQLite backups** and reopened each in two fresh verifier processes. Both were intact; only the second included the locally acknowledged revocation.

The native fixture creates a new randomly identified paper-only incarnation, makes one local request that remains HELD (no execution or dispatch), closes, and takes a real native `backupLedger` backup. A separate writer then reopens and revokes the same incarnation. The parent captures the actual synchronous return and the native verified head, pins it separately **before** the second backup, and compares both restores via the [existing guard](../w1_native_restore_frontier/guard.mjs). Writers are network-denied and may write only their new fixture directory, not the existing checkout ledgers or parent's checkpoint; verifiers are network- and write-denied. Source ledger and old backup bytes stayed unchanged during the restore reads. An independent pre-existing book B was checked by hash before and after and never opened by a writer.

| Physical backup | Native internal replay | Relative to the same local checkpoint |
|---|---|---|
| Before revocation | Passed: head 1, not revoked | INTACT_BUT_STALE |
| After revocation | Passed: head 2, revoked | MATCHES_PINNED_FRONTIER |

Run `../../../.venv/bin/python -B run.py` from this directory for a fresh, isolated, auto-cleaned drill. `run.py <new-child-directory>` preserves another pair but refuses to reuse an existing path. Checked-in outputs: [results](observed/result.json), [parent's fixture checkpoint](observed/custody/acknowledged-frontier.json), and the two backups in `observed/native/`. The UUID, hashes, and process IDs change between independent drills, as they should.

The UUID is encoded in the native mandate binding by construction; there is **no separate authenticated native incarnation service**. The acknowledged cut is the local fixture writer's return/verified head, not an external source receipt, off-host latest checkpoint, signed exchange status, complete multi-store restore, or production disaster-recovery qualification. No financial account, credentials or external service was used.
