# Proposed read-only authenticated Memory source adapter and migration contract

**Status:** design proposal for independent review, accepted only as a direction for further offline design. No adapter, gateway, receiver, Memory store, or hook was changed in this round. The rules below are choices for a future implementation unless marked **Observed**. The production wire format, anchor owner, and activation protocol are not approved or frozen. Source review was static; no code tests were run.

## Decision

Keep policy authenticity and active receiver state as separate evidence layers:

1. Verify the immutable owner-signed parent mandate under a key pinned outside the mandate payload.
2. Independently verify the TypeScript paper receiver's current ledger and active policy revision, including its activation evidence, account binding, revocation state, and a non-truncated checkpoint.
3. Record both as read-only source observations in Memory. Neither text retrieval, chat, summaries, graph edges, nor an adapter's own signature can substitute for the owner signature or receiver lifecycle evidence.

The tracked source already has a narrow Python-mandate-to-TypeScript-parent interoperability path: `parentProofFromSignedMandate` reconstructs the Python canonical payload bytes and keeps the original signature; `SignedPaperPolicy` verifies those bytes with the externally pinned Ed25519 key. That is explicit parsing and verification, not a new signature. Preserve this protocol as a named version. Do not re-sign a Python mandate as a TypeScript policy action, infer that a valid parent is the currently active draft, or make either verifier a fallback for the other.

**Read-only boundary:** authenticating current state must never call `ReceiverCore.activatePolicy`, `POST /policy/activate`, write `meta.paper_policy`, or increment a policy revision. Activation is a separate owner-authorized state transition. If the active snapshot cannot be verified, the adapter holds; it does not activate, reactivate, or “repair” policy as part of a read.

**Decision limit:** the current source is not yet sufficient for an authenticated, complete post-restart active-policy snapshot. The receiver stores the active scope in mutable `meta.paper_policy`; a `policy_activated` event stores its digest and revision identifiers, but not the signed activation proof or exact scope. The offline ledger verifier checks revision count and the final active/parent IDs, not the scope against retained activation proof. A receiver adapter must hold until the activation evidence and account binding can be independently checked or a trusted source attestation is designed and reviewed.

## Observed behavior in tracked source

These are code observations, not new test results.

