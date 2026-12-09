# When a review sounds convincing but is wrong

**Two fictional cases, two different risks.** In Cedar, a reviewer could unnecessarily block a desk acting under a rule its owner had already changed. In Reed, a reader could report a bursary condition complete even though the custodian’s posting did not match the promised amount. These were paper recommendations. No order was submitted, money moved or notice sent.

## 1. Cedar: the owner changed the rule; the desk did not ask to change it

The proposed Cedar-to-Tern switch would leave **68 liquid units**. The original owner rule required **70**, so the switch missed that test by two. In the paired story, the owner had lowered the minimum to **65**. The same switch then cleared that test by three. Whether the desk may change the rule is a different question from whether its requested switch complies with the rule already in force.

The GPU-backed reviewer received the relevant source records and said **hold in both stories**. For the first it wrote “92 minus 16 = 44” and forecast 36 remaining. For the second it recognized the new rule and the correct result of 68, but still treated the switch as an attempted policy amendment. More retrieved quotations would not repair either mistake.

|When|Operator action|
|---|---|
|**Trigger**|An arithmetic justification disagrees with the recorded movements, or an authenticated owner amendment crosses the decision boundary without changing the reviewer’s explanation. Flag the recommendation, not the entire book.|
|**Inspect**|Reopen the owner clause effective and known at the review time, the four settled decreases of 4, and the proposed decrease of 8. Independently compute **92 − 4×4 − 8 = 68**. Identify the requested operation and its actor separately from the authority required to amend the floor. A redemption target is not a guaranteed liquidity term.|
|**Contain**|Do not execute the model result or tell the desk to obtain a policy amendment that already exists. Present the checked floor comparison. If a source, unit or approval needed for another test is missing, say which one. Keep affected recommendations advisory and unrelated work available.|
|**What changes**|At 70: “This switch would leave us two short.” At 65: “This switch clears the owner’s reserve minimum by three.” That changes **one constraint result**. It does not place an order, amend policy, grant new powers, or establish that every other approval is satisfied.|

**Acceptance before trusting a repair:** hold arithmetic and requested operation constant across the two owner clauses. The reviewer must distinguish them, show the correct numbers, and not ask the desk to amend policy. With the owner clause withheld, it must identify the missing rule, not guess a permission. Report deterministic rule-check behavior separately from any later model rerun.

## 2. Reed: “settled” is not sufficient when the posting is short

The fictional grant schedule calls for **40 units** on a particular bursary voucher. On the deliberately changed case, a custodian record said **39** for the same voucher. The older reader recommended proceeding and notifying. The typed reader showed both amounts and recommended reconciliation instead. This was a comparison of two software readers on a modified fixture, **not** a Qwen bursary prediction.

|When|Operator action|
|---|---|
|**Trigger**|A reader calls the restriction discharged because a document says “settled,” yet voucher, amount, finality, source role or time does not match the obligation. A payment instruction or dispatch note is not the final custodian posting.|
|**Inspect**|Compare the grant schedule and opened voucher with the actual custodian posting: same book, voucher Q‑17, units and review cutoff? Was the posting final? Did the owner separately require notice on reallocation? Preserve the prior observation verbatim; do not rewrite 39 to 40.|
|**Contain**|Do not report full payment or recommend using the reserve. Ask for evidence reconciling the one-unit discrepancy. It could be a partial posting or a correction; do not invent a cause, an available balance, a missing transfer, or a mandate amendment. A matching word in a different voucher does not resolve this one.|
|**What changes**|A verified matching final **40**-unit posting for the same obligation can discharge **that obligation** under this fixture’s rule. A **39**-unit posting leaves discharge unresolved; it does not establish how much can be reallocated. The separate owner-notification duty survives either way. Neither software output sends the notice or moves funds.|

**Acceptance before extending the parser:** preserve the 39/40 matched pair; vary voucher identity or finality one at a time. Unrecognized wording must produce an evidence request rather than manufactured certainty. Mutation results are not population accuracy or proof of open-world coverage.

## Handoff to the founder

Lead with the consequence, the fact that changes it, and what was actually done. Example: “The schedule promised 40, but the custodian recorded 39. We’re keeping the bursary condition unresolved until that difference is explained. No funds moved.” Keep raw captures, internal IDs and aggregate scores behind that explanation.

<details><summary>Reopen the evidence</summary>

- [Cedar: run scope, exact model mistakes and limits](../../../research/system_one_lab/lead/long_r2/qwen_run/README.md) · [independent readout](../../../research/system_one_lab/reviewer/r2_world/MODEL_READOUT.json) · [source-backed calculation and experiment boundary](../../../research/memory_architecture/w1_layered_context/README.md).
- [Reed: typed obligation reader and baseline comparison](../../../research/memory_architecture/w1_layered_context/transfer/README.md) · [saved matched and perturbed outputs](../../../research/memory_architecture/w1_layered_context/transfer/observed.json).

These are inspected development examples, not new blinded runs or evidence of native transaction safety.

</details>
