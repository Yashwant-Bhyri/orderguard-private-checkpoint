# Is this stopped paper image behind a retained cut?

A **behind** result means the selected image is an exact authenticated ancestor of a later image the operator independently retained. It does not mean the retained cut is current, tell which caller original filled, or authorize starting an older writer. **Unavailable** means the observer could not establish this relationship; no negative outcome is inferred.

| Report | Required evidence |
|---|---|
| `behind` (exit 0) | Exact SHA-256 and native head of each stopped image, matching enrolled paper scope/generation and signed historical hold, and the selected event hash at its sequence in the later verified native chain. |
| `matches_witnessed_cut` (exit 0) | Same enrolled anchor, exact head, and byte-identical digest at the independently pinned cut. This is not a currentness result. |
| `unavailable` (exit 3) | Missing or inconsistent pin, unusable/local live image, wrong source/ledger incarnation, missing ancestry, or any other failed prerequisite. |

## Operator inputs

The independently retained flat JSON witness has schema `og.paper.restore-image-witness/v1`. It contains the enrollment's exact `tenantId`, `bookId`, `ledgerId`, `parentId`, `mandateId`, and `sourceKeySha256`, plus:

- `anchorReviewId`: a stable scanned historical hold ID present in both images, not a ticker, matching name, order ID, or guessed review.
- `candidateImageSha256` and `retainedImageSha256`: SHA-256 of full closed images, not scope strings or ledger event-head hashes.
- `candidateHead` and `retainedHead`: exact observed native heads as `SEQ:HASH`.

Pass a separately trusted SHA-256 for this witness and the enrolled SPKI PEM source key. Do not make the witness by reading back a claim from the image being judged. Custody and witness collection are operator prerequisites, not capabilities this CLI certifies. Use closed checkpointed files without locks, WAL, SHM or journal sidecars. No writer is opened or started:

```sh
node research/paper_behind_status/check.mjs \
  --candidate OLD_IMAGE --retained WITNESSED_IMAGE \
  --manifest INDEPENDENT_WITNESS_JSON --manifest-sha256 WITNESS_SHA256 \
  --source-pub ENROLLED_SOURCE_PUBLIC_PEM
```

The stopped-image read opens immutable SQLite and checks file identities and hashes before and after verification. Rows or caller-order outcomes are not displayed. The 32 MiB image cap is for this research slice; unverified evidence must stay unavailable. There is no deploy, new default, retry/release, capacity estimate, or failover certification.

## Reproduce on the disposable stock path

```sh
node --no-warnings --test research/paper_behind_status/test_stock_behind.mjs
```

The test makes real stock loopback paper events: hold, stop, retain older image, restart only the original unadvanced active file, fill an unrelated synthetic order, stop. It independently reconstructs both chains from raw SQLite and witness bytes. A separate genuinely signed book uses the same labels, signing key, and deterministic order ID but a distinct ledger generation. Controls cover a date-only edit preserving the native event head, wrong/missing witness, wrong source key, foreign generation, reversal, and lock. No retained older image ever runs a writer. On macOS each stock setup child permits only localhost outbound and each checker child denies all network access; do not nest a sandbox around the test process. The test compares unchanged file bytes and native row states after each set of observations.
