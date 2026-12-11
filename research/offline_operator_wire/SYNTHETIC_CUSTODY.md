# Disposable private observation pair

This is a synthetic single-slot backend, not a sink to configure or a launcher.
No CLI, socket, signer, account, credentials, existing database, or public
result. The slot creates a new private temporary directory and removes only
that owned directory at the end. Test the new slice alone:

    python3 -B -m unittest -v research.offline_operator_wire.test_synthetic_custody

A separately trusted caller supplies the exact reviewer/sender names and seal
(run, case, independent length and SHA-256 for each member). The model does not
authenticate these names or learn the seal from the offered files. In this
test, both supplied streams must be finite plain BytesIO objects at offset zero.
It reads in at most 8 KiB chunks plus an end check; the observation is capped at
1 MiB and the separate teardown at 64 KiB. This does **not** solve allocation,
timeout, or true message finality for a future network/IPC transport.

After reserving the only attempt, the sender verifies both member pins before
commit. The v2 observation must say observations_only and refer to the exact
teardown bytes. Both documents must name this run/case. The teardown schema
here is a synthetic observation, **not** proof of clean termination. Custody
doesn't evaluate the observation or upgrade a negative/unknown teardown.
One hard link publishes a single complete private pair without overwriting a
final name. A newly constructed reviewer handle opens it afresh and validates
the persisted seal, expected member lengths/digests, exact end and linkage
before exposing either byte string. Source scratch is not an input to reopening.
The authorized reviewer can reconcile a committed pair even after sender
cancellation; this does not reopen a sender offer or reactivate a delivery lease.

Controlled interruption immediately before/after the visibility commit yields
the same unconfirmed sender result. A new sender object in the same slot
cannot retry (persistent local spent marker); private readback alone distinguishes
the two. Cancellation is serialized with commit in this process. The separate
ACK guard is not storage proof; its cancellation and any real promotion must be
owned by an independent supervisor. No method produces a public result or
implements product publication. File closure and one local atomic visibility
point are **not** fsync/power-loss durability. Tests replace sender and reader
objects, not a host or OS restart. This disposable, cooperative one-process
model is not a cross-process registry, a hostile-filesystem security boundary,
authenticated reviewer storage, retention, or authorization. No real records
or host were used.
