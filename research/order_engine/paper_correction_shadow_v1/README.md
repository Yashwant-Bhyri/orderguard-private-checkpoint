# Did the source change its account of the fill?

**Yes in this disposable paper case, and no money moved.** The native receiver recorded an original for **16 units**. A new, separate, explicitly enrolled shadow report from that same local signing key proposed **15 units instead of 16**. The native receiver still shows 16. A separate 3-unit order was unchanged.

At the [earlier, fully pinned review cut](observed/views/before.json), there was no proposal in this occurrence's shadow inbox. At the [later cut](observed/views/later.json), the proposal named the exact original and requested an **absolute replacement**, not a subtraction of 15. The scripted report refers back to the original simulation time; it was reported three seconds later and observed by the review inbox four seconds after the original. These are explicitly simulated clocks. There is no basis to say that the earlier reviewer knew of it. No actual venue error was discovered; the discrepancy is the synthetic test stimulus. No corrected cash, booked fill, working amount, reserve or permission is inferred.

## Try the public, read-only path

From the checkout root (uses already installed Node/tsx). All three pins below are supplied by the operator **outside** the submitted proposal, not accepted from an agent's attachments.

```sh
D=research/order_engine/paper_correction_shadow_v1
export NODE_PATH="$PWD/../orderguard/node_modules" TSX_DISABLE_CACHE=1 NODE_NO_WARNINGS=1
ROOT=97d43d73aa1078e8c8dfd65b2581833bfcca17ae481c2fa5c582fc0cc380091d
ROLE=b44c75b149615f668f9c42802f30feb61fc0f2dd49677d7f1ca59f550b17aa6a
HEAD=2520e87c6bc97d968e442e5f984498a1aed303dcb6dedbed8c5dcb1b9836a6bb
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
  node "$D/verify.cjs" "$D/observed" later "$ROOT" "$ROLE" "$HEAD"
```

The source and root keys were generated in a new fixture. The phase-one archived 40/60-unit ledger isn't implicated. The new native database was closed **before** the test source signed the shadow report. Source and custodian private keys were never saved; anyone can independently verify the public material. The query-scoped custodian grant is independent of the native signer: having issued an original doesn't itself grant the shadow role.

* Native phase: use the actual [L8 original reader](../../../receiver/core/paper-execution-original.ts) with named order and material, pinned key/scope/incarnation and **exact native head**. Any later physical native head requires a new explicit review, not a quiet retarget. No existing product modules changed here.
* Shadow phase: the externally supplied **exact shadow head** pins a separately signed inbox prefix (hash, order and first observed time of each envelope); this is distinct from the native event head. An otherwise valid previously signed prefix is insufficient if it doesn't match the requested current head. Completeness is only for this enrolled finite simulation, not an unobserved or venue-wide stream. The two signers and trusted cut distributor belong to a single local fixture trust domain, not a real off-host custody deployment.
* Normal, [repeated](observed/views/repeat.json), [forked](observed/views/fork.json) and [same-ID/different-material](observed/views/same-id-conflict.json) inputs are separate alternatives. A repeat does not make a third revision. A fork has no winner. Wrong predecessor, authority, scope, epoch, or native/shadow head cannot produce a replacement. An invalid proposal after a separately verified authorized original may retain **that original only** in this internal proof; owner-facing views should not expose identity on unavailable/unauthorized requests. No claim that a nonexistent inbox item was denied.
* [Capture](capture.cjs) is the only fixture setup: no extra model or service, no SQL writer in the verifier. Re-run on a new path with `/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' node "$D/capture.cjs" "$(mktemp -d)/capture"` to get a different genuine original, signing generation and set of pins. Do not join runs. See [scope, DB hashes and alternate-case heads](observed/review-custody.json), [signed role](observed/role.json) and [contract](CONTRACT.md).
* **Promotion recommendation:** useful for reviewer investigation now; do not connect to risk or settlement. Legacy native/SDK positions and budget readers consume the original booked order quantities. A future native correction needs one first-party economic owner, an authenticated reason/input obligation, atomic generation and recomputation, and readiness of every dependent reader. This verifier neither supplies nor assumes those capabilities.
