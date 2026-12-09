# Operator card: the mandate changed while an order was in flight

**Decision rule:** an earlier permission check does not authorize a later commit. If current authority or the receiver's exact scope cannot be confirmed, leave the original unresolved. Do not resend, lift the hold, release cash, or tell the owner a rejection was delivered.

### What should happen

1. The caller durably anchors the exact original and its receiver generation **before** the local handoff. A receiver evaluating that request may initially see an active paper mandate. This is not an enduring grant.
2. The scoped mandate changes after the first check but before the economic write. The receiver must recheck authority in the same transaction that would create the order. A revocation already recorded by this native actor wins. A global issuer revocation that never reached this actor is a different failure mode; a local flag check cannot establish propagation latency or cross-host ordering.
3. Keep three different questions separate:
   - **Which mandate changed?** A verified mandate-level revocation record in this receiver can answer that, subject to its scope, integrity and cutoff. It is not a new signed owner instruction or proof of external issuer identity.
   - **Did this particular order receive a denial?** A receiver's transient typed denial, if captured at the call boundary, shows a local decision. It is not an order-specific durable receipt. A closed, matched snapshot with no order establishes absence **there at that read**, not a durable rejection, a returned response, or no order anywhere else.
   - **Did a reply reach anyone?** A caller acknowledgment and an owner-channel delivery receipt are separate. A written draft, a missing row and a mandate event establish neither.
4. If the record or authority source is missing, the report should say what was unavailable, not “the mandate was revoked” or “the order failed.” A receiver custodian can help recover the exact closed snapshot or an order-specific receipt; an authenticated authority administrator can confirm current scope/generation. Only the relevant delivery-channel evidence can confirm the owner was told.

### Why the distinction exists

In the native [receiver](../../../receiver/core/receiver-core.ts), `propose` checks active authority, `commit` rechecks `revoked_seq` inside the write transaction, and `deny` returns a decision with no ledger effect. `revoke` appends a **mandate-level** event with no order ID; it does not append the denied request. Source review is a description of the code path, not evidence that a particular simulation reached it. An owner-signed or issuer-authenticated change of policy would require its own evidence. This is not a claim about a live venue, account balances or settlement.

### What the independent paper run actually established

[Witness](../paper_revocation_acceptance_v1/witness.json), SHA-256 `cc4aa8659c161fb828d07f5d2e8d0f0bbbd6129aa4aa168d0b2a4820396d600e`. The signed precheck allowed A's original. A **local liveness double** initially said active. At the native approval-before-commit boundary, the fixture applied a revocation. The local decision was `denied: mandate_revoked`; the SDK actually **received** it as `Reject`. The verified closed A ledger then contained one mandate-level revoke event, zero order rows and zero held cents. It contained **no durable per-order rejection record**. Neither an exchange rejection nor a message reaching the owner was observed.

| Information available to the operator | Defensible wording |
|---|---|
| Exact original, local receiver return, scoped closed ledger | “The paper receiver denied this request after its mandate was revoked. The SDK received that denial. No order or reservation was recorded at this cut.” |
| Same verified ledger, but saved call receipt deliberately unreadable | “This paper mandate was revoked. No order or reservation is recorded here for the original. I cannot establish what reply the caller received.” This is a **read-visibility** control; the original SDK did receive the denial, and the fixture did not lose it in transit. |
| No matched authority source or stale/mismatched receiver generation | “Current authority is unknown; do not retry.” Ask the appropriate issuer/custodian for an authenticated current scope and frontier. **This is the required fallback, not a third measured revocation arm:** the witness did not simulate an unreachable real issuer or distributed revocation propagation. |

The positive control used the same signed parent but a **different** receiver incarnation: without the revoke it recorded a local 40-unit paper fill at $10. A separate book B's **earlier** paper fill was byte-identical afterward. No new B order was sent after A was revoked. There is no cross-book capacity, remote timing or production post-revocation availability claim here.
