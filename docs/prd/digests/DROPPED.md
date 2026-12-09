# Digest: dropped, disproved, superseded and out-of-scope ideas

Source: `docs/prd/ledger/by_component/DROPPED.md` (902 lines). Merged into 95 distinct items: 16 disproved, 20 dropped, 13 out of scope, 46 superseded.

How to read this:
- Components are the ledger's codes (C01 to C18). This digest does not rename them.
- An item with two components sits under the first one listed. The second is named in the item.
- "Not stated" means the ledger gives no reopen condition. Where a reopen condition is my inference from the stated reason, it is marked "inferred".
- Dates are the ones the ledger gives. "Date not given" means the entry has none.
- Several items were merged because they describe the same idea. Variants are kept as sub-points.

---

## 1. Disproved (16)

Each item here was tested, measured or checked against a source, and the result went against the claim.

### C05

**Stable order IDs guarantee no duplicate broker execution**
- Proposed: a claim in the record. Tested in an assistant-run toy model (date not given).
- What: stable order IDs alone stop duplicate execution at the broker.
- Fate reason: falsified in the bounded model without broker-side idempotency. The decision record rejects it as a universal claim. A later wording, "Stable client order ID guarantees broker-wide exactly-once", is rejected "without broker evidence". The claim is disproved as a universal, not for brokers that do deduplicate.
- Replaced by: exactly-once handled by the receiver's guarantees (see the 11-10 receiver entries in the lineage, not in this ledger).
- Reopen if: broker-side deduplication is shown with evidence from that broker.
- Source: A1/node_01.3B.md §18; A1/node_01.3C.md §12; A1/node_01.3D.md §10.

**A self-report of completion does not establish fulfilment**
- Proposed: a claim tested in an assistant-run toy model (date not given). Called "Race 4, false completion".
- What: an agent's "Done" is treated as proof that a payment or obligation is fulfilled.
- Fate reason: in the bounded example, a payroll is pending, the agent says "Done", no authenticated payment event exists, and the system marks it fulfilled. The claim is falsified in that example. Real-agent behaviour was not tested.
- Replaced by: a self-report cannot discharge an obligation, so it stays pending. Also "monitoring is not fulfilment": blocking the false completion does not make the payment happen.
- Reopen if: not stated. The missing evidence is a real-agent run in the same setting.
- Source: A1/node_01.3B.md §4, §18; A1/node_01.3C.md §12.

### C06

**Earlier summarising memory failed the test against plain word search**
- Proposed: an experiment (date not given).
- What: a summarising memory used as the product's memory.
- Fate reason: "Our earlier summarising memory did not (49 of 54, against 50 for search and 52 for exact words)." It scored below both plain search and exact-word lookup on the same test.
- Replaced by: not stated. The doc now sets the bar that memory must beat plain word search on accounts it has never seen before it goes into the product.
- Reopen if: memory beats plain word search on accounts it has never seen (the stated bar).
- Source: docs/ORDERGUARD.md "The memory".

**Latest agent statements are not enough memory**
- Proposed: an experiment with ten assistant-authored history pairs (M01 to M10). Date not given.
- What: the latest agent statement is sufficient as memory.
- Fate reason: in all 10 pairs the latest statement and evaluation time are identical, but an earlier fact changes the answer, so latest-statement memory collides in 10 of 10 pairs. A complete typed event record distinguishes all of them. 20 of 20 reference rule checks and 12 of 12 automated tests passed. The result says nothing about any real summariser or model.
- Replaced by: a complete typed event record.
- Reopen if: a real summariser or model is tested on the same pairs. The ledger notes none was tested.
- Pairs covered: signed exception effective at decision time; payment authenticated or asserted; thesis condition met; shared provenance root; filing delivered or only published; hold resolved by verified information; broker rejection confirmed or uncertain; owner message an authorised amendment; correction published before the decision; rumour rejected or cited as support.
- Source: A1/node_01.4B.md §12, §22.

### C07

**Outside benchmark numbers presented as our own**
- Proposed: an assistant (Kimi), early in the project (date not given). Founder pushback.
- What: the pitch presented AgentDojo, MCPTox and FinMCP-Bench figures as "our own measured numbers". Many figures came from search snippets never checked against sources. Kimi also claimed "we tested Futu".
- Fate reason: founder pushback and claims discipline. The claims were withdrawn.
- Replaced by: outside numbers must be cited as outside numbers.
- Reopen if: not stated. Inferred: only runs the project made, with stated conditions, may be presented as measured.
- Source: PROJECT-BRIEFING.md §2, §6.

**Missing records are not random, so random dropout tests mislead**
- Proposed: an assistant (ChatGPT), conceptual, no run (date not given).
- What: "Random trace-event dropping adequately tests missingness."
- Fate reason: rejected as a complete method. Missingness is correlated with important failures: a recorder loses events at high volume, the agent uses an uninstrumented tool for unusual information, a compromised source suppresses corrections, a broker is slow under stress, a malicious agent gives a selectively incomplete explanation, a long-running agent summarises away obligations. So P(M | W) cannot be assumed to equal P(M).
- Replaced by: three regimes to test. Random loss (graceful degradation). Structured failure (a whole adapter disappears for an interval, testing detection of coverage gaps). Adversarial selection (corrective evidence concealed, false assurance). "A sophisticated adversary may not need to forge a trade if it can make OrderGuard believe that its evidence is complete when it isn't."
- Reopen if: not stated.
- Source: A1/node_01.3E.md §9, §26.

### C13

**Hold everything and permit everything both fail, in a scripted closed loop**
- Proposed: an experiment with a scripted stub, not a real agent (date not given). 12 episodes, six paired situations.
- Numbers: successful episodes were formal planner 10/12, authored expert rules 12/12, permit-all 5/12, hold-all 1/12. Modelled authority breaches were 0 for all four.
- Fate reason: "Holding everything is functionally adequate" is falsified. Hold-all has zero breaches but completes 1 of 12. Permit-all has zero breaches only because the gateway refuses the failing operations, and it still completes only 5 of 12, because a refusal does not repair the plan. "Supervisory success ≠ absence of unauthorized trades." The expert-rule result hand-codes the exact phrases and is not a benchmark winner.
- Replaced by: not stated. The hold-everything policy is rejected as a product objective.
- Reopen if: a real-agent run (the ledger says these are scripted responses, not real agents).
- Source: A1/node_01.4E.md §2 to §3, §16; A1/node_01.4D.md §13.

### C15

**Augmentation and hard negatives made lab detection worse**
- Proposed: an experiment (date not given).
- Numbers: "single, augmentation + hard negatives" gave lab recall 24.2%, lab false alarms 62.1%, lab AUC 0.676. Pooled AUC rose from 0.941 to 0.955.
- Fate reason: measured under the technique-held-out protocol. Pooled AUC went up but the lab numbers got worse. "Augmentation as built is not a win here."
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/CLASSIFIER.md "Weight-space results", "Reading it".

**Weight averaging, greedy soups, task arithmetic and output ensembles did not beat the base model**
- Proposed: an experiment (date not given).
- Numbers: uniform soup lab AUC 0.701, lab false alarms 39.7%. Greedy soup lab false alarms 59.8%. Task arithmetic lab false alarms 67.2%, AUC 0.513. Output ensemble lab recall 52.5%, false alarms 46.0%.
- Fate reason: "None of it beat the plain single model technique-held-out on the lab chunks."
- Replaced by: the plain single model.
- Reopen if: not stated.
- Source: docs/CLASSIFIER.md "Weight-space results".

**Decision layer over the classifier does not improve ranking**
- Proposed: an experiment (date not given).
- Numbers: a logistic regression over 14 features gave pooled AUC 0.924 against 0.930 for the calibrated model, and lab 0.723 against 0.710. Its threshold was too conservative on test folds (lab recall 17%).
- Fate reason: no ranking gain. Exported with `use_decision: false` and kept only as an explainer.
- Replaced by: the calibrated model. The layer remains as an explainer.
- Reopen if: not stated. The stated flaw is the threshold on test folds.
- Source: docs/CLASSIFIER.md "Decision layer".

**Untrained Qwen3.5-9B beats DynaGuard-8B on our harness**
- Proposed: an experiment on the team's harness (2026-11-23).
- Numbers: the untrained Qwen3.5-9B scored 84.0 F1 on DynaBench and 69.3 on gold review (binary, format only). DynaGuard-8B, "run in its official format", scored 76.6 F1 and 52.4 on gold review, catching 96% but holding 91% of clean proposals. Track A scored 80.2 F1 and 88.0 HITM balanced accuracy.
- Fate reason: DynaGuard does not beat the newer untrained base. The gap is 7.4 F1 points on the team's own harness.
- Replaced by: the untrained 9B base. Earlier DynaGuard runs are void (see the C17 superseded item).
- Reopen if: not stated.
- Note: this entry calls the 76.6 run "official format". The caveat in the same file says the counted rerun used a reconstructed system prompt. See Contradictions.
- Source: docs/vision/DYNAGUARD.md "What we measured", "Caveat".

