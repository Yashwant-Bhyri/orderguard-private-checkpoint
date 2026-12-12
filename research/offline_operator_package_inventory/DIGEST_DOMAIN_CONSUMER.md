# Synthetic typed digest-slot comparison

The [P1 source crosswalk](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7639640927)
distinguishes the [expected-side handoff](EXPECTED_SIDE_HANDOFF.md) from the
exact stock wire domains at `15dbad49a31a1818f0dd50270926aa598c106f3f`.
This additive in-memory model verifies which digest claim goes in which
slot. It never opens a browser, file, stock runtime, protected store, or child.

A modeled custodian enrolls the exact detached expected-artifact hash and four
separate wire pins before the fixture's modeled creation. A distinct modeled
observer reports the resulting typed timeline and exact frame digests. Every
slot binds purpose, domain, LF/no-LF framing, scope, lane, attempt and pinned
stock revision. The artifact's nested purpose manifest is unchanged. Healthy
expects observed C3 current receipt/packet pins, and no modeled lag archive;
lag requires a C4 writer head, published C3, explicit lag tag, null current,
and separate C3 archive receipt and packet hashes. Expected artifact, manifest,
logical digests and wire roles cannot substitute for each other; the bounded
fixture conservatively withholds if any wire digests coincide across slots.

This checks types, byte-domain declarations, hashes and order supplied to the
model, not actual LF bytes, capture authentication, authority, custody, or
clock order. In particular a declared observed packet hash does not establish
that a packet was read or preserved. The positive enum is only a comparison.
Actual protected custody, independent capture/reopen evidence and separate
PREP and RUN decisions are unchanged and outside this module.

```sh
python3 -B -m unittest -v research.offline_operator_package_inventory.test_digest_domain_consumer
```
