# Stock signed paper held-review identity

This is an opt-in L8 paper-only workflow. It records the identity of the original held event, not an approval, fill, delivery, release, retry decision, current authority, or a Memory read. The stable ID is random at the native event commit. It is not a duty ID, order ID, ticker, or database path. A hold returned by ordinary non-enrolled Bridge startup does not have this review ID.

## Writer and reader

1. Start the stock Bridge with a separately signed paper mandate, explicit persistent ledger, and dedicated source signing key. The trusted host owns the flags, files and independently retained pins; the model must not supply any of them. The enrollment is a flat JSON object:
   - Create: `mode="create"`, `tenantId`, `bookId`, `signingKeyFile` (absolute path or relative to enrollment JSON). The target ledger must not already exist.
   - Resume: the same tenant, book and source key with `mode="resume"` plus `ledgerId` and `minimumHead="SEQ:HASH"` from the prior enrollment and a separately retained native observation. Resume requires a stopped writer and closed checkpoint without locks or SQLite sidecars. The source key is a distinct Ed25519 PKCS8 PEM and is never included in a witness.
2. Start `node receiver/bridge/serve.mjs --mandate MANDATE --pub OWNER_PUB --ledger LEDGER --paper-review-source ENROLLMENT_JSON`. On its ordinary `/propose` path a legitimate paper step-up hold adds `reviewId` to the response, with `ledgerEffect:false`. L8 signs and persists it inside the same transaction as the held event and order. A duplicate of the same still-held proposal reuses the ID. The Bridge does not create approvals.
3. Read with the writer stopped from a closed checkpoint. The reader separately needs the enrolled public source key (Ed25519 SPKI PEM), a trusted flat scope file containing `tenantId,bookId,ledgerId,parentId,mandateId,sourceKeySha256` (SHA-256 of the source key's SPKI DER), the persisted `reviewId`, and the **exact** observed native head from an independently retained ledger witness:

   ```sh
   node receiver/bridge/ledger-tool.mjs read-held-review \
     --ledger LEDGER --review-id REVIEW_ID --scope SCOPE_JSON \
     --source-pub SOURCE_PUB_PEM --expect-head SEQ:HASH
   ```

   A successful read returns `verified_historical_hold`, exact identity and event/head bindings, and `actionAuthority:false`. Failure returns `unavailable` with null identity, not a guessed match or proof of nonexistence. The signature covers the event identity and previous hash; the exact retained head independently binds the event hash and any later ledger history. The writer's `minimumHead` is a resume floor; the reader never confuses ancestry, fast delivery, or a self-reported head with exact equality. Do not use a live writer's file, and do not create or delete sidecars to force a read.

## Verify in disposable storage

`node --no-warnings --test receiver/test/paper-held-review-stock.test.mjs` generates fictional keys and two stock loopback Bridge books. It exercises a committed hold, cold restart, and offline reads, independently verifies the event hashes and signature, compares raw order/exposure state and file digests, and checks same-order-ID foreign book, wrong key/ID, stale and malformed head, and an open writer. Its pin lives outside the ledger and is retained across the cold restart. This is a small local proof for the producer-to-consumer handoff; it does not establish a joined Memory run, model receipt, live availability or tamper-proof witness custody.
