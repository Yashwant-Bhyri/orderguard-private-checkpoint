# Nominated inert PREP entry and verify-only bootstrap

Source nomination: `research/offline_operator_package_inventory/prep_entry.py::prepare_inert`.
Separate verify-only bootstrap: `prep_verify.py::verify_inert_prep`. This is
the executable **inert model** of [the distinct PREP contract](PREP_DEPENDENCIES.md).
There is no physical PREP entry, installer, or callable CLI. No host-approved
interpreter, installed distribution, selected origin, or execution policy has
been supplied. The source nomination is not approval or a host dependency seal.

The caller models two distinct channels:

- An independently authenticated approval pin and the exact, bounded, canonical
  manifest bytes (`og.offline-operator.inert-prep-facts/v2`). They name PREP,
  the exact nominated entry and bootstrap source origins/digests, mock host
  profile and interpreter/stdlib/SQLite DELETE identities, installed/mock
  module identities and selected origins, ordered role-typed search roots,
  asset allowlist, and injected-only operation with **no children**. The
  independent approval also carries separately labeled expected healthy and
  lag byte digests, pinned before fake setup.
- A separately injected observation double returning the *actual* fact bytes
  for comparison. For this increment all values are invented; `inert:/` labels
  cannot name real paths. Do not generate the allowed pin from this observation.

The verify-only function checks the approval digest, exact format, stage and
closed dispatch before reading the observation. It then requires identical
immutable bytes, not a partial match or a version match. Only the inert entry,
after verification, calls its trusted **fake** setup interface once and returns
separately labeled healthy/lag byte values. These are not v3 RUN plans or a
capability to launch, publish, or write anything. It does not call the existing
plan constructor or retest that constructor's contract. Missing/mismatched or
failed observations never reach fake setup; errors or an unavailable pair
never retry. Injected callbacks are trusted test doubles, not a sandbox for a
real callback. A successful model check authenticates neither a host nor
dependency/package bytes; the missing physical entry, dependency closure,
approvals and independent source/custody observation remain separate.

Run only the new inert delta tests:

```sh
python3 -B -m unittest -v research.offline_operator_package_inventory.test_prep_entry_delta
```