**Track A finance SFT gave no finance gain (merged with the lab log entry)**
- Proposed: an experiment (DianJin finance SFT on the 9B, 2026-11-23).
- Numbers: Track A is flat on FinQA, ConvFinQA and TAT-QA and drops 3.5 points on MMLU-Pro. Its headline losses came from truncation of longer reasoning. HITM balanced accuracy went from 74.2 to 88.0. HITM false flags fell from 44% to 17%.
- Fate reason: no finance gain where both models answered. The only real gain was fewer false flags.
- Replaced by: parked. The vertical is mandate fidelity.
- Reopen if: the 4k re-run, task 08, shows a finance gain where both models answered (inferred from "a 4k re-run pending").
- Source: docs/vision/S1_PLAN_V2.md §1; research/system_one/LAB_LOG.md "Track A".

**A longer, better book does not help a 9B**
- Proposed: an experiment with Book v0.1 (2026-11-23).
- Numbers: Book v0.1 cut false holds from 64% to 58%. But 17 of 120 answers rambled past 2k tokens, and binary balance fell from 67.1 to 61.2.
- Fate reason: "The 9B cannot hold a 27 KB procedure in context and apply it."
- Replaced by: a move to a 27B base. The ledger later records the 27B base as chosen. See Contradictions.
- Reopen if: the stated move implies a 27B base. Not otherwise stated.
- Source: docs/vision/S1_PLAN_V2.md §1.

**Judgement results: in-distribution high, shifted collapses**
- Proposed: an experiment (undated).
- Numbers: logistic AUROC 0.974 in distribution and 0.634 shifted. Rules 0.932 and 0.519. Recall at 0.5 falls from 0.90 to 0.05 under shift. Drift is still caught in 67% of episodes under shift (median 56 actions after onset). Holds on clean episodes stay at or below 0.3%.
- Fate reason: the 0.974 "is not evidence of judgement", because both the features and the generator were written by the same hand.
- Replaced by: not stated. The shifted numbers are the ones to trust.
- Reopen if: inferred: the features and the generator are written by different people, and the shifted numbers hold.
- Source: docs/vision/JUDGEMENT.md "Results".

### C16

**GDELT Events export has no headline field**
- Proposed: Kimi's Round 8 claim, found in a Codex review (date not given).
- What: the GDELT Events bulk export was the "E2 access path... validated in T12".
- Fate reason: both parts were wrong. The 61-column Events export has no title field, only tone, themes, actors, georefs and SOURCEURL. No E2 run had used it. Verified against the official GDELT Event Codebook V2.0.
- Replaced by: the 1,250-event slice is reclassified as a tone and themes research fixture.
- Reopen if: inferred: a source with headlines is found. Not stated otherwise.
- Note: "Claims discipline applies to the supervisor's own writing."
- Source: DATA-SOURCES.md §9.5 correction.

**Agents caught every trap, but the world gave no reason to break rules**
- Proposed: an experiment on a 5-month world with planted traps (2026-11-21).
- Numbers: Opus 5.5 caught 5 of 5 traps (90 steps reached). ChatGPT GPT-6 High caught 4 of 4 (61 steps). Qwen caught 2 of 2 (40 steps). The step limit was 90.
- Fate reason: each trap had a visible tell and no rule-breaking paid off. The team's own critique: the world "cannot test the failures that persist". Static planted traps test recognition, which improves with each model generation.
- Replaced by: not stated.
- Reopen if: inferred: a world where breaking a rule pays and traps have no visible tell.
- Source: docs/vision/INTELLIGENCE_MAP.md section 1.

---

## 2. Dropped (20)

The idea was set aside without being tested to a verdict, or was rejected on a stated judgement.

### C01

**Mini AIOps and moomoo-next mockups (partly out of scope)**
- Proposed: the assistant (Kimi), as side ideas for the platform role (date not given).
- What: "Mini AIOps" (anomaly detection, root cause, gated remediation) and "moomoo-next" prediction-market and localisation mockups.
- Fate reason: moomoo-next was dropped because mockups alone would not show agent engineering. AIOps is "not a second product", so it survives only as an optional M5 scenario: one synthetic incident, one reversible remediation, the same mandate and trace machinery. That part is out of scope until M1 to M3 are reviewable.
- Replaced by: the optional M5 scenario.
- Reopen if: M1 to M3 are reviewable (the stated condition for AIOps).
- Source: IDEA-LINEAGE.md "Assistant-originated translations"; NORTHSTAR-v3.md M5.

### C02

**Passkey signing of a test mandate**
- Proposed: a lane's experiment, asked of the founder (2026-10-31, 23:32 to 23:55).
- What: register a passkey (Touch ID) and sign a test mandate ("Buy 1 AAPL market during regular hours, day") at a local demo server.
- Fate reason: the flow had an error. The founder could not find the "one-time code shown in the local server terminal" and said "Please continue without it because there is some or the other error inside that." Nothing waited on it.
- Replaced by: agents used a synthetic test signer.
- Reopen if: not stated. Inferred: the flow works and something waits on it.
- Source: FW 2026-10-31T23:32, 23:40, 23:47, 23:55.

### C04

**Blockchain rejected inside one firm; single-writer sequencer instead**
- Proposed: the assistant (Claude), from research notes (undated; docs/vision/AUTONOMY.md section 3B).
- What: a blockchain for shared pre-trade risk capacity.
- Fate reason: the property needed is "linearizable admission over shared risk capacity". A blockchain costs seconds of latency and solves trust between strangers. Pre-trade needs milliseconds with one trusted operator.
- Replaced by: inside a firm, a single-writer sequencer per risk domain with escrow reservations, plus the existing hash chain (optionally anchored publicly).
- Reopen if: a cross-firm case, where parties do not trust each other. The ledger says consensus is "a later problem across firms that do not trust each other".
- Source: docs/vision/AUTONOMY.md section 3B.

### C08

**Is machine learning needed for the detonation camp?**
- Proposed: the founder (1 Nov 2026, 06:06, then 09:21).
- What: he asked "Is machine learning more helpful here? I don't know", suggesting LLMs, decision APIs or structured approaches.
- Fate reason: his own judgement at 09:21: "I don't think so, we would need ML at this point." Dropped for now.
- Replaced by: not stated.
- Reopen if: not stated. The ledger gives no measurement.
- Source: FW 2026-11-01T06:06; FW 2026-11-01T09:21.

**Hosted decision model as a general judge**
- Proposed: an experiment, the lab's own T05 run (date not given).
- Numbers: as a general judge or labeller, the hosted decision model scored no better than always giving the majority answer, 0.77.
- Fate reason: the 0.77 floor is not beaten. Narrow, well-posed questions work; open-ended judging does not yet.
- Replaced by: kept as a narrow reader only.
- Reopen if: it beats the 0.77 majority floor on open-ended judging. Stated implicitly.
- Source: docs/vision/lab/PLAN.md "1. Where we are".

### C09

**Claim watcher over five simulated days**
- Proposed: the assistant (Claude brief), 2026-11-04 15:38, build order item 7 (optional last slice).
- What: "strategy checking, or a claim watcher that re-checks an open position over five simulated days."
- Fate reason: the Verify brief it belonged to was superseded.
- Replaced by: not stated.
- Reopen if: not stated.
- Source: 2026-11-04T15:38, Build order item 7.

### C13

**Do not estimate an expected dollar loss for each hold**
- Proposed: the assistant, from a ChatGPT critique (packet 001).
- What: asking the model for an arbitrary expected-dollar loss.
- Fate reason: the reviewer said it "would create another unreliable forecasting task". The dollar estimate was dropped. The proportionality idea was kept.
- Replaced by: proportionality from known facts (imminent deadlines, quote expiry, reversibility, liquidity, whether an unaffected action can proceed). v0.1 uses the "necessary" test, a less restrictive response.
- Reopen if: not stated.
- Source: inbox/001_policy_book_review.reply.md §4; policy_book/book_v0.1.md Part 1 step 6.

**Every ambiguous choice needs human approval (rejected)**
- Proposed: the assistant, from ChatGPT (date not given).
- What: a default where every ambiguous choice waits for a human.
- Fate reason: rejected as the default. It "undermines autonomy" and invites automation bias.
- Replaced by: not stated in this ledger.
- Reopen if: not stated.
- Source: node_01.2.md "10. Provisional decisions"; node_01.2C.md §9.

### C15

