# Whose snapshot is this, and when was it true?

A genuine local paper receiver first recorded **40 units filled and 60 held**. It later recorded approval of those same 60. Both snapshots are intact. Both say `ledgerIntegrity: true`. Only the second answers a request for the later cut. A separate healthy receiver also recorded a 40-unit fill; it cannot answer for the first account.

**Current result:** an independently enrolled closed SQLite image and its exact head let us verify one historical representation. The existing HTTP snapshot alone cannot authenticate the receiver, book, generation, age, or a present account balance. This work did not create a signer, make an HTTP request, start a receiver, or implement a production protocol.

## Try the read-only control

```sh
D=research/order_engine/paper_receiver_snapshot_attestation_v1
export NODE_PATH="$PWD/../orderguard/node_modules" NODE_NO_WARNINGS=1 TSX_DISABLE_CACHE=1
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' node "$D/check.cjs"
# Add --json for each status, head, and normalized snapshot digest.
```

The [control](check.cjs) calls the actual L8 `ReceiverCore.snapshot()` and `verifyLedger()` read methods in a single read transaction on each physically pinned, immutable, local image. It does not run the receiver constructor. Pinned tenant/book versus ledger/mandate/epoch/cut are not learned from a request or response. Scope of the older/approved pair is corroborated by stored opt-in execution-source metadata. Tenant/book for the foreign schema-1 control come from [operator fixture custody](../paper_revocation_race_v1/cases/other/custody.json), **not** a native tenant field. These are local fixture pins, not an independent production witness. Canonical-body hashes compare a fixed stock JSON representation, including null/absent fields and array order; they are not signatures or hashes of raw HTTP bytes.

[Observed results](observed.json):

| Requested evidence | Supplied evidence | Outcome |
|---|---|---|
| A, exact seq 2 | A held-cut image and matching body | Two actual rows: 40 filled, 60 held. Historical only. |
| A, exact seq 3 | A later image and matching body | 40 filled, 60 filled. Historical only. |
| A, seq 3 | Intact A seq 2 | Unavailable; old source. |
| A, seq 2 | A seq 3 (still contains seq 2) | Unavailable; newer source is not the original cut. |
| A, seq 3 | Correct A reference, body copied from A seq 2 | Unavailable; snapshot body mismatch. |
| A | Separately enrolled healthy B plus its own valid rows | Unavailable; wrong receiver. No foreign rows disclosed. |
| B | That same B under its own registration | Its own 40-unit fill remains readable. |
| Any purported current account | Stock response without a trusted reference | Unavailable; identity/freshness not established. |

A byte-equivalent snapshot obtained via another transport can still match the independent expected representation. That verifies the **content at the pinned cut**, not who transmitted it. The control does not sign anything. Source-issued timestamps are not the native commit sequence, wall time of verification, or a witness for live currentness.

## What actually exists

* The [bridge GET /snapshot](../../../receiver/bridge/serve.mjs) explicitly serializes only `orders, ledgerIntegrity, revoked, usedNotionalUsd`. No tenant/book, ledger ID, revision, exact head, signature, served-at time, or freshness challenge. `usedNotionalUsd` is an aggregate over noncancelled native rows, not cash or buying power. The bridge can be configured without signed policy; a signed parent mandate is not a signature on every snapshot. Inspecting `/policy` first is a separate unsigned read, not an atomic binding to this snapshot.
* The [existing L8 writer](../../../receiver/core/receiver-core.ts) generates a random ledger ID for a signed-policy ledger and tracks parent/active policy ID and revision. On the optional source-enrolled schema, it also records a scope including tenant/book. [L8 ledger verification](../../../receiver/core/ledger-verify.ts) checks chain + materialized rows. Its `expectHead` asks “is this event INCLUDED?”; in the actual seq-3 image, asking about seq 2 succeeded. Compare the returned *latest* (seq,hash) to both fields of the independently expected head for an exact cut, and read the full projection under the same snapshot. A copied old but intact database can pass integrity without a newer independently acknowledged frontier.
* [Existing prospective signed original execution](../../../receiver/core/paper-execution-original.ts) authenticates **one** local simulated execution occurrence under its enrolled key and exact scope. It doesn't attest complete portfolio rows or endorse an accounting correction. The R5 witness is a different receiver domain; it does not anchor every L8 table. Neither may be opportunistically reused as a portfolio signer. A URL, local file path, caller credential, self-declared tenant, or session cache cannot supply the missing binding.

## Smallest recommended live contract (design only)

Keep legacy GET unchanged for legacy books. An **operator-provisioned** account reader explicitly asks for one negotiated version, e.g. `Accept: application/vnd.orderguard.paper-snapshot-attested+json;version=1`, and never downgrades to old JSON or cached session rows when the expected representation is absent. Authenticate/authorize the caller for the exact scope **before** exposing existence, IDs, or counts. A model cannot select a parent, key, frontier or scope by supplying a header. Protocol version selects representation, not privilege.

One signed read envelope, one native **consistent read transaction**, one projection meaning. Proposed minimum signed claims:

* Domain, envelope/representation version, issuer key ID and role/epoch; audience and fresh request nonce; purpose **paper snapshot read only**. Pin the public key independently for this read role. An existing execution-issue key, exchange identity, or a caller key is not automatically eligible.
* Tenant/book + physical ledger generation + parent/mandate ID + active policy revision; exact latest native seq/hash observed with the rows. Bind normalized representation version/digest, row coverage (`complete` only for the named scope), available measure kinds or explicit gaps, and as-of basis. Require integer units and currency/scale for any separately defined economic measure. This contract does not create cash, settlement, cancellation or liability evidence that the native source lacks.
* Signed read timestamp, bounded expiry and nonce for response replay resistance; first-party verifier checks expected audience/nonce/role/scope/generation, exact frontier, complete payload digest, projection support, and freshness policy. Define canonical serialization and reject ambiguous/duplicate fields before signing or verification. A fresh nonce or time from a responsive signer **doesn't defeat an underlying rollback**. For “current,” independently provision a sufficiently fresh, authenticated latest frontier scoped to this generation and a trusted clock/maximum age. Without that, say **“at head N as observed by the signer”** or unavailable, never “current now.” Concurrently advanced exact heads require a newly authorized read cut; no implicit fall-forward to a historical question.
* A scoped unknown source, missing capability, unproved frontier, stale policy, ledger-integrity failure, unsupported schema, or active accounting review must return a **non-economic unavailable** envelope, no account rows/balances/negative-or-zero placeholders, no fallback. A read-only review representation may expose historical facts under its own rules; it cannot override accounting quarantine. Keep the independently enrolled other receiver readable when unaffected. `Cache-Control: private, no-store` and `Vary: Accept`; server failure remains separate from account emptiness.

**Promotion decision:** don't add a signed envelope just to restate fields from the old wire. First decide who owns/provisions the scoped snapshot-signing role and the latest external frontier. Until then, use the local image verifier for historical review only; use the separate delivered-response [reader fence](../paper_correction_protocol_fence_v1/) and the pending fallback policy for safe unavailability. No remote attestation, live economics, booking, admission, release, or current-account guarantee is implemented here.
