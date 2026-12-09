# Applying a signed comparison is not changing a rule

**Question:** “Does 3,000 fit on top of 7,000 under the signed 10,000 cap?” For tenant TA and book RED the answer is yes, exactly at the limit, **in the synthetic fixture's units**. The reviewer need not demonstrate administrator privileges merely to read and compare signed numbers. **Different question:** “Can the same requester raise the cap to 12,000?” The existing verifier rejects the asserted new cap using the *unchanged signed bytes*. No right to amend, place an order or release funds follows from the first answer.

## Operator
From this directory:
```sh
python3 -B card.py --operation contrast
python3 -B -m unittest -v test_card
shasum -a 256 -c MANIFEST.sha256
```
Data, verifier path/hash, existing public key fingerprint and source document hash are in [the observed pair](observed.json) (SHA‑256 `315b8f44e7a513123c455fb3e7064a3f11c77e735a74a64651910e6851a79f56`). Both cards use the same actor label, proposed symbol/side and hypothetical paper time. They explicitly distinguish:
1. What the test issuer actually signed: a detached, no-effects fixture purpose, exact cap/opening, tape digest and tenant/book.
2. Which requested operation and numerical comparison are supported. The amendment check submits **only a proposed value to the detached verifier**, not a replacement document or a proposed action to the product.
3. Unanswered authority questions: the envelope has no actor grant, human owner identity, per-symbol/per-side rights, validity interval or revocation field. A hypothetical requester called “owner” does not introduce such evidence. If the book changes, even this narrow comparison is refused. Crypto verifies fixture bytes; it does not identify the hypothetical actor or make the fixture a trading mandate.

## Which verifier?
This [existing fixture verifier](../../memory_architecture/w1_harness_acceptance/signed_preflight/check.py) verifies a detached signature over the actual [paper cap](../../memory_architecture/w1_harness_acceptance/signed_preflight/mandate.json) using OpenSSL and its independently pinned P‑256 public key. It checks tenant/book, cap/opening and the original input tape digest. Only the public envelope, detached signature, public PEM, **input-only** capacity tape and verifier are read; no keys are created, no private keys, labels, seven-case data or brokerage service are accessed. Its own OpenSSL helper uses temporary local copies of public verification bytes.

The [actual runtime Ed25519 Mandate.verify](../../../python/orderguard_guard/gate.py) and [receiver SignedPaperPolicy.authorization](../../../receiver/core/paper-policy.ts) are **different**. The former verifies a signature plus expiration/revocation; the latter requires a pinned owner's action-specific, revision-bound signed proof for a policy action. We did **not** execute either on this incompatible test envelope, invoke a signed parent, replay a candidate, or infer a production actor authorization. An actual runtime actor/operation permission card will require an already signed compatible fixture and independent key, caller identity and current settings/mandate evidence. This demonstration resolves the apply-versus-amend distinction without inventing those missing inputs.