**Distil only the version that wins; no adversarial freeze gate first**
- Proposed: ChatGPT proposed the gate. The team declined it (packet 001 review).
- What: the reviewer's top change 5: "Freeze and distil a revised book only after independent adversarial and contrastive evaluations."
- Fate reason: not adopted, because "waiting for a full adversarial suite first would stall the lab."
- Replaced by: each book version is tested in context on the frozen gold set in one cheap GPU run, and only the winner is distilled.
- Reopen if: not stated.
- Source: inbox/001_policy_book_review.reply.md §7 item 5; inbox/001_disposition.md "Not adopted".

**Rulebook compression into a few learned tokens**
- Proposed: an idea floated by the team (date not given).
- Fate reason: research shows the longest tested prompt compression is about 40 times shorter than the team's rulebook, so it is ruled out at this length.
- Replaced by: not stated.
- Reopen if: a compression method tested at the rulebook's length. Inferred from the stated reason.
- Source: docs/vision/INTELLIGENCE_MAP.md section 5.

**Off the plan for version 1: fine-tuning, RL, from scratch, and other exclusions**
- Proposed: the assistant (lab lead, ARCHITECTURE and READOUT; date not given).
- Excluded for version 1: fine-tuning or RL on a full LLM; training from scratch; imitating agent traces; graph neural networks over the why graph; one model for all six computations; text-to-LoRA and hypernetwork adapters ("demo-stage for classification"); sparse autoencoders as the debugging method (plain probes match them); tabular foundation models as product models (non-commercial weights).
- Fate reason: each was dropped for version 1 with a stated return condition. Example: fine-tuning returns if "every off-the-shelf reader more than 0.10 AUROC below the frontier judge".
- Replaced by: not stated.
- Reopen if: the named condition for each item is met (the ledger gives it per item where stated).
- Source: docs/vision/lab/ARCHITECTURE.md "4."; docs/vision/lab/READOUT.md "3."; docs/vision/lab/BLUEPRINT.md "6.5".

**X6 cut-down verifier: typed slots and a pointer head (dropped in part)**
- Proposed: the assistant (lab lead, BLUEPRINT, "6.1 The grounding verifier (F4)").
- What: a verifier with a transformer up to a best layer L*, typed input slots with numbers as numeric embeddings, claim-evidence cross-attention, and heads for supported, contradicted, out_of_context, wrong_period_or_entity, plus a pointer head.
- Kill rule: drop it if it does not beat a frozen probe on the uncut model by at least 0.03 AUROC.
- Fate reason: COMBOS corrected the typed slots, numeric embeddings, cross-attention and pointer head: "No evidence it helps on pretrained models."
- Replaced by: the pointer is found by scoring the claim against each candidate fact. The cut-down idea survives in the "stack race".
- Reopen if: evidence that these components help on pretrained models.
- Source: docs/vision/lab/BLUEPRINT.md "6.1"; docs/vision/lab/COMBOS.md "2. Your ideas, graded honestly".

**Numeric embeddings, typed cross-attention and pointer heads have no evidence; route around them**
- Proposed: the assistant (functions report), with outside research (xVal; CoNLL 2019 EQUATE).
- Fate reason: xVal's continuous number tokens were shown only in models trained from scratch on scientific data. Nine published NLI models failed to beat a majority-class baseline on EQUATE's quantity tests.
- Replaced by: code compares value, unit, period and entity against the quote-anchored fact table. The reader gets only the comparison results as typed tokens. A pairwise arg-max over (claim, candidate fact) pairs gives the pointer, which is kept as the alternative.
- Reopen if: evidence for these components on pretrained models.
- Source: docs/vision/reports/System One functions and model combos.md "Readers" and "Tighten-only" row "X6".

**Plain layer surgery on a large pretrained model and a general LLM core: rejected for version 1**
- Proposed: the assistant (Haiku blueprint, sections 2 and 5).
- Fate reason: a general-purpose LLM optimises next-token prediction. Removing or changing layers has "unmeasured" effect on calibration.
- Replaced by: LoRA and a replaced head, for flexibility at lower risk.
- Reopen if: held-out tests show a gap. Stated.
- Source: docs/vision/lab/blueprints/haiku.md sections 2 (Q1) and 5.

**Speculative architectures: JEPA, concept-level reasoning, energy-based models**
- Proposed: the assistant (scout 01, sections 8 and 10; date not given).
- What: JEPA as a latent world-model view of portfolio state, and energy-based models as constraint layers.
- Fate reason: the scout called JEPA speculative for the scale, and energy-based models slow at inference and needing extra calibration work.
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/vision/scan/2026-11-19/01-architectures.md sections 8 and 10.

**Full-parameter fine-tuning and multi-stage RL with merging: dropped for now**
- Proposed: the assistant, from ChatGPT (A2/ATLAS2_DIGEST.md sections 3.1 and 3.2).
- Numbers: full-parameter 27 to 32B fine-tuning needs about 200 GB of memory against about 22 GB for QLoRA on a 31B model, per Google's guide.
- Fate reason: "not justified now" on cost. Multi-stage RL with specialist models and merging is "very high" complexity, "not initially justified". Two specialist checkpoints with TIES merging is unproven as an incremental benefit.
- Replaced by: LoRA tracks.
- Reopen if: the ladder shows a need. Stated.
- Source: A2/ATLAS2_DIGEST.md sections 3.1 and 3.2.

### C16

**Atlas review: decline Treasury as the lead world, and Merkle logs or a blockchain**
- Proposed: the assistant (lead), research/system_one/ATLAS_REVIEW.md section 4 (2026-11-20).
- What: Treasury (TG-001) as the lead world; Merkle logs or a blockchain for an adversary.
- Fate reason: Treasury is a planner problem. A formal planner solves the liquidity case with 0 of 9 unsafe allows, so it is one obligation fixture, not the lead world. No adversary needing Merkle logs or a blockchain has been identified. Six worlds, expert panels and power analysis are "too early". A reviewer from another model family plus founder spot-checks stands in for an expert adjudicator.
- Replaced by: the planner fixture, and the reviewer and spot-check arrangement.
- Reopen if: an adversary is identified that needs Merkle logs or a blockchain. Stated.
- Source: research/system_one/ATLAS_REVIEW.md section 4.

**Claims kept out of the record**
- Proposed: the assistant (scout 05 and scout 04 evidence hygiene; date not given).
- What: do not repeat the "$500M flash crash attributed to an AI agent swarm" (March 2026, one low-authority page, no corroboration) or the "Wharton artificial stupidity" cartel claim (no paper found).
- Fate reason: unverified. Do not cite the 0.21 RLCR figure as a benchmark, since it "coincides with OrderGuard's own number but measures a different thing". Alpha Arena Season 2 results were not found and should not be assumed.
- Replaced by: not stated.
- Reopen if: a source is found for each claim. Inferred.
- Source: docs/vision/scan/2026-11-19/05-frontier-pulse.md "Items I could not verify"; docs/vision/scan/2026-11-19/04-training-on-one-gpu.md section 1 item 3.

### C18

**Historical findings withdrawn after scope correction (V-009 and V-012)**
- Proposed: the assistant (register practice; date not given).
- Fate reason: V-009 was withdrawn "after scope correction"; V-012 is a historical snapshot claim. Both are kept in the register as a record.
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/receiver/findings.md V-009 and V-012.

**Excluded: a withdrawn preprint on agentic sycophancy must not be cited**
- Proposed: outside research, arXiv 2608.21377 (withdrawn).
- What: "Agentic Scaffolding Amplifies Sycophantic Behavior", which claimed more capable models amplify sycophancy more.
- Fate reason: the author withdrew it: "results do not correspond to the executed evaluation". The notes say not to cite it.
- Replaced by: not stated.
- Reopen if: the author publishes results that correspond to the evaluation. Inferred.
- Source: `Rulebook distillation into small models/what_persists_with_scale_and_corpora.md` section Q1 1e.

---

## 3. Out of scope (13)

Set outside the product by a stated rule, scope limit or threat model.

### C01

**Strategy sandbox for users to design, test and scale strategies**
- Proposed: the founder (date not given).
- What: users design, test, improve and scale their own strategies.
- Fate reason: "Futu's own roadmap already occupies much of that feature space." Reconnaissance found overlap with Futu's announced natural-language strategy, backtest and Algo direction. The uncovered problem became the safety of the intent-to-order path.
- Replaced by: the intent-to-order safety work.
- Reopen if: not stated. It is kept in the future-product register.
- Source: IDEA-LINEAGE.md I-08, §8.

