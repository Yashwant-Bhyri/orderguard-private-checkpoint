# Pre-approval did not survive a late paper mandate revocation

The signed precheck allowed 40 SYN on A. The synthetic issuer reported active. The matching native receiver then crossed its deliberately instrumented **approval-before-commit** stage, applied the native revocation and returned `denied / mandate_revoked` to the SDK. In that disposable local ledger the only event at the cut was the revocation, and no order or held reservation was recorded. It was not an exchange rejection.

**The reply and the ledger answer different questions.** With the saved native call evidence, the exact local refusal can be attributed to the original request. Under OS denial of file reads from that receipt, a new read-only process could still show the revocation and absence of a local order/reservation. It could **not** establish the original reply or authorize a retry. The local receiver does not write a distinct per-order denial row for this path.

Two controls are deliberately distinct: the **same signed parent policy in a different, unrevoked receiver incarnation** produced a 40-unit paper fill at $10. An **unrelated signed parent** had a prior recorded local paper fill; the unrelated file's bytes before and after A were identical. Nothing tested submission of another order to that unrelated parent after A's revocation. The creation and checking of two signed parents here is fixture-local; the issuer-liveness response is a double.

**Technique:** A process observer forwards the exact scoped proposal to the three frozen native actor entry points (one deliver invocation per arm), compares it at entry with the committed caller envelope/native genesis, and captures the actual local return and named fault site. An independent closed SQLite reader checks mandate, revocation sequence, order rows, event types and file hashes. The controls and OS-enforced ledger-only reader are checked separately. No new service, external broker, venue acknowledgment, owner delivery or production scope is tested. This is a controlled deterministic ordering, not a proof for asynchronous issuer revocations across processes or shared accounts.

[Predeclared outcome](expected.md) · [Frozen compact witness](witness.json), SHA-256 `cc4aa8659c161fb828d07f5d2e8d0f0bbbd6129aa4aa168d0b2a4820396d600e`.

On macOS, with existing local project dependencies, run from the repository root:
```sh
.venv/bin/python -B research/order_engine/paper_revocation_acceptance_v1/accept.py
```
This creates three fresh isolated paper ledgers in temporary storage, denies network, and denies writes during fresh reads; only the serialized evidence is printed. New keys/receivers and physical hashes will differ. Do not replace the retained capture with a rerun.
