# Frozen expected side for the two synthetic review cases

The custodian can retain a deterministic expected-side artifact without opening
the stock writer or using its forecast reader. It uses the existing independent
logical oracle and the unchanged purpose manifest at
`11d9d5e27e5f903eb0abdcb9ee775b3d59d1a102`. Stock and forecast are neither
imported nor consulted. This is not a new oracle or a physical plan.

| Expected case | Writer | Publication | Expected reply | Current receipt pins | Retained archive pins |
| --- | --- | --- | --- | --- | --- |
| Complete | C3 | C3 | RESOLVED | C3 | None in this comparison |
| Lag | C4 | C3 | PUBLICATION_LAG | Null | C3 |

All eight historical, expected, or negative vectors retain their original
purpose, head, inner receipt digest and full packet digest. The artifact emits
no packet bytes, protected-member observations, runtime enrollment, or launch
arguments. The role tags above describe expected comparisons, not observed
outputs. The C4 lag vector supplies a writer-head expectation, not a current
receipt. Receipt digests for hypothetical/history cuts cannot be promoted by
editing the artifact.

From this checkout, Python 3.12:

```sh
python3.12 -B -m research.offline_operator_package_inventory.expected_handoff emit > expected-side.json
python3.12 -B -m research.offline_operator_package_inventory.expected_handoff verify "$ENROLLED_SHA256" < expected-side.json
```

The emitter outputs one canonical UTF-8 JSON value with no trailing newline.
Enroll the detached SHA-256 independently from the candidate bytes before
inspection; do not accept a digest copied from the same untrusted handoff as
independent custody. Verification requires both that detached pin and exact
canonical fixture bytes; it reads at most one byte beyond the expected size.
It returns 0 for a match and 2 for refusal, with no output. Exit 0 says only
that the expected-side handoff matches, not that anything ran or was admitted.

Actual stock writer and returned evidence, the real scoped pointer/frontier,
legal SQLite members, protected fresh reopening and custody still need the
separately approved observers. Host approval, PREP and RUN are outside this
entry point.
