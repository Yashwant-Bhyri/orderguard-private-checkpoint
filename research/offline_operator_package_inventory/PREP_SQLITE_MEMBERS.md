# Synthetic four-family clean SQLite gate

Additive to the [two-case PREP reopen decision](PREP_PAIR_MODEL.md).
Based on the [P1 source coverage](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7635284754).
This is a pure model: **no SQLite open, schema query, fixture mutation,
cleanup, filesystem observation, authentication, or PREP/RUN**.

For each exact scoped healthy and lag reopen, use a separate modeled
legal-name policy, independent of the sealed census. The canonical
census itself must match that policy and the complete, independently
supplied entry inventories both before and after the clean open. The
modeled inventory compares relative path, kind, device/inode and content
digest to the exact sealed metadata, and the base model independently
checks all raw bytes. The policy requires four family data files:
`forecast.sqlite`, `sources/reservoir/writer.sqlite`,
`host/inbox.sqlite`, and `host/jobs.sqlite`. It permits the exact
phase-specific `sources/reservoir/publication.json.lock` and
`host/inbox.sqlite.setup-lock` only when independently listed; they
are ordinary non-SQLite retained members, not rollback sidecars.

Each of the twelve exact `-journal`, `-wal`, and `-shm` siblings must
be explicitly absent before and after the modeled open, never merely
missing from an inventory. Unexpected or unknown members, recovery needed,
wrong read settings or wrong file identity withhold both cases. All four
same-case reads must identify the exact file and report clean
`mode=ro`, `query_only` and DELETE. No writable fallback, immutable
shortcut, cleanup attempt or recovery is modeled.

A deliberately resealed census including a sidecar can pass the old
raw-byte admission but remains ineligible here. Passing the new gate
simply delegates to the unchanged older diagnostic, where separate exact
RUN decision evidence is still required. No physical approval, plan
release, launch input or authority is returned.

Run the new pure tests only (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_sqlite_members
```