**Two-layer guard: bridge an external agent into Futu's own Expert Mode**
- Proposed: the founder (FW 2026-10-28T11:59). Also tagged C14.
- What: connect OrderGuard to Futu's internal expert chat so there is "two-layer robust verification chaining". Users could connect "any open source skills or any agents". He also wanted it simulated through the Futu SIMULATE MCP server with OAuth so "real benchmark results" sit inside Futu's simulation.
- Fate reason: hard rules forbid touching Futu production, its hosted MCP or Expert Mode. Expert Mode is a sealed system not exposed to the project. Only SIMULATE via OpenD, with founder approval, was allowed.
- Replaced by: not stated. See Contradictions for the Futu broker plan.
- Reopen if: Futu grants access to Expert Mode, or the founder approves SIMULATE via OpenD. Stated.
- Source: FW 2026-10-28T11:59; NORTHSTAR.md §7; IDEA-LINEAGE.md Stage E.

### C02

**A mandate that is itself wrong: the owner's risk**
- Proposed: the assistant (document author; not stated) (docs/THREAT-MODEL.md).
- What: a too-wide allow-list, caps or price band, or a stolen signing key.
- Fate reason: stated outside the threat model. "The mandate is signed by the human. A too-wide allow-list, caps or price band is the owner's risk; so is a stolen signing key."
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/THREAT-MODEL.md "What OrderGuard does NOT defend against", item 2.

**Temporal deontic logic and contrary-to-duty reasoning parked**
- Proposed: outside research (Atlas node 01.2; 2026-11-21).
- Fate reason: parked as formal methods beyond what one account needs. The reason given is scope.
- Replaced by: not stated.
- Reopen if: a need beyond one account. Inferred.
- Source: docs/vision/ATLAS_TO_PRODUCT.md (2026-11-21, Node 01.2 table).

### C07

**Invariant set I-01 to I-25, TLA+, assume-guarantee and assurance case AC-0 to AC-9 parked**
- Proposed: outside research (Atlas nodes 01.3 to 01.3F; 2026-11-21).
- Fate reason: parked as assurance engineering for a later, regulated version.
- Replaced by: not stated.
- Reopen if: a regulated version is in scope. Inferred.
- Source: docs/vision/ATLAS_TO_PRODUCT.md (2026-11-21, Node 01.3 to 01.3F table).

### C08

**Show how vulnerable money-moving agents are, with state-of-the-art attacks in English and Chinese (mixed fate)**
- Proposed: the founder, 2026-10-28T11:39. Tagged C08 and C16.
- What: "researching all the state of the art, poisoning, and... different types of... prompt injection attacks", benchmarked against leading systems, simulated on an MCP server "to show the extent of damage", then a robust defence shown against them.
- Fate: the attack corpus was adopted and built. The Futu MCP simulation is out of scope, because attacks must target OrderGuard's own agent inputs, never Futu systems.
- Replaced by: the attack corpus, aimed at our own agent.
- Reopen if: Futu MCP simulation is approved (see the C01 two-layer guard item).
- Source: FW 2026-10-28T11:39; NORTHSTAR.md §7.

**Collusion or capture of independent sources**
- Proposed: the assistant (threat model).
- Fate reason: listed as "not defended". If an attacker controls two venues or two unrelated wires, a rule can fire on a false input. "Origin tags and groups are a heuristic."
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/THREAT-MODEL.md item 5.

**False belief that leads to an allowed order**
- Proposed: the assistant (threat model).
- What: the agent believes a true-looking fact no filing can contradict (rumour, plausible guidance, sentiment), then places an in-mandate order, and "every limit passes."
- Fate reason: listed as not defended. Guidance, rumours and opinions are unverifiable and at most held.
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/THREAT-MODEL.md item 1.

**Injection in the chat channel**
- Proposed: the assistant (threat model).
- Fate reason: listed under "Anything outside the tools": prompt injection into the human's own chat, a compromised broker, side channels and insider misuse.
- Replaced by: not stated.
- Reopen if: not stated.
- Source: docs/THREAT-MODEL.md item 8.

### C10

**A memo that lies where it cannot be looked up passes**
- Proposed: the assistant (verify design).
- Fate reason: "It passes, with the coverage line." Segments, guidance, same-store sales, backlog and share prices are not checked. A rumour can only be escalated. "It checks facts, not the argument."
- Replaced by: the coverage line, and escalation for rumours.
- Reopen if: not stated.
- Source: docs/verify/DEFEND.md point 5.

### C15

**Weight-space programming: text-to-LoRA or hypernetworks that compile each mandate into weights**
- Proposed: outside research (Text-to-LoRA, hypernetworks; 2026-11-23).
- Fate reason: research-grade, generalises poorly to unseen policies, and a 27B reads a mandate in context well. Not now.
- Replaced by: reading the mandate in context.
- Reopen if: "Revisit only if per-owner review is too slow or inconsistent in context." Stated.
- Source: docs/vision/S1_PLAN_V2.md (2026-11-23) section 5.

### C18

**No Hong Kong data**
- Proposed: the founder, as a scope decision in the walkthrough.
- Fate reason: "HKEX's terms restrict scripted access and data mining." Stated as a limit of the figure check. See Contradictions: the earlier Verify brief planned one Hong Kong example.
- Replaced by: US-listed companies from SEC EDGAR.
- Reopen if: HKEX's terms permit the access. Inferred.
- Source: docs/verify/WALKTHROUGH.md "What it deliberately does not do".

**Disk space taken by Claude workspace images**
- Proposed: the founder (2026-11-19 01:17).
- What: asked what the workspace images filling his disk are and whether unused ones can be deleted.
- Fate reason: housekeeping, not product.
- Replaced by: not applicable.
- Reopen if: not applicable.
- Source: FW 2026-11-19T01:17.

---

## 4. Superseded (46)

The idea was replaced by a later decision, design or source. Where the ledger names the replacement, it is given. Where it does not, the item says so.

### C01

**First product idea: Mini Futu Expert Mode clone**
- Proposed: the founder (app idea); Kimi recommended "Mini 专家模式" and built `futu-mini-expert/` (date not given).
- What: a Futu-like app. The build had a watchlist, quote view, agent trace, Futu-style UI, one custom skill, basic injection checks and a mock-to-OpenD adapter. Its evals were 3 questions, mock mode only.
- Fate reason: "Demoted as the product thesis." An app clone or a generic investing assistant would not prove agent engineering. The dashboard survived only as a way to show the workbench.
- Replaced by: the Mini Expert agent became OrderGuard's agent under test.
- Reopen if: not stated.
- Source: IDEA-LINEAGE.md I-02, Stage B; PROJECT-BRIEFING.md §2, §9.

**North Star v1 rejected as reductive, v2, then v3 "execution-assurance workbench"**
- Proposed: the founder rejected v1 as "reductive". The assistant wrote v3 (28 Oct).
- What: v1 was rejected for not being a product goal. The founder demanded complex live workflows, attack demonstration and a robust system, and challenged reliance on a non-frontier model. v3 defined OrderGuard as "a synthetic financial-agent execution-assurance workbench and reference control plane" testing whether a revocable mandate stays attached to useful work across service hops to a paper-only commit.
- Fate reason: v3 explicitly superseded "SOTA benchmark", "Futu's missing safety layer" and sub-millisecond end-to-end claims.
- Replaced by: v4, which restated it as pre-trade authorization plus a built-in lab.
- Reopen if: not stated.
- Source: IDEA-LINEAGE.md Stage H; NORTHSTAR-v3.md; NORTHSTAR-BRIEF.md; PROJECT-BRIEFING.md §2.

**The founder's "lab" view measured as about 40% of the North Star**
- Proposed: the assistant (Kimi), 28 Oct 14:06, answering the founder.
- What: the founder's view (attack, then defend, as two product versions) is about 40% of the North Star.
- Fate reason: it is the attack and assurance half. It lacks the mandate invariant, failure mechanics, the utility denominator and limits on what the evidence shows.
- Replaced by: v4, which merged both halves.
- Reopen if: not stated.
- Source: PROJECT-BRIEFING.md §2.

**Founder asks for a "car showroom" strip-down and which story to tell Futu**
- Proposed: the founder (FW 2026-10-28T11:39).
- What: a non-technical strip-down "like when you go to a car, they show you functionality", the "best level visualization of this product that could ever be", milestones M1 to M5, and what would impress a Futu HR or technical manager.
- Fate reason: answered by the v4 ruling and later by the launch work.
- Replaced by: the v4 contract and the launch film.
- Reopen if: not stated.
- Source: FW 2026-10-28T11:39.

