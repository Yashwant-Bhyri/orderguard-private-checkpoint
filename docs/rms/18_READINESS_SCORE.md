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

## From 57.00 to 59.50

C12 alone moved from 1.25/5 to 3.75/5. In an [independent paper race](../../research/order_engine/paper_shared_capacity_acceptance_v1/witness.json), two live callers under distinct signed mandates reached one owner budget with $20 already used. Their requests for $60 and $55 each fit alone but exceeded the $100 cap together. The authoritative ledger admitted $60 once, refused $55 and ended at $80. A new $65 request under an unrelated owner succeeded without changing the first owner’s budget. This proves the opted-in, single-host paper path; it does not prove current authority can be revoked inside that same transaction, cross-host behavior, live settlement, or production readiness. Other components and hardening remain unchanged.

## Original paper receipt verified; score remains 59.50

The [separate fresh-process witness](../../research/order_engine/paper_original_effect_observation_v1/witness.json) verified an original receipt for a 40-unit local paper fill, no original while a separate order was held, and a new 60-unit original after approval. An aborted insertion left no order or receipt event. Existing SDK/MCP read logic was exercised with actual local native snapshot outputs and a local read-only transport double; the default snapshot does not expose or prove the signature, and this was not a booted default bridge. C05 remains tier 2: linked correction and its effect on positions, capacity and owner statements are separate evidence gates.

## Owner-report verification made explicit; score remains 59.50

The actual public MCP result distinguishes a supported-in-scope draft from a contradiction or a draft that is not fully supported. The legacy lint field remains compatible, and no result authorizes sending. A [seven-case before/after witness](../../research/order_engine/paper_report_whole_claim_acceptance_v1/witness.json) covers a genuinely supported fill, mixed or unchecked corrections, foreign scope and unreadable source. No outbound behavior or correction economics changed.

## Exact Memory data observed after native compaction and restart

The [independent exact-read witness](../../research/memory_architecture/native_compaction_data_acceptance_v1/witness.json) distinguished the first ordinary callback (which requested the read), the next callback (which received the exact 289-byte envelope as tool output), and a fresh process replaying that result. The local research wrapper rechecked the requested historical source and refused a foreign scope before resume. This does not establish native ACL, fresh lookup at each request, intact signed trading authority, or model performance. The deterministic System One baseline now distinguishes what an order receipt does and does not prove on disclosed development turns; no model was benchmarked. No readiness points changed.

## Receiver-required reads and linked due lookup verified; 59.50 unchanged

The opt-in receiver-required mode withholds stale order facts on refusal or disconnect, preserving independent local duty reads. The stock endpoint still cannot prove which exact receiver and head served a successful snapshot. In a [linked paper due journey](../../research/order_engine/paper_due_after_receiver_gap_v1/observed.json), a genuine different receipt could not close a late review; the exact 60-unit original closed only that lookup and left the distinct notification duty open. Replaying changed nothing. This does not prove durable catch-up and acknowledgment during a real outage, a production clock, or any delivery. C09 remains 2.5/5.

## From 59.50 to 60.75

C09 moved from 2.50/5 to 3.75/5. In the [observed paper catch-up](../../research/order_engine/paper_due_catchup_observation_v1/witness.json), the process was stopped before the due time and a later process found one still-open review. The clock moved 25 simulated hours past the deadline; the process gap was real. Before acknowledgment, another restart offered the same occurrence. After a local acknowledgment, the next restart offered nothing, while both source duties stayed open. Separate readback verified the saved cuts. No operating-time scheduler, external delivery, fulfillment or production hardening was demonstrated.

## Temporal routing and provenance verification; 60.75 unchanged

On thirteen independent development turns, the deterministic temporal router improved from five to nine responsive answers and stopped three wrong or unselected source opens. It still asks unnecessarily on exact timestamp phrasing. A separate exact proof read retains the earlier $150 calculation and recomputes $192 under the new source; equal-looking evidence from an older version does not pass a fresh check. No model, public release, owner delivery or authorization was established.

## Review release and drift knowledge cuts verified; 60.75 unchanged

The [preferred paper approval readout](../../research/system_one_lab/lead/paper_review_release_handback_v1/native_recheck_v2_1/README.md) distinguishes a failed old challenge from a fresh exact owner approval, and a later lookup from a new submission. The synthetic review acknowledgment does not establish that a real supervisory concern closed; C13 stays tier 2. Separately, the [drift reader](../../research/order_engine/paper_drift_known_cut_v1/README.md) preserves the earlier recorded alert while explaining a recomputation under a later admitted signed amendment. Evidence still covers one history; C11 stays tier 1.

## From 60.75 to 62.00

C11 moved from 1.25/5 to 2.50/5. In [the independent development comparison](../../research/order_engine/paper_drift_independent_history_dev_v1/witness.json), the real cumulative monitor detected 11 of 12 planted changes; a rolling-eight comparator detected 8 of 12. Neither flagged its 12 matched clean histories. All three extra detections came from slow recurring changes. The monitor configuration was fixed; the comparator was calibrated on separate clean roots to the same alarm budget. This is directional synthetic evidence, not statistical superiority, production false-alarm assurance or authorization. A new signed-change world and the connected alert-to-review flow are still open. No production points.
