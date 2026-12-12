# Synthetic private evidence journey

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m research.offline_operator_private_evidence_journey
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v research.offline_operator_private_evidence_journey.test_journey
```

The fixed nominal and two-role transport-only fixtures assemble invented
records through the existing private receipt serializer, offer the pair to a
separate disposable test store, remove mock scratch, then use the existing
one-use handoff to reopen both records. The expected member lengths and hashes
are frozen fictional vectors derived from the canonical format independently
of the runtime assembly step. Mutating an invented stdout or teardown record
does not regenerate those pins. No private member contents, digests, paths,
identifiers, or acknowledgment challenges are printed.

This uses real temporary fixture files, not an actual runner, child, authenticated
reviewer, protected host storage, teardown observation, or cleanup approval.
The transport-only case tests the private record topology, not an actual foreign
child. Success demonstrates composition and a readback after mock scratch
removal only. It is not proof of host custody, authentication, cleanup, reviewer
acceptance, release readiness, PREP, RUN, browser evidence, or authorization.
