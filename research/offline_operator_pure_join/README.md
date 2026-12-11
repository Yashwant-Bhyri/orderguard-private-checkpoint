# Inert PREP → pure byte-construction join

Source base: `6b370d939cb34d8f4fc67ec67e5a0592f77d6b58`. The base includes the
same `research/offline_operator_materializer/plan.py` blob
`1e5f1cf7af64443e4c74444491a38a33cca3a39a` as `8e62e01a`. The actual public
constructor in that file is `build_pair`. Neither accepted component is
modified. The adapter uses `prepare_inert` (and its verify-only bootstrap) to
gate the optional callback, with synthetic byte-returning dependencies only.

A new fictional ceramics fixture uses independent azure/amber scopes and
illustrative UTF-8 source receipts. The healthy writer is at 6 and the lag
writer at 8 with its own published and pending C3 still at 6. The mock approval
pins the two exact distinct signed observation blobs and the two lane-specific
expected plan hashes. `oracle.py` is stdlib-only and can derive the fixture and
expected bytes without importing or calling the PREP gate or plan constructor.
The checked-in test expectations were captured from that standalone oracle
before the glue was written, not from actual constructor output:

- Healthy plan: `b5b6387316b2a7f7eac3750701f475c52a56e9f99e7a9a7ea076f58c23e457b8`
- Lag plan: `249cb8fc04c812731d64904472a8f4ac5ec4dfe3ba05fa291e0069a8c986844b`

The two lane tags are domain-bound HMAC-SHA256 with a deliberately public
fixture key. They demonstrate separate authenticated inputs only in this mock
model and do not prove real ownership, host properties, or custody. A real
issuer or physical approval channel is intentionally absent. The adapter
decodes only the exact approved signed lane bytes before pure construction; the
gate still checks both resulting plan digests before returning either output.

Run only the new synthetic integration:

```sh
python3 -I -B research/offline_operator_pure_join/oracle.py
python3 -B -m unittest -v research.offline_operator_pure_join.test_pure_join
```

The new tests cover exact matching pair/no runtime file opens, refusal before
the envelope callback on an observed mock profile mismatch, swapped or
wrong-signature envelopes, a separately re-enrolled wrong pending cut refused
by the actual byte constructor, and swapped expected output pins refused after
a valid construction. No existing suite is repeated. No service, browser,
installed dependency/host check, physical PREP, native or stock path, or RUN
is invoked or approved.