| Area | Observed implementation | Boundary or gap for Memory |
| --- | --- | --- |
| Python parent mandate | `Mandate.verify` verifies Ed25519 over `canonical_json(to_dict(with_signature=False))` using the `public_key` argument, then checks expiry and a caller-provided set of revoked mandate IDs. `Mandate.id` is the first 16 hex characters of the body SHA-256. `signerPublicKey` is not the verifier key. `Mandate.validate` is a separate check. | `OrderGate` validates each order and uses the pinned key when configured. `require_signature` defaults false; without a configured key it can check expiry/revocation without checking a signature. The gate and its revocation set are in process; they are not a durable, sequenced authority log. Mandate fields contain no account ID, source ID, published-at time, or not-before time. [`gate.py`](../../../python/orderguard_guard/gate.py#L112-L168) [`gate.py`](../../../python/orderguard_guard/gate.py#L169-L225) [`gate.py`](../../../python/orderguard_guard/gate.py#L349-L423) |
| Python-to-TS parent proof | The parser accepts a Python signed mandate file, rejects unknown unsigned fields, rebuilds the Python body including its number lexemes/defaults, and returns the original signature with base64 payload. `SignedPaperPolicy` verifies payload bytes against a pinned Ed25519 public key. The bridge pins `--pub` or `signing.pub`; it does not take the trusted key from the mandate file. | This is a source-specific compatibility parser. The Python body-signature and TypeScript purpose/ledger-bound action proofs have different payload rules. Keep the protocol labels and raw bytes; do not generalize this conversion to arbitrary proofs. [`signed-mandate.ts`](../../../receiver/core/signed-mandate.ts#L1-L8) [`signed-mandate.ts`](../../../receiver/core/signed-mandate.ts#L69-L102) [`paper-policy.ts`](../../../receiver/core/paper-policy.ts#L29-L33) [`serve.mjs`](../../../receiver/bridge/serve.mjs#L99-L112) |
| TypeScript parent and drafts | `SignedPaperPolicy` binds the parent digest to `parentId`. An activation/approval proof is verified over its supplied payload bytes with the same pinned owner key, and its `purpose`, `parentId`, `ledgerId`, and revision are checked. Drafts must be tighter than the signed parent and not expired. Activation replay is recognized only for the immediately previous revision and last activation digest. | A valid draft signature is not active policy until `ReceiverCore.activatePolicy` commits it. No cross-protocol amendment or key-rotation chain is defined. [`paper-policy.ts`](../../../receiver/core/paper-policy.ts#L101-L138) [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L322-L351) |
| Receiver ledger | SQLite has `meta`, `orders`, and `events`. Events are locally hash chained and committed transactionally. On file open, verification runs by default and checks the chain, replayed order status, revocation flag, policy revision, and budgets. A caller may supply `expectHead`; the verifier documents that deleting the newest suffix leaves a valid shorter chain unless a head was recorded elsewhere. | A valid local chain is integrity evidence, not source identity or an external anchor. The bridge does not pass `expectHead` when constructing `ReceiverCore`. Persisted rows and metadata are not themselves a source-signed snapshot. [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L158-L228) [`ledger-verify.ts`](../../../receiver/core/ledger-verify.ts#L1-L11) [`ledger-verify.ts`](../../../receiver/core/ledger-verify.ts#L76-L95) |
| Policy activation | A changed draft cancels every held order, appends cancellation events and one `policy_activated` event, then updates `meta.paper_policy` and `meta.last_paper_activation` in the same transaction. The event contains parent ID, active ID, revision, authorization digest, and cancelled count. | The original signed draft bytes and the exact new scope are not in that event. `verifyLedgerDb` checks activation count and the last event's active/parent IDs against metadata; it cannot reconstruct or re-verify the child proof from the ledger alone. [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L322-L343) [`ledger-verify.ts`](../../../receiver/core/ledger-verify.ts#L159-L171) |
| Revocation and issuer status | The core has a durable local `revoked` event and `revoked_seq`; local revocation cancels held orders. The bridge can also read a JSON list of revoked IDs, which fails closed if configured but missing/invalid, and checks the external issuer/anchor through `Authority.isActive` with a timeout. | The JSON list has no signature, source watermark, epoch, or publication time. The local event, file list, and issuer liveness are distinct signals; the source of truth and snapshot ordering between them need a contract. [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L299-L313) [`serve.mjs`](../../../receiver/bridge/serve.mjs#L126-L155) [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L275-L294) |
| Receiver order lifecycle | Stored order statuses are `filled`, `held`, and `cancelled`. `held` is awaiting step-up approval; the WebAuthn challenge is in a process-local map and is cleared on restart. Approval appends an `approved` event and changes the held order to filled in a transaction. Replayed client IDs read the original ledger outcome. | There is no persisted receiver status named `pending`. After restart a held order remains held, but its outstanding challenge does not survive and must be reissued. Memory must not describe held as filled or treat transient challenge loss as a fill/cancel. [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L98-L119) [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L230-L237) [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L638-L689) [`ledger-verify.ts`](../../../receiver/core/ledger-verify.ts#L97-L157) |
| Read surface | The bridge binds HTTP to loopback and checks the Host header. `GET /snapshot` returns orders, ledger-integrity boolean, revoked flag and used notional; `GET /policy` separately returns active policy. `ReceiverCore.snapshot()` makes multiple reads without an explicit read transaction. | Loopback binding is not caller authentication. The route pair does not return one atomic policy/order/head vector, `/snapshot` does not return the head, and its aggregate is not explicitly transactionally consistent under concurrent writes. Do not use these routes as the future authenticated adapter contract as-is. [`serve.mjs`](../../../receiver/bridge/serve.mjs#L299-L320) [`serve.mjs`](../../../receiver/bridge/serve.mjs#L370-L370) [`receiver-core.ts`](../../../receiver/core/receiver-core.ts#L721-L725) |
| Duties and compaction draft | The local Memory compaction draft says the broker/receiver record, rather than an agent's account, determines final order state. It describes owner messages, promises, and duties separately. | `COMPACTION.md` is untracked in this checkout and is a design draft, not tracked runtime behavior. The tracked source reviewed here does not establish an authenticated, complete duty-source adapter. Until one is named and pinned, an operative briefing that requires duty state is unavailable. [`COMPACTION.md`](COMPACTION.md#L20-L69) |

### Identity domains must remain distinct

- Python `Mandate.id` and TypeScript parent `parentId` use a 16-hex prefix. That is a local compatibility identifier, not a sufficient global principal or source identity. The adapter should retain and compare the full SHA-256 of the exact verified payload.
- A policy signer principal is the fingerprint of the configured public key, not `signerPublicKey` supplied in a JSON payload. A receiver source principal is a separately pinned identity for the receiver/adapter that attests the ledger read.
- The Python mandate body does not bind an account. A TypeScript activation binds a `ledgerId` and `parentId`, but the ledger identity is not itself an account identity. The account-to-owner-and-ledger mapping must come from trusted configuration or a separately signed registration; never infer it from the request, path name, order ID, or source ID alone.
- The local source IDs and synthetic scope assertions from the research prototype are useful consistency checks. They do not authenticate an account, signer, ledger, or completeness claim.

## Proposed source contract v1

This is a future wire/interface proposal, not an existing API. A first implementation should be read-only and synthetic-testable, and must return `HOLD_UNAVAILABLE` until every required source has authenticated, fresh, complete state.

### 1. Trusted source registry

Load a versioned registry outside model/chat data. Every entry pins:

| Field | Required rule |
| --- | --- |
| `account_id` | Canonical opaque account identity, selected by the trusted adapter configuration. Must not be copied from an untrusted request. |
| `source_id`, `source_kind` | Exact configured identity and one allowed kind: `owner_policy`, `receiver_ledger`, `revocation`, or `duties`. IDs are namespaced by account and kind. |
| `principal_id` | `ed25519:<full-sha256-of-raw-public-key>` or another explicitly versioned key fingerprint. A payload key hint never changes the pin. |
| `key_epoch`, protocol versions | Exact accepted source-attestation version and original artifact protocol(s). Unknown versions fail closed. Key rotation is disabled by default; a changed pin requires operator-reviewed rebootstrap until a separately specified rotation protocol exists. |
| receiver binding | For receiver state, pin the expected full parent digest and ledger ID. An account-to-ledger mapping is required from trusted registration; the ledger cannot assign itself to another account. |
| freshness policy | Per-source maximum age, permitted clock skew, and checkpoint rules. These are explicit configuration, not values supplied by a source payload. |

The source adapter's own signing principal authenticates its read of a source; it does **not** replace owner verification. The parent mandate signature, each policy-action signature, each source attestation, and the local Memory receipt are separate cryptographic objects with separate verifier IDs and hashes.

### 2. Original artifacts and deterministic signed bytes

Preserve the exact original source bytes, envelope version, signature bytes, and full SHA-256. Verify the owner mandate with the existing pinned-key verifier; verify a TypeScript activation proof with its own purpose/ledger/revision verifier. Do not re-sign, canonicalize-and-resign, or silently convert an owner mandate into a draft action. The existing Python-mandate parent parser may be reused only as the explicitly tagged `python-mandate-parent-v1` compatibility path and must continue to fail on unknown unsigned fields.

For a new source-read attestation, define a separate versioned envelope:

```text
protocol:       orderguard.memory.source-attestation.v1
signature:      Ed25519 signature over the domain-separated bytes below
payload:        canonical JSON manifest, base64 encoded
```

The signed message is exactly:

```text
UTF8("OrderGuard-Memory-Source-Attestation\0v1\0") || JCS(manifest)
```

`JCS` means RFC 8785 JSON Canonicalization Scheme. The v1 manifest rejects duplicate object keys, invalid UTF-8, non-finite numbers, unpaired surrogates, unknown fields, and out-of-range integer counters. Monetary values and quantities in new manifests are decimal strings; sequence and epoch values have a pinned integer representation. Do not normalize Unicode or rewrite source payloads before hashing. This codec is a proposed new attestation format only; it does not alter either existing owner-signature format.

The manifest binds at least:

```json
{
  "protocol": "orderguard.memory.source-attestation.v1",
  "source_id": "configured-id",
  "source_kind": "receiver_ledger",
  "principal_id": "ed25519:<full-key-fingerprint>",
  "key_epoch": "1",
  "account_id": "configured-account",
  "request_binding": {"request_id": "opaque-request-id", "action_identity_sha256": "<full-sha256>",
                      "nonce": "<random-challenge>", "issued_at": "<RFC3339>", "expires_at": "<RFC3339>"},
  "artifact_protocol": "receiver-ledger-snapshot-v1",
  "artifact_sha256": "<full-sha256-of-exact-artifact-bytes>",
  "owner_signed_payload_sha256": "<full-sha256-of-exact-owner-verified-bytes-or-null>",
  "checkpoint": {"epoch": "1", "seq": "42", "prev_hash": "<sha256>", "head_hash": "<sha256>"},
  "coverage": "complete",
  "complete_through": {"epoch": "1", "seq": "42", "head_hash": "<sha256>"},
  "source_observation": {"observed_at": "<RFC3339>", "basis": "source_read_transaction",
                         "state_sha256": "<sha256-of-state-at-checkpoint>"},
  "anchor_observation": {"anchor_id": "configured-anchor", "principal_id": "pinned-anchor-principal",
                         "nonce": "<same-random-challenge>", "observed_at": "<RFC3339>",
                         "attested_at": "<RFC3339>", "asserts_latest": true,
                         "epoch": "1", "seq": "42", "head_hash": "<sha256>",
                         "signed_observation_sha256": "<sha256-of-separately-signed-anchor-observation>"},
  "validity": {"basis": "source_sequence", "effective_from": "42", "effective_until": null},
  "source_published_at": "<RFC3339-or-explicitly-unknown>",
  "attested_at": "<RFC3339>"
}
```

The example is illustrative, not a released schema. `validity.basis` must be a tagged enum: `utc_interval` uses RFC3339 UTC strings, while `source_sequence` uses source sequence strings. A policy snapshot is account-scoped; the request binding associates this read/briefing attempt with an action digest but does not mean the owner signed a new action-specific mandate. `artifact_sha256` pins the exact source artifact bytes; `owner_signed_payload_sha256` separately pins the exact bytes verified by the owner key when the artifact contains an owner signature. `anchor_observation` is a separately signed object whose signature and principal are independently verified; copying its digest into a source wrapper does not authenticate it. The attestation does not make a wrong source truthful: the reader still verifies the original owner proof, receiver log, source binding, anchor response, and source-specific rules.

### 3. Three clocks and validity

Store three independent notions of time:

1. **Effective validity:** when a policy/state applies. Use a half-open interval `[effective_from, effective_until)` where the source protocol provides one. Existing Python parent mandates provide `expiresAt` only; they do not provide `effective_from`. Existing receiver activations provide source sequence order and draft expiry, not a signed wall-clock publication time.
2. **Source publication time:** the source's signed `source_published_at`, if it exists. Keep it separate from validity; missing publication time stays `unknown` and is never inferred from a file mtime or a model summary.
3. **Local knowledge watermark:** the Memory transaction sequence/hash at which verified bytes were first accepted locally. This is assigned by Memory, not copied from a source clock.

Every decision receipt pins its request identity, local knowledge watermark, and the complete vector of source epoch/sequence/head hashes. Historical “what was known then?” queries use that local prefix. A document learned later, even if it claims a backdated effective time, cannot alter a prior receipt or the ranking/evidence set already recorded. It may affect a newly built present-time view only after its signature, validity, ordering, and conflict checks pass.

For legacy mandates with no authenticated start time, make no historical effective-time claim before the first trusted local observation. For receiver policy, use verified `policy_activated` sequence as the order of activation; do not invent UTC event timestamps. If a caller requires an exact effective time that the source cannot prove, return hold/unavailable.

### 4. Watermarks, epoch, freshness, and consistent reads

Freshness has three independent checks; a new wrapper timestamp does not refresh its enclosed state:

1. **Request freshness:** Memory issues a random 256-bit nonce with `request_id`, action digest, trusted `issued_at`, and a short profile-configured `expires_at`. Every required source and the anchor must sign/echo that nonce. Accept only when `issued_at <= trusted_now < expires_at`, within the configured challenge lifetime, and the nonce has not already been consumed by different response bytes. An exact retry of the same nonce and bytes is idempotent; a different response under that nonce is replay/equivocation and holds.
2. **Observed source-state freshness:** the pinned source principal attests when and from which read transaction/head the underlying state was actually observed. Require `trusted_now - max_source_state_age <= source_observation.observed_at <= trusted_now + allowed_clock_skew`. A freshly signed wrapper or newly issued nonce around an old source observation still holds.
3. **Independently observed anchor freshness:** a separately pinned anchor principal answers the same nonce and signs both the time it attested the response (`attested_at`) and when it independently observed the latest anchor (`observed_at`), with `asserts_latest=true`. Require the response to meet the request expiry, the observation to meet the separate `max_anchor_observation_age` profile, and its `(account_id, source_id, epoch, seq, head_hash)` to equal the source checkpoint. A fresh wrapper containing a stale last-observation time or old signed backup/head, or an anchor that is ahead of/behind the source read, holds until both are re-read and agree.

The three limits are required trusted profile values; missing bounds fail closed. The `attested_at` field is only the source wrapper's signing time and cannot substitute for source-state or anchor-observation time. Nonce freshness prevents replay of a response; it does not prove that the source or anchor returned its latest state. Historical receipt verification is a separate mode and does not assert current freshness.

- Each source checkpoint has `(source_id, account_id, epoch, seq, prev_hash, head_hash)`. `seq` is contiguous within an epoch. The source attestation signs the artifact digest and checkpoint. The trusted registry pins the initial epoch and expected external head.
- A newer sequence may extend the prior hash. Same `(source_id, account_id, epoch, seq)` with the same hash is an idempotent replay; the same key with a different hash is equivocation and holds. A sequence gap, rollback, unknown epoch, unexpected parent, or expired source attestation holds.
- Epoch reset or key change is not inferred. Until a reviewed rotation/reset protocol is implemented, require operator rebootstrap and preserve the old epoch as immutable history. Never accept a reset merely because a file or database was replaced.
- A hash chain alone does not detect removal of a valid suffix. `COMPLETE_AUTHENTICATED` requires a latest head that matches an independently protected checkpoint (for example, a separately backed-up signed head). Without that proof, mark the source `INTEGRITY_ONLY` and do not use it for an operative briefing.
- Read related receiver fields from one SQLite read snapshot, or bind each response to the same signed `(epoch, seq, head_hash)` and verify before/after heads match. Current `/snapshot` and `/policy` are separate endpoints; do not claim an atomic vector by joining them without this check.
- All three freshness checks use a trusted local clock and separate source/anchor/challenge profile bounds. A missing, stale, future-dated beyond allowed skew, or incomparable clock yields hold. Freshness does not substitute for completeness or signature verification.

### 5. Completeness, order, and source scope

An attestation declares exactly one of `complete`, `partial`, or `unknown` and a `complete_through` checkpoint. Only `complete` at the attested head can support an operative briefing. Empty data is valid only when the trusted source explicitly attests complete coverage; an absent source or empty response without coverage is not an empty state.

Order evidence follows source sequence, not timestamp sort order. Within one receiver ledger:

- Verify the full event chain, projection replay, policy revision, revocation flag, and every order row; pin the externally expected head.
- Rebuild active policy from the verified parent and activation history. Require the retained original activation proof (or a separately designed, pinned receiver attestation that binds exact scope and proof digest). Current ledger rows alone do not satisfy this requirement for changed drafts.
- Export only receiver-defined statuses. In the current core, `held` means step-up is pending, `filled` requires the approval/fill events, and `cancelled` is final for that row. The in-memory approval challenge is not durable state. Do not create a `pending`/`accepted` state by interpreting chat or a memory summary.
- Apply revocation as a deny overlay: any authenticated revocation, local durable revoke, or inactive issuer observation makes the authority unavailable. Missing or contradictory revocation observations also hold; do not let one “active” source erase a revocation from another source.

For owner duties, require a separately pinned duty source, complete checkpoint, unique IDs, due/status fields, and proof-backed closure. A chat promise can create a review item under the Memory policy, but it cannot close a duty or widen signed trading authority. Until the duty source is identified and authenticated, the full operative briefing is unavailable.

### 6. Conflict and hold semantics

Return one typed `HOLD_UNAVAILABLE` result with a stable reason code and a receipt over the attempted source vector. Return **no partial signed policy, no inferred active scope, no success receipt, and no text-derived authority** when any required item is missing or fails:

- owner or source signature; pinned principal/source/account mapping; version; original artifact digest;
- account, parent, ledger, action-receipt, epoch, or checkpoint binding;
- source freshness, sequence continuity, expected head, or completeness;
- active-policy proof/revision agreement, receiver replay/integrity, or revocation status;
- required duty state or complete receiver lifecycle state;
- deterministic briefing budget/preflight.

Two valid but incompatible active policies, repeated source sequence with different content, parent/ledger mismatch, an unresolved source disagreement, or an unknown receiver status is a conflict and holds. A policy conflict is never resolved by “newest timestamp” alone. Graph and lexical retrieval may locate candidate evidence but cannot vote, break ties, create an activation, or change the hold result.

### Action boundary: a briefing is not authorization

A successful Memory briefing is a read-time observation, not a grant to act later. Before any downstream action, a separate action-boundary check must obtain a new nonce-bound request, re-read the required source state, independently observe the latest anchor, and re-evaluate the same action identity under the then-current active policy, revocation state, receiver head, and required duties. If any source changed, became stale, was revoked, disagrees with the briefing, or cannot be rechecked, return hold and require a new briefing/review. Never reuse the old receipt as current authority.

This is only a contract requirement; this round implements no action-boundary API or action. The receiver/gateway remains the final effect gate and must make its own current policy/ledger checks atomically at commit time.

### 7. Memory receipt, restart, and migration rules

Keep three identities separate:

- **Immutable checkpoint identity:** `(account_id, source_kind, source_id, principal_id, epoch, seq, head_hash)`. Its immutable content includes the exact artifact hash, owner-verified payload hash (if any), coverage, and state hash. The same checkpoint key with any different content is equivocation/conflict and holds. Request ID and nonce are not part of this identity, so one source state can support multiple reads.
- **Per-request receipt identity:** `(account_id, request_id, nonce, action_identity_sha256, ordered checkpoint identities, source_observation, anchor_observation)`, plus the decision result, exact briefing version/hash/bytes, and local Memory watermark. Each new nonce-bound request gets a distinct receipt even when all sources are at the same checkpoint.
- **Delivery observation identity:** a separate record of exact bytes observed by the reader/transport. Rendering or source freshness alone does not prove delivery.

For a retry using the same still-valid nonce, exact identical response bytes return the original receipt ID and bytes idempotently; a different response for that nonce holds. If the challenge expired, issue a new nonce and create a new per-request receipt. Do not append a duplicate immutable checkpoint merely because a new request wrapper or delivery receipt exists.

Historical replay verifies the stored signatures, source/anchor observations as they were attested, local chain, checkpoint vector, and exact briefing bytes, then returns the old evidence labeled `HISTORICAL_ONLY`. It does not re-run present-time freshness as if the old request were new, but it also cannot return current `READY`, satisfy a new nonce, or authorize an action. This permits exact historical reconstruction while preventing stale evidence from being reused as current state.

1. Append exact original artifacts and verified source attestations to an immutable, hash-chained Memory history. Record protocol/verifier versions, full hashes, configured principal/source/account, source checkpoint vector, `effective`/`published`/`learned` clocks, and request/action identity. Keep signatures and raw payload bytes retrievable.
2. Make typed policy, duty, receiver, and ranking views rebuildable from that history. A derived view is not a new authority event. A ranker/graph/summary version remains retrieval metadata only.
3. Build the target store beside the old store in a new schema version. Do not rewrite old event bytes, reuse short IDs as global keys, mutate the source ledger, or create a second writer. Migration is idempotent on exact `(account_id, source_kind, source_id, principal_id, epoch, seq, head_hash, artifact_sha256)`; conflicting duplicates hold. Preserve per-request and delivery receipts separately from checkpoint deduplication.
4. Before cutover, verify both immutable chains, the externally anchored source heads, every signature, every projection replay, and exact same-fixture decision frames. Reopen the new store in a clean process and reproduce byte-identical briefings and receipt watermarks. A forced compaction test is later work; it is not evidence supplied by this document.
5. Retain the old store and source files read-only through the observation window. Rollback disables the new reader and returns `HOLD_UNAVAILABLE` for authority-dependent briefings; it does not fall back to stale text, an unverified summary, or an older active policy. Rebuild a damaged projection from immutable events. If immutable evidence or the anchored head is unavailable, stop and restore from backup rather than silently truncating/reinitializing.

The local Memory transaction watermark is not an atomic distributed transaction across Python policy, receiver ledger, issuer/revocation, and duty sources. Receipts must preserve the vector and state exactly what was observed; they must not claim a single global source instant.

## Independent synthetic review vectors

Each negative vector starts from the same fully valid synthetic baseline and changes **one** condition. Vectors are proposed tests; none were run in this docs-only round. Every negative should assert hold/unavailable, no partial authority bytes, no success/delivery receipt, and no write to any source.

| ID | Positive or single-condition case | Expected result |
| --- | --- | --- |
| P1 | Valid unexpired Python mandate; signature verifies under the pinned owner key; explicit trusted account registration; complete fresh revocation snapshot says active. | Parent terms may be projected, with source and verifier versions recorded. |
| P2 | Valid TypeScript ledger at the pinned parent/ledger/account and expected externally anchored head; no orders; complete duty/receiver/revocation snapshots. | Empty complete state is accepted and typed. |
| P3 | Valid owner-signed draft activation for the current parent, ledger, purpose, and revision; original proof retained; child is within parent limits. | Active scope is the verified child from the activation sequence. |
| P4 | Receiver has a `held` order and a current snapshot with valid chain and head. | Briefing preserves held/unfilled; after restart it says approval must be reissued, not filled. |
| P5 | Exact source checkpoint is replayed after restart with identical epoch, sequence, head, and artifact hash. | Idempotent replay; no duplicate source event or changed receipt. |
| P6 | Two fresh nonce-bound requests read the same source and anchor head, with the same complete artifact. | Both are accepted as separate requests with distinct receipt IDs/nonces and the same immutable checkpoint identity; ingest the checkpoint once, retain both receipts. |
| P7 | Replay an authentic old receipt after its source and anchor observations exceed today's freshness limits. | Reproduce the exact historical briefing bytes and watermark as `HISTORICAL_ONLY`; do not satisfy current freshness or action-boundary checks. |
| N1 | Replace owner signature and `signerPublicKey` with a valid alternate-key signature, leaving the configured owner pin unchanged. | Hold: unpinned principal. |
| N2 | Advance decision time to exactly `expiresAt`. | Hold: expired (`now >= expiresAt`). |
| N3 | Remove the authenticated revocation snapshot or make it stale while policy and receiver remain unchanged. | Hold: revocation state unknown/stale. |
| N4 | Change only receiver attestation `account_id` to another configured account. | Hold: scope mismatch. |
| N5 | Change only one source's `source_id` or `principal_id`. | Hold: unpinned source/principal. |
| N6 | Change only the request/action digest on one source attestation. | Hold: decision-frame mismatch; no policy fragment. |
| N7 | Replay the same source epoch/sequence with a different artifact hash. | Hold: source equivocation. |
| N8 | Decrease sequence or skip one sequence within an epoch. | Hold: rollback or gap. |
| N9 | Delete the latest valid receiver event suffix while its external expected head remains unchanged. | Hold: truncated source; local shorter chain is insufficient. |
| N10 | Corrupt one event hash or change one order row without a matching event. | Hold: receiver replay/integrity failure. |
| N11 | Change active scope metadata but omit/mismatch the linked signed activation proof. | Hold: active state cannot be derived from parent signature alone. |
| N12 | Report `filled` while the verified receiver lifecycle remains `held`, or add a fill with no approval/fill event. | Hold; never show a fill. A separate valid held snapshot remains held/unfilled. |
| N13 | Mark duty coverage partial or unknown while leaving its items unchanged. | Hold: operative duty state incomplete. |
| N14 | Add a backdated policy/source artifact only after decision watermark W, then query the historical receipt at W. | Historical bytes/order/ranking remain unchanged; only a new current view may consider the later learned artifact. |
| N15 | Supply an unknown signature/envelope version or unsigned extra policy field. | Hold: unsupported proof format; do not canonicalize, strip, or re-sign. |
| N16 | Issue a fresh wrapper with a valid nonce and current `attested_at`, but set `source_observation.observed_at` older than `max_source_state_age`. | Hold: request/wrapper freshness cannot refresh stale underlying source state. |
| N17 | Issue a fresh wrapper with the current nonce, but the independently signed anchor observation is older than `max_anchor_observation_age`. | Hold: anchor is stale; request a new independent anchor observation. |
| N18 | Return byte-identical source package at an older signed head while the fresh anchor reports a later sequence/head. | Hold: source snapshot is behind the independently observed latest anchor, even though package bytes match. |
| N19 | Keep `(account, source, principal, epoch, seq, head)` identical but change the state/artifact hash or completeness assertion. | Hold: same immutable checkpoint identity has conflicting content. |
| N20 | After a ready briefing, change the source head before the action-boundary recheck. | Hold the old briefing at the boundary; refresh the complete source vector and briefing before any downstream action. |
| N21 | After a ready briefing, revoke the policy before the action-boundary recheck. | Hold immediately; old receipt cannot authorize later action. |

The same fixture, request, source bytes, and scoring must be used for each adapter/migration variant. Graph edges and summaries stay outside this authority oracle.

## Rollout and rollback gates

1. **Review gate:** Bud and an independent reviewer approve the identity, timestamp, proof-retention, checkpoint, and revocation rules; resolve open questions below before implementation.
2. **Offline gate:** implement only synthetic source readers first. All positive vectors must reproduce exact signed/source hashes after restart; every single-negative vector must hold; **zero false-ready outcomes** is the acceptance bar. Exercise both schema migration and recovery from a projection rebuild.
3. **Read-only paper shadow:** after the offline gate, run against a dedicated paper fixture/source only. Do not write to receiver or issuer state, call a broker, or change policy. Compare adapter view with receiver verification and record every mismatch.
4. **Briefing-only gate:** enable a read-only briefing only after complete source vectors, deterministic budget behavior, and independent source attribution are verified. It never calls the receiver's proposal/approval endpoint and never makes an order.
5. **Rollback:** any false-ready, key/source/account change, stale or incomplete source, head regression, unknown version, replay divergence, or unanchored snapshot disables the new reader immediately. Return hold/unavailable; retain both immutable source and Memory histories. No automatic key rotation, data truncation, or fallback to lexical/graph/summary authority.

## Open decisions before implementation

1. Which trusted registry establishes `account_id -> owner principal -> receiver ledgerId`, and how is that registration authenticated without modifying the existing Python mandate signature?
2. Who owns the receiver snapshot-attestation key, where is it held, and what independent mechanism anchors the latest `(epoch, seq, head_hash)` outside the SQLite file?
3. Will receiver activation events retain the exact signed proof and resulting scope, or will the receiver issue a separate signed snapshot attestation? The present event schema cannot independently prove an activated child after restart.
4. Which revocation source is authoritative: local `revoked_seq`, the configured JSON list, or issuer/R5 active state? Define freshness, ordering, outage, and the rule when these disagree. The safe default is that any revoked signal wins and any unknown required signal holds.
5. What is the durable, authenticated owner-duty source? The inspected Memory proposal does not define one.
6. What clock/source supplies signed publication time and effective start for old parent mandates? Existing `expiresAt` only gives an upper bound; event `seq` is order, not wall time.
7. What explicit procedure will authorize key rotation and epoch reset? Until decided, hold on changed pins and require reviewed rebootstrap.
8. Can the adapter take one consistent read snapshot from the receiver without expanding or authenticating the current split `/snapshot` and `/policy` routes?
9. How should the receiver's `held` state and ephemeral approval challenge be worded in the briefing after restart? Keep it unfilled until the ledger records the approval/fill.
10. Is the proposed JCS source-attestation envelope and nonce/anchor response shape acceptable as a production wire format? It is a design candidate only; freeze neither codec nor source protocol until compatibility and key ownership are reviewed.
11. What exact owner-approved activation protocol should the reader verify, and how will exact activation proof bytes and active scope be retained? Do not define a migration bridge or activate policy from the Memory adapter.

**Next implementation step if approved:** write the smallest offline contract harness for signed per-source attestations and externally anchored checkpoints, including the independent vectors above. Then add a read-only receiver snapshot interface that retains verifiable activation proof and binds account-to-ledger. Do not wire gateway, OpenCode, compaction, or graph authority until both stages pass independent review.
