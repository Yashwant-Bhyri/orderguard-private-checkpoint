# OrderGuard readiness model

The founder's scale: **100 = fully functional MVP**, **150 = robust production grade**. The canonical scoring artifact for local Fieldnotes is [readiness.json](dashboard/readiness.json). Its 15 component rows correspond to the existing C02–C16 PRD digests. These are transparent planning weights, not a line-count, staff-usage score, delivery-date forecast, or release certification.

- Earn a component's weight in four equal steps: runnable isolated result; working product boundary; connected same-scope paper flow with independent clean and failure evidence; full declared MVP behavior in the intended environment. Design alone gets zero. A successful independent concern can raise a gate only when the entire gate is supported, not whenever another test/file is added.
- The extra 50 points are hardening qualification: recovery (10), capacity (10), external integration and release (12), safety/authority (8), independent eval quality (7), and operations (3). Report these credits separately before the declared MVP is complete. Working local safety prototypes do not by themselves earn production qualification.
- When updating a row, keep the original blocker visible unless evidence genuinely resolves it. Record one concrete new capability, evidence and remaining scope. Reweight only if the product scope has changed and explain why. Unrelated demos and repeat runs are not additional readiness. The UI rounds the rough score; the source tracks the earned steps.
- No live integration, funds movement, provider credentials, signed venue outcome or model performance is implied. Show physical GPU, accepted model output and independently scored result separately. Current zero-model and offline evidence can advance the relevant local steps only.

## From 53.75 to 57.00

Only C04 moved, from 6.5/13 to 9.75/13. An [independent run](../../research/order_engine/paper_same_receiver_acceptance_v1/witness.json) observed the exact paper intent on disk before the SDK’s single local send. The receiver recorded one HELD order and then lost the return. A fresh reader denied access to the receiver file preserved the original request but could not confirm the outcome. With the same ledger readable, a fresh reader confirmed the real local hold: 40 fictional units, $400 reserved, not filled. No second order or owner message was sent. The SDK exited normally after receiving an unconfirmed outcome; this is not evidence of an OS-killed sender, venue acknowledgment, or live trading.

Next: connect that held order to capacity accounting through late or corrected evidence, and verify stale authority cannot commit. C05 outcome recovery, C14 reporting, and production hardening have not gained points from this run.

## Revocation proof; score held at 57.00

A [separate independent paper run](../../research/order_engine/paper_revocation_acceptance_v1/witness.json) verified that a signed precheck accepted a request, but a mandate revocation before commitment stopped it with no order and no reservation. The direct local reply proves the refusal; a later ledger-only view cannot prove the reply. C02 stays at tier 2 until a concurrent test covers two distinct mandates under one explicitly enrolled, atomic owner budget. No production hardening points were earned.