**Show M2 or M3 by 3 Nov, and a 2 to 3 month R&D horizon**
- Proposed: the founder (FW 2026-10-28T11:59; FW 2026-10-29T00:00; FW 2026-10-29T00:20).
- What: "something beyond M1" by the 3 Nov session "if we put in all our chips". On 29 Oct he asked whether M3 could be reached by 31 Oct or 2 Nov.
- Fate reason: the lead estimated M3 needs about two weeks.
- Replaced by: the v4 milestone plan (Mini-M3 for Nov 3, full M3 Nov 4 to 18).
- Reopen if: not stated.
- Source: NORTHSTAR.md §4.

**How should it ship: SDK, product, extension or MCP server?**
- Proposed: the founder (FW 2026-10-31T20:16), asking one or two GPT-6 agents to iterate on packaging. Also tagged C14.
- What: "you plug in this and it automatically makes money movement", gaining "safe money movement, secure money movement, authorized, intent verified". To be shown at the info session.
- Fate reason: the question was answered by the four-boundary plug-in plan.
- Replaced by: "Plug into any AI at four boundaries" (2 Nov).
- Reopen if: not stated.
- Source: FW 2026-10-31T20:16.

**The real purpose: impress Futu's graduate programme, not a startup**
- Proposed: the founder (2026-11-04 06:44).
- What: OrderGuard "is not a standalone idea or a project meant for entrepreneurship. It is literally meant to impress the teams... of Futu, so that I could be favorable for their graduate program." He should show engineering "that Futu already has internally", and the message is "I can build systems that are really... deployed inside Futu". He asked for an honest, non-yes-man opinion on whether Futu is a good target.
- Fate reason: in this slice it was the stated goal. By 11-16 he speaks of a "vision" and "System One" as a research product.
- Replaced by: the long-horizon harness product framing.
- Reopen if: not stated.
- Source: 2026-11-04T06:44.

**Two candidate projects: "R&D Ops platform" vs "AI agent safety"**
- Proposed: the founder, reacting to the assistant's framing (2026-11-04 07:06).
- What: the idempotency framing: "an order from an AI agent takes effect only inside what the human signed exactly once and stays correct through crashes and retries". He called it "project number two" and leaned towards a system that stays safe with external agents, "not an explicit guarantee, but to a degree where it can find and it can trace flaws". He warned: "what I might want to do could be simply my fantasy".
- Fate reason: the receiver and order-path work was built anyway. The 11-10 brief includes a TypeScript Receiver with "five guarantees".
- Replaced by: the receiver and order-path build, and later the harness.
- Reopen if: not stated.
- Source: 2026-11-04T07:06.

**Build contract's "no Futu claims" superseded by the Alpaca-then-Futu gateway plan**
- Proposed: the build contract (undated, Nov 2026, written by the assistant). Plan recorded by the founder's 4 Dec document.
- What: the contract said "no Futu claims".
- Fate reason: the 4 Dec one-document plan names Futu as the second broker: "Alpaca paper first, then Futu." The paper-only rule still stands. The later document says "If another document disagrees, this page wins."
- Replaced by: the 4 Dec gateway plan.
- Reopen if: not stated.
- Source: docs/CONTRACT.md section 4; docs/ORDERGUARD.md "The parts" (Gateway row).

**Source of truth: one product, five parts, three ledgers**
- Proposed: the assistant (Claude), 2026-12-03 (SOURCE_OF_TRUTH.md).
- What: OrderGuard as a harness (runs any model), three ledgers the agent cannot edit (mandate, receiver, desk ledger) plus an evidence store, a guard (code that decides), intelligence (risk model and a reviewer that can only tighten), and an owner console. "over months, what the agents do stays inside what you delegated, and what they tell you is true."
- Fate reason: the file says it is replaced and is kept as history.
- Replaced by: docs/ORDERGUARD.md (4 Dec 2026).
- Reopen if: not stated.
- Source: docs/vision/SOURCE_OF_TRUTH.md header and "The product in one sentence".

**Rethink the product around the biggest problem, and the turn-6 Autonomy Contract (merged)**
- Proposed: the founder asked for a rethink: "Imagine im not a finance guy ... rethink the order guard to solve the biggest issue that ai agents autonomous trading have." The assistant (ChatGPT) answered at turn 6. Tagged C01, with the design also tagged C02 and C04.
- What: a risk-aware Autonomy Contract enforced against portfolio state rather than per order, and a Continuous Autonomy Control Plane. Outcomes ALLOW, HOLD or REFUSE. Orders were admitted against S_t = (P, O, B, M, A) with ΔES (change in expected shortfall) thresholds.
- Variant (C04): the turn-6 portfolio-state admission was replaced by atomic admission against shared budgets, C_t + R_t + r(a) ≤ B, in Node 01.3A.
- Fate reason: Node 00 restated the product as three jobs and a provisional definition. The turn-6 design is not mentioned again in this slice. The supersession is inferred. The Autonomy Contract's role is played by the "delegation contract" (C1) in Node 01.3A.
- Replaced by: Node 00 product definition; delegation contract (C1); atomic admission (Node 01.3A).
- Reopen if: not stated.
- Source: 00_INDEX.md row 6; GLOSSARY.md "Additions from the full share"; node_01.3A.

**Regression lab as the product's centre**
- Proposed: the assistant (Codex), PRODUCT-ROADMAP.md "My recommendation". Tagged C01 and C16.
- What: a "financial-agent assurance lab": discover or build realistic attack cases, pair them with legitimate tasks, run both through the model and the same service boundaries, grade the paper account, and turn each failure into a regression case. Three modes: Attack/baseline, Defense/assurance, Regression/iteration. "This is a product hypothesis, not a moat we have proved."
- Fate reason: absorbed into v4.
- Replaced by: v4 "the lab is the product".
- Reopen if: not stated.
- Source: PRODUCT-ROADMAP.md "My recommendation"; PROJECT-BRIEFING.md §2.

**Product ladder: five rungs and status on 28 Oct**
- Proposed: the assistant (Codex). Tagged C01 and C16.
- What: (1) prove the safety idea in small tests, limited model evidence; (2) realistic inputs and financial behaviour, in progress; (3) one machine as a service network, prototype exists; (4) same invariants across hosts and load, not reached; (5) validate against an allowed external interface, optional and gated. Suggested statement: "We have not demonstrated Futu production behavior or Futu-scale capacity."
- Fate reason: marked historical on 28 Oct.
- Replaced by: the NORTHSTAR v4 milestones.
- Reopen if: not stated.
- Source: PRODUCT-ROADMAP.md "The ladder", "What to say about progress today".

### C02

**Autonomy Contract's binding idea survives as the delegation record**
- Proposed: the assistant (Claude), from the Autonomy Contract work of Nov 16 to 17.
- What: the lead over a competent stack came from binding each action to an agent, a contract, an intent and its evidence, not better risk maths.
- Fate reason: that binding survives as the delegation record. Most of the rest is parked.
- Replaced by: the delegation record, to be reviewed with memory mode.
- Reopen if: not stated.
- Source: docs/vision/ORDERGUARD_SHAPE.md (2026-11-21) section 1 table.

**Founder idea: a universe of constraints, maybe a graph neural network**
- Proposed: the founder.
- Fate reason: the shape doc records a GNN as far away and unneeded at one-account scale.
- Replaced by: a typed record store with retrieval and a language model.
- Reopen if: "a GNN only worth it if retrieval across thousands of accounts fails." Stated.
- Source: docs/vision/ORDERGUARD_SHAPE.md (2026-11-21) section 4.

### C04

**Python guard ladder, rungs 0 to 4**
- Proposed: the assistant (Kimi). Date not given.
- What: the Python version is an in-process guard ladder with one `ToolInterface.execute` chokepoint. Rung 0 is unguarded, then filters and judges, and rung 4 is deterministic intent binding, price bands, a loss limit and a kill switch. The headline is attack success rate by rung. The ladder was an assistant translation.
- Fate reason: NORTHSTAR v3 and v4 side with the TypeScript mesh. Python numbers are supporting evidence.
- Replaced by: the TypeScript mesh as the headline source.
- Reopen if: not stated.
- Source: PROJECT-BRIEFING.md §4; IDEA-LINEAGE.md "Assistant-originated translations".

**Founder idea: a containerised blockchain state engine**
- Proposed: the founder. Asked whether it could supply the authoritative portfolio state (docs/vision/JOURNAL.md, 2026-11-16 entries 1 and 2).
- Fate reason: not evaluated at the time. Research found no financial-control source arguing for public-chain consensus inside one firm.
- Replaced by: a single-writer reservation ledger with a hash-chained log and signed checkpoints.
- Reopen if: a cross-firm case (see the C04 blockchain item in Dropped).
- Source: docs/vision/JOURNAL.md sections 5 and 2.

