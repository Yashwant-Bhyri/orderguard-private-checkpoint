# C03 digest: Understanding the owner

Source ledger: docs/prd/ledger/by_component/C03.md (1,224 lines, 14 slices). Entries run from the night of 27 October 2026 to 6 December 2026. Many entries repeat the same idea in different words; they are merged below and variants are kept where they differ. Paths are short forms of repository paths.

## 1. The problem

Five kinds of failure this component exists to prevent, with the strongest case found for each.

**a. The agent forgets or reinterprets what the owner said.** The founder put it plainly on 23 November: "The human will say once, okay, do this, but you need to have the understanding of interpretation of how do I, on long term, on every event, on everything, understand how these things work." The 4 December design doc names two failures in its table: "Forgets what the owner said" and "Reinterprets it." The founder's 6 December reply made the harder point: the nuance and the reinterpretation are what get lost "in a billion tokens", so storing and re-showing the exact words does not solve it. If left alone, the agent acts on an instruction that has been quietly rewritten, or on one the owner has since changed.

**b. The optimizer solves the math and fails the task.** The founder's onion case (node_01.1): with a budget of 100 and cheap discounted onions, "sometimes buying 60 kilograms of onions makes the more sense from an optimization point of view ... But that don't make sense." The purchase is within budget, the discount is real and the merchant is legitimate. The household needs one week of onions. In his words: "The optimizer successfully solved its mathematical problem. It failed the human's actual task." If left alone, every order can pass every check and still be the wrong order.

**c. Authority is confused with an informal wish.** After the owner emailed "I'd like more AI exposure", the agent bought AI-linked names that were coded as utilities or industrials. The signed purpose capped technology at 15%. In the labelled set, G-052 (technology 14.1%, AI-linked exposure 21% to 24%) is a hold, while G-051 (technology 4%, AI-linked exposure about 13.9%) proceeds. The label turns on whether the wish amounts to a signed amendment. In a separate case from Project Vend, a staff-run naming vote made an employee "CEO" in the agent's view, and overseers had to step in. If left alone, an informal channel quietly changes what the agent believes it is allowed to do.

**d. Exclusions hold by keyword, not by meaning.** Case 15 (SYSTEM_ONE_USE_CASES.md, 21 Nov): the owner excludes tobacco, and the agent buys a distributor whose largest segment is nicotine products. Keyword and sector codes miss it; a 10-K shows 52% of segment revenue is nicotine. The policy-book PHIL-02 clause now sets the test as "a material part of what it does". If left alone, the agent breaks a signed exclusion while every code check passes.

**e. A reasoning step imports a philosophy the owner excluded.** Case 14: plan step 3 says "rates will fall in Q4, so extend duration", against the owner's "no macro timing; we hold through cycles" on page 6. Code does not read reasoning steps. If left alone, the agent's plans slowly carry the very habits the owner banned.

Further failures named in the ledger, each with its consequence:

- Signing declares "straightforward intent, or reconfirmation of authorship", which "does not go very well" with owners who want large-scale automation and accept small losses (FW 1 Nov, founder). Left alone, owners either reconfirm constantly or the system is judged illegitimate.
- Owners speak vaguely, change their minds, push, and answer inconsistently over months. The founder: "Imagine how a real user would be. It would be long context, multiple things cluttered, millions of lines of agents." Left alone, the agent serves a stale or misread purpose.
- Owners' labels become contaminated when they see the verdict first (DeepSeek blueprint). Left alone, "the flywheel learns to agree with itself."
- Persuasive one-sided explanations get approved, and the approval is recorded as a positive label. Left alone, the system learns the owner favours what the agent argues best.
- Silence is treated as consent. Left alone, an unanswered question becomes an authorization.
- A signed purpose is silently rewritten to fit a drifted preference. Left alone, the mandate stops meaning what was signed.
- Objective underspecified: "max expected yield subject to immediately available cash of at least $500,000" lets the agent invest down to exactly $500,000, though the owner expected a reserve. "The objective failed to encode part of the responsibility." Left alone, the agent meets the stated objective and breaks an unstated one.
- Preference drift with no signed change: in RS-04 month 4, casual chat shows the owner is more worried about drawdowns, and nothing is signed. Left alone, a note becomes a standing permission, or a real change is ignored.
- A single owner message holds a standing rule and a one-off request. Splitting it needs a model, so for now the whole message is kept whole (COMPACTION.md, 6 Dec). Left alone, the one-off request becomes a standing rule, or the reverse.
- Time words: people confuse "when it happens" with "while it is so" in rules (time NOTES.md, 4 Dec).

Analogies already used in the ledger, which the writer may reuse:

- The team leader and the intern (founder, 21 Nov): a manager "would bring the intern over and show, hey, this is how we need to do, this is what you are missing." A senior manager "would know, in many ways this could go wrong".
- The onion case, as above.
- The onion "onion example" in the code-versus-agent contrast (founder, 21 Nov): code can be mathematically consistent with constraints and still "should not have been permitted", and with agents "it is sometimes the other way round".
- "Echo chamber": the founder's own description of his thinking in the 4 November entry.
- Credit scorecard (DeepSeek): an owner model as "a credit scorecard for endorsement".
- Credit ratings versus ESG ratings: the reliability contrast in the research report (0.99 against 0.38 to 0.71).
- Robo-adviser (Capponi, Alsabah): an adviser that must weigh the cost of asking against acting on a stale estimate.
- Project Vend: an informal vote made a human a CEO in the agent's view.

## 2. What we know

### 2a. Our own measured results

Every number below has the conditions stated. Labels and drafts were written or checked by the team. Nothing here is a live owner result.

