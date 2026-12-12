# Synthetic private pair acknowledgement

The existing private acknowledgement guard covers one exact byte string. This
composition offers canonical **metadata only** for two independently enrolled
members: the private observations and their linked teardown record. The
tuple binds run, case, sender, separate reviewer, both member lengths and
both digests. The exact challenge and independently supplied reviewer identity
are checked before a single fresh readback through the named private reader.
The bytes must satisfy the same strict custody parser, including the exact
teardown reference and run/case, before the underlying one-use guard confirms.
Neither byte content is exported in the offer (only the manifest digest and
length) or in the boolean disposition.

An echo or transport receipt without readable matching members is not enough.
A rejected precondition never opens the reader. Once an exact offer is admitted,
one failed, expired or cancelled readback cannot be retried, even after a
late matching call. An in-flight reader is not interrupted by this model; its
result is discarded after cancellation or expiry. The read checks use the
existing sealed member limits, but the trusted reader must enforce its own
operational bounds. Abandon a lost acknowledgement; do not infer completion.
A private confirmation is not a review result, clean teardown, public success,
execution authority, durable delivery, or a proof of real isolation or custody.

The supervisor must supply the separately authenticated capability and the
independently enrolled seal. The model does not implement credential or
transport handling, prove reader provenance, exercise the launcher, create
real enrolled evidence, or authorize PREP/RUN. The disposable local backend
in the test is used only with invented bytes.

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v research.offline_operator_paired_ack.test_handoff
```