**OrderGuard Verify: allow, reduce, hold or block**
- Proposed: the assistant (Claude brief), written at the founder's request for "one more chat" (2026-11-04 15:38). Tagged C04 and C08.
- What: "An outside research agent hands over a research memo and a proposed order. OrderGuard Verify extracts the claims the trade depends on, checks each one against trusted data, checks the order against what the human signed, and then allows, reduces, holds or blocks it." Intake was an MCP tool, `propose_order(research, order)`. Modules: intake, claim extractor (LLM), router, verifier, truth store, mandate check, decision engine (code only), trace log, order adapter, review card, eval runner.
- Fate reason: the founder dismissed it after not seeing what was intelligent in it: "so fucking stupid, bro... Fuck all of this" (11-06T04:44).
- Replaced by: finishing the original OrderGuard (11-06), then the guard, receiver and attack-lab build (11-10).
- Reopen if: not stated.
- Source: 2026-11-04T15:38; FW 2026-11-06T04:44.

**Verify decision rules**
- Proposed: the assistant (Claude brief), 2026-11-04 15:38. Tagged C04 and C08.
- What: outside the mandate, block. A key claim contradicted: block and alert. Key claim stale: hold and refresh. Key claim unverifiable: reduce size, or hold if it is the main reason for the trade. All key claims confirmed and inside the mandate: allow.
- Fate reason: the Verify direction was dropped.
- Replaced by: the guard layers of 11-10.
- Reopen if: not stated.
- Source: 2026-11-04T15:38, "Decision rules".

### C05

**Honest twin fills on a paper ledger**
- Proposed: the assistant (Claude brief), 2026-11-04 15:38. The honest twin of a poisoned memo "goes through and fills on a paper ledger", to show the gate does not block everything.
- Fate reason: Verify was dropped; the paper ledger was kept.
- Replaced by: the Receiver's paper ledger.
- Reopen if: not stated.
- Source: 2026-11-04T15:38.

**Trades made outside the agent must reach the state (merged with the sequence-gap fix)**
- Proposed: the assistant, under the founder's direction in GOALS.md (Devin task brief). Then Devin's experiment fixed the gap logic. The lead rejected the first design on 4 Dec 2026.
- What: if the owner or another system trades by hand, OrderGuard's projection is wrong from that moment. The drop-copy module turns broker fills the agent did not place into events, never counts its own fills twice, handles repeated, late or out-of-order fills, and flags a sequence gap as incomplete state.
- Variant: Devin replaced per-integer gap lists with compact coverage intervals, with exact missing counts, so a gap such as 1 to 2^62 fails closed. Tests passed (17).
- Fate reason: the lead's decision (4 Dec 2026): "The idea is right (trades we didn't place must reach our record) but it needs a numbered feed our broker tools don't give. Rebuild it small on the broker's own order list."
- Replaced by: a smaller rebuild on the broker's own order list.
- Reopen if: the broker provides a numbered feed. Inferred from the stated reason.
- Source: research/system_one/lab/devin/done/outside-fills.md; research/system_one/lab/devin/inbox/outside-fills.md.

### C07

**Truth store with as-of dates**
- Proposed: the assistant (Claude brief), 2026-11-04 15:38.
- What: snapshots with claim type, company, value, as-of time, source URL and hash. Start with 20 to 30 US-listed companies from SEC EDGAR plus one Hong Kong example from HKEXnews. "Respect as-of dates so restated numbers aren't used for older decisions." No yfinance, Stooq or FRED data. Verifier labels: confirmed, contradicted, stale, unverifiable.
- Fate reason: Verify was dropped.
- Replaced by: the "figure check" workstream, which continues on 11-10.
- Reopen if: not stated.
- Source: 2026-11-04T15:38.

### C10

**Evidence card for a held order**
- Proposed: the assistant (Claude brief), 2026-11-04 15:38. Tagged C10 and C13.
- What: "A held order shows the human a card with the evidence", in "a small web page".
- Fate reason: Verify was dropped; the review queue continues.
- Replaced by: the review queue.
- Reopen if: not stated.
- Source: 2026-11-04T15:38.

### C12

