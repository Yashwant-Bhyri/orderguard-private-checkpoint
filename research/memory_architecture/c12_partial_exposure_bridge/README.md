# Thirty-nine filled, one cancelled: can the shared budget be spent again?

**No recoverable headroom figure is available.** The native receiver's frozen paper ledger has the original 40-unit order HELD at head 1; its actual [read projection](../../../receiver/core/paper-v2-shadow.ts) reports **40,000 USD cents ($400)** reserved for that row. This is a read of the native held status and original notional, not a separate escrow settlement receipt or an assertion about a later live book.

The [existing inspected lifecycle adapter](../w1_paper_order_lifecycle/inspect_order.py) attaches fictional operational observations to that same original **for display**. Before projection, it verifies the selected tenant/book/mandate, exact client and native order IDs, canonical action and creation-event SHA, and the tape's explicitly enrolled receiver and order incarnation. Its venue execution and settlement are unknown. Reopening the same immutable native snapshot alongside each tape cut gives:

| Fictional tape knowledge cut | Units executed / explicitly cancelled / unclassified | Native local hold | Free to spend |
|---|---|---:|---|
| 4: partial | 39 / unknown / 1 | $400 | unknown |
| 7: cancellation confirmed | 39 / 1 / 0 | $400 | unknown |
| 8: E2 revised from 19 to 18 | 38 / 1 / 1 | $400 | unknown |
| 9: conflicting E1 | unknown / 1 / unknown | $400 | unknown |

Even at cut 7, zero *unclassified units* does not establish zero *reserved dollars*. At cut 8 we do not silently reuse that cut-7 state. A request to read the same tape as a different generation withholds the execution observation; the separately identified local order remains readable.

**Why the C12 escrow cannot fill the gap:** the actual [C12 enrolled native-state replay](../c12_pending_exposure_view/view.py) includes another 40-unit original, stream `paper-stream/shared/inc-001`, order `O2`, key `original/O2`, reservation `firm/A/blue#1:O2`, domain `firm/A/blue`, with **$40** at that cut. It has neither the receiver order `og_b5a44ed73b365a23`/key `paper-40` nor its action or creation binding. The publisher's `sim-order/1` isn't an Autonomy reservation generation. Same symbol, units, book-like labels or “held” terminology cannot join them; the $40 and $400 must never be combined. The [native Autonomy state types](../../../python/orderguard_autonomy/state.py) identify an escrow reservation by order, reservation ID and domain. Its [owner's transitions and settlement](../../../python/orderguard_autonomy/admission.py) change economic state; this reader invokes none of them. The separate SDK unknown-outcome path likewise cannot establish a fill or reconstruct an original ACK. We did not edit the SDK.

**Smallest missing data gate:** the reservation owner must commit a verifiable relationship from **(scope + original intent/action + receiver order incarnation)** to **(risk domain + reservation ID/generation)**. To change dollars, need the owner's applied-once, versioned settlement/reconciliation record for the specific execution/cancel revision, currency, new authoritative residual and commit frontier. To calculate *available shared capacity*, separately need the authoritative aggregate cap and every contributing obligation at a compatible cut. No member of that bundle can be replaced by `(quantity − fills) × price`, and a sidecar read can never authorize a new reservation.

Run `../../../.venv/bin/python -B readback.py --case corrected`, add `--json` for exact stable references and byte offsets. [Corrected readback](corrected.json) · [four knowledge cuts and wrong-generation control](controls.json). The operator calls the prior readers fresh rather than reimplementing their arithmetic. `../../../.venv/bin/python -B check.py` verifies read-only, network-denied processes and unchanged snapshot/tape/C12 bytes. This is a bounded local paper example, not a synchronized cross-system snapshot or real money action.
