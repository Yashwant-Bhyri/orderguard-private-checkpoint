# Single-authority binding candidate (offline, not G1 integration)

**One result:** a local process cannot reserve against a stale authority, quote or pending-generation vector as long as **this one synthetic SQLite file is the actual authority for all those fields**. A SHA-256 reference to evidence is never a permission. It does not solve the separate native Memory / receiver storage boundary discovered in G1a, and no upstream code changed.

## Run it

In `research/memory_architecture/w1_g1_binding_candidate/`:

```sh
python3 -B verify.py
# optional retained stand-alone reproduction:
python3 -B verify.py --artifacts /tmp/new-not-yet-existing-g1-probe
```

The verified retained database is `checked-run/fixture.sqlite`; `evidence.json` contains the 21 sibling-process/SQL checks. To challenge the CLI yourself, start three independent **roles**, passing one JSON object per line: `python3 -B candidate.py /path/to/fixture.sqlite admin|read|admit`. [PROTOCOL.md](PROTOCOL.md) freezes wire examples, request identity and outcome semantics. The administrator is a local trusted fixture writer, not a remote login or signature verifier; only the administrative role may provision a file. `admit` holds no credentials, makes no network calls, and does not touch any order system.

## Why it works in this bounded model

1. A proposal includes a scope + expected incarnation, authority generation, pending generation and scoped quote digest. The quote digest commits to price, scope, incarnation, mark time, age and monotonically increasing generation. A disjoint but numerically identical book or a reissued mark cannot reuse it. Time comes from a separate monotonic fixture clock, not the proposal.
2. `BEGIN IMMEDIATE` on the authoritative database serializes all fixture-admin and admission writers before reading current state. On a new request, test expectation, authority activity, age and positive price, and exact integer headroom. Pin what was checked in a scoped receipt. Write outcome, reservation row and aggregate in **one** durable transaction. Success means the commit already returned. A hold/refusal does not spend or advance pending generation.
3. Each well-formed new request in a known scope receives one durable original verdict, including a refused request. Identical retries return that exact receipt and current state with `new_reservation:false`; a changed payload under the same ID is a conflict. Only a **new** explicit request with a new vector can benefit from changed state. Unprovisioned scope is unavailable, not inferred from historic evidence.
4. For the race test, two separate child processes receive proposals based on one pre-read vector, with their deliveries released by a two-party barrier. Either writer may win. Independent SQL found exactly one 600-cent reservation, pending generation 1, and matching aggregate. This is one local SQLite serialization example, not a throughput result, distributed coordination proof or a multi-process native broker test.

## Current evidence and boundaries

- 21/21 self-authored checks passed. Commit-boundary race, scoped isolation, stale/current/replayed cases, receipt immutability across reopened processes, and table-to-table conservation are explicitly checked. There is also a blocked-writer termination control: the owning test process held an exclusive write transaction, so the killed process could not have committed. This is **not** comprehensive crash testing at every fsync/ack boundary. Independent challenge is separate; don't replace it with these tests.
- It's a buy-side fixed-notional reservation model in integer cents. The only state released by the prototype is the SQLite transaction lock; **there is no order fill/cancel or settlement API**. No shared multi-book risk buckets, evidence-content verification, native online feed, historical retrieval, token authentication, billing or real trading.
- The evidence reference is saved as caller-provided nullable metadata, not dereferenced, verified or used for authority. A local receipt hash detects ordinary byte changes but is **not** a signature or durable external attestation. Fixed scope and capability trust are simulated by local process role + isolated file. Someone who can write the file or run admin can change authority. For unprovisioned scopes, malformed requests, database downtime, or an uncertain transport/storage outcome, do not infer permission or a completed economic operation; reopen and reconcile by exact scoped ID. No claim to distributed exactly-once.
- Next legitimate integration test would require the real authoritative owner to support the comparison and record binding inside its own reservation commit, with a verifiable protocol for each external generation. Duplicating upstream values into this file or sending the native receiver a second order after this fixture reserves would **not** establish that.

### Second pass: partial-write faults and lost consumer response

`python3 -B fault_probe.py` → [fault-evidence.json](fault-evidence.json). Two test-only SQL triggers in a fresh disposable file abort, respectively, the reservation insert after the receipt write and the aggregate update after both row inserts. In each case direct reopened SQL reports **zero** decisions/reservations/pending cents. A separate real child committed 400 cents; its consumer never read the response, killed the child after another SQLite reader observed commit, then revoked authority. Restart plus exact retry returned only the original historical ALLOW, `new_reservation:false`, still precisely 400 cents held. This probes lost consumer observation and SQL rollback, not interruption inside SQLite's fsync, native production restart, or real venue receipt semantics.

Separately, an independent acceptance agent tested actual file-descriptor-open competing processes in the same local fixture store: one 3,900-cent reservation, the other held; a stale writer after revocation was held despite sufficient spare headroom. This is independent case evidence for the synthetic binding only.
