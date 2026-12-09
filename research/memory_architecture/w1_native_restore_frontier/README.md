# Restore frontier: intact is not current

**Finding.** The same native paper ledger passed verification before and after a revocation. Restoring its earlier state would show a held order and omit the revocation. A clean SQLite file (or a successful replay) alone cannot certify recency.

| Dataset / read | Internal native verify | Compared with separately pinned A / event 2 |
|---|---|---|
| Frozen closed ledger A; fresh readonly native replay | Passed at 2; revoked | MATCHES_PINNED_FRONTIER |
| Actual recorded earlier observation of ledger A, before revoke; native replay captured by the original producer | Passed at 1; not revoked | INTACT_BUT_STALE; the exact event-1 hash is in A's independently pinned event sequence |
| Frozen closed ledger B; fresh readonly native replay | Passed at 1; not revoked | WRONG_MANDATE, **not** an older A |

The closed A and B SQLite files are in [the pre-existing frozen fixture](../w1_native_s0_evidence_reader/frozen/manifest.json). That fixture's [original native observations](../w1_native_s0_evidence_reader/frozen/observations.json) record both the actual earlier seed verification (PID 80350) and later reopen (separate PID, printed in the source). [Fixture frontier](fixture-frontier.json) is pinned separately from the restored file and copied from that later reopen's mandate ID, head and exact event hashes. It is a captured local test observation, **not** an externally authenticated receipt or an assurance that nothing happened later. Current head 2 ends in `…f4254cc1`; older head 1 ends in `…040c7995c`. No order was created or revoked for this experiment.

**Run.** Node 26.0.0 was used. From this directory:

```sh
node --disable-warning=ExperimentalWarning witness.mjs
node --disable-warning=ExperimentalWarning guard.mjs \
  ../w1_native_s0_evidence_reader/frozen/scope-a.closed.sqlite fixture-frontier.json \
  333600dc151215bbf5c29a5a7bd7a5778a31193cfa5aa83375839bc1a4f5f136
```

The guard requires the expected pin digest separately; pass it from trusted custody, not from the candidate restore. CLI exit 0 = exact match to that pin only; 2 = read succeeded but no exact match; 1 = unavailable or unverified. It invokes the actual [native verifier](../../../receiver/core/ledger-verify.ts) on a readonly immutable SQLite connection, reads the stored mandate, and invokes the verifier again with that scope and `expectHead` for same-scope physical candidates. The verifier's `expectHead` is an **inclusion** check: it passes for A at 2 against a pin at 1. We deliberately label the extra tail unattested, not “verified up-to-date.” A shorter head without a matching independently recorded prefix is unknown, not proven to be an ancestor. Refuses open-looking files (WAL, SHM, journal or lock sibling) and files over 8 MiB; inputs must already be trusted closed copies, never active databases. SHA-256 of the original closed file checked before/after. Fixture replay uses no services and makes no disk changes. [Machine results](result.json) reproduced byte-for-byte in fresh processes.

**What this did not prove.** No closed copy at head 1 exists in the nominated A fixtures, so the stale result uses the pinned historical native verification, not a fresh physical restore of that missing older SQLite. No DB was truncated, rolled back, or reconstructed to hide that limitation. The fixture pin shares the developer/test trust domain; real recovery still needs a monotone, separately retained source checkpoint with authenticated scope/incarnation and rotation rules. “Complete” across channels/partitions, missing external ACKs, orders rejected before they reached this ledger, and the time between the last external checkpoint and now are not certified here. Nothing authorizes an order.