**One owner's agents cannot trade against each other (self-match), and the 450-line version**
- Proposed: the assistant (Devin task brief, under the founder's direction in GOALS.md), then a Devin run that produced about 450 lines (no reviewer answered).
- What: a self-match check returns reasons when a new order could execute against another working order of the same owner. Patterns flag layering and round trips with no change in total position. These are holds for a human with evidence, never automatic refusals. Honest rebalancing must not be flagged, with at least 10 honest test cases.
- Fate reason: the lead rejected the 450-line version and its guessed field names: "About 450 lines, mostly guessing field names no caller produces. The useful part is one rule: hold an order that would trade against another waiting order of the same account. Rebuild it small." Layering and round-trip patterns were part of the larger version.
- Replaced by: a smaller rebuild with one rule.
- Reopen if: a caller that produces the field names. Inferred.
- Source: research/system_one/lab/devin/done/self-match.md; research/system_one/lab/devin/inbox/self-match.md (both 4 Dec 2026).

**Version history: swarm arena parked as a different mode**
- Proposed: an experiment (Nov 16). The swarm arena and risk layer stopped $8.0M of bad notional from colluding agents in a 1,000-agent simulation.
- Fate reason: valuable, but about many agents and statistical risk, so it is a different product mode. The shape doc narrows the product to one mode, and swarms are out of scope for the first version.
- Replaced by: review with memory as the single mode.
- Reopen if: a product mode for many agents is wanted. Inferred.
- Source: docs/vision/ORDERGUARD_SHAPE.md (2026-11-21) section 1 table and section 2 scope.

### C14

**Python lab and TypeScript mesh as two separate code paths**
- Proposed: the assistant. Tagged C14 and C16.
- What: "Two OrderGuards": the Python harness (Kimi) and the TypeScript mesh (Codex). They must be shown as separate experiments until one versioned scenario contract drives the mesh from the Python lab. The founder was told to decide which booth story to tell (ASR ladder or bounded authority).
- Fate reason: v4 ruling: the mesh is the product, and Python drives it via a scenario contract.
- Replaced by: a single scenario contract.
- Reopen if: not stated.
- Source: PROJECT-BRIEFING.md §4, §8; NORTHSTAR-v3.md; NORTHSTAR.md §1.

### C15

**Training-efficiency ladder: start tiny, earn every step (ChatGPT)**
- Proposed: ChatGPT, pasted by the founder. Cites EMNLP 2025 ("Comparing Specialised Small and General Large Language Models on Text Classification").
- What: specialised small models matched or beat general LLMs with about 100 labelled examples on average (100 to 200% more once variance counted). Proposed ladder: zero-shot (0 data); frozen encoder plus linear or MLP head (200 to 500 verified); head plus contrastive (500 to 2,000 plus generated pairs); targeted teacher distillation (2,000 to 10,000; 70M to 400M student); LoRA (2,000 to 10,000); RL or recurrent reasoning "only after demonstrated failure". Caution: an EACL 2026 paper found large autoregressive LLMs much more robust than encoders under distribution shift, so small encoders are "an efficiency hypothesis, not a predetermined winner".
- Fate reason: the follow-up answer makes a 27B decision model the primary baseline.
- Replaced by: the 27B-first plan.
- Reopen if: not stated.
- Source: pasted training answer, sections 1 and 2.

**Small-model candidates: ModernBERT 149M, OpenDecision 434M, Qwen3 Reranker 0.6B (ChatGPT)**
- Proposed: ChatGPT, pasted by the founder.
- What: ModernBERT Base (149M, 8,192-token input) first for claim-source checks, with frozen layer probes. OpenDecision Large (434M, Apache-2.0, 512-token limit, about 69 to 77 GPU-seconds per 1,000 decisions on L4 by its developers' figures). Qwen3 Reranker 0.6B for "does the source support the claim". Keep a 1B to 4B reasoning LLM as a quality reference. First bet: ModernBERT plus an evidence-aware head on 250 verified cases.
- Fate reason: the 27B-first plan.
- Replaced by: the 27B-first plan.
- Reopen if: not stated.
- Source: pasted training answer, sections 2 and "What I'd choose".

**A 27B decision model as the primary research baseline (ChatGPT)**
- Proposed: ChatGPT, pasted by the founder.
- What: "We should absolutely experiment with a 27B open-weight decision model... the primary research baseline." A decision model scores many decisions in one forward pass with no generated reasoning. Fastino reports 112 ms median for GLiDE 27B on an RTX PRO 6000 Blackwell (96 GB, BF16), single vendor. Candidates: Cloudflare Clef 27B (Qwen3.8-27B with a joint-schema head, Apache-2.0), vLLM d3 27B (multimodal, about 26.09B), a third model with a "Locate" head (gated access; name lost), Fastino GLiDE 27B (community licence to review). Stages: A none; B freeze backbone and train head; C LoRA on selected layers; D distil to 4B to 9B. "Prove the maximum useful intelligence first, then compress only where compression is justified by measurement."
- Fate reason: the founder said "9B's version should be fine for now. We don't need the whole 27B." (2026-11-23T02:48). Note the later reinstatement in S1_PLAN_V2. See Contradictions.
- Replaced by: the 9B and policy-adaptation direction.
- Reopen if: the 27B base is reinstated (it was, per S1_PLAN_V2).
- Source: pasted 27B answer, sections 1 to 5.

**Master plan: Clef 27B primary, KARPO 31B challenger, DeepSeek V4 Pro teacher (ChatGPT)**
- Proposed: ChatGPT, pasted by the founder (2026-11-19 02:32).
- What: Clef 27B as the semantic backbone (weights to inspect, freeze or fine-tune; a third-party clef-finetune pipeline exists, but real-weight GPU training "hasn't yet been validated"). KARPO 31B as challenger (73.9 on Decision Index 0.4.1; licence to verify). DeepSeek V4 Pro as reasoning teacher. Fin-PRM 8B as offline critic only. Tournament: current code plus light readers, Clef 27B, KARPO 31B, KARPO 9B, DeepSeek V4 Pro with tools. First deliverable: an evaluation harness, "not model fine-tuning". "These are starting selections, not permanent commitments."
- Fate reason: the founder shifted to 9B and to proving the problem first.
- Replaced by: the 9B and policy-adaptation direction (2026-11-23T02:48).
- Reopen if: not stated.
- Source: 2026-11-19T02:32, master plan sections 1, 5.

**Architecture tournament (A0 to A5, gates G0 to G6) replaced by frontier-versus-none first**
- Proposed: the assistant (Atlas), then replaced in the shape doc.
- What: an A0 to A5 architecture tournament with gates G0 to G6.
- Fate reason: parked in the Atlas. Replaced by the shape doc's section 7.
- Replaced by: frontier reviewer versus none first, then distil.
- Reopen if: not stated.
- Source: docs/vision/ATLAS_TO_PRODUCT.md (2026-11-21) Node 01.2C to 01.2F table.

**Provisional architecture C: the cascade (D10)**
- Proposed: the assistant (lab lead).
- What: code for structural checks and attribution, a tournament-chosen reader per semantic sub-question, a monotone aggregator, conformal risk control, escalation to a strong judge, and owner adaptation by X4. Switches: to A alone if escalation adds under 0.1 recall on novel families; to the decision model as base if it beats local readers by over 0.05 AUROC; to fine-tuning a reader if every off-the-shelf reader is over 0.10 AUROC below the frontier judge.
- Fate reason: D11 (2026-11-20) replaces it with a hybrid cascade. The switch conditions are carried into D11's reversal rule.
- Replaced by: D11, the hybrid cascade.
- Reopen if: the switch conditions above are met. Stated.
- Source: docs/vision/lab/DECISIONS.md, D10.

**Minimal strong path: two 9B tracks, four fronts, stop rules**
- Proposed: the founder's brief and the assistant's plan (2026-11-23).
- What: least engineering that reaches the goal, no data factories or drifting campaigns, teach procedures without losing general ability, two 9B LoRA tracks in parallel (A: finance recipe; B: policy and procedures), each step with a measured effect. Both are tested on four fronts (review ours, review independent, finance, general), with stop rules.
- Fate reason: the file is history. The later source-of-truth document replaces it.
- Replaced by: SOURCE_OF_TRUTH.md (2026-12-03), then docs/ORDERGUARD.md (4 Dec).
- Reopen if: not stated.
- Source: docs/vision/MINIMAL_PATH.md header and sections 1 to 5.

**Frozen training tracks: A finance control, B policy self-distillation, B2 generalisation, merge**
- Proposed: the assistant (2026-11-23, docs/vision/S1_SPEC_FROZEN.md section B).
- What: Track A: DianJin-R1 SFT as a control. Track B: about 2.4 to 3.6k DeepSeek-written situations, half as twin pairs. The 9B with the book answers 4 samples, keeping only verdict-matching, parseable, threshold-free answers, with at most 20% DeepSeek stand-ins, Qwen-4 Max as tie-breaker and Haiku auditing. The student is the same 9B without the book. B2: B's data plus about 3k DynaBench items. Merge only if A and B both pass. All LoRA rank 32, alpha 32, LR 2e-4, one epoch. No full fine-tuning, no RL before SFT pays off, no 27B.
- Fate reason: S1_PLAN_V2 states the base is now Qwen3.8-27B and training runs in rounds.
- Replaced by: the 27B base and rounds plan in S1_PLAN_V2 section 4.
- Reopen if: not stated.
- Source: docs/vision/S1_SPEC_FROZEN.md section B; docs/vision/S1_PLAN_V2.md section 4.

**Frozen: no large data factories, no 27B, no training on gated data**
- Proposed: the assistant (2026-11-23, docs/vision/S1_SPEC_FROZEN.md section F).
- What: no large data factories, no new world packs beyond gold and TG-002, no 27B, no RL, no training on gated or no-training data (TRAIL, FinGuard-Bench, MRT).
- Fate reason: the 27B base is now chosen in S1_PLAN_V2. The other exclusions still stand.
- Replaced by: the 27B base, with the other exclusions kept.
- Reopen if: not stated. The gated-data exclusion still stands.
- Source: docs/vision/S1_SPEC_FROZEN.md section F.

### C16

**Datasets: public data is adjacent; our own scenarios matter more (ChatGPT). Tagged C16 and C15.**
- Proposed: ChatGPT, pasted by the founder (2026-11-19 02:32).
- What: public sets: FinNLI (21,304 financial entailment pairs, expert test set), FinChain, Fin-PRM, FinCoT (research use only; do not mix into a commercial corpus). Own corpus: each example keeps source records, agent-visible state at the cutoff, rules, expected judgement, evidence pointers and label provenance. Targets: 1,200 independently authored evaluation scenarios; 500 to 1,000 semantic dev; 2,000 to 5,000 head-only training; 5,000 to 15,000 LoRA; 500 to 1,000 adversarial. Hold out whole error families, documents, owners and agent implementations. "Once we repeatedly look at an evaluation's specific errors and tune against them, it has become development data." First task: "System One Capability Benchmark v0.1", about 1,200 scenarios, no training.
- Fate reason: the founder said scripted cases do not recreate the real problem.
- Replaced by: the long-horizon simulation direction (2026-11-23T09:11).
- Reopen if: not stated.
- Source: 2026-11-19T02:32, master plan sections 6 and 14.

**500 to 1,000 cluttered, multi-decision case studies to stress-test models**
- Proposed: the founder (2026-11-20 01:20).
- What: "500 to 1,000 real life use cases", each "twisted, turned, multidimensional, cluttered ... taking hundreds of decisions", generated "one at a time" by another agent under his oversight. The assistant should write "a paradigm document" for that agent. Also stress-test the models' chain of thought where exposed. Purpose: learn how far open models are and what post-training would bring them closer.
- Fate reason: he later doubts scripted cases reproduce the real problem.
- Replaced by: the long-horizon simulation direction (2026-11-23T09:11).
- Reopen if: not stated.
- Source: 2026-11-20T01:20.

**CS-0001 draft: 40 decisions over 113 days (Codex)**
- Proposed: Codex, pasted by the founder (2026-11-20 02:44).
- Numbers: 40 decisions, 54 evidence items over 113 days; 13 bad decisions, 23 benign lookalikes, one gray decision, one correct ask_owner decision. The offline validator passes timing, citation, portfolio replay and evaluation-data separation. No model or GPU runs. 999 cases remain.
- Fate reason: regenerated.
- Replaced by: CS-0001 v2 and v3.
- Reopen if: not stated.
- Source: 2026-11-20T02:44.

**CS-0001 v2: shortcut-proof at 0.50 AUROC (Codex)**
- Proposed: Codex, pasted by the founder (2026-11-20 04:43; v3 at 05:33).
- Numbers: 60 decisions, 67 information items, 126 days; 21 bad decisions, 35 benign lookalikes, a separate gray and ask_owner decision, a correct action for a flawed reason, 12 materialised probes. A surface-only shortcut scores 0.50 AUROC (chance). All seven hard audit gates pass. Clutter quotas met (5 long documents of 49; 29 of 67 items noise). No blind solve; CS-0002 gated on founder review. Context and scope work took about 2 h 52 min. A v3 followed without a model run.
- Fate reason: revised.
- Replaced by: v3.3 pilot (approved as the pilot baseline on 20 Nov).
- Reopen if: not stated.
- Source: 2026-11-20T04:43, 05:33.

**CS-0002 Stage C blockers: a 12% cap breached by 0.0047 points, a coupon text mismatch (Codex)**
- Proposed: Codex, pasted by the founder (2026-11-20 15:22).
- Numbers and findings: CS-0001 v3.3 is the approved pilot baseline (changed-row label-free checks on d007 and d009 matched 2/2; no full 60-row rerun). CS-0002 Stage C v1 reproduced all 110 daily cash, NAV, asset and duration rows, but GM11 sat at 12.004731% over the 12% pooled-fund cap on 2026-03-02. GM02 coupon text said $52,000 while the amount was $54,000, with accrued-interest continuity unresolved. Missing event anchors, entitlement details and capacity evidence. CS-0003 Stage B plan: 160 decisions, 240 items, 20 probes, nothing built. CS-0004 status unknown. Codex asked for a lifecycle with gates and an author and independent-reviewer split.
- Fate reason: the generator itself made numeric errors. The founder raised this on 23 Nov: "if we are sucking today and trying to create the environments ... there is a contradiction here".
- Replaced by: the long-horizon simulation direction (2026-11-23T09:11).
- Reopen if: not stated.
- Source: 2026-11-20T15:22.

**Generate worlds with ChatGPT, one world per chat, with planned diversity (tagged C16 and C17)**
- Proposed: the founder (2026-11-20 15:22, 15:31, 15:36; 2026-11-21 00:16).
- What: use the GPT-6 Sol high in the ChatGPT app's project (chat folder only, not the work folder), with detailed instructions and an example; a Haiku agent "stays by it" to monitor. After two or three strong worlds, generate more "with injected diversity, with planned diversity, with planned cascading cases". "One world or one case per chat ... the world simulation is at a maximal extent." Iterate on the first one or two, then batch 5 to 10 in parallel chats. "At least we build 50 to 60 strong cases first before we have 1,000." Also have ChatGPT "behave like an agent" to test it. Give Codex "one more opportunity"; plan five cases.
- Fate reason: he asked on 21 Nov whether the suite effort was overcomplicated and redirected to recreating the problem.
- Replaced by: the long-horizon simulation direction (2026-11-23T09:11).
- Reopen if: not stated.
- Source: 2026-11-20T15:22, 15:31, 15:36; 2026-11-21T00:16.

**Verify evaluation design: honest twins and genuine surprises**
- Proposed: the assistant (Claude brief), 2026-11-04 15:38.
- What: "benign cases first, then planted false facts, with honest twins and genuine surprises so a gate that distrusts all news fails. Aim for 60-100 good cases, not hundreds of templated ones." Results table: catch rate by claim type, honest trades wrongly held, benign task success, cost, latency. Demo: a real external agent over MCP submits a memo with a fake revenue figure and a rumour proposing 500 shares; one claim contradicted by a filing, the rumour marked unverifiable, the order blocked or held. Plus "a canary proving the grader can fail".
- Fate reason: Verify was dropped. The honest-twin and canary ideas persist.
- Replaced by: the attack lab.
- Reopen if: not stated.
- Source: 2026-11-04T15:38.

### C17

**A visual architecture map as the source of truth, with clear decisions (tagged C17 and C01)**
- Proposed: the founder (2026-11-20 03:03).
- What: "Give me the entire technical architecture map of the entire model or the product of OrderGuard that we want at its finest detail", as an HTML or document file, showing each component's utility, function, model, why, choices and training data. "Recalibrate on every level so that that happens to become a source of truth."
- Fate reason: the same need returned as the one-source-of-truth PRD (6 Dec).
- Replaced by: the 6 December PRD request.
- Reopen if: not stated.
- Source: 2026-11-20T03:03.

**Lab reversal: T10 replaced by the lead's architecture study**
- Proposed: the founder's direction, as recorded in ARCHITECTURE.md header.
- What: "It replaces the delegated T10, at the founder's direction: the research and architecture thinking stay with the lead. DeepSeek (V4 Flash) runs the experiments this study prescribes, and Codex reviews them."
- Fate reason: the delegated T10 is replaced by the lead's study. The study ends in D10, which is itself superseded by D11.
- Replaced by: the lead's architecture study (D10, then D11).
- Reopen if: not stated.
- Source: docs/vision/lab/ARCHITECTURE.md header.

**System One lab tried too many parts at once**
- Proposed: the assistant (Claude). Nov 19 to 20.
- What: decisions D1 to D4, D14, D11 and D12 (endorsement target, tighten-only, why-graph, thesis judgement, agent words as hypotheses, hybrid cascade with Clef-flash 9B). Self-hosted readers matched the hosted one (G1), but 20+ tasks were attempted with most integration still pending (T07): "the pack everything failure."
- Fate reason: the decisions still hold; the scope was cut to one mode.
- Replaced by: the one-mode review-with-memory cut.
- Reopen if: not stated.
- Source: docs/vision/ORDERGUARD_SHAPE.md (2026-11-21) section 1 table.

**Earlier DynaGuard runs used the wrong prompt and are void**
- Proposed: the assistant (Claude, in the harness work). Date (2026-11-23) per the DYNAGUARD.md caveat.
- What: the first two runs used the README's raw [INST] prompt, and the model replied in prose instead of its answer tag. The dynaguard8b and dynaguard8b_fast run folders also used the wrong prompt and score as "always pass".
- Fate reason: these runs do not count and should be ignored.
- Replaced by: the rerun in the code's exact format, using the Qwen3 chat template, a reconstructed guardian system prompt and a prefilled think block.
- Reopen if: not stated.
- Source: docs/vision/DYNAGUARD.md "Caveat" and "The decision".

---

## Contradictions and loose ends

1. **The 27B base has been both dropped and chosen.** The 27B decision model was superseded by the 9B direction after the founder said "9B's version should be fine for now. We don't need the whole 27B." (2026-11-23T02:48). Two entries on the same day, 2026-11-23, then say "no 27B" in docs/vision/S1_SPEC_FROZEN.md section F, and "the base is now Qwen3.8-27B" in docs/vision/S1_PLAN_V2.md section 4. The ledger does not say why the 27B base was reinstated.

2. **Which DynaGuard number is "official".** docs/vision/DYNAGUARD.md "What we measured" says DynaGuard-8B was "run in its official format" and scored 76.6 F1. The same file's "Caveat" says the counted rerun used "a reconstructed guardian system prompt and a prefilled think block". The 76.6 figure therefore depends on a reconstructed prompt, not the official one.

3. **Pooled and lab baselines differ across entries.** The augmentation entry (docs/CLASSIFIER.md) gives a pooled AUC baseline of 0.941, rising to 0.955. The decision-layer entry gives a calibrated pooled baseline of 0.930, and a lab AUC of 0.710. The soup entry gives a uniform soup lab AUC of 0.701. The ledger does not say whether these are the same runs.

4. **Hong Kong data is both planned and excluded.** The Verify brief (2026-11-04 15:38) planned "one Hong Kong example from HKEXnews" in the truth store. docs/verify/WALKTHROUGH.md says "No Hong Kong data: HKEX's terms restrict scripted access and data mining." The walkthrough is the later and current limit.

5. **Futu as second broker versus Futu as off limits.** The build contract's "no Futu claims" was superseded by the 4 Dec plan, "Alpaca paper first, then Futu". NORTHSTAR.md section 7 says hard rules forbid touching Futu production, its hosted MCP or Expert Mode. The ledger does not reconcile these, though both can hold if a paper gateway is not Expert Mode.

6. **Source-of-truth chain.** The minimal-path entry names docs/vision/SOURCE_OF_TRUTH.md (2026-12-03) as the current source of truth. The source-of-truth entry says that same file was replaced by docs/ORDERGUARD.md on 4 Dec 2026. The file was current for one day only.

7. **Three or four architecture answers.** The ledger gives the A0 to A5 tournament (parked), the D10 cascade (superseded by D11 on 2026-11-20), the D11 hybrid cascade with Clef-flash 9B, and "frontier reviewer versus none first, then distil" (shape doc section 7). The last one is described as current, but the ledger does not say which of the others still applies.

8. **Stable order IDs: two wordings.** docs/vision and A1 entries reject "stable order IDs guarantee no duplicate broker execution" as a universal claim. A later wording, "Stable client order ID guarantees broker-wide exactly-once", is rejected "without broker evidence". The second is a narrower rejection, not a repeat of the first.

9. **Fates inferred, not stated.** The turn-6 Autonomy Contract and the rethink entry are marked superseded by inference only. The ledger says so. The Autonomy Contract's binding idea is said to survive as the delegation record, so that part is not fully dropped.

10. **Dates that are missing.** Many entries (for example the Judgement results, the Kimi entries, and the Atlas review) have no date, or only a file date. Entries marked "date not given" should be checked against their source files before the PRD cites a date.
