# Synthetic one-attempt RUN admission, not an execution path

Source base `5343b8db846a94c6bd4e025f0bb214b2d214f816`.
[P3's independent source review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7625333247)
identified the missing durable outer admission rule. This candidate uses invented
HMAC keys/records, one disposable SQLite store per sealed decision, and injected
**fake callbacks only**. It has no production runner integration, shell/command
execution, trading, network, real host authorization, or launcher.

- The canonical RUN packet is authenticated for the trusted exact issuer and
  stable decision ID. It binds a canonical store path, validity ticks, and
  fixed order `healthy → lag → foreign` (the foreign slot represents a
  separate synthetic control, not a third stock launcher case). Each slot
  binds its exact package, host, command, case seal, and run ID. Admission also
  requires a separately authenticated non-revoked sample for the exact packet
  and current trusted logical tick. PREP is not RUN.
- `provision()` is explicit, exclusive initial enrollment, never recovery.
  The trusted custodian must pin and retain the returned path, device/inode,
  random store nonce and approval digest independently of the candidate and
  outside case scratch. Admission opens only that already existing store
  (`mode=rw`, not create), checks the pinned approval and exact three rows,
  and never repairs a missing or incomplete ledger. A signed old packet is
  not eligible on another path, and an authenticated replacement packet or
  reminted run/decision does not match the original enrolled digest.
- In a SQLite `BEGIN IMMEDIATE` transaction, the exact
  `(issuer, decision ID, slot)` is spent once. A unique nonce is written with
  full synchronous DELETE-journal mode. Only a clean commit **and** a fresh
  matching projection allow that call's single fake callback. No reusable
  permission is returned. An unacknowledged commit or failed post-commit
  projection sends nothing; an actually committed spend remains absorbing on
  restart. No admission is automatically retried. This is not an assertion
  that a failed/ambiguous commit actually persisted: if authentic state ever
  establishes an unspent row, no callback could have been issued by a call
  that failed to make and confirm its spend.
- The returned disposition isn't observed launch. `status()` keeps spent,
  start observation, teardown, and final result separate. `observe()`
  accepts independently authenticated exact-attempt facts and never refunds.
  After an observed start, both clean teardown and the expected result are
  required to advance to the next slot. A final failure is not replaceable by
  a different successful result.

The stable owner-to-enrollment mapping, control clock/currentness and observer
facts are trusted inputs, not proved by HMAC fixtures. This does not detect an
owner re-enrolling a retired decision with new authority, restoring old bytes
onto an otherwise identical trusted store, or editing a writable store in
place. An attacker with the same owner privileges is outside this synthetic
model. File identity checks are point-in-time, not atomic path isolation or
tamper-proof custody. No power loss, physical-flush guarantees, multi-host or
exactly-once process execution, genuinely trusted host witnesses, external
authorization, or native launch readiness is established.

## Verification (repository root)

    /usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
      python3.12 -B -m unittest -v research.offline_one_attempt_admission.test_attempt

The test child deliberately exits (1) following COMMIT, before calling the
injected callback, and (2) inside the fake callback, after a fictional marker
but before any trusted start record. Both fresh projections show spent and
unknown observations, with no repeated callback and no next case. Concurrent
claims, lost COMMIT acknowledgement and failed post-commit projection,
missing/incorrect state, rewrap/remint, and ordered trusted evidence use
separate disposable synthetic checks.
