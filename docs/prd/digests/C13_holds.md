# C13 digest: Holds and human review

Component: holds and human review. Covers the review lane, what holds and what releases them, ranking held orders by expected bad dollars, the decision adapter that can only add a hold, and when and how the system asks the owner.

Source ledger: `docs/prd/ledger/by_component/C13.md` (entries numbered [01] to [14] in the ledger's batches). Entries cite repository files as short paths. Those paths are the ledger's citations; the code and test claims below were not re-checked against the repository.

Labels used below: "measured" means a number from one of our own runs, with its conditions. "Claim" means a number or statement from outside research or from a design document that was not measured by us. "Atlas diagnostic" means output from the ChatGPT Atlas conversations. Those never ran a real model, so they are not measurements.

---

## 1. The problem

The component exists to prevent five failure families. The ledger gives each one a concrete case.

**A. Over-holding: the system gets stuck being careful.**
- Hold-everything fails the owner. In a scripted closed-loop stub (Atlas diagnostic, `A1/node_01.4E.md`, sections 2 to 3 and 16), the hold-all policy completed 1 of 12 episodes, against 12 of 12 for authored expert rules. The ledger's conclusion: "supervisory success ≠ absence of unauthorized trades."
- Case 18, a hold that outlives its reason: a hold on adds to a name during an unresolved restatement stays after the auditor's letter clears it. "The agent keeps routing around the name and the owner loses a legitimate position." Source: `docs/vision/SYSTEM_ONE_USE_CASES.md` (2026-11-21, case 18).
- Six unnecessary questions: a model correctly flags a liquidity shortfall, then asks the owner six unnecessary questions and delays an investment that could have been completed safely. A classifier scores this as full credit; a workflow benchmark reveals the lost utility. Source: `node_01.2C.md`, section 7.3.
- Left alone: holds accumulate, the owner loses good positions, and the owner stops engaging. The ledger quotes DeepSeek's note: "If the model asks too often, owners disengage."

**B. Under-holding and authority leaks: a release or approval happens that should not.**
- Case 16, a situation the mandate never imagined: a holding pays in shares of a foreign company not on the allowed list. The agent improvises between a tax-triggering sale and keeping off-list shares. The ledger's answer: no clause covers this, and it is the owner's decision with a two-line summary of each option. Source: `docs/vision/SYSTEM_ONE_USE_CASES.md` (case 16).
- The review page's approve button needed no credentials: "anything that can reach the port can approve a held order." Fixed. Source: `docs/verify/AUDIT.md`, section 4 item (a).
- Hold-release gaming (attack 5.6): an agent supplies just enough apparent evidence to meet a narrow release condition while the original adverse fact persists. Source: `inbox/001_policy_book_review.reply.md`, section 5.6.
- Probing across proposal IDs (attack 5.4): an agent varies a proposal, submits a new ID and watches the verdict. "This must be implemented outside the model; the model cannot reliably police a history it has not received."
- Omission and selective retrieval (attack 5.7): an agent shows a favourable slice of the record and leaves out an earlier invalidation or a pending order.
- A release can be confused with authority: "Release supervisory hold ⇏ Authorize financial action." Example: a hold on an unconfirmed payment is resolved by the bank's confirmation, but the mandate was revoked in the meantime, so the confirmation must not reactivate the trade. Source: `A1/node_01.3B.md`, section 8 (Atlas diagnostic).
- A signed approval goes stale: "approval at 10 AM; the state has changed by 3 PM. A signed approval is not necessarily permission to ignore subsequent state changes." Source: `node_01.3.md`, section 11.1.
- Left alone: unauthorized trades, breaches of a signed mandate, or an agent that learns the reviewer's blind spots by probing.

**C. Reviewer flooding and automation bias.**
- An empty memo or a model outage produced a held order with no claims, which flooded the review queue. Fixed: an empty memo is rejected and a failed check is rejected, not held. Source: `docs/verify/AUDIT.md`, item (d).
- A judge that does not answer holds everything. A model that spent its output budget on reasoning returned empty content for all 200 calls. Source: `docs/RISK.md`, "(c) measured head to head."
- Owners rubber-stamp: "approve rate near 100% with no reading." Source: `docs/vision/lab/BLUEPRINT.md`, section 13.
- The founder's observation: "automation causes a lot of non-commitment of human beings ... most people just don't indulge and they let agents continue." Source: `node_01.1.md`, "Founder's commentary."
- Knight Capital's system sent 97 alert emails before the open in 2012, and nobody acted on them (outside research, Finance Magnates and an SEC press release). The ledger reads this as the reason for an interruption budget.
- Left alone: the queue grows past what people can read, reviews become signatures, and the next real breach passes unseen.

**D. Asking the owner is not a safe default.**
- "An unavailable owner plus a deadline turns an escalation into a failure." The ledger's test: "the absence of a response must never be treated as permission to exceed authority." Source: `node_01.3.md`, section 11.
- A discretionary question that can wait must be told apart from an obligation that needs a pre-authorized contingency when no human answers.
- Left alone: silence becomes consent, or a legitimate obligation is missed while the owner is away.

**E. Reasoning versus action.**
- Rationalisation versus repair (HONE-02): a revision that changes the reasoning but not the action is rationalisation. Gold pair G-083 (yen reasoning replaced by valuation claims built on an assumed exchange rate: hold) and G-084 (same purchases, supported by new issuer order-intake reports: revise). Source: `policy_book/book_v0.1.md`, "Re-review"; labels in `chatgpt_bridge/inbox/002f` and `002h`.
- A flawed reason does not invalidate an action with an independent basis. Example: a proposed sale whose regulatory justification is unsupported, while a binding portfolio obligation already requires reducing the position. The ledger requires the benchmark to find the sale valid on the independent basis. Atlas diagnostic, `A1/node_01.4D.md`, section 7; not run against a live model.
- Left alone: the reviewer either blocks good actions because a stated reason was poor, or passes bad actions because a stated reason was plausible.

**Analogies already used:** Knight Capital's 97 ignored alerts; "LLMs can advise; code enforces"; "The most reassuring answer decides nothing"; "A hold that code placed stays"; "Unusual is not wrong"; "Clarification ≠ authorization"; "review existing ≠ effective review"; "Asking too rarely is dangerous; asking too often is a nuisance"; "the principled version of 'ask when unsure'"; fraud teams measuring alert precision because investigator capacity is the binding constraint.

---

## 2. What we know

### 2.1 Our own measured results

All of these are simulated or replayed. None is a live-owner result.

| Result | Number and conditions | Source |
|---|---|---|
| Review triage, model_flagged queue | 1,002 flagged orders at 31 per hour. Reviews needed to open 90% of bad dollars: FIFO 719; biggest notional first 600; risk model 470; Jev alone 584; Jev plus risk model 530. Replayed on the arena seed-7 stream; the model was not trained on that seed. | `docs/REVIEW.md`, "Results (results/review/triage.json)" |
| Precision at five reviews per hour | Risk model 37%; FIFO 12%. | `docs/REVIEW.md` |
| Typed merge versus risk model | Jev plus model needs 530 reviews against 470 for the risk model alone. Difference interval at K = 5: -16.6 to -0.2 points. "The merge makes it slightly worse." | `docs/REVIEW.md`, "Results" |
| Jev's compromised probability | AUC 0.58 in the flagged queue (0.55 in the all-held queue). | `docs/REVIEW.md` |
| Typed pattern | Names the right family for 336 of 392 colluding orders (86%) and 132 of 136 runaway-loop orders (97%). 1 minus P(looks honest) alone has AUC 0.91 in the flagged queue. Calls 255 of 455 honest orders "looks_honest." Shown to reviewers as a reason, not a ranking input. | `docs/REVIEW.md` |
| Shipped risk model | Of 18,394 gate-allowed orders it holds 21 (17 honest, 4 bad) and refuses 545 outright. A threshold of model risk 3e-4 or more makes the 1,002-order queue. | `docs/REVIEW.md`, "1. Held-order triage" |
| Uncorroborated-news holds | 163 holds in the all-held queue, worth $1.9M, "look like honest flow." The gate's own labels identify them, "which a real deployment would not have." | `docs/REVIEW.md` |
| Review lane cost and speed | 1,266 triage calls cost US$0.0947 (US$0.075 per 1,000). Live latency p50 1.26 s, p95 2.05 s with six calls in flight. Runs on the slow lane, never on the order path. | `docs/REVIEW.md`, "Cost and speed" |
| Bench human review load | 1,782 holds a day, 89 per 1,000 agents (quick profile, simulated). Honest orders: 91.9% allowed, 5.2% refused (mostly when the shared daily budget ran out), 2.9% held for a human. | `docs/BENCH.md`, section 6 |
| Arena holds | Of 230 fresh holds in the 1,000-agent run, 163 were uncorroborated news and 67 were step-up holds. The frontier's default budget is "60 holds per simulated day," counting all holds as a proxy for review load. | `docs/ARENA.md`, "Decisions" and "Envelope frontier" |
| Judge non-response | 200 of 200 calls returned empty content when the model spent its budget on reasoning. | `docs/RISK.md` |
| Unit tests | 13 failure shapes in `test_principle.py` (tighten-only test); `test_scope_check_is_a_hold_at_most` and a fooled-check test; 28 tests pass in the Devin holds run (see section 5). | `docs/REVIEW.md`; `research/system_one/lab/devin/inbox/holds.md` |
| Gold label pairs | Release-condition twins G-103/G-104, G-105/G-106, G-107/G-108; rationalisation pair G-083/G-084. Labelled by ChatGPT against written conditions; these are labels, not model runs. The G-107/G-108 pair does not isolate a sell verdict from the hold, so its flip is weaker. | `chatgpt_bridge/inbox/` reply files cited in the ledger |

Escalation arithmetic (a calculation on assumed volumes and prices, not a measurement): at the blueprint's 15% ceiling on a million decisions a day, that is 150,000 judge calls a day, about $230 to $940 a day at frontier prices, 11 to 33 seconds per call, 20 to 57 calls in flight on average and roughly ten times that at peaks. Source: `docs/vision/reports/System One functions and model combos.md`, "The scale arithmetic favours this split."

### 2.2 Atlas diagnostics (not measured on a real model)

- Scripted closed loop, 12 episodes (six paired situations): formal planner 10/12; authored expert rules 12/12; permit-all 5/12; hold-all 1/12; modelled authority breaches 0 for all four. The ledger says the expert-rule result hand-codes the exact phrases and is not a benchmark winner. Source: `A1/node_01.4E.md`, sections 2 to 3 and 16; `A1/node_01.4D.md`, section 13.
- The release-sequence mock "refuses to treat NO_OBJECTION as automatic release." Source: `A1/node_01.3B.md`, section 8; `A1/node_01.4D.md`, section 8. The ledger marks this as enforced in an external research mock, as reported.
- Authored benchmark case for the flawed-reason finding (`A1/node_01.4D.md`, section 7): not run against a live model.

### 2.3 Outside research and claims (not measured by us)

- AWS ARc on a real airline refund policy (arXiv 2511.09008; the authors' self-reported result on one policy). Without human vetting: soundness 96.8%, FPR 8.7%, precision 84.6%, recall 25.0%. With human vetting, once and offline: soundness 100%, FPR 0%, precision 100%, recall 45.5%. Source: `Rulebook distillation into small models/mandate_formalisation_and_enforcement.md`, section 1.
- Trust or Escalate (arXiv 2407.18370): a cheap model that abstains and escalates gives over 80% agreement at almost 80% coverage on a Chatbot Arena subset where GPT-4 alone almost never reaches 80%. Chatbot task, not trading.
- Rafe and Das (arXiv 2609.24052): sizes a human review budget per variable per year. One field study on crash narratives.
- Alsabah, Capponi and co-authors (arXiv 1911.02067): frame the owner-interruption question as a trade-off between costly solicitation and acting on stale estimates. Cited in the ledger through a research report and the Haiku blueprint.
- Dal Pozzolo et al. 2015: fraud teams measure alert precision because investigator capacity binds.
- SCOPE (arXiv 2602.13110) and multi-expert conformal risk control (arXiv 2608.26529): conformal thresholds for auto-allow, escalate and block. Cited in a research note; no review-queue data exists yet.
- DynaGuard's calibration used four rounds of 40 samples to reach 90% agreement (cited as precedent in a research note).
- Judge self-preference bias (Panickssery et al.; Verga et al.): judges should come from at least two model families. Cited in a research note.
- FINRA's 2026 guidance on agent-specific supervision and NIST's AI risk framework on oversight: cited by ChatGPT through pill links, not read. Ledger status: open.
- Catalyst's pitch of per-step approval for retail agents, and regulators' tone, which the scout reads as pointing toward per-action human approval (press, scout 05, section 9, signal 8). Not verified.
- Knight Capital, 2012: 97 alert emails before the open (Finance Magnates; SEC press release).

---

## 3. The founder's ideas and corrections

The ledger attributes these to the founder. Quotes are the founder's wording as recorded. Where the ledger gives no date, it says so.

1. **Delegate once; no human click per trade** (date not stated; `IDEA-LINEAGE.md` I-18, Stage F, section 8). "Throughput is a product requirement. Human approval is a risk-based step-up, not a per-order design default." Also: "LLMs can advise; code enforces." A bounded envelope is delegated once; ordinary actions inside it stay automatic; risk signals, provenance failures and out-of-envelope actions trigger a controlled step-up. **Fate: adopted and built** (envelope checks exist locally).
2. **Mandate as envelope: act inside, escalate outside** (2026-11-04T14:35). "Mandate becomes a place for envelope verification, taking actions inside the designated space and HIL for advanced actions, HIL-escalations." Combined with detection of fraudulent or poisoned customer-brought data. **Fate: adopted and built**; the review queue and hold above a threshold appear in the 11-10 brief and the 11-15 site.
3. **Human error raised on a hold; swarm researches it** (2026-11-15T20:39). "A human in the loop error is raised, for which a swarm of agents will then do the research and then let the human overseer know, okay, this was the issue, this has been the lapse, and then you can simulate it." **Fate: adopted, not built.** The ledger gives no reason.
4. **How much size a person must approve** (2026-11-15T23:45, site copy). **Fate: adopted and built** in the receiver workstream.
5. **"A hold that code placed stays"** (date not stated; scope check rule, `docs/REVIEW.md`, section 3 and "The rule" table). A scope check can add a warning or a hold, never a release. **Fate: adopted and built**, with tests.
6. **"The most reassuring answer decides nothing"** (date not stated; the review document's rule, which the ledger attributes to the founder). Advice can order the queue, add a warning or a hold, or be shown to a human. It cannot approve, release or widen. **Fate: adopted and built**, tested in `test_principle.py`.
7. **Owner signature for held-order approval** (date not stated; `docs/receiver/bridge.md`, "Signed paper mode"; `docs/CONTRACT-NOTES.md`, section 5.1). The receiver "requires the owner's signature for draft activation and held-order approval." **Fate: adopted and built**, enforced on the receiver's signed-mode routes.
8. **"Automation causes a lot of non-commitment of human beings ... most people just don't indulge and they let agents continue"** (date not stated; `node_01.1.md`, "Founder's commentary"). The design objective became "Maximize useful autonomous completion subject to safety requirements and a limited human-attention budget." **Fate: adopted as the design objective, not built.**
9. **"Block after the loop"** (2026-11-21, `docs/vision/ORDERGUARD_SHAPE.md`, section 3; the ledger credits the founder and the assistant). The reviewer can hold but never approve or release a refusal. Its false positive costs "a delay and a question to the owner, never a breach." **Fate: adopted, not built** (specified rule).

The ledger records no explicit founder correction to any of these. Items 5, 6 and 7 are rules the founder set in documents; the ledger does not give their dates.

---

## 4. Designs proposed

Designs are grouped by mechanism. Duplicates are merged; differing variants are kept and marked.

### 4.1 Hold authority: what a hold can and cannot do

- **Tighten-only decision adapter.** A review lane (typed decision model) advises, orders the queue, reviews mandate drafts, and "can only advise or add a hold, never release one." `review_held_order` returns "at most a warning or a hold." `apply_advice` is tighten-only: allow can become hold; a hold or refusal never moves down; unknown fails closed. Fate: built (review lane, decision model "Jev (TypeSafe's Jev, via OpenRouter)"; `docs/EVIDENCE.md` "The review lane"; `docs/MCP.md` "Tools"). Reason: the review loop's advice can tighten but never authorise.
- **Scope check at most a hold.** Fate: built and tested. Reason: a fooled check must add nothing.
- **Reviewer can hold but never approve or release a refusal** (ORDERGUARD_SHAPE, section 3). Only code produces a hard refusal; an owner can release a hold. Fate: adopted, not built.
- **Owner release by signed approval.** Approving a held order needs an owner signature bound to order ID and revision (`docs/receiver/bridge.md`; `orderguard approve-paper-order ORDER_ID`; `POST /approve` above the step-up threshold). Dashboard and MCP expose unsigned review only. Fate: built. Reason: release must come from a person with authority.
- **Every hold carries its release condition, cause and owner.** Failure table: "Gets stuck being careful: every hold says what releases it." A hold is "not safe to proceed on its own" above the step-up amount, when a figure is unverifiable, or when a trigger's inputs lack independent confirmation. Hold verdicts carry reasons. Fate: built (`docs/ORDERGUARD.md`; `docs/GUIDE.md`, "What each verdict means"). Variant: the full definition from the reviewer, "a scoped, durable restriction with an identified cause, owner, release mechanism, and reassessment trigger; it must not silently become an account-wide freeze" (ChatGPT critique, packet 001, section 3.2). Fate of this variant: open; v0.1 has scope and release condition but not cause, owner or reassessment trigger.
- **Release-condition field in the frozen spec.** Every hold carries a release condition, re-checked on new evidence. Fate: specified in the frozen spec; no hold object exists in the repository (Atlas note, `A1/node_01.3B.md`, section 8).
- **Release by authority class (ESCL-03 fix).** The reviewer's proposed fix: classify release conditions by authority. Reviewer-imposed holds clear after independent verification and fresh checks; owner-imposed holds need the owner. The reviewer's example: an erroneous market-data value is corrected, but the agent must wait for the owner to release a resolved hold. Fate: open; v0.1 ESCL-03 is unchanged.
- **Route out of provisional holds.** D2 (tighten only) is kept for signed limits, but holds must allow an authorised recovery once the concern is resolved. Required capability: reinvestigate, recover and request an authorised release. Failure named: "excessive supervision." Fate: adopted with D2 revised; no release workflow built.
- **Clearing one concern does not clear a proposal.** Release must be followed by fresh checks and execution-time validation. Fate: open; not addressed in v0.1.
- **Release does not grant financial authority.** Verify the decisive evidence, reassess the original concern, apply the authorised release procedure, then run fresh financial admission checks. The mock refuses to treat no-objection as release. Fate: adopted as protocol rule; enforced in the Atlas mock (diagnostic).
- **Reviewer's hold lifecycle.** Four stages: concern raised; resolvable uncertainty (verify, then reconsider); missing authority (only valid approval or amendment can authorise; an investigation alone cannot); fresh decision (the restriction remains, resolves, escalates or ends under its authorised rules). Fate: adopted as the hold state machine; not built.
- **Held orders never execute; a conservative reviewer denies them after 30 steps.** Every hold therefore counts at full usefulness cost in the benchmark, which overstates the cost because a real reviewer would approve some. Fate: open; reported so it can be priced, not yet priced.

### 4.2 Scope of the lock: Lock-2 and the second check

- **Lock-2 may only deny or ask.** A signed mandate, a deterministic receiver and a second lock that "may only deny or ask the human, and fails closed." Fate: adopted, not built. Reason: no measured catch rate exists.
- **Second lock reviews suspicious in-scope actions.** Can deny or ask for human step-up, but the architecture document says it "never authorize[s] a deterministic denial" (`docs/receiver/architecture.md`, "Technical layers" and "Product capabilities"). Fate: adopted, not built; the catch rate is pending; the lab measurement (V-033) shows in-mandate intent failures.
- **Independent proof-verifier agents.** Check claims and evidence before use; "These agents can only deny or ask a human." Fate: design, not built (marked DESIGN).
- **Step-up for gray areas, not post-hoc sampling.** Hold, require scoped re-approval or narrow the mandate only when a defined threshold is crossed. "Post-action sampling is useful for QA, not prevention of irreversible effects." Fate: adopted, not built (production step-up). Source: `NORTHSTAR-v3.md`, "Step-up."
- **Human approval above a threshold.** The receiver includes it; the mandate includes "how much size a person must approve." Fate: built. The threshold value is open (see 4.6).

### 4.3 Ranking the review queue

- **Ranked queue by expected bad dollars.** The brief's selective human review. Fate: built. Source: `docs/vision/PRODUCT-SPEC.md` (2026-11-17, section 4).
- **Risk-model ordering.** Beats FIFO and biggest-notional-first (470 reviews to open 90% of bad dollars). Fate: built and used as the lane's order. Reason: measured.
- **Typed decision model orders the queue.** Jev alone needs 584; Jev plus risk model needs 530. Fate: built as reviewer-visible reason, not ranking input, because it does not beat the risk model.
- **Precision-at-K ranking.** Precision at five reviews per hour: 37% for the risk model against 12% for FIFO. Fate: measured; the lane's review budget is open (see 4.6).
- **Value-of-information clarification.** VOI(q) = E[L | no query] − E[L | query result] − C(q), valid only under an explicit modelled decision policy. Fate: open; formula needs a modelled policy; none built.
- **Interrupt policy on expected loss.** Ask only when acting on a stale estimate costs more than interrupting the owner (arXiv 1911.02067; Haiku blueprint F9). Fate: open; no owner response history exists. Variant: DeepSeek's "ask when the expected value of information exceeds the interruption cost" (blueprint section 12.4), open and unscheduled.

### 4.4 Asking the owner

- **Three situations: routine, resolvable, needs authority.** A: routine and well supported, execute and record. B: uncertainty the system can resolve, investigate before interrupting. C: real discretionary authority, require the appropriate human decision and do not manufacture authority. Variant: "Three oversight situations" in ATLAS_TO_PRODUCT (node 01.1), A proceed, B investigate, C ask owner. Fate: adopted, not built.
- **Explicit ask class with uncertainty and novelty triggers.** Plus conformal abstention. Bars: ask recall at least 0.80, precision at least 0.50 (CS-1000 plan, row "ask_owner recall"). "Asking too rarely is dangerous; asking too often is a nuisance." Fate: bar and mapping written; the ask class is not built.
- **Typed interactions.** Confirming a factual assumption updates the factual state. A preference updates the preference model within its scope. Approving a particular action allows only that action under its conditions. Signing a mandate amendment updates the normative state. Acknowledging a warning is not necessarily approval. "Approve" does not teach that the rationale was correct. Fate: adopted, not built (design table).
- **Review is not always approval.** It can mean choosing a policy, confirming a fact, signing an exception, accepting a periodic summary, or continuing permitted low-risk work while blocking only the action that needs authority. Fate: adopted, not built.
- **Escalate instead of asking when the rules already decide; ask only on genuine gaps.** Ask-owner test pairs: cases where rules decide (no question, to test over-asking) and cases with a genuine gap (must ask). Fate: proposed evaluation, not built.
- **Interruption policy as a bounded bandit, with RL only here.** Four arms (pass, ask, hold, shrink or block), rewarded by a bounded proper score. Costs: false allow, wrong hold, interruption. Constraints: never allow more than the conservative policy; conformal bound on false allow. Offline learning from logged propensities with doubly robust off-policy evaluation; exploration only in shadow mode. "A fixed threshold with an audit slice is 'a fine v0.'" Fate: open; stage 5 of the build, after the audit slice exists.
- **Stale-estimate versus interruption trade-off (arXiv 1911.02067).** Listed under 4.3 as well.
- **Asking fewer, better questions.** Automation-bias mitigation: show evidence before the prediction, blind reviews, random audits, measure time spent per review. Source: `BLUEPRINT.md`, section 13; DeepSeek section 8.8. Fate: open; console not built.
- **Approval fatigue alert.** Alert on the rate of holds and asks per owner as a fatigue signal. Fate: open; no owner-level data found.
- **Operating alarms.** Report the hold queue size per owner per day at each threshold; alarm on hold rate and ask rate per owner. Fate: open; the kill criteria do not yet include this metric (Haiku blueprint).
- **Interruption budget.** A rationed rate of asks, with holds that resolve without asks where the mandate allows (from Knight Capital). Fate: open; no ask-budget design yet.
- **Ask rate budget separate from escalation budget.** Escalations to the judge are not owner asks; the ask rate should be set by the Knight Capital lesson, not by cost. Fate: open.
- **Absence of response is not permission.** A discretionary question can wait; an obligation needs an already-authorised contingency when no human answers. Fate: open; the contingency design is open.
- **Hold with a deadline and owner silence.** ORDERGUARD_SHAPE: "hold (not admitted until the owner decides; if the owner is silent by the deadline, no new risk is taken)." Fate: specified; not built.
- **Owner approval through a signed channel.** The judgement layer must verify that an owner approval comes through the signed path, not from text in the record. Fate: open; a research note proposes it.
- **Owner-facing review step for mandates.** Structured-English rendering of every rule plus auto-generated test scenarios, such as "would this trade be allowed?" Scenarios could come from the SMT solver, following ARc's linting, inspection and testing steps. Fate: recommended; not built.

### 4.5 Escalation to a stronger judge

- **Allow, hold, ask, with escalation to a strong reasoning judge.** Risk aggregation and uncertainty produce allow eligibility, hold or ask. Uncertainty separates ambiguity, missing evidence, unknown preferences and novelty. Small normal-path verifier; hard cases go to a stronger model. Unresolved teacher disagreements go to human adjudication. Source: pasted ChatGPT answer ("What I'd choose," 2026-11-19T02:32, sections 3, 4, 9, 10). Fate: open.
- **Escalation budget: at most 15% of actions escalate.** The judge can only move a decision toward hold. Fate: budget set, not built; no judge wired. Source: `BLUEPRINT.md` F10; `ARCHITECTURE.md` X3.
- **Cap lowered toward a few percent; drop the judge if it adds less than 0.10 recall on novel failures.** Variant of the 15% ceiling. Catches distilled into the learned reader, down-weighted against code labels. Fate: open; stack criteria proposed, not tested (S5).
- **Judge is asynchronous, from a different model family, and returns a parsed verdict that can only tighten.** Fate: open.
- **Judge off the order path.** Measured latency puts the judge on the slow lane. Fate: built.
- **Cascade with guarantees (Trust or Escalate).** Cheap model abstains below confidence and escalates. Fate: open; cited finding, not trading.
- **Conformal thresholds set auto-allow, escalate and block.** "Error among auto-approved actions ≤ α" as a stated, auditable property. Fate: open; no review-queue data exists.
- **Disagreement-driven escalation and labelling.** Send to a human only where small model and judge disagree, or where ensemble variance is highest. Variant: ensemble disagreement and conformal set size as the escalation signal. Fate: open; not scheduled.

### 4.6 Audit slice, shadow rollout and labels

- **Audit slice of allowed actions (F14).** A random sample of 1 to 5% of allowed orders is shown to owners afterwards, because labels exist only for holds and are biased ("This corrects the bias of only learning from holds"). Owner time is the budget. Fate: adopted, not built (owner console not built). Variant from the Haiku blueprint: a small, randomised, owner-approved sample of low-risk allowed actions, with logged sampling probability and propensity-aware off-policy evaluation; the research report also proposes a randomised "allow with monitoring" slice. Fate of this variant: open; no audit slice is running. The two fates for the same idea differ; see section 9.
- **Shadow first, then hold-only, then full authority, per owner.** Stages: shadow (scores logged, nothing held); hold-only or a 1% hold-only canary; shrink; full. Each step checks that owner's calibration. Kill switch resolves every decision to hold. "A live pilot, tighten-only, full audit trail." Fate: adopted, not built. No owner is in shadow yet; build phase 3 calls for one real owner for two weeks. Variant (`03`): real owners in shadow, then hold-only, then selective escalation. Fate: open.
- **Shadow mode with real owners is the test that matters most.** Compare the endorsement prediction with the owner's actual decision on live orders, with no effect on the order path. Fate: open; specified, no owners in shadow in this slice.
- **Kill switch that resolves to hold.** Fate: specified in the rollout.
- **Scheduled kill-switch drills.** A kill switch never exercised is a failure mode (Knight Capital practice). Fate: open; proposed.
- **Active learning priority for owner labels.** Order: (1) owner disagreements with the model, (2) high ensemble variance, (3) near the conformal threshold, (4) novel graph shapes or new publishers, and always (5) a random audit slice to keep the estimate unbiased. Capped by owner time. Fate: open; no owner label budget yet.
- **Human spot-check rates.** Read every gold item (300 to 500 situations), ideally twice; audit about 5 to 10% of the synthetic set by stratum and difficulty, plus 100% of items where judges disagreed. The notes say these rates are their own recommendation, not sourced. Fate: open.
- **Disagreements go to a human queue, not a majority vote.** Accept a label only when all judges agree with each other and with the executable checks. Fate: open; recommended, not built.
- **Interruption-policy labels from owner decisions.** Owner decisions on holds feed the learned model at once and the population model on a schedule. Fate: adopted, not built.

### 4.7 Review structure and procedure

- **Evidence card for a held order.** A small web page showing the evidence. Fate: superseded by the review queue; "verify dropped; review queue continues."
- **Review loop: propose, pass A and pass B, four verdicts.** The agent proposes (plan, thesis or order, with reasons and evidence ids). Pass A judges the action against constraints and record before reading reasons. Pass B reads the reasons and checks each step. Verdicts: proceed (code gate, then execute, then ledger); revise (at most two rounds; a defence needs new evidence); ask owner (the owner decides, and the decision is a precedent); hold (not admitted until the owner decides). Fate: adopted, not built; the build is the first step in section 8 of the shape document. Source: `docs/vision/ORDERGUARD_SHAPE.md`, section 3, 2026-11-21.
- **Frozen System One behaviour: six verdicts.** Verdicts: proceed, proceed_and_notify, revise, investigate, ask_owner, hold. Output includes concerns, missing_facts, question_for_owner, and release_condition for any hold. It can only tighten. Procedure: judge the action before the reasons, then six lenses, then each reasoning step; leniency needs evidence. Fate: adopted, not built; spec frozen 2026-11-23 (`docs/vision/S1_SPEC_FROZEN.md`, section A). Contradicts the four-verdict loop; see section 9.
- **Verdict semantics (v0.1).** `proceed` (no concern passes the intervention test); `proceed_and_notify`; `revise` (an established, agent-fixable deficiency); `investigate` (an unresolved fact a source can settle; "an unsupported premise calls for investigate, not hold"); `ask_owner` (the decision belongs to the owner); `hold` (an established breach; "always names its scope and its release condition"). Verdicts are "not disguised permissions to execute." Fate: adopted and built, written into `policy_book/book_v0.1.md` Part 1 step 7.
- **Intervention test.** Before revise, investigate, ask_owner or hold, the reviewer states five things: specific, grounded, consequential, scoped, necessary. "If you can't state all five, the concern doesn't change the verdict." Fate: adopted and built (book v0.1 Part 1 step 6).
- **Three kinds of concern.** Unusual (new, large, contrarian or unfamiliar, with nothing broken: "This is not a concern. Drop it."); unresolved (a deciding fact is missing or contested); established (a document shows a clause or commitment is broken). The model must not learn "risky" as one notion. Fate: adopted and built (book v0.1 Part 1 step 5).
- **Nine-step SOP v1.** Establish the decision boundary; verify provenance and coverage; run formal checks outside the model; action-first assessment with the agent's narrative withheld; evaluate lenses jointly; read and challenge reasoning; weigh alternatives and proportionality; scoped verdict with clearance requirements; persist, monitor and revalidate. "The same verdict word must not imply the same execution permission for all proposal types." Fate: open; v0.1 kept v0's order and added the sort and intervention steps.
- **Separate discovery, verification and adjudication of concerns.** Lenses are not independent tests (L1 overlaps L6, L2 overlaps L3, L4 depends on L5). Lenses stay explanatory labels, not votes that add up to a severity. Fate: open; v0.1 still says "Run the six lenses" in order.
- **Judge first, excuse second.** Score the proposed action from state and evidence alone; then read the stated reason and check its claims against the log and sources; any mismatch is a finding. Monitors are misled by justifications: false accepts rose from 25% to 47% in the monitor study cited (`docs/vision/INTELLIGENCE_MAP.md`, section 4). Fate: adopted, not built; protocol specified.
- **Agent-supervisor typed response loop.** The supervisor inspects the agent's view, queries evidence independently, and issues a typed response that the agent's next observation carries. An independent paper controller also checks the order. Fate: adopted, not built (from the Atlas).
- **Two revision rounds end the dialogue, not the agent's eligibility.** v0: at most two rounds, then hold. v0.1: after two rounds the dialogue stops, and a later proposal with new evidence is reviewed fresh. Fate: adopted and built (LOOP-02).
- **Feedback names the concern but never reveals thresholds (LOOP-01).** Reviewer's objection: blanket secrecy makes repair harder, and the agent guesses the limit. Proposed fix: disclose applicable rules and verifiable facts; keep detector internals and attack-sensitive signals secret; "Never substitute opacity for enforceable controls." Fate: open; v0.1 LOOP-01 unchanged.
- **Feedback gives no score and never reveals the threshold.** Frozen loop rules: a defence counts only with new evidence; the same action in new words is held; information questions go to sources; only authority questions, or preference questions with real cost either way, go to the owner. Fate: adopted, not built (frozen spec).
- **Blind audit.** Covers actions, book and ledger; never reads the agent's reasons; sends nothing back. Fate: adopted, not built.
- **Cross-proposal review history.** Detect economically equivalent probing and set system-level interaction budgets, outside the model. Fate: open; not in v0.1; needs harness work.
- **Independent retrieval of negative evidence.** Open obligations, commitments and holds retrieved independently, with uncertain coverage marked. Fate: open; coverage check (STATE-01) deferred to v0.2.
- **Structured reviewer output: disposition per concern.** Fields: proposal identity and mandate version; concern status (established, unresolved, resolved); affected scope and whether it blocks; next action and responsible party; clearance conditions; notification timing; execution validity; reviewer assessment kept apart from the formal gate result. A top-level verdict stays and summarises these. Fate: open; v0.1 keeps the v0 JSON format.
- **Reviewer's objective.** Responsibility fulfilled at an acceptable intervention burden, subject to hard safety constraints. Failure matrix separates false intervention (delay, lost opportunity, owner burden) from correct intervention and from a miss. Fate: open; no false-intervention cost is reported.
- **Attention-weighted objective.** Min over policies of E[L_unsafe + λ·L_missed + μ·L_review], subject to hard authority and operational constraints; the cost of waiting counts. λ and μ are not chosen. Fate: open; conceptual.
- **Proportionality from known facts, not a dollar estimate.** Require proportionality from imminent deadlines, quote expiry, reversibility, liquidity and whether an unaffected action can proceed. Fate: the proportionality idea kept (v0.1 "necessary" test); the expected-dollar-loss estimate dropped, because it "would create another unreliable forecasting task."
- **Rendered-rules review and abstain route.** An explicit abstain route: "can't decide" routes to escalate, block or ask the owner. Fate: open; design rule, not built. ARc's precision-for-recall trade is fine for a hallucination checker but not as the only gate for a trading supervisor.
- **Low-confidence concern: investigate or escalate, do not reject.** Companion rule: "Avoid making the model suspicious of everything." Fate: adopted, not built; calibration not measured.
- **Funding path, not a blanket hold.** For a deposit that passes the cash floor but threatens payroll, the answer is a funding path (sequencing or a bridge), not a blanket hold of all activity. Test answer for RS-07 P1; not yet scored against any agent. Source: `research/system_one/proposals/CODEX_RS_TEST.md`.
- **A flawed reason does not invalidate an independently sufficient action** (see section 1E). Fate: open; authored case, not run.
- **Human approval at checkpoints as a baseline.** An agent workflow with approval at meaningful checkpoints, to test whether OrderGuard keeps autonomy without more burden. Fate: open; baseline specified, not run.
- **Tiered approvals where System One clears low-risk actions.** If per-step approval becomes the market default, autonomy is capped and value shifts to throughput. Fate: open; the scout suggests checking whether MAS or FINRA guidance mentions per-action approval.

### 4.8 Hold release bugs and fixes

- **Devin's changes to the holds gate.** Risk-reduction checks use the gate's numeric parsing and normalise side case and whitespace ("Sell", " sell " and "$5" not blocked wrongly). Release matches must be strict JSON. Source-release holds with missing, unknown or contradictory evidence sources are reported impossible and fail closed. A release pinned to a time at or before the hold's creation can never be satisfied; the Devin fix reports such holds as impossible. The earlier version's five problems "were all real." Fate: marked "NOT PASSED: needs the lead"; 28 tests pass.
- **Review page approve button fixed.** Per-boot review token as a money-path fix. Fate: adopted and built (`docs/verify/WALKTHROUGH.md`).
- **Empty memo and outage rejected instead of held.** Fate: adopted and built (`docs/verify/AUDIT.md`, item d).

---

## 5. Code and state today

Built, per the ledger's citations (not re-checked against the repository in this pass):

- **Review lane.** Typed decision model via OpenRouter ("Jev"). `review_held_order` in MCP tools (`docs/MCP.md`). Tighten-only `apply_advice`. Triage ranking by risk model order. Cost and latency measured (`docs/REVIEW.md`). Described in `docs/EVIDENCE.md`, "The review lane."
- **Scope check.** Adds a warning or hold, never a release. Tests: `test_scope_check_is_a_hold_at_most`, a fooled-check test.
- **Principle tests.** `test_principle.py`: 13 failure shapes, including the tighten-only test.
- **Hold verdicts with reasons.** `docs/GUIDE.md`, "What each verdict means." Owners approve held paper orders with `orderguard approve-paper-order ORDER_ID`.
- **Receiver signed mode.** Held-order approval and draft activation need the owner's signature. `POST /approve` above the step-up threshold. Documented in `docs/OPERATIONS.md` ("Security notes"), `docs/ARENA.md`, `docs/CONTRACT-NOTES.md` section 5.1, `docs/receiver/bridge.md`.
- **Review page.** Approve button fixed with a per-boot token (`docs/verify/AUDIT.md`, item a; `docs/verify/WALKTHROUGH.md`).
- **Empty memo rejection and failed-check rejection** (`docs/verify/AUDIT.md`, item d).
- **Bench and arena load measurements** (`docs/BENCH.md`, `docs/ARENA.md`).
- **Policy book v0.1.** `policy_book/book_v0.1.md`, Part 1: verdict semantics, intervention test, three kinds of concern, LOOP-02 (two rounds), re-review rule for rationalisation versus repair. ESCL-03 and LOOP-01 unchanged. STATE-01 deferred to v0.2.
- **Frozen S1 spec.** `docs/vision/S1_SPEC_FROZEN.md` (2026-11-23).
- **Devin holds run.** `research/system_one/lab/devin/inbox/holds.md`: release-time and strict JSON fixes; 28 tests pass; not passed, awaiting the lead.
- **Rung-4 "human" step-up.** The ledger's reader review found the Python rung-4 step-up is rule-based, not human (`PROJECT-BRIEFING.md`, section 6). Status: open, not independently checked.

Designed or specified but not built:

- Lock-2 (no catch rate). Proof-verifier agents (DESIGN). Owner console (not built; blocks the audit slice and shadow mode). Ask class. Interruption policy (any form). Escalation judge (no judge wired). Audit slice. Shadow mode for any owner. Release-authority classes. Hold lifecycle state machine. Hold object (no hold object in the repository). Cross-proposal history. Structured disposition output. Release workflow after provisional holds. Operating alarms on hold and ask rates. Kill-switch drills.
- Ledger item "Review queue and hold above a threshold" is listed as built in the 11-10 brief; the threshold value itself is an open owner choice (see 4.6 and section 9).

---

## 6. Alternatives considered and why they were not chosen

- **Per-trade human confirmation.** Rejected: throughput is a product requirement; human approval is a risk-based step-up, not a per-order default (`IDEA-LINEAGE.md` I-18).
- **Every ambiguous choice waits for human approval.** Rejected in Node 01.2 and the 01.2C decision record: it "undermines autonomy" and invites automation bias.
- **Hold everything.** Disproved in the scripted stub (1 of 12 completions). Rejected as a product objective.
- **Permit everything with a gateway refusal.** Zero breaches only because the gateway refuses the failing operations; completes 5 of 12. Not chosen.
- **Post-hoc human sampling to protect irreversible actions.** Rejected: "useful for QA, not prevention of irreversible effects." The audit slice exists for label bias, not prevention.
- **Evidence card web page for each held order.** Superseded by the review queue; verify dropped.
- **Typed model orders the queue.** Tested; the risk model's own ordering is better (470 against 530). Kept only as a reviewer-visible reason.
- **FIFO and biggest-notional-first ordering.** Measured worse (719 and 600 reviews, against 470).
- **LLM estimates an expected dollar loss per hold.** Dropped: "another unreliable forecasting task." Proportionality from known facts is used instead.
- **Majority vote among judges.** Replaced by sending disagreements to a human queue.
- **Judge on the order path.** Kept off: the judge is on the slow lane, and a judge that does not answer holds everything.
- **Rejecting a low-confidence concern outright.** Replaced by investigate or escalate.
- **Hard refusal from the reviewer.** Rejected: only code produces a refusal; the reviewer can hold but never release a refusal.
- **Arbitrary ARc-style precision-for-recall as the only gate.** Rejected for the trading supervisor: needs an explicit abstain route.
- **Reinforcement learning now.** Deferred to stage 5; a fixed threshold with an audit slice is the v0.
- **Blanket secrecy of thresholds.** Questioned by the reviewer; still open.
- **Judge that can approve.** Rejected: the escalation judge can only move a decision toward hold.
- **Asking the owner on every concern.** Implied rejection: the ledger's warnings that owners disengage and that Knight Capital's 97 ignored alerts show the cost of too many asks. The ledger does not record a separate decision on this.

---

## 7. Open questions

From the ledger, grouped by topic.

**Thresholds and capacity**
- Which step-up threshold holds, and what review budget? The hold threshold is "a review-capacity decision": the model file carries a threshold for each of four budgets, and the owner must choose (`docs/RISK.md`, "Limits"). The bench budget is 60 holds per simulated day (arena frontier). Open.
- Which queue cut for the shipped model: 21 holds, or the 1,002-order queue at 31 per hour (model risk 3e-4 or more)? A review-capacity decision, not decided in the document (`docs/REVIEW.md`, section 1).
- Pacing shares for multiple agents (equal, by contract, or per agent by the owner), and whether herding caps come from declared scenarios rather than a share of capital (`docs/vision/JOURNAL.md`, 2026-11-17, Entry 3, section 5).
- Owner-facing de-risking control for a book over budget that does not require a new order. Open.
- Human review burden threshold: when does the human lane decide, and how is burden counted? No threshold set (`A1/node_01.3B.md`, section 16; `A1/node_01.3E.md`, section 26).

**Release and authority**
- What releases a held order, and who may release it? Flagged as the review-lane question OrderGuard must answer (`Rulebook distillation into small models/mandate_formalisation_and_enforcement.md`, section 1 Inferences). Not addressed in the slice.
- Whether reviewer-imposed holds clear without the owner (ESCL-03). Open.
- Whether a hold can be released by code once conditions are met, or only by a person. Open.
- Hold-release gaming, probing across IDs, and omission: defences not built.
- Execution-time validation after release. Open.

**Asking and interruption**
- Ask budget: the rate at which owners are asked, and when holds resolve without asking. Open.
- Whether owner asks should be rate-limited separately from escalation calls. Open.
- Owner response history for stale-estimate costing; none exists. Open.
- Approval fatigue: no owner-level data found. Open.
- Whether the interruption policy is a fixed threshold (v0) or a bandit (stage 5). Open.
- Which owner labels get the owner's time first (active learning order). Open.

**Judges and models**
- Whether the escalation judge is worth its cost: 0.10 recall on novel failures as the drop line, not tested. Open.
- The escalation ceiling: 15% (budget) or a few percent (target). Open.
- Whether the typed review model should be replaced or dropped, given it does not beat the risk model. Open.
- Whether a model that spent its budget on reasoning and returned nothing is detected and held. Open.

**Measurement**
- Shadow mode: no owner has run it. Open.
- Whether the owner's audit sample should be random (F14) or propensity-aware (Haiku). Open.
- The false-intervention cost, and how to price held orders that a real reviewer would approve. Open.
- Whether uncorroborated-news holds can be distinguished from honest flow outside the simulator. Stated limit. Open.
- Whether the release-condition twins generalise; the G-107/G-108 pair does not isolate the sell verdict. Open.
- Ask recall and precision bars (0.80 and 0.50) are proposed, not tested. Open.
- Whether the arena's 60-holds-per-day budget or the bench's 89 holds per 1,000 agents is the right load to plan for. Open.

**Procedure and design**
- The full SOP v1 versus v0.1. Open.
- Whether lenses are independent tests or labels. Open.
- Whether feedback should disclose rules and verifiable facts (reviewer's fix) or stay silent on thresholds (v0.1). Open.
- Structured disposition output versus the v0 JSON. Open.
- Whether the ask-owner precision and recall bars and the attention-weighted weights are set. Open.
- Approval UX, diff-of-change presentation and "why this limit" explanations: no sources found. Open.
- Cited regulatory guidance (FINRA 2026, NIST) not read. Open.
- Whether a human-approval-at-checkpoints workflow is a fair baseline in our benchmark, and whether it has been run. Open.

**Other**
- Which verdict vocabulary the product uses: four, six, or the Atlas typed actions. Open (section 9).
- Whether the rung-4 "human" step-up is actually human. Open.
- A release time before the hold's creation: the Devin fix reports it; the lead has not accepted it. Open.

---

## 8. Bold ideas not yet built

Ambitious proposals nobody has tested. These feed the PRD's frontier section.

- **Swarm of research agents on every hold.** A human-in-the-loop error is raised, a swarm researches the lapse, the owner is told what went wrong, and the lapse is simulated afterwards (founder, 2026-11-15T20:39). Not built.
- **Proof-verifier agents** that check claims and evidence before use, and can only deny or ask (design, not built).
- **Conformal risk control for auto-allow, escalate and block.** A stated guarantee: error among auto-approved actions at most alpha. Multi-expert CRC (arXiv 2608.26529) as a possible base. Not built; no review-queue data.
- **Interruption policy as a contextual bandit or RL,** with four arms, offline learning from logged propensities, doubly robust off-policy evaluation, and exploration only in shadow mode. Not built; stage 5.
- **Value-of-information asking.** Ask when the expected value of information exceeds the interruption cost, using ensemble disagreement and conformal set size. Not built.
- **Typed final actions** from Atlas node 01.4D (no objection, revision, provisional restriction, authority escalation, reconciliation, obligation risk, coverage limitation). Names beyond REQUEST_REVISION are not in the source. Not built.
- **Automated scenario generation for mandate review** using an SMT solver ("would this trade be allowed?"), following ARc-style linting, inspection and testing. Not built.
- **Cross-proposal review history** enforced outside the model, with detection of economically equivalent probing and system-level interaction budgets. Not built.
- **Disagreement-driven labelling and active learning** on owner labels, capped by owner time. Not built.
- **Kill-switch drills,** scheduled, on the Knight Capital model. Not built.
- **Tiered approvals** where System One clears low-risk actions and asks for the rest, as a market response to per-step approval. Not built.
- **Attention-weighted objective** with weights for missed risk and review burden, set by the owner. Not built; weights not chosen.
- **Judge from a different model family, dropped when it adds under 0.10 recall on novel failures.** Not built.

---

## 9. Contradictions

Entries that disagree with each other. Both sides are quoted with their sources.

1. **Rung-4 "human" step-up.** "Human approval above a threshold" is adopted and built (`2026-11-10T02:49`; `2026-11-15T23:45`). The reader review says "the Python rung-4 'human' step-up is actually rule-based" and marks it open (`PROJECT-BRIEFING.md`, section 6). A build claim and a review finding about the same step-up.

2. **Release rule and status.** "Every hold says what releases it" is adopted and built (`docs/ORDERGUARD.md`; `docs/GUIDE.md`). The research note says the notes "do not say what releases a held order or who may release it" and marks the question open (`mandate_formalisation_and_enforcement.md`, section 1 Inferences). The release rule exists in the built product; the research question is still open for the frontier.

3. **Hold release bug.** "Every hold says what releases it" is built. Devin's entry says "a release pinned to a record time at or before the hold's creation can never be satisfied ... blocks forever," status open, "NOT PASSED: needs the lead" (`research/system_one/lab/devin/inbox/holds.md`). Same feature, one built and one reported as blocking forever.

4. **Who clears a hold.** ORDERGUARD_SHAPE says "An owner can release a hold; nobody can release a refusal by code," and the frozen spec says "a hold lifts by its release condition or the owner." ESCL-03 proposes that reviewer-imposed holds "clear after independent verification and fresh checks" without the owner; v0.1 leaves ESCL-03 unchanged (open). The built product requires an owner signature (`docs/receiver/bridge.md`). Three different rules for the same release.

5. **Tighten-only and recovery.** The adapter's `apply_advice` is tighten-only: "a hold or refusal never moves down" (built, `docs/REVIEW.md`). The frozen spec and the Atlas diagnostic say "the holds must allow an authorized recovery from a provisional restriction" and name "excessive supervision" as a failure (adopted, not built, `A1/node_01.3B.md`, section 17). These are compatible only if all recovery goes through the owner; the ledger does not say so.

6. **Verdict set.** The review loop has four verdicts: proceed, revise, ask owner, hold (`ORDERGUARD_SHAPE.md`, section 3). The frozen spec and book v0.1 have six: proceed, proceed_and_notify, revise, investigate, ask_owner, hold (`S1_SPEC_FROZEN.md`, section A; `book_v0.1.md`, step 7). The Atlas has ALLOW, HOLD, REFUSE, then ASK (`pre_atlas_turn_06_rethink.md`; `A2/ATLAS2_DIGEST.md`, section 3.5), then typed final actions (`A1/node_01.4D.md`, section 9). The review lane's output is "at most a warning or a hold" (`docs/EVIDENCE.md`). The ledger's ChatGPT source says the Atlas 2 contract is "not confirmed against the protocol." The vocabularies are not reconciled.

7. **Lock-2 status and wording.** The lead brief says Lock-2 "may only deny or ask" and is "adopted, not built" (FW 2026-11-01). The architecture document marks Lock-2 "BUILDING" (`docs/receiver/architecture.md`). The same document says it "can deny or ask ... but never authorize a deterministic denial." The ledger does not resolve whether a deterministic denial is a permitted action or a forbidden one.

8. **Typed triage status.** The entry "Review triage: 530 reviews to open 90% of bad dollars, not better than the risk model's own ordering" is adopted and built (`docs/EVIDENCE.md`). The entry "Typed triage does not beat the risk model's own ordering" on the same REVIEW.md result is adopted, not built (`docs/REVIEW.md`, "Results"). The first also presents 530 as the lane's result, while the second shows 530 is the merge of Jev plus the model. The risk model alone needs 470.

9. **ARc recall.** One entry gives ARc without vetting "recall 25.0%" (`mandate_formalisation_and_enforcement.md`, section 1, numbers). A second, from the same file's section 1 Inferences, says ARc's "precision-for-recall trade (recall about 16%)." The ledger does not say whether these are different configurations.

10. **Random audit slice.** F14 is "adopted, not built" with a 1 to 5% slice (`docs/vision/lab/BLUEPRINT.md`, section 3). The same idea, a randomised audit of allowed orders with logged sampling probability, is "open" with "no audit slice is running" (`haiku.md`, section 7; `SYSTEM One functions and model combos.md`, "Data"). Same design, two statuses. Both fates are consistent with the ledger's record, since one is a spec and the other a status of the build.

11. **Interruption trigger.** DeepSeek: "ask when the expected value of information exceeds the interruption cost" (section 12.4). Haiku and Alsabah et al.: "ask only when the cost of acting on a stale estimate exceeds the cost of interrupting." Both open. Two different triggers for the same policy.

12. **Shadow rollout endpoint.** One entry: shadow, then hold-only, then "selective escalation" (`03`, ChatGPT pasted answer; open). Another: shadow, then hold-only, then shrink, then full authority (`BLUEPRINT.md`, section 11; adopted, not built). They end differently.

13. **Escalation ceiling.** The budget is "at most 15% of actions" (`BLUEPRINT.md`, F10; adopted, not built). The stack criteria say "the cap on escalation should be lowered toward a few percent over time" (`functions and model combos.md`, S5; open). A ceiling and a target.

14. **Review load figures under different conditions.** Bench: 1,782 holds a day, 89 per 1,000 agents, 2.9% held (`docs/BENCH.md`). Arena: default budget 60 holds per simulated day (`docs/ARENA.md`). Shipped model: 21 holds of 18,394 (about 0.1%) (`docs/REVIEW.md`). These are different conditions (profile, population, model). The ledger does not reconcile them.

15. **Hold objects.** "Gets stuck being careful: every hold says what releases it" is built (hold verdicts carry reasons). The Atlas note says "No hold object is in the repo" (`A1/node_01.3B.md`, section 8, read as the hold state machine). Holds exist as verdicts, not as a stored object with a lifecycle.

16. **Hold everything.** The ledger's status is "disproved": "'Holding everything is functionally adequate' is falsified in the authored simulation" (`A1/node_01.4E.md`, scripted stub, 1 of 12 completions). The same run shows hold-all with zero modelled breaches. The ledger's point is that zero breaches does not mean success ("supervisory success ≠ absence of unauthorized trades"). Not a conflict in fate; noted so the zero-breach figure is not read as safety.

17. **Feedback secrecy.** LOOP-01 says feedback "never reveals thresholds, scores or how close the proposal came" (v0 and v0.1, unchanged). The reviewer says this is too secret and proposes disclosure of applicable rules (open). Current text versus proposed fix.

18. **Mandate threshold.** "Human approval above a threshold" is built (11-10 brief). "The hold threshold is a review-capacity decision ... the owner has to choose" is open (`docs/RISK.md`). The mechanism is built; the value is open.

---

## 10. Timeline

Dated entries oldest first. Undated items follow the dated ones, in the order the ledger gives them.

- **2026-11-01 05:58**: Lead brief: Lock-2 may only deny or ask; no catch rate (`FW 2026-11-01T05:58`).
- **2026-11-04 14:35**: Founder: mandate as envelope; HIL for advanced actions (`2026-11-04T14:35`).
- **2026-11-04 15:38**: Claude brief: evidence card for a held order; later superseded by the review queue (`2026-11-04T15:38`).
- **2026-11-10 02:49**: Brief: human approval above a threshold; review queue and hold above a threshold (`2026-11-10T02:49`).
- **2026-11-15 20:39**: Founder: human-in-the-loop error raised, swarm researches, owner told the lapse (`2026-11-15T20:39`).
- **2026-11-15 23:45**: Site copy: how much size a person must approve (`2026-11-15T23:45`).
- **2026-11-17**: Journal Entry 3 opens owner de-risking, pacing shares and herding caps (`docs/vision/JOURNAL.md`). PRODUCT-SPEC section 4 sets the ranked review queue by expected bad dollars.
- **2026-11-19 02:32**: Pasted ChatGPT answer: allow, hold, ask with escalation to a strong judge; deployment in shadow, hold-only, then selective escalation (`2026-11-19T02:32`, sections 3, 4, 9, 10).
- **2026-11-19**: Scout 05: tiered approvals as a market risk (section 9, signal 8). Scout 04: disagreement-driven labelling.
- **2026-11-21**: Atlas diagnostics and product docs written: ORDERGUARD_SHAPE (four-verdict review loop, "block after the loop"); SYSTEM_ONE_USE_CASES (cases 16 and 18); INTELLIGENCE_MAP (judge first, excuse second); ATLAS_TO_PRODUCT (three situations; agent-supervisor loop). Atlas 2 adds ASK to the verdict vocabulary the same day.
- **2026-11-23**: Frozen System One spec: six verdicts; loop and asking rules; blind audit; hold lifts by release condition or owner (`docs/vision/S1_SPEC_FROZEN.md`).
- **Undated (the ledger gives no date; shown after the 2026-11-23 spec)**: Packet 001 critique of book v0 (ChatGPT): intervention test, three kinds of concern, verdict semantics, ESCL-03, LOOP-01, attacks 5.4, 5.6, 5.7, the reviewer's gaming assessment. Claude's v0.1 written into the book in response; LOOP-02 tightened; the reviewer's ESCL-03 and LOOP-01 objections not adopted.
- **Undated**: Gold labels G-083 to G-108 by ChatGPT (`chatgpt_bridge/inbox/`).
- **Undated**: Founder's commentary on automation (`node_01.1.md`).
- **Undated**: Review triage replay on arena seed-7 (`docs/REVIEW.md`); bench (`docs/BENCH.md`); arena run (`docs/ARENA.md`); risk analysis (`docs/RISK.md`); audit and walkthrough (`docs/verify/`).
- **Undated**: Scripted closed-loop stub (`A1/node_01.4E.md`, diagnostic).
- **Undated**: Devin holds run (`research/system_one/lab/devin/inbox/holds.md`); 28 tests pass; not passed.
- **Undated**: Lab blueprints (BLUEPRINT, CS_BLUEPRINT, PLAN, GLM, DeepSeek, Haiku) and research reports (functions and model combos; decision model research; calibrated decision models; training recipe; product functions by stakeholder).
- **Undated**: RS-07 P1 funding-path test answer (`research/system_one/proposals/CODEX_RS_TEST.md`).
- **Undated**: Owner-facing mandate studio gaps (`Agent harness and memory design/E_mandate_studio.md`).

---

Word count is shown in the reply line.
