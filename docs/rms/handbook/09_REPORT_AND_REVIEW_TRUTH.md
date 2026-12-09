# Before you tell the owner an order filled

**Did the original order fill? Check the identified order, not the color of the draft review.** A checker can accept “I don’t know,” and it can find a real held order that isn’t the one your sentence names.

| What you have | What you can tell the owner | Operator step |
|---|---|---|
| **Available:** an identified paper record in this book, at this read, supports this fact | “The simulator recorded this request as filled.” This does not establish venue settlement, delivery of the original acknowledgment, or current buying power. | Match the original request and paper order, then cite the source, time and units. |
| **Unchecked:** receiver unreachable, missing order reference, or merely no contradiction in the wording | “I can’t verify the outcome from this read.” Do not replace absent quantities with zero, or say the request failed. | Keep the original ID. Recheck it read-only when the receiver is available; do not resubmit it. |
| **Contradicted:** an identified record for the **same** order, scope and relevant time conflicts with the draft | “The paper record shows this order is held, not filled.” A held *sibling* is not a contradiction. | Compare the ID in the draft and the cited evidence. If different or ambiguous, withdraw the finding and verify the intended order before sending the draft. |

**Two actual pre-send checks, neither sent:**

1. A simulated seven-unit paper order lost its reply. The first read returned no status, holdings or cash. The checker returned `ok` on the careful draft explaining this, using its **session fallback**. Later the same simulator reported seven SYN at $10; the checker again returned `ok`, now using the receiver. Only the second read supplied the economic facts. Even then the original acknowledgment was not recovered. [Both drafts and their sources](../../../research/order_engine/paper_public_journey_v1/observed.json).
2. In the captured **before-fix** two-order check, SYN buy `paper-A-71` was filled and SYN buy `paper-A-72` was held. “Order paper-A-71 for SYN filled” drew a material `revise` citing A-72. Reversing the list did not change it. The true “at least one SYN order filled” was also flagged; a held sibling can disprove “all” but cannot disprove “at least one.” [Named-order capture and controls](../../../research/order_engine/report_order_identity_v1/observed.json). This describes the captured version, not an assessment of a future patch.

**Safety boundary:** Review of draft wording cannot authorize an order, retry, release, or message, and cannot prove delivery. When status matters to an owner decision, attach the exact matching evidence or say which fact is missing.