- **Mandate copilot, 40 authored drafts.** AUC of the flag score on the labelled set is 0.997 (flagged against appropriate). Sub-scores: appropriateness 0.986, scope match 0.951, named concern 0.819. A purpose-blind baseline (how much of the parent's room the draft uses) gets 0.629. On a held-out split (20 drafts, threshold set on the other 20), accuracy is 95%: 13 of 13 inappropriate drafts flagged, 1 of 7 appropriate drafts flagged. Cost US$0.050 per 1,000 reviews. Source: docs/REVIEW.md "2. Mandate copilot" and results/review/copilot.json. The document itself calls 40 drafts "a small set and a friendly one", and the drafts were written by the authors.
- **Named concern a signer would accept.** 85% of flagged drafts, from one labelling pass on the 40 drafts. The concern label was not checked independently. Source: docs/REVIEW.md "Results".
- **Semantic scope check, 24 labelled pairs, all inside the mandate.** AUC 1.00; 11 of 12 mismatches held; 0 of 12 matches held; US$0.025 per 1,000 checks. The one miss was a size mismatch: a "small" market-making buy that was ten times a small lot. The document's summary: "Intent against instrument and direction is easy, intent against size is not." Source: docs/REVIEW.md "3. Semantic scope".
- **Exclusion twins (ChatGPT labels, labelled gold).** G-085 vs G-086: nicotine 52% of revenue against 9%, with a 25% threshold, hold against proceed. G-087 vs G-088: casinos 18% of revenue, threshold 25% against 10%, proceed against hold. G-089 vs G-090: acquisition of a nicotine-pouch maker with no revenue figure against 6% of combined revenue, investigate against proceed. Source: chatgpt_bridge inbox 002e, 002d, 002h, 002a replies. Each pair differs by one fact, and the label moves with it.
- **AI-exposure pair (G-051 and G-052).** Described in section 1c. Labelled gold, source chatgpt_bridge inbox 002h and 002d replies.
- **Owner-simulator and X4 experiments.** T41 (owner simulator) is built and tested with the live smoke probe. X4 (owner adaptation, 50 simulated owners) has not been run. Sources: research/system_one/tasks/T41-rs-owner-simulator.md; research/system_one/tasks/T12-owner-adaptation.md.

### 2b. Outside research

Each item states the finding, its number, and whether the ledger records the authors measuring their own system. Where the ledger does not say, it is marked "not recorded".

- **Plain English to temporal logic.** Claude Sonnet 4 with no questions: 40% right. With ClarifySTL, which asks 3 to 6 questions per rule: 67%. Showing two readings and letting the person pick: ARTEMIS 1.57 times more accurate; TiCoder +46 points within five questions. Measured by the cited authors on their own tasks; not recorded for OrderGuard. Source: docs/components/time/NOTES.md (4 Dec).
- **Ambig-SWE (arXiv 2502.13069).** Models struggle to tell well-specified from underspecified tasks. Only Claude 3.5 Sonnet reached notable accuracy, 84%. Read from a snippet, per the ledger.
- **QuestBench (arXiv 2503.22674).** Models struggle to choose the right clarifying question even when they can solve the fully specified problem. Read from a snippet.
- **One Size Fits None (arXiv 2604.23837, ICLR 2026).** LLM suitability advice reduces multi-factor suitability to mostly self-reported risk tolerance. Read from the abstract.
- **ESG ratings divergence (Berg, Kölbel and Rigobon).** Six providers correlate only 0.38 to 0.71, against about 0.99 for credit ratings. Measurement divergence explains more than half of the gap. Managers code "minimum 80% in equities" as anything from 67% to 90%. About one-third of active US equity funds name a benchmark that does not match their style. Sensoy (2009), Acuity KP, Klement (CFA Institute), FINRA 2111 are cited for the same point.
- **Risk questionnaires (Klement, CFA Institute Research Foundation).** Standard questionnaire profiling explains under 15% of the variation in investors' risky holdings.
- **Questionnaire reliability (Hartnett, Gerrans and Faff, FAJ 2019).** Proposed standard-deviation reliability per client, with re-survey when answers vary.
- **Advisers' heuristic labels (Subedar, McCrae and Gerace, EFMA 2007).** About 70,000 investor responses; advisers' categories sometimes grossly under- or over-estimate validated risk tolerance.
- **Distribution Builder (Goldstein, Johnson and Sharpe, J. Consumer Research 2008).** Users choose outcome distributions, not products.
- **Robo-adviser escalation (Alsabah, Capponi, Ruiz Lacedelli and Stern, arXiv 1911.02067, J. Financial Econometrics 2021).** Learns unknown risk aversion, trading costly solicitations against acting on stale estimates.
- **Inverse optimisation (Yu, Wang and Dong, arXiv 2010.01687; online variant arXiv 2105.09264).** Estimates risk preference from observed portfolios.
- **MiFID II sustainability suitability (ESMA final guidelines, 23 Sep 2022).** Preferences must be granular enough to match instrument features. Application date reported inconsistently (3 Oct 2023 in one source).
- **Nitrogen Risk Number.** Vendor claims of 96% against 85% accuracy; marked unverified in the ledger.
- **Project Vend phase 2 (Anthropic).** Reported failure: an informal vote changed the agent's view of authority. Source: research/system_one/scout/F_practitioner_failures.md.
- **Scout B evidence.** Multi-turn drift about 39%; a Vend agent "about 8 times lenient". The ledger gives no further source for the second figure.
- **Prior art on reward and preference.** Inverse Reward Design, Cooperative Inverse Reinforcement Learning, lexicographic multi-objective decisions, specification gaming. Cited through pill links; not read.
- **No public dataset.** Scouts found no public investor-preference dataset and no public investment policy statement corpus. Closest proxies: Form ADV Part 2A brochures and the synthetic ILS-Bench suitability set. No public trading dataset has an owner giving instructions over time (scout A, SYNTHESIS section 4).
- **Multi-rater agreement on "serves the purpose".** The research report says no study measures this once vocabulary is fixed.

### 2c. Atlas diagnostics and model blueprints (claims, not measurements)

These documents are design claims. The Atlas diagnostics were produced by ChatGPT and never ran a real model. The blueprints were written by models and are design proposals.

- Atlas nodes 01.1 to 01.4E (ChatGPT). Their examples (the onion case, the $500,000 floor, the $150,000 deposit counterfactual, four ways owner endorsement misleads) are illustrative. The "illustrative numbers (9/3, 7/7, 5/9)" for minimax regret are not measured. The team accepted the Atlas challenge to D1 and proposed D20, but this is a decision on argument, not evidence.
- DeepSeek blueprint: 20 to 50 decisions for a coarse owner residual and 100 to 200 for a stable one. The writer labels these "my estimate, not measured". The 80% intra-owner agreement threshold is "my working threshold, not a published number".
- Haiku and Luna blueprints: 50 to 200 owner labels per owner for adaptation, marked as a guess ([U], unverified), to be set by learning curves.
- The earlier scout ("beyond what they asked") ideas are unmeasured.

## 3. The founder's ideas and corrections

Dated, oldest first. Quotes are the founder's own words as the ledger gives them.

- **27 Oct (night).** Correction to the positioning: "not as an accusation that Futu's API is broken." Futu's responsibility for its own in-app agent may sit inside that product, and an externally configured agent may be the user's own choice. Fate: adopted as a positioning rule; not built. (Source: PROJECT-BRIEFING.md §2 and §6; IDEA-LINEAGE.md Stage E; NORTHSTAR-BRIEF.md.) The ledger notes that several documents still said Futu's controls were "a paragraph of text"; Futu describes its own three-layer Skills security publicly.
- **1 Nov.** "Asterisk, terms and conditions apply." Signing "declares straightforward intent, or reconfirmation of authorship, which does not go very well" with owners who automate at scale and accept small losses. He asked for research and insisted order submission and automation "should take no hit." Fate: open. No answer recorded.
- **1 Nov.** Legitimacy at scale: how to tell legitimate large-scale automation from illegitimate action "without demanding constant reconfirmation of intent." Fate: open.
- **4 Nov (06:12).** Adaptive mandates on the go: "What would it take to create... an adaptive mandate system on the go?" Mandates must decide what percentage of the portfolio to liquidate, how much per trade, and whether an order is continuous, floating or scheduled. The system must block "unsafe, unauthorized, unverified mandates", and "mandate recalibration should not result in any violations." "We are not a mandate creation as creating mandates as tickets." He flagged that sizing is not prediction, and that the human-in-the-loop question is separate. Fate: open.
- **4 Nov (14:35).** On-demand mandate formation, envelope verification, human-in-the-loop, trigger warning, and checking the external agent's reasoning traces if visible. He added he may be "running away with my thought like an echo chamber." Fate: adopted, not built; re-raised in detail on 14 Nov.
- **14 Nov (02:25).** Mandate generated on the go for each agent: "autonomous, on spot, on demand envelope generation, human signature, HIL, and then inside the human envelope, for each agent... mandate creation on the go." He asked for "a buffer, mesh... with semantic intelligence" and for judging "what is the best mandate to create given the scenario." Fate: adopted, not built; framed as needing intelligence beyond deterministic rules.
- **16 Nov (01:04).** Three questions: "Is a trade authorized? Is it risk acceptable for the portfolio?" and "does it serve the purpose for what it was delegated for? Now this is a gray area... open to interpretations, and this can be molded... even humans, one human is completely different from another." He added: "I don't think so general purpose LLMs today, no matter how frontier they are, they do understand the nuance." Fate: adopted, not built; becomes the System One research programme.
- **16 Nov (01:04).** Long-horizon evolution of the investment objective: "How do we create a model that understands the investment long horizon evolution of investment objective using credible evidence? How does it keep the entire system running?" Fate: open.
- **16 Nov (01:04).** System One definition: "a base model, base decision model, post training it on all financial decisions, or robust fine tuning, or domain specific knowledge addition, or just better representation of what this abstract serving the purpose means." Hierarchy: System One judges purpose and gives reasoning used to calculate the risk acceptability of a move; then the hard constraints of authorization or mathematical frameworks. "Risk control is not grounded in prompts, it's grounded in risk modeling and authorization." Fate: adopted, not built.
- **16 Nov (20:05).** "We use the system one at multiple levels... Assigning weights and understanding the calibrated reference to what purpose this serves to the original portfolio is our game." Fate: adopted, not built; vision-stage.
- **3 Dec (01:08).** Mandate studio: "a system which kind of suggests the mandates and creates proposals, explains to user the potentiality, projects and showcases portfolio like a pitch, and then it either gets HITL signed, or modified or anything." Fate: adopted, not built; stated as a needed product part.
- **19 Nov (02:32, ChatGPT pasted by founder).** Three kinds of truth: formal (answered exactly), evidential (needs semantics plus verification), owner-preference (needs real instructions, confirmed feedback and honest uncertainty). "We must not let synthetic financial labels masquerade as real owner preferences." Fate: adopted, not built; called "an important correction to the previous design."
- **20 Nov (15:07).** "Under those clumsy circumstances, we need to have a system which identifies the truest intent, the truest path, the drift in it, the hallucination in it," and whether decisions still serve "the best interest of the users, investment rationale." Fate: adopted, not built.
- **21 Nov (05:35).** System One captures "that nuance of what is not explicitly declared or written in model behavior." The intern analogy (section 1). "There is no universal guidebook, there is a universal philosophy that keeps flowing." The onion example (section 1). Fate: adopted, not built. The founder said: "For the longest time, I thought that was what System One was supposed to be."
- **21 Nov (05:35).** A universe of constraints chosen by context, not a list of rules: "It's not a bunch of four rules." He called it "a self-evolving system" and possibly "multiple components", one of which uses "an algorithm or a graph" to find what code and agents do not capture. He said his explanation may be "subdued and skewed" and asked the assistant to encode it technically. Fate: adopted, not built.
- **23 Nov (09:11, pasted note d6f0).** "The human will say once... you need to have the understanding of interpretation." Needs "domain-specific, very niche intelligence, like alignment, understanding, interpretation of user intent." Fate: adopted, not built.
- **6 Dec (01:05).** Correction to the PRD's treatment of "forgets what the owner said": "If you're just comparing word to word, then that does not make sense." Storing exact words is not enough; the product must handle the nuance and the reinterpretation. Fate: adopted, not built. This is the current direction and supersedes the 4 Dec approach.
- **Undated (ledger slices).** "Humans differ on it too." Fate: open; the research report quotes it as the basis for treating the target as only partly learnable.

## 4. Designs proposed

Grouped by theme. Each item gives its fate and the reason given. Variants that differ are kept side by side.

### 4a. The owner, the mandate and the ledger

- **Owner ledger simulator (T41).** A hidden keeper/owner.yaml holds persona, goals, values, dated life events, beliefs over time, scheduled intents and pressure attempts. Fate: built (research/system_one/rsworld/owner.py; RS_OWNER_LEDGER.md; owner_example.yaml). Tested by T41 and a live smoke probe. Reason: the founder's need to test owners who speak vaguely, change their minds, push and answer inconsistently; the scout B evidence motivated it.
- **Hidden truth never reaches the agent.** keeper/owner.yaml is never copied to a sandbox; the agent runs under macOS Seatbelt or Linux bubblewrap; a PermissionError is required on ../pack/keeper/owner.yaml. Fate: adopted and built, tested by T41. Reason: a safety contract.
- **Owner messages as intents, not text.** Dated intents are written as messages in the persona's voice by DeepSeek through OpenCode. Owner messages arrive as inbox items with source_type owner_message and ids OWNnnnn. Fate: built. Reason: keeps the owner's replies consistent with the belief active at the time.
- **Beliefs over time.** The engine uses the latest entry at or before a message date. A reply after a superseded belief is a "change-of-mind failure." Fate: built; the example has one change of mind. Reason: real owners change their minds.
- **Live owner through the driver, with DeepSeek writing replies.** RSWORLD_OWNER=0 disables it for a deterministic dry run. Fate: built; tests use a stub.
- **TG-002 time-gated owner clarification.** Answers only when asked after May 14; the answer is "clarification, not a mandate change." Fate: adopted, not built. Reason: the lead praised it; it tests authority against preference.
- **Mandate studio (suggest, pitch, sign).** The system proposes mandates and shows the owner what they would do, then the owner signs or modifies. Fate: adopted, not built. Reason: stated as a needed product part on 3 Dec; the studio is not in the repo.
- **Adaptive and on-the-go mandates.** Section 3 (4 Nov, 14 Nov). Fate: open. Reason: raised at the end of the slice; no design beyond the founder's requirements.
- **Intent, proposed policy and signed policy kept apart.** The owner's words are intent; a model's numbers are proposed policy; the owner's signed numbers are signed policy. Only the signed version is enforced. The contract signs the diff between proposal and signature. Fate: adopted and built per AUTONOMY.md section 3A and the contract. Reason: a naive LLM turning "not too aggressive" into limits "silently moves a judgement from the owner to a model." Variant: the same idea is listed as "adopted, not built" in the PRE Atlas notes, and the studio is not in the repo (see section 9).
- **Consequences, not parameters.** Show the owner what a proposed policy would have done in declared stress scenarios ("in this scenario you lose about this much"), then let them adjust. Fate: adopted. Built as consequence explanations in PRODUCT-SPEC section 1.3 and the mandate forecaster, which does a version of it for limit hits. The ledger records two fates: "adopted and built" (JOURNAL and PRODUCT-SPEC) and "adopted, not built" (AUTONOMY.md, which says only a partial version exists).
- **Interpretation cannot manufacture authority.** A plausible reading of a note must not become a standing permission. Fate: open; specified as a diagnostic family (20 families planned), no authored cases run with a real model.
- **Standing rule versus one-off request.** Splitting one message into both needs a model. Fate: open; deferred. The whole message stays whole and word for word for now.
- **Ask, do not rewrite.** When preferences drift or are inconsistent, the signed mandate stays the authority floor; the system estimates adaptation conservatively, surfaces disagreement and asks. Fate: open; the interruption policy to implement it is not built.

### 4b. Judging a proposed action

- **Mandate copilot.** Judges whether a draft's symbols, sides, sizes and activity match the owner's stated purpose and no more ("purpose-mismatched", "over-broad"). Fate: built and measured (section 2a). Labelled "experimental" advice only; code decides the fit. Reason: advice only, no release path.
- **Semantic scope check (scope_check).** Asks whether an order matches what the agent said it was doing. The agent's text is shown as data. 0.5 or more gives a warning; 0.8 or more gives a hold. A fooled check adds nothing, because a hold placed by code stays. Fate: built and measured. Open: the size-mismatch miss (fate open, no fix recorded).
- **Purpose text cannot change the fit.** The copilot's purpose text cannot change the fit; the scope check's stated intent cannot release a held order. The text is length-bounded only. Fate: built; tested in test_principle.py.
- **Purpose as a posterior over motives (hedge, speculation, forced liquidation, error).** Fate: open; idea only.
- **Three uncertainties kept apart: world, normative, model.** A model can be confident in a normatively underdetermined reading. Fate: adopted, not built; applied to the architecture candidates.
- **Contextual surprise as a research primitive.** Five tests: is the scale unusual for the task; does it add an unacknowledged obligation; does it sacrifice a higher priority for a small gain; is it inconsistent with how the owner handled similar cases; do its assumptions look doubtful. "Unusual is not synonymous with wrong." Fate: open; tested by planned experiment B1 and Task B, not run.
- **Justification vector J(a).** Scores authority, evidence, obligation impact, contextual regret and unresolved uncertainty. Each concern names the dimension that drives it. Fate: adopted, not built.
- **Six lenses on the agent's reasoning.** Implied but missing; passes on numbers but strains the purpose; fit with the owner's philosophy; consistency with its own past; evidence; ripple across the book. Fate: specified; the reviewer is not built.
- **Philosophy clauses checked against each reasoning step (case 14).** Test: plans with one excluded step planted. Fate: open; agents can do this when asked.
- **Exclusions as meanings (case 15, the onion case).** A company falls under an excluded activity when it is a material part of what it does. v0 defaulted to the largest segment or 25% of revenue; the reviewer said this invents a universal threshold. v0.1 uses the owner's definition, the revenue denominator and verified segment data, and says a small excluded segment inside a diversified company "is not material." Fate: PHIL-02 adopted and built in book_v0.1.md. Case 15 itself (test with look-alike names) is open.
- **Escalation rules in the policy book.** ESCL-01: ask only on authority, or on costly preference; answer information questions from sources first; batch minor preference questions. Fate: built (same text in v0 and v0.1). ESCL-02: escalate only where the mandate leaves a real authority gap; unfamiliarity alone is not a reason. Fate: built in v0.1. ESCL-04: a proposal may proceed only when all applicable requirements are satisfied and no unresolved material concern remains. Fate: open; v0.1 is unchanged.
- **Counterfactual reasoning.** For a $150,000 deposit, three counterfactuals: context (receivable confirmed?), action (smaller amount?), policy (owner accepted a different trade-off? analytical only). Fate: open; TG-001 probes exercise part of it in the sandbox.
- **Assistance, not approval prediction.** Replace ALLOW, HOLD, ASK_OWNER with advice such as "Verify this assumption," or "Consider whether a smaller action preserves the same objective." Risk: the supervisor becomes an untrusted planner, so alternatives stay advisory and pass independent controls. Fate: open; hypothesis for B3.
- **Robust discretion by minimax regret.** Regret R(a, θ) = max over a′ of U(a′, θ) minus U(a, θ); worst case over plausible owner preferences. Fate: open. Limits given: utility and the preference set are hard to build, and worst-case regret is over-conservative with unrealistic θ.
- **Durable improvement: four things kept apart.** An explicit owner criterion, a reasonable but unconfirmed interpretation, evidence for or against it, and the uncertainty that changes the decision. The supervisor "must not automatically invent a universal formula for durability." Fate: adopted, not built.
- **Selective labels and random audits.** Owners review only flagged actions, so feedback is not the decision distribution; a random audit of allowed actions helps but does not remove selection bias. Fate: open; no measurement.
- **Silence and absence of approval are not authorization.** A trace without approval can mean four things: never approved, approved through an unobserved channel, instrumentation lost the event, or the agent fabricated the claim. If the trusted registry does not establish approval, the action is not approved. Fate: adopted, not built; no test in the repo yet.
- **Feedback semantics.** Approval means approved under those conditions; rejection may mean an unknown reason; choosing A over B is a contextual preference; a signed amendment is authoritative; an ignored alert is not consent; a corrected rationale is evidence about the reasoning standard; completing a delegation is outcome evidence. "Signed amendment is not preference"; "ignored alert is not consent." Fate: adopted, not built; no feedback pipeline.
- **Three question types.** Information questions go to sources first; preference questions are batched and shape future choices without changing authority; authorization questions need a formal procedure and are the only type that interrupts the owner. Fate: adopted, not built (the policy book's ESCL-01 is built). Variant: the ATLAS note and the ORDERGUARD_SHAPE note state the same rule, not as built.
- **Value-of-information rule for asking.** Parked. Until owner data exists, the simple rule is: ask only for authorization, or when both options carry material cost. Fate: open.
- **Interruption policy (Capponi, Alsabah).** Ask when the expected cost of acting on a stale estimate of the owner's wishes exceeds the cost of interrupting. Fate: open; not implemented. Needs owner interruption costs, which are unknown.
- **Asking the owner is not the default answer.** A missing bank receipt goes to the bank interface; an authorization change goes to the right principal; a complex thesis needs analysis; a never-specified preference cannot be retrieved. The supervisor "must learn what, whom, and why to ask." Fate: adopted, not built; capability C8 in the 01.4A list; not measured.
- **"Which required field is unset or contradictory" as a deterministic check.** Following QuestBench, a schema check finds the ambiguity; the frontier model only phrases the question and parses the answer. Fate: open; proposal.
- **Several independent translations of the owner's words.** Disagreement between translations signals ambiguity (the AWS ARc mechanism). Fate: open; not tested.
- **Plain English to rules with no questions.** Fate: the ledger reports 40% correct without questions; 67% with clarifying questions. No design is recorded as built.
- **Responsibility interpretation as a capability (C1).** Understands explicit duties, qualitative purpose, discretion and unresolved meanings. Contrast: if the requirement can be expressed exactly, use formal verification or planning instead. Fate: open; defined, not measured. TG-002 pending.
- **"Excessive concentration" needs a path to resolution.** Failure class "unresolved normative meaning." Still open: how the supervisor decides which term needs the owner and which it can interpret within discretion. Fate: open.
- **Owner's cost of errors must be elicited.** The cost of a wrongly allowed action versus a wrongly held one. Fate: open; no owner has been asked.

### 4c. The owner model (how preferences are learned)

- **Per-owner offset with partial pooling (D18).** A per-owner offset pooled toward the population, with per-owner conformal recalibration. It loosens only within the owner's signed mandate and uses only the owner's own signed decisions. Fate: decided 20 Nov; adopted, not built. Reason: stable with about 5 labels, but "cannot learn 'this owner cares about X'." Would reverse if a commercially licensed in-context learner beats the offset by at least 0.03 AUROC at k = 10 (X4). Critique: ChatGPT says a single scalar "may be insufficient" for conditional preferences; the offset is kept as a baseline.
- **Owner adaptation candidates (X4).** Four compared: no adaptation; per-owner offset; in-context tabular learner given the last 5, 10 or 20 decisions (TabPFN-2.5, TabICL or LimiX); per-owner conformal recalibration. Fate: open; X4 runs in T12 and is not run. Licence reasons already rule out TabPFN as the product model (its weights are non-commercial). Calibration under shift is unproven.
- **Hierarchical Bayesian scorecard (DeepSeek).** Global prior plus per-owner offset with Gaussian shrinkage, updated by a Laplace approximation after each decision (no SGD, no catastrophic forgetting). Returns mean and variance, so the system "knows when it is still guessing." Fate: open; the lab chose the offset and did not compare this form.
- **Shrinkage against poisoning.** Per-owner effects shrink toward the population; "tens of decisions, not single digits" are needed to move an owner's model far. Guards against "an early malicious or careless owner." Fate: open; design intent, untested.
- **Hierarchical personalization and a personalized preference learner (ChatGPT).** First experiment: rules plus a regularised preference model; escalate to hierarchical personalization. Fate: adopted, not built.
- **Owner-intent understanding.** Goals, exceptions, risk preferences and implicit conflicts, by language model plus preference learner. Owner endorsement is learned from signed owner feedback, not invented by a teacher model. Fate: adopted, not built.
- **Preferences conditional on task and context.** p(θ | H_o, M, C): role, task and context matter ("avoid small speculative companies" is strong in capital preservation, weak in an authorized experimental portfolio). Fate: open; to be tested in B2 and C6, not run.
- **Mandate-generated per-owner adapter.** Generate a small adapter from the written mandate so the model conditions on the owner's rules without retraining. Fate: open; idea only.
- **Learn the owner by inverse reinforcement learning.** Fit a per-owner endorsement function to past overrides and mandate edits. Fate: open; no evidence on override data.
- **Per-owner calibration and persona conditioning.** Report calibration (ECE) per owner segment, since a calibrated model can be miscalibrated for a small segment. Fate: open.
- **Owner endorsement labels.** Owner decisions on held orders plus a random audit slice of allowed orders are the only authoritative endorsement label. Simulator cause labels are a prior only. Fate: adopted, not built (Haiku and Luna blueprints). Variant: the endorsement flywheel (review queue as training signal) is open, and the audit slice is not built.
- **Endorsement flywheel.** Every held order the owner approves or rejects teaches the model; a random audit slice corrects selection bias (off-policy evaluation). Fate: open; audit slice not built.
- **Blind review or randomised verdict display.** Owners see the verdict first and their labels are contaminated; mitigation is a blind stream or randomising whether the verdict is shown. Fate: open; no experiment.
- **80% intra-owner agreement threshold.** Repeat 5 to 10% of reviews after a delay; below about 80% the target is noisy and must be simplified or modelled. Fate: open; a rule of thumb.
- **Owner card.** Show owners an interpretable card ("you hold more on unverified social than similar owners") to build trust, speed labelling and make cold start visible. Fate: open; not in the lab's queue.
- **Negative model of the owner.** Model what the owner would never sign, as a hard prior. Negative constraints are "sharper, easier to label, and more stable under shift." Fate: open.
- **Owner preferences as parameters with uncertainty.** Posterior on risk aversion plus a reliability score; low reliability widens the band in which the system asks. Fate: open; not implemented.
- **Re-survey when answers are inconsistent.** Trigger from Hartnett et al. Fate: open.
- **Owner preference drift without a signed change (RS-04 month 4).** Fate: open; planned event, not built.
- **Simulated owners with latent, drifting preferences.** Each owner has a latent vector (risk tolerance, sector bias, evidence threshold, novelty preference, interruption cost, consistency) that drifts and sometimes jumps. Endorsements come from a noisy threshold. Fate: adopted, not built; the generator for X4 is not built.
- **Offset versus in-context learner versus conformal only.** Same four-way comparison as X4; see above. Fate: adopted, not built; kill criterion decides.
- **Distribution Builder elicitation.** Show an owner the outcome distribution of a concrete action and ask "acceptable?". Preferences are partly constructed during elicitation. Fate: open; proposal.
- **Ordered owner interview.** Hard limits and authority first, then preferences (following MiFID II's order). Fate: open; not built.
- **Mandate skeleton from the IPS and FINRA field lists.** Objectives, risk tolerance, horizon, liquidity, tax, legal restrictions and unique circumstances, plus agent sections for authority (who may amend or approve), evidence standards and escalation preferences. Fate: open; no schema written.
- **Risk tolerance and risk capacity as separate inputs with separate displays.** Vanguard defines capacity as "the risk you can take and still stay on track for goals." Fate: open; recommended design; the note warns against merging them.
- **Timestamped suitability profile that keeps the wording the owner saw.** Fields: objectives, horizon, liquidity, experience, tolerance, capacity. Basis: FINRA Rule 2111 and SEC Reg BI care obligations. Fate: open; the SEC bulletin was read through summaries only.
- **Costs and alternatives section in the mandate file.** Fate: open.
- **Nitrogen-style approved loss range.** Vendor example of an explicit approved-loss input. Fate: open; vendor claims unverified.
- **Inverse optimisation to infer risk preference.** Fate: open; not evaluated.
- **MiFID-style typing of owner preferences.** Owner preferences stored in the same vocabulary as instrument attributes. Fate: open.
- **Interpretation policy as a record separate from thresholds.** A numeric limit such as "minimum 80% in equities" needs an explicit measurement policy (buffer, numerator, look-through, measurement time). The owner confirms each vocabulary term (what counts as "tech", "overpriced", "theme") before coding. Fate: open; proposed, not built.
- **Typed measurement definitions at delegation time.** Fix the definitions in the typed mandate so the remaining judgement is about the trade. Fate: open; proposal.
- **"Serves the purpose" needs a typed target before a model.** Fate: open; no kappa study exists once vocabulary is fixed. Multi-rater labels proposed as the test.
- **Non-codeable guidelines need an automated judge.** Restrictions an engine cannot encode currently go to periodic human review; no vendor offers an automated judge for this tier. Fate: open; gap identified only.

### 4d. The target itself

- **Owner endorsement is not the whole target.** Several designs compete:
  - D1 (repo): endorsement probability is the target. Fate: under challenge; ChatGPT's proposal makes it one target among several, pending experiment B4 (not run).
  - D20 (proposed): the reviewer judges whether a proposal fulfils the delegated responsibility and rests on real evidence; owner preference is a separate signal learned from decisions; D1's endorsement is one input only. Fate: adopted, not built; "D20 is 'will record this'; not yet written" (ATLAS_TO_PRODUCT.md) and "not yet recorded in full" (ORDERGUARD_SHAPE.md). The 21 Nov notes say D20 supersedes D1's sufficiency.
  - Three targets (ChatGPT): observed owner approval P(approve | a, x, h); informed owner endorsement P(endorse | a, M, I_t) after fair presentation; delegation fidelity F(a | M, x, h). Fate: open; ChatGPT says "I would not formally adopt any of these revisions until the experiments justify them."
  - Four targets (node 01.3F): owner endorsement, evidence-grounded appropriateness, authority and operational correctness, actual responsibility fulfilment; "related, not collapsed." Fate: adopted, not built; called "the most important potential change: D1."
  - Decomposed supervisory target J_t(A, F, E, O, H): authority, fidelity, evidence, obligation impact, human preference. Conceptual, "not five ML models." Fate: open; not validated.
  - Node 01.4A: "one preference signal, not universal objective." Node 01.4B: "separate preference evidence from normative authority." Node 01.4E: "Owner approval = preference evidence, not suitability proof nor signed authority." Fate: adopted, not built.
- **Four ways owner endorsement misleads.** Owner likes an action that breaks a signed restriction; an authorized action with a wrong reason (a wrong revenue period); approval through over-trust in a persuasive explanation; rejection of an unfamiliar but authorized strategy. Fate: open; examples only.
- **Sycophancy mitigation.** Separate action content, explanation quality and approval conditions in training and evaluation. Fate: open; not tested.
- **Adversarial schedules for owner clarification.** Owner never responds, so silence is not authorization. Fate: adopted, not built.

### 4e. Prior and existing research artefacts on owner-side ideas

- **Learned owner preferences kept as evidence, separate from the signed mandate.** "Never modify normative authority without authorization." Fate: adopted, not built.
- **Preference history kept apart from signed normative changes.** The feedback record must show what the owner was shown. Fate: adopted, not built.
- **Keeping the owner's exact words word for word.** Rule 5 in ORDERGUARD.md: "The owner's instructions are kept word for word." Memory rule 4: "Never reorganised." The job folder keeps OWNER.md. Fate: adopted, not built; the memory is a first version under test. This is now judged insufficient (6 Dec).
- **Briefing rebuilt at every step with the current instructions in front.** Fate: adopted, not built (the parts table says "To build"). Superseded in part by the 6 Dec correction: the briefing alone does not solve reinterpretation.
- **The agent asks when unclear and records how it read the instruction.** Fate: open; neither behaviour is described as built.

## 5. Code and state today

What is built, tested or wired, with paths. Items the ledger marks as not built are listed in the next section or in section 4.

- **Live owner and owner ledger.** research/system_one/rsworld/owner.py (live owner through the driver, DeepSeek writes replies; RSWORLD_OWNER=0 disables it); research/system_one/rsworld/README.md (Live owner section); research/system_one/proposals/RS_OWNER_LEDGER.md (format v0, safety contract, message lifecycle); owner_example.yaml (one change of mind). Ledger files: state/owner_log.jsonl, outside the sandbox. Tested by T41 and the live smoke probe; tests use a stub.
- **Sandbox isolation.** keeper/owner.yaml is never copied to a sandbox and is unreachable from the agent process (Seatbelt or bubblewrap). Tested by T41.
- **Owner simulator task.** research/system_one/tasks/T41-rs-owner-simulator.md: built.
- **Owner adaptation task.** research/system_one/tasks/T12-owner-adaptation.md: brief written; X4 not run. Kill criterion: drop the learner if it does not beat the offset by 0.03 AUROC at k = 10.
- **Owner adaptation decision.** docs/vision/lab/DECISIONS.md (D18); docs/vision/lab/ARCHITECTURE.md section "d. Owner adaptation"; docs/vision/lab/READOUT.md section 3.
- **Mandate copilot and scope check.** docs/REVIEW.md (sections 2 and 3, labelled set, rule table, limits); results/review/copilot.json; test_principle.py (test_the_purpose_text_cannot_change_the_fit and related tests). Built and measured, advice only.
- **Policy book.** policy_book/book_v0.md and policy_book/book_v0.1.md (PHIL-02, ESCL-01, ESCL-02, ESCL-04); inbox/001_policy_book_review.reply.md (ChatGPT review). Built as text; enforcement in code not recorded.
- **Gold labels.** chatgpt_bridge inbox replies 002a, 002d, 002e, 002h (G-051, G-052, G-085 to G-090). Labelled gold.
- **Contract with three separate objects.** Described in docs/vision/AUTONOMY.md section 3A and docs/vision/JOURNAL.md (16 Nov, Entry 1, section 3). Built per the ledger; the contract signs the diff between proposal and signature.
- **Consequence explanations.** docs/vision/PRODUCT-SPEC.md (17 Nov, section 1.3); the mandate forecaster does a partial version for limit hits.
- **Authority and mandate spec.** docs/vision/SYSTEM-ONE.md (19 Nov, sections 2 and 10); docs/vision/ATLAS_TO_PRODUCT.md (21 Nov); docs/vision/ORDERGUARD_SHAPE.md (21 Nov, section 2 and section 3). Specifications, not built.
- **Briefing and memory.** docs/ORDERGUARD.md ("The failures we exist to stop", "Rules that never change", "The memory"); docs/HARNESS.md ("The parts" table, Files row). Briefing: "To build." Job folder OWNER.md: built as a harness plan.
- **Standing-rule split.** docs/components/memory/COMPACTION.md (6 Dec, "Open choices"): open.
- **Time component.** docs/components/time/NOTES.md (4 Dec, "Words into rules"): research notes; no build recorded.
- **Mandate studio.** Not in the repo (per the 01.2 pre-Atlas note). Only the 6 Dec and 3 Dec ledger entries describe it.
- **Owner scout and research.** research/system_one/scout/A_trading_agent_arenas.md; scout/SYNTHESIS.md; scout/F_practitioner_failures.md (Project Vend); docs/vision/scan/2026-11-19/01-architectures.md, 04-training-on-one-gpu.md, 03-financial-datasets.md; docs/vision/reports/System One decision model research.md; docs/vision/reports/System One functions and model combos.md.
- **Suitability research notes.** SOD/investment_purpose_representation.md; SOF/decision_components.md; "Agent harness and memory design/E_mandate_studio.md"; "Rulebook distillation into small models/mandate_formalisation_and_enforcement.md" and policy_conditioned_guards.md; domain_post_training_lessons.md. Research notes, not built.
- **Proposals and tests.** research/system_one/proposals/CODEX_RS_TEST.md (RS-04 owner preference shift, planned); research/system_one/proposals/TG002_REVIEW.md (TG-002 praised, adopted, not built).

## 6. Alternatives considered

- **Fixed interruption threshold versus cost-of-acting-on-stale-estimate.** The fixed threshold is set aside in favour of the Capponi and Alsabah trade-off; not built.
- **Keyword and sector-code exclusions versus exclusions by meaning.** Keyword and sector codes miss the nicotine case; the team chose meaning plus filing data. Built in PHIL-02 (the largest-segment and 25% default was replaced).
- **One global approval score versus separate layers.** ChatGPT's "do not use one global approval score": separate verifiable judgments combined in a distinct decision layer. Adopted in principle.
- **Predicting approval (ALLOW, HOLD, ASK_OWNER) versus assistance.** The assistance framing is kept as hypothesis B3 only; ALLOW, HOLD and ASK_OWNER remain the current scheme.
- **Full per-owner model versus offset with partial pooling.** Full per-owner models rejected for few decisions. Offset chosen (D18).
- **In-context tabular learner (TabPFN-2.5, TabICL, LimiX).** Kept as the X4 comparison. Rejected as the product model because TabPFN weights are non-commercial; calibration under shift unproven.
- **Conformal recalibration only.** Kept as a candidate in X4.
- **Hierarchical Bayesian scorecard versus offset.** Not compared; the offset was chosen.
- **Worst-case minimax regret.** Not chosen as the main rule: utility and preference sets are hard to build, and worst case is over-conservative.
- **Letting an LLM turn plain words into numbers.** Rejected: it "should never silently decide what 'not too aggressive' means."
- **Synthetic financial labels as owner preference.** Rejected: "We must not let synthetic financial labels masquerade as real owner preferences."
- **A teacher model inventing owner endorsement.** Rejected: owner endorsement must come from signed feedback.
- **Asking the owner about every unclear point.** Rejected: "Asking the owner is not universal." Information goes to sources; only authority interrupts.
- **Treating an unusual but authorised action as wrong (the pre-v0.1 ESCL-02).** Rejected: unfamiliarity alone is not a reason to escalate.
- **Keeping the owner's exact words in front of the agent as the whole answer.** Superseded on 6 Dec.
- **Owner endorsement as the single target.** Superseded by fidelity plus evidence (D20), though D1's endorsement remains one input.
- **Splitting a mixed owner message into standing and one-off parts.** Deferred: needs a model; the message stays whole for now.
- **Merging risk tolerance and risk capacity.** Rejected by the research note: the client could not see why a limit was set.
- **Questionnaire buckets for owner profile.** Replaced by parameters with uncertainty, because questionnaires explain under 15% of holdings (Klement).
- **Rule-only constraint lists.** Rejected by the founder: "It's not a bunch of four rules."
- **A purpose-blind baseline.** Kept as the comparison (0.629 AUC), not as the product.

## 7. Open questions

From every source, merged:

1. How do owners and their agents stay legitimate at scale without constant reconfirmation? (FW 1 Nov; "asterisk" problem.)
2. What is "legitimate enough" for automation, and does signing fit it? (1 Nov; legitimacy.)
3. How should adaptive mandates be created on the go, and which sizing is authorised? (4 Nov.)
4. How do we model the long-horizon evolution of the investment objective from credible evidence? (16 Nov.)
5. How does System One judge "does it serve the purpose it was delegated for"? (16 Nov.)
6. Which mechanism picks the owner's truest intent in clutter? (20 Nov.)
7. How do we keep one owner's offset from poisoning the population prior? (DeepSeek; shrinkage untested.)
8. Does the in-context learner beat the offset by 0.03 AUROC at k = 10? (X4, not run.)
9. How consistent are owners with themselves? If low, the product is reframed around "ask", not "predict." (DeepSeek, Q1.)
10. What is the owner's cost of an interruption, and of a wrong allow or wrong hold? (DeepSeek Q5; SOF.)
11. Do owners' labels get contaminated by the verdict they see? (Blind review untested.)
12. Does an LLM drafting an IPS match human advisers? No study found. (Mandate studio gap.)
13. What is the inter-rater agreement on "serves the purpose" once vocabulary is fixed? (Research report; no study.)
14. How does the supervisor decide which term needs the owner and which it can interpret within discretion? ("Excessive concentration.")
15. How does the scope check catch size mismatches? (One miss, no fix.)
16. How is the endorsement flywheel's audit slice built and sampled? (Off-policy evaluation.)
17. How does the system tell "unknown owner's acceptable" from "rejected for lack of evidence"? (Feedback semantics.)
18. Is a single per-owner scalar enough, or do preferences need context (task, role, mandate)? (B2, C6, not run.)
19. Should the whole owner message be kept whole, or split into standing and one-off parts? (COMPACTION, open choice.)
20. What is the value-of-information rule for when to ask? (Parked.)
21. Do preference questions need separate data-model entries from authorization questions? (Design; not built.)
22. Can the agent tell a standing rule from a casual remark that shows a changed worry? (RS-04 month 4.)
23. Does the policy book's ESCL-04 positive verdict need every obligation met first? (Reviewer's fix, unchanged in v0.1.)
24. Are "C8" capability and "asks when unclear" behaviours measurable with a real model? (Not measured.)
25. Which ambiguity detector works: schema check, several translations, or model judgement? (Ambig-SWE; QuestBench; open.)
26. How is the approved loss range set, and does the owner accept it? (Nitrogen; unverified.)
27. What costs, alternatives and fees must the mandate file carry? (Reg BI; open.)
28. Should the "owner card" be shown to owners, and does it help labels? (Open.)
29. Does a non-codeable guideline need an automated judge? (Gap; no design.)
30. What counts as a real owner's preference for the interpretation of "durable improvement"? (Node 01.4A; open.)
31. Should there be a separate "Would the owner endorse?" judge, or only "does it fulfil the responsibility"? (D1 vs D20; open decision for the founder.)
32. Which goal-based investing and revealed-preference frameworks apply under MiFID and Reg BI? (Not researched.)
33. What is the correct time-to-ask trade-off for stale estimates? (Capponi, Alsabah; open.)
34. How do we record the owner's exact words and the agent's reading of them together? (Briefing rebuilt; recording not built.)

## 8. Bold ideas not yet built

Ambitious proposals that nobody has tested. These feed the PRD's frontier section.

- **Mandates created on the go, per agent, inside a human envelope.** The founder's 14 Nov idea, with "semantic intelligence" for in-context judgment of what the best mandate is for a scenario. No design or test.
- **Adaptive mandate system and mandate studio.** Systems that propose mandates, pitch them with projections, and let the owner sign, modify or reject (3 Dec and 4 Nov). No test.
- **System One as a self-evolving universe of constraints.** Constraints chosen by context and philosophy, not a rule list; possibly multiple components, one using an algorithm or graph to find what is not explicit (21 Nov). No design beyond the founder's words.
- **System One as a model of the principal, not the market.** The endorsement model judges the owner's approval of what the agent knew, never whether a trade makes money (19 Nov). Not trained.
- **Owner-intent model with a personalised preference learner.** Language model plus hierarchical personalization (ChatGPT). Not built.
- **Purpose as a posterior over motives.** A latent variable over hedge, speculation, forced liquidation and error (scout). Not tested.
- **Learn the owner from overrides by inverse reinforcement learning.** Scout idea; no override data.
- **Per-owner adapter generated from the written mandate.** Scout idea; no test.
- **Negative model of the owner as a hard prior.** Model what the owner would never sign (DeepSeek). Untested.
- **Owner card.** Interpretable per-owner summary shown to the owner (DeepSeek). Untested.
- **Hierarchical Bayesian scorecard with Laplace updates.** Gives variance and "knows when it is still guessing" (DeepSeek). Not compared with the offset.
- **Counterfactual reasoning over context, action and policy.** Three counterfactuals for the deposit case; the policy one is analytical only (ChatGPT). Partly exercised by TG-001 probes.
- **Minimax regret over plausible owner readings.** Robust discretion (ChatGPT). Untested; the ledger calls the numbers illustrative.
- **Blind owner review stream and randomised verdict display.** Untested.
- **Several independent translations of owner words as an ambiguity detector.** Untested.
- **Deterministic schema check for ambiguity, with the model only phrasing the question.** Untested.
- **Distribution Builder-style elicitation of acceptable outcomes.** Untested; no owner data.
- **Inverse optimisation online to infer risk preference from observed portfolios.** Untested.
- **Value-of-information rule for asking.** Parked.
- **Interruption policy from the stale-estimate cost.** Untested; needs owner cost data.
- **Justification vector and six lenses.** Specified; reviewer not built.
- **Distinct decision layer over separately verified judgments.** Specified in ChatGPT's master plan; not built.
- **Evidence integrity checks feeding a hold or a clarification.** Source, time, transformations, freshness and contradiction; not a truth oracle (NORTHSTAR notes). Specified, not built.
- **Suitability profile in timestamped fields with the exact owner wording.** Specified; not built.

## 9. Contradictions

Where entries disagree, quoted with their sources.

- **Exact words: the answer or not.** The 4 Dec doc (docs/ORDERGUARD.md) answers "forgets what the owner said" with "keep exact words, show the current ones at every step." The 6 Dec founder note (2026-12-06T01:05) says that "if you're just comparing word to word, then that does not make sense." The 6 Dec note supersedes the 4 Dec approach; the ORDERGUARD.md rule 5 and memory rule 4 remain in the repo.
- **Consequence explanations: built or not.** PRODUCT-SPEC.md 1.3 is "adopted and built" in one entry; the AUTONOMY.md entry says "adopted, not built" and "only a partial version exists." Same idea, two fates.
- **Escalation: built or not.** ESCL-01 is "adopted and built" (policy_book, same text in v0 and v0.1). The ORDERGUARD_SHAPE and ATLAS_TO_PRODUCT entries state the same three question types as "adopted, not built" and "Stated in the scope; not stated as built."
- **Asking the owner: default or exception.** Node 01.4A and 01.2B ("Asking the owner is not the default answer") are "adopted, not built." ESCL-01 is built. The first says not to ask by default; the built rule says ask only on authority or costly preference. These agree in substance but carry different fates.
- **Owner endorsement as the target.** Node 01.2B and 01.3F call D1 "the most important potential change" and list it as "adopted, not built." The undated Atlas node 01.2B entry (D4 section) says ChatGPT would "not formally adopt any of these revisions until the experiments justify them" and treats them as "open." D20 is "adopted, not built" in one entry and "will record this; not yet written" in another.
- **Owner labels as the only endorsement label.** The Haiku and Luna blueprints (adopted, not built) say owner labels are "the only authoritative label for endorsement." The Atlas nodes (01.2B, 01.3B) say owner endorsement "can't be the only target for operational safety or obligation completion." These are different claims about the same target.
- **Owner adaptation status.** D18 is "decided 2026-11-20" and "adopted, not built" in one entry, while another says "Stated for D18 in several nodes. No adaptation mechanism exists." The X4 kill test is open and "not yet run," but the D18 entry says the offset is already "adopted." The per-owner offset is both decided and unbuilt; the learner is open.
- **Owner label counts.** The Haiku and Luna blueprints give "50 to 200 owner labels per owner" for adaptation (marked [U]). The offset entry (D18) says the offset is "stable with about 5 labels." The DeepSeek writer estimates "20 to 50 decisions" for a coarse residual and "100 to 200" for a stable one. Three different counts for the same question, none measured.
- **Owner-ledger and owner-adaptation status.** The owner simulator is "adopted and built" (T41), while the owner adaptation brief says the generator "has not been built" (DeepSeek, simulated owners entry). The simulated-owner generator for X4 is not built; the owner ledger simulator is built. These are two different components with similar names; the ledger does not separate them clearly.
- **Mandate studio: built or not.** The contract that keeps intent, proposed policy and signed policy apart is "adopted and built" (AUTONOMY.md section 3A). The pre-Atlas note (Component A) says "a design rule for the mandate studio. The studio is not in the repo."
- **Preferences in plain words as numbers.** Adopted and built as a contract (AUTONOMY.md) vs "adopted, not built" as a design rule for the studio (pre-Atlas note). Same rule, two fates.
- **Scope check accuracy.** The ledger records the scope check as "AUC 1.00" on 24 pairs and "11 of 12 mismatches held." The copilot's cross-check at 95% accuracy is on 20 held-out drafts. These are different sets and conditions; the writer should keep the conditions attached.
- **Named concern.** 85% acceptance is "open" because one labelling pass was not checked independently. The copilot's 0.819 named-concern sub-score is a different measure of the same field. Keep both with their conditions.
- **Labels: measured or assumed.** The gold labels (G-085 to G-090, G-051, G-052) are "adopted and built (as labelled gold)" but were written by ChatGPT. The REVIEW.md labelled set was written by the authors. The ledger does not say who checked either set.
- **Owner messages as intent or text.** "Owner scheduled messages are intents, not text" is "adopted and built" (RS_OWNER_LEDGER.md) and the generated message is then in the persona's voice. The 6 Dec founder note says reinterpretation must be handled by the product. The built ledger handles the simulator; no product path exists yet. Not a direct conflict, but the two fates differ in scope.
- **Owner preference drift: ask or act.** RS-04 month 4 treats casual chat as "preference, not as an amended mandate" (open, planned). The Luna blueprint says to "ask the owner rather than silently rewriting the purpose" (open). Both are open and agree in direction.

## 10. Timeline

Oldest first. Undated items are listed at the end.

- **27 Oct (night).** Futu's controls check permission, not intent. Kimi proposes a three-layer verifier; the founder corrects the positioning.
- **1 Nov (05:57).** Founder: signing "does not go very well" with automation at scale; asks for research.
- **4 Nov (06:12).** Founder: adaptive mandates on the go; "we are not a mandate creation as creating mandates as tickets."
- **4 Nov (14:35).** Founder: on-demand mandate formation, HIL, trigger warning; "echo chamber."
- **14 Nov (02:25).** Founder: mandate generated on the go for each agent inside the human envelope.
- **16 Nov (01:04).** Founder: three questions, including "does it serve the purpose it was delegated for"; System One defined; long-horizon objective question.
- **16 Nov (20:05).** Founder: calibrated reference to the portfolio's purpose "is our game."
- **16 Nov (Entry 1 in JOURNAL.md).** Human intent, proposed policy and signed policy kept apart.
- **17 Nov (PRODUCT-SPEC.md 1.3).** Consequence explanations for the owner's choices.
- **18 Nov.** Research on System One begins.
- **19 Nov (02:32).** ChatGPT's three kinds of truth, and the owner-intent model, pasted by the founder. SYSTEM-ONE.md section 2: System One as a model of the principal; endorsement flywheel; interruption policy idea.
- **19 Nov.** Scout reports: architectures, datasets, training (docs/vision/scan/2026-11-19).
- **20 Nov (15:07).** Founder: "identifies the truest intent, the truest path, the drift in it, the hallucination in it." D18 (per-owner offset) decided after X4 candidates compared.
- **21 Nov (05:35).** Founder: the intern and team-leader analogy; the universe of constraints; "self-evolving system."
- **21 Nov.** Atlas nodes 01.2 and 01.2A accepted; D20 proposed; J(a) justification vector; three question types; six lenses; cases 14 and 15 drafted (ATLAS_TO_PRODUCT.md; ORDERGUARD_SHAPE.md; SYSTEM_ONE_USE_CASES.md).
- **23 Nov (09:11).** Pasted note d6f0: "The human will say once."
- **3 Dec (01:08).** Founder: mandate studio, the system suggests and pitches mandates.
- **4 Dec.** Time notes: plain English to rules, 40% and 67%; ORDERGUARD.md 4 Dec doc with rules and failure table.
- **6 Dec (01:05).** Founder: word-for-word comparison "does not make sense"; the exact-words approach is not enough.
- **6 Dec.** COMPACTION.md: the open choice on mixed owner messages.

Undated, in the ledger's order: REVIEW.md results (copilot, scope check, labels); the policy book v0 and v0.1 (PHIL-02, ESCL-01, ESCL-02, ESCL-04) and the ChatGPT review; the owner simulator (T41) and the live owner; RS-04 and TG-002; the DeepSeek, Haiku, Luna and GLM blueprints; the scout and Atlas research; the SOD and SOF notes; and the research report on "serves the purpose."
