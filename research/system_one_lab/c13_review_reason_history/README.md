# C13 | One question answered; the held proposal stays held

The North Gallery C09/C10 report is **not** this case. This example opens a fresh, synthetic desk review on an actual, frozen paper receiver order (`paper-40`, tenant DEMO, book A). Two questions matter: what quantity the receiver recorded and whether the requesting actor had authority for this specific proposal.

The desk first gets a more reassuring **opinion**. The real triage routine lowers its ordering key from 300 to 20, but neither question is answered. These are deliberately stubbed opinions supplied to the native routine, not model measurements, portfolio losses or an ordinal rank among actual cases. Then an evidence receipt matching the proposal and its revision is rechecked against the actual joined receiver row and event: both say **40 units**. Stop asking about quantity. **Next:** the mandate reviewer needs evidence of this actor's delegation for that exact proposal. The native row is still **HELD**, no grant to release cash or place an order was created, and nobody was notified.

## Operator
From this directory:
```sh
../../../.venv/bin/python -B history.py --stage 2  # lower priority, both questions open
../../../.venv/bin/python -B history.py --stage 3  # same history + one question answered
../../../.venv/bin/python -B -m unittest -v test_history
```
[Actual stage 3 output](observed.json), SHA‑256 `9b3fbdb9b14a1270c1b11f8b381a505db632aac2e078e1c188a42b68bcb006a8`. Code, input and output pins in [MANIFEST.sha256](MANIFEST.sha256). Receipt failures use equal-shape but wrong proposal, revision, book, quantity or named question and a low-priority advisory offered as evidence. No fixtures are rewritten by the tests.

## What is evidence?
* [Independent witness](../../order_engine/independent_acceptance_v1/witness.py) opens the existing native paper DB with `mode=ro&immutable=1`; its result must reproduce [the pinned capture](../../order_engine/independent_acceptance_v1/NATIVE_WITNESS_AFTER.json). Scope comes from the existing pinned paper scope for this DB. The source records **held**, not why it was held, actor authority, dispatch, venue outcome, finality, or release. We do not misrepresent the desk's synthetic questions as historical native reasons.
* [The review request](../../../python/orderguard_review/requests.py) and its [native triage](../../../python/orderguard_review/triage.py) rank work and return advisory reasons; they cannot resolve reviewer questions or release a hold. We use the actual `TriageRequest`, `order_dict`, `triage(..., decisions=PaperOpinion)`, and `apply_advice` locally. The wrapper does not offer isolation via injected decisions, so we deliberately do **not** call its default model route. This desk's question history sits outside it.
* The local quantity receipt binds the exact receiver order ID, human-readable client order ID, tenant/book/mandate, native action content hash (our proposed-version binding, **not** a native revision number), desk-case revision, reason, journal sequence and externally pinned witness digest. Its claim is reproduced from both native rows; it isn't trusted merely because a JSON file asserts it. The fixture is not an authenticated issuer or distributed event registry.
* This read model accepts only evidence for the **quantity** question; it deliberately offers no way to resolve the mandate question, place an order, contact anyone or release a hold. Stage selection is a reproducible paper sequence, not clock or production workflow history.
