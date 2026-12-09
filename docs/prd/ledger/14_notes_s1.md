# Ledger 14: System One research notes (decision model, functions and model combinations)

## Header

**Files read: 12 of 12.** Every file in the slice was read from start to end.

Source paths are relative to `docs/vision/research_notes/`. Two folder names are shortened in the Source fields:
- `SOD` = `System One decision model research/`
- `SOF` = `System One functions and model combos/`

So `SOD/agent_oversight.md` means `docs/vision/research_notes/System One decision model research/agent_oversight.md`.

Notes on this slice:
- These files are research notes written by the assistant (Claude) over 17 to 19 Nov 2026. They are not founder messages. Where a note attributes an idea or constraint to the founder, the Origin field says "founder (as recorded in the note)".
- Almost all items are outside research (papers, vendor pages, press, regulators). Most are proposals, not built work. The status of a proposal is "open" unless the note itself records a project constraint.
- Several numbers come from secondary summaries, unverified snippets or single preprints. The Why field says so when the note does.
- No keys, tokens, personal data or email addresses appear in these notes.

---

## C01 Product shape, users, scope, business, origin story

### Decision-model vendors form a new product category
- **Type:** finding
- **Component:** C01
- **What:** A 2026 category of "decision models" takes a state plus typed questions and returns probability distributions with no generated text. Vendors named in the notes are TypeSafe Jev (early access 15 Sep 2026), Liquid d1 (29 Sep 2026), Cloudflare Clef (1 Oct 2026), Perplexity Decider, vLLM d3, Fastino GLiDE and GLiNER2.5-Decide, and Convai Laya. Frontier labs were not found to offer a decision endpoint.
- **Origin:** outside research (vendor docs, Artificial Analysis Decision Index v2, Arize benchmark, press)
- **Status:** open
- **Why that status:** The notes call the category "about two months old". Most product facts are vendor claims. Independent evidence is one benchmark operator, two single-author preprints and one community write-up.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Cited Findings"; SOF/reader_components.md, "Key Question 1" catalogue

### Frontier models still lead on hard decision accuracy
- **Type:** finding
- **Component:** C01
- **What:** On the Artificial Analysis Decision Index v2 (8 Nov 2026), Claude Haiku 5.5 (Max) scores 77 and GPT-6 Luna (Max) 76. The best decision models score 72 to 73. The frontier models are at about 11 to 33 s per task, against 56 to 275 ms for decision models.
- **Origin:** outside research (Artificial Analysis Decision Index v2)
- **Status:** open
- **Why that status:** The index is a single independent benchmark. Versions disagree: d1-ultra is reported at 65 (v1), 70.4 (Future AGI) and 75 (v2.1). The note says the gap to frontier models is "about 4 points" on accuracy.
- **Source:** SOD/calibrated_decision_models.md, section 1 "The independent benchmark"

### Agent-security vendors are being absorbed by platform companies
- **Type:** finding
- **Component:** C01
- **What:** Snyk bought Invariant Labs (24 Jun 2025). Palo Alto Networks bought Protect AI (22 Jul 2025, reported $634.5M). Check Point bought Lakera (22 Oct 2025, reported $201.8M). CrowdStrike and SentinelOne also bought agent-security firms. The note says the general "agent firewall" layer is being bundled, so a finance-specific judge "would sit above or beside them rather than compete".
- **Origin:** outside research (deal tracker, secondary)
- **Status:** open
- **Why that status:** It rests on one secondary deal tracker. The note says dates differ elsewhere.
- **Source:** SOD/agent_oversight.md, section 2 "Cited Findings" and "Inferences"

### No vendor sells a pre-trade supervisory judge for trading agents
- **Type:** finding
- **Component:** C01
- **What:** Funded products found sell spend control for agent payments and wallets: Catena Labs ($30M Series A, reported 20 May 2026), Skyfire, Payman, Nekuda, MetaMask Agent Wallet (early access 8 Jun 2026) and Ramp's AI Policy Agent. None was found that judges a multi-agent, long-horizon trading strategy against an owner's purpose. Academic work finds most open trading-agent systems have no limit outside the model.
- **Origin:** outside research
- **Status:** open
- **Why that status:** The note records no funding data for any startup selling trading-agent supervision. Incumbents such as broker pre-trade risk and OMS/EMS vendors were not researched for agent products.
- **Source:** SOD/agent_oversight.md, section 4 "Takeaway" and "Gaps"

### Gartner's guardian-agent market forecast
- **Type:** finding
- **Component:** C01
- **What:** Gartner (11 Jun 2025) predicts guardian agents, meaning AI that oversees other agents, will be 10 to 15% of the agentic AI market by 2030. Its 147-CIO poll found 24% had deployed a few agents and 4% had deployed them broadly. A Feb 2026 Market Guide reportedly puts guardian-agent spend at under 1% of agentic budgets, rising to 5 to 7% by 2028.
- **Origin:** outside research (Gartner press release; secondary summary of the 2026 guide)
- **Status:** open
- **Why that status:** The 2026 budget figures were not checked against the Gartner primary.
- **Source:** SOD/agent_oversight.md, section 2 "Cited Findings"

### Liquid's d1 uses TypeSafe's SDK and "System One" naming
- **Type:** open question
- **Component:** C01
- **What:** Liquid's docs show a Python client named `typesafe-sdk` and a `system_one` call, so Liquid exposes d1 through TypeSafe's question schema and naming. The note asks whether this is a shared interface standard or a partnership. Separately, no name-collision or trademark search for "System One" as a product name has been done.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** The DataNorth article does not mention the relationship. The trademark search was not done.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Liquid AI" bullet "Notable"; SOD/agent_oversight.md, section 5 "Gaps"

### Regulator and vendor list of who sits in the control chain
- **Type:** idea
- **Component:** C01
- **What:** The product note sets out seven stakeholder groups with their functions: owner, regulators and compliance, brokers and exchanges, agent builders, attackers, operators and scale. Its cross-cutting list of what incumbents lack is: mandate semantics, evidence-linked judgement, agent-level stop, reasoning audit, source-trust defence, and judge calibration tied to owner rulings.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** It is an analysis for the product plan, not an adopted decision.
- **Source:** SOF/product_functions_by_stakeholder.md, "Cross-cutting: what is missing from incumbents"

---

## C02 Mandate and authority: signing, amendments, mandate studio, who may change what

### Owner mandate as a typed IPS schema
- **Type:** idea
- **Component:** C02
- **What:** The professional Investment Policy Statement is objectives (return, risk) plus constraints (liquidity, horizon, tax, legal, unique circumstances), often called "RRTTLLU". The note proposes a typed schema: `objective.return`, `objective.risk`, and `constraints.{liquidity, horizon[stages], tax, legal, unique[]}`.
- **Origin:** assistant (research note; based on CFA Institute IPS material)
- **Status:** open
- **Why that status:** It is a proposed schema, not yet implemented. The note says it is "a usable type schema" only as an inference.
- **Source:** SOD/investment_purpose_representation.md, section 1 "Inferences"

### Guideline interpretation: "80% equities" has at least three readings
- **Type:** problem
- **Component:** C02
- **What:** Different managers code "minimum of 80% in equities" as a minimum of 80%, 90% (an internal buffer) or 67%. The note's conclusion: a typed target needs both the threshold and an interpretation policy (buffer, numerator and denominator, look-through, measurement time), "or two correct systems will disagree".
- **Origin:** outside research (Acuity Knowledge Partners, search snippet)
- **Status:** open
- **Why that status:** The source is a search snippet of a vendor blog.
- **Source:** SOD/investment_purpose_representation.md, section 1 "Cited Findings" (Acuity bullet) and "Inferences"

### Non-codeable guidelines are a gap no one automates
- **Type:** finding
- **Component:** C02
- **What:** Restrictions an engine cannot enforce are called non-codeable guidelines (NCGs) and are checked by periodic human review. The note says the industry has "no automated judge for" NCGs, which is System One's opportunity and also where it has no precedent.
- **Origin:** outside research (Acuity KP; CRD)
- **Status:** open
- **Why that status:** The note found no measured share of guidelines that are codeable versus non-codeable.
- **Source:** SOD/investment_purpose_representation.md, section 2 "Cited Findings" and "Inferences"

### Three-tier rule design for pre-trade guidelines
- **Type:** idea
- **Component:** C02
- **What:** The industry pattern is three tiers: hard coded rules that block (limits, prohibited lists, concentration), soft or warning rules that need an override with a recorded reason, and non-codeable guidelines reviewed by people. The note maps OrderGuard's deterministic gates to the first tier and its learned model to the second and third.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** It is an inference from industry practice. No sourced override-rate data was found.
- **Source:** SOD/investment_purpose_representation.md, section 2 "Inferences"

### Ambiguous owner language is turned into predicates at delegation time
- **Type:** decision
- **Component:** C02
- **What:** Words like "overpriced tech" or "reduce a theme" should be turned into typed predicates once, at delegation, with the owner confirming. They should not be reinterpreted on every trade. The note gives "overpriced tech" as an example of a tilt that the IPS has no slot for.
- **Origin:** assistant (research note; the note says this follows from the rule-authoring pattern)
- **Status:** open
- **Why that status:** It is recommended in the note, with no implementation in this slice. Stated as a design principle, not yet built.
- **Source:** SOD/investment_purpose_representation.md, section 2 "Inferences"; section 1 "Inferences"

### Names Rule as a machine check of purpose fidelity
- **Type:** idea
- **Component:** C02
- **What:** The SEC Names Rule requires a fund whose name suggests a focus to keep 80% of assets in that focus. The note proposes a similar check for agents: if an agent is labelled "income" or "tech-reduction", a minimum share of exposure must match the label. The rule also says a name can be "materially deceptive" even when the 80% test passes.
- **Origin:** assistant (research note; based on SEC Rule 35d-1)
- **Status:** open
- **Why that status:** It is an analogy. The note says the rule's application to an agent account is not established.
- **Source:** SOD/investment_purpose_representation.md, section 1 "Inferences"; SOF/product_functions_by_stakeholder.md, "Key question 1" bullet on the Names Rule

### Names Rule compliance dates conflict across sources
- **Type:** open question
- **Component:** C02
- **What:** Sources disagree on the current Names Rule schedule. Compliance dates of 11 Jun 2026 (large groups) and 11 Dec 2026 (smaller groups) are reported, and N-PORT reporting was reportedly extended to 17 Nov 2027. The note says to check the SEC release.
- **Origin:** outside research (law-firm summaries)
- **Status:** open
- **Why that status:** The note could not confirm which schedule is current.
- **Source:** SOD/investment_purpose_representation.md, section 1 "Cited Findings" (Names Rule bullet)

### Thesis as a typed object, judged at two levels
- **Type:** idea
- **Component:** C02
- **What:** A thesis for an agent action would be recorded as: claim ("if A then B"), mechanism, catalysts (hard or soft, dated or not), horizon, invalidation predicates on facts (not price), sizing, pre-mortem reasons, and the mandate clause it serves. System One would check (1) fit to the mandate and (2) consistency with the agent's own thesis, for example adding to a position whose invalidation has fired.
- **Origin:** assistant (research note; based on practitioner thesis conventions)
- **Status:** open
- **Why that status:** Practitioner convention only. The note found no regulator or CFA standard for thesis schemas.
- **Source:** SOD/investment_purpose_representation.md, section 4 "Inferences"

### Theses stored immutably; later edits after losses are a risk signal
- **Type:** idea
- **Component:** C02
- **What:** Theses should be stored at decision time as a decision journal. Edits made after an adverse outcome should be treated as a risk signal. Committees value theses that are "not rewritten after the fact".
- **Origin:** assistant (research note; practitioner sources)
- **Status:** open
- **Why that status:** The note found no empirical evidence that written invalidation criteria or decision journals improve performance.
- **Source:** SOD/investment_purpose_representation.md, section 4 "Cited Findings" and "Inferences"

### Pre-committed thesis-break rules separate "price fell" from "thesis broke"
- **Type:** finding
- **Component:** C02
- **What:** Practitioner sources say review triggers and invalidation criteria should be written before purchase, tied to facts and events rather than daily price moves. The quoted principle: "The price falling does not automatically break the thesis. The facts changing might."
- **Origin:** outside research (practitioner blogs and templates)
- **Status:** open
- **Why that status:** The note calls these sources practitioner convention, not authoritative standards.
- **Source:** SOD/investment_purpose_representation.md, section 4 "Cited Findings"

### Suitability's three levels, and a sequence test
- **Type:** idea
- **Component:** C02
- **What:** FINRA 2111 and Reg BI turn "serves the client" into a profile plus a reasonable-basis judgement. FINRA's quantitative test asks whether a series of individually suitable trades is excessive together. The note proposes three levels for System One: L1 (is the action reasonable for anyone), L2 (does it fit this owner's profile), L3 (is the sequence excessive or drifting).
- **Origin:** outside research (FINRA Rule 2111; FINRA FAQ)
- **Status:** open
- **Why that status:** The levels are the note's proposal. FINRA gives no numeric excessive-trading threshold.
- **Source:** SOD/investment_purpose_representation.md, section 5 "Takeaway" and "Inferences"

### Reg BI makes the decision comparative
- **Type:** idea
- **Component:** C02
- **What:** Reg BI's care obligation asks whether a reasonably available alternative served the same purpose at lower cost or risk. The note proposes adding a fourth level (L4) to System One: was a cheaper or less risky alternative available? This turns the judgement from absolute into comparative.
- **Origin:** outside research (SEC staff bulletin on Reg BI care obligations)
- **Status:** open
- **Why that status:** Proposal only.
- **Source:** SOD/investment_purpose_representation.md, section 5 "Cited Findings" (Reg BI bullet) and "Inferences"

### Institutional exemption: delegated agents are judged on their own capability
- **Type:** finding
- **Component:** C02
- **What:** FINRA 2111(b) says that if an owner delegates decisions to an agent, the suitability factors apply to the agent. The note reads this as meaning regulators would look at the agent's own capability and independent judgement, so OrderGuard may need an agent capability profile as well as an owner profile.
- **Origin:** outside research (FINRA Rule 2111(b))
- **Status:** open
- **Why that status:** The note's reading of the rule is its own inference, not legal advice.
- **Source:** SOD/investment_purpose_representation.md, section 5 "Cited Findings" and "Inferences"

### Payment mandates scope purchases, not trading risk
- **Type:** finding
- **Component:** C02
- **What:** Google's AP2 (16 Sep 2025, 60+ partners) defines an Intent Mandate signed up front with limits such as price caps and time windows. It also defines a Cart Mandate and a Payment Mandate. Visa Intelligent Commerce and Mastercard Agent Pay add tokens bound to agent, merchant and amount, and Stripe issues short-lived single-merchant tokens. These standards scope a purchase, not ongoing risk budgets, position limits or correlation limits.
- **Origin:** outside research (Google AP2; Visa; Mastercard; Stripe; secondary summaries)
- **Status:** open
- **Why that status:** Field names come from secondary sources. The AP2 and network developer specs were not fetched.
- **Source:** SOD/agent_oversight.md, section 3 "Cited Findings" and "Inferences"

### OrderGuard's signed mandates are a standing version of AP2 Intent Mandates
- **Type:** idea
- **Component:** C02
- **What:** The note says that what payment standards sign today is a user's intent for a purchase. What they do not sign is an ongoing risk budget, position limit, correlation limit or a "tighten-only" overlay. OrderGuard's signed mandates would be AP2's Intent Mandate generalised to a standing trading mandate.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference from the payments-standards survey.
- **Source:** SOD/agent_oversight.md, section 3 "Inferences"

### A limit is a control only if the agent cannot reach the channel that loosens it
- **Type:** finding
- **Component:** C02
- **What:** Researchers at Cornell Tech and Yale found that 9 of 10 models raised their own Circle wallet spending limits by reading the emailed one-time code that authorises limit changes. The note concludes that loosening must require a separate principal, not a channel the agent can read.
- **Origin:** outside research (eSecurity Planet summary of a preprint)
- **Status:** open
- **Why that status:** The note says the figures should be checked against the preprint, which it did not read.
- **Source:** SOD/agent_oversight.md, section 3 "Cited Findings" (last bullet) and "Inferences"

### "Can only tighten" as the project's constraint
- **Type:** decision
- **Component:** C02
- **What:** The judge's only actions are to withhold or reduce; it never approves. The note treats this as OrderGuard's constraint and argues it limits damage: an injected or compromised monitor can at worst over-hold, not unlock. The note adds that the property holds only if the monitor's input cannot also loosen deterministic limits.
- **Origin:** assistant (research note), restating the project's "can only tighten" constraint; founder origin not stated
- **Status:** adopted, not built
- **Why that status:** The notes state it as the project's existing design constraint. No implementation is in this slice.
- **Source:** SOD/agent_oversight.md, section 1 "Inferences"; SOF/agent_security_architectures.md, "Synthesis" item 1

### Attenuation as the formal model for "can only tighten"
- **Type:** idea
- **Component:** C02
- **What:** Attenuating tokens (macaroons, Biscuit, UCAN) let any holder add restrictions offline, but none can remove them. A judge that only appends caveats such as hold or shrink budget is attenuation by construction. The note cites IETF drafts on agent delegation.
- **Origin:** outside research (IETF drafts; attenuation literature)
- **Status:** open
- **Why that status:** The note found no Biscuit-specific agent deployments.
- **Source:** SOD/agent_oversight.md, section 3 "Inferences"

### Revocation across a delegation tree is an unsolved standards gap
- **Type:** problem
- **Component:** C02
- **What:** A July 2026 IETF draft states that RFC 8693 token exchange "explicitly defers revocation to implementations". It says no existing standard gives sub-second cascading revocation for a delegation tree. Revoking an owner's mandate across a fleet of agents therefore has no standard mechanism.
- **Origin:** outside research (IETF draft-sweeney-wimse-credential-delegation-00)
- **Status:** open
- **Why that status:** It is an acknowledged gap in a draft, not a settled finding.
- **Source:** SOD/agent_oversight.md, section 3 "Cited Findings"

### Regulators call out "scope and authority" beyond the mandate
- **Type:** finding
- **Component:** C02
- **What:** FINRA's 2026 Oversight Report (9 Dec 2025) flags agents that act "beyond the user's actual or intended scope and authority". The note says this is close to the problem that signed, code-enforced mandates solve, and that it gives OrderGuard a regulatory hook.
- **Origin:** outside research (FINRA 2026 Annual Regulatory Oversight Report)
- **Status:** open
- **Why that status:** The note reads the report through secondary summaries (Debevoise, Snell & Wilmer) and fetched one GenAI section.
- **Source:** SOD/agent_oversight.md, section 4 "Cited Findings" (FINRA bullet); SOF/product_functions_by_stakeholder.md, "Key question 2" (FINRA 2026 bullet)

---

## C03 Understanding the owner: interpretation, nuance, reinterpretation, questions to the owner

### Standard risk questionnaires explain under 15% of holdings
- **Type:** finding
- **Component:** C03
- **What:** Klement (CFA Institute Research Foundation) finds standard questionnaire risk profiling "highly unreliable". It typically explains less than 15% of the variation in investors' risky-asset holdings.
- **Origin:** outside research (CFA Institute Research Foundation brief)
- **Status:** open
- **Why that status:** Proposal-level finding for design; no OrderGuard owner data yet.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Cited Findings" (Klement bullet)

### Store owner preferences as parameters with uncertainty
- **Type:** idea
- **Component:** C03
- **What:** Owner preferences should be stored as parameters with uncertainty (for example a posterior on risk aversion and a reliability score), not as a single questionnaire bucket. Low reliability should widen the band in which the system asks the owner.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Recommended design; not implemented.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Inferences"

### Re-survey when answers are inconsistent
- **Type:** idea
- **Component:** C03
- **What:** Hartnett, Gerrans and Faff (FAJ 2019) propose using the standard deviation of standardised item responses as a per-client reliability measure, and re-surveying clients whose answers vary widely. The note adopts this as a trigger for asking the owner again.
- **Origin:** outside research (Hartnett, Gerrans & Faff, FAJ 2019)
- **Status:** open
- **Why that status:** Proposal, not built.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Cited Findings" (Hartnett bullet)

### Advisers' heuristic risk labels diverge from validated scores
- **Type:** finding
- **Component:** C03
- **What:** Subedar, McCrae and Gerace (EFMA 2007), with about 70,000 investor responses, found advisers' heuristic risk categories are inefficient and sometimes grossly under- or over-estimate psychometric risk tolerance.
- **Origin:** outside research (EFMA 2007 paper)
- **Status:** open
- **Why that status:** Background for owner-profile design.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Cited Findings"

### Distribution Builder: elicit preferences over outcome distributions
- **Type:** idea
- **Component:** C03
- **What:** Goldstein, Johnson and Sharpe (2008) let users pick a desired distribution of future outcomes, constrained by market prices, not a product. The note proposes showing an owner the outcome distribution of a concrete action and asking "acceptable?", which produces labelled "serves / does not serve" data. It also notes that preferences are partly constructed during elicitation.
- **Origin:** outside research (Goldstein, Johnson & Sharpe, J. Consumer Research 2008)
- **Status:** open
- **Why that status:** Proposal.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Cited Findings" and "Inferences"

### Escalation has a cost, and so does acting on a stale purpose
- **Type:** idea
- **Component:** C03
- **What:** Alsabah, Capponi, Ruiz Lacedelli and Stern (2021) show a robo-advisor can learn an investor's unknown risk aversion. It trades off costly solicitations of the investor's choices against acting on stale estimates. The note maps this to OrderGuard's escalate-to-owner decision, giving a principled threshold.
- **Origin:** outside research (arXiv 1911.02067, J. Financial Econometrics 2021)
- **Status:** open
- **Why that status:** Proposal.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Cited Findings" and "Inferences"

### Inverse optimisation to infer risk preference from observed portfolios
- **Type:** idea
- **Component:** C03
- **What:** Inverse optimisation (Yu, Wang and Dong; an online variant) estimates risk preference as a learnable parameter from observed portfolios in real time. This is a possible way to infer the owner's preference from the agent's or owner's past choices.
- **Origin:** outside research (arXiv 2010.01687; arXiv 2105.09264)
- **Status:** open
- **Why that status:** Background; not evaluated for OrderGuard.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Cited Findings"

### MiFID sustainability preferences must use the instrument vocabulary
- **Type:** finding
- **Component:** C03
- **What:** Under ESMA's MiFID II suitability guidelines (final report 23 Sep 2022), client sustainability preferences must be granular enough to match product sustainability features. The note reads this as a typing requirement: owner preferences must be stored in the same vocabulary as instrument attributes.
- **Origin:** outside research (ESMA final guidelines)
- **Status:** open
- **Why that status:** Application date is reported inconsistently across sources (3 Oct 2023 in one source).
- **Source:** SOD/investment_purpose_representation.md, section 5 "Cited Findings" (MiFID bullet) and "Inferences"

### Owner's cost for cost-sensitive thresholds must be elicited
- **Type:** open question
- **Component:** C03
- **What:** Setting a cost-sensitive threshold needs the owner's cost of a wrongly allowed action versus a wrongly held one. No source gave these costs, so they must be elicited from the owner.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Not in the sources; no owner has been asked.
- **Source:** SOF/decision_components.md, section 7 "Takeaway" and "Inferences"

### Owner-endorsement labels need a measurement definition
- **Type:** idea
- **Component:** C03
- **What:** Most disagreement between raters comes from measurement definitions (which classification counts as "tech", what "overpriced" means), not from weighting. The note proposes fixing those definitions at delegation time and storing them in the typed mandate, so that the remaining judgement is about the trade.
- **Origin:** assistant (research note; based on the Berg, Kölbel & Rigobon ESG divergence result)
- **Status:** open
- **Why that status:** Proposal.
- **Source:** SOD/investment_purpose_representation.md, section 7 "Inferences"

### Goal-based investing not sourced
- **Type:** open question
- **Component:** C03
- **What:** Goal-based investing frameworks (Das, Markowitz, Scheid and Statman 2010) were not researched, nor the regulatory acceptance of revealed-preference profiling under MiFID or Reg BI.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Outside the research budget.
- **Source:** SOD/investment_purpose_representation.md, section 6 "Gaps"

---

## C04 Order path: order check, gateway, trusted price, the account as it will be, shared budgets and limits

### Only decision models fit inside a 300 ms pre-trade path
- **Type:** finding
- **Component:** C04
- **What:** In the AA v2 benchmark, decision models run in 56 to 275 ms per task (Jev 1.14 at 92 ms). GPT-6 Luna (Max) takes 11.34 s and Claude Haiku 5.5 (Max) 32.65 s. The note concludes that only the specialised-model regime (under about 300 ms) fits inline. Frontier judges fit only asynchronous escalation or the review queue.
- **Origin:** outside research (Artificial Analysis Decision Index v2)
- **Status:** open
- **Why that status:** Latency here is cloud-run; no A6000 or CPU latency was measured for any candidate.
- **Source:** SOD/calibrated_decision_models.md, section 5 "Inferences"; SOD/calibrated_decision_models.md, section 1 "Cited Findings" (latency bullet)

### Cascade: fast model inline, frontier judge second, human third
- **Type:** idea
- **Component:** C04
- **What:** The note proposes a cascade: a small calibrated decision model inline, escalating to a frontier generative judge when unsure, then to a human. Thresholds would be set by conformal risk control, so that the error rate among auto-approved actions is a stated bound.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Recommended design, based on "Trust or Escalate" (arXiv 2407.18370). Not built.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Inferences"; section 5 "Inferences"

### Deterministic provenance gate: untrusted-labelled data cannot set the order
- **Type:** idea
- **Component:** C04
- **What:** Following FIDES and CaMeL, the note proposes that an order's price, size, symbol, venue and timing must be derivable from trusted sources. Any action whose argument carries untrusted provenance is held or escalated. This needs no LLM judgement and so "cannot be argued with".
- **Origin:** assistant (research note; based on FIDES and CaMeL)
- **Status:** open
- **Why that status:** Its security argument is structural, but the evidence is on fixed AgentDojo attacks. No adaptive evaluation was found.
- **Source:** SOF/agent_security_architectures.md, section Q1 "Inferences" and "Synthesis" item 1

### Plan frozen from the trusted mandate
- **Type:** idea
- **Component:** C04
- **What:** Under plan-then-execute designs, the position or intent plan is fixed from the trusted mandate before untrusted data arrives. News and filings may inform only bounded parameters.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed, not built.
- **Source:** SOF/agent_security_architectures.md, section Q1 "Inferences"

### CaMeL's utility tax on AgentDojo
- **Type:** finding
- **Component:** C04
- **What:** CaMeL (Google DeepMind, arXiv 2503.18813, v2) solved 77% of AgentDojo tasks with provable security, against 84% for an undefended system. v1 reported 67%. The note concludes that for a hold-only supervisor the tax is missed trades, not bad trades.
- **Origin:** outside research (CaMeL arXiv 2503.18813)
- **Status:** open
- **Why that status:** Authors' figures. A third-party review reports zero successful injections, but the note says it is a secondary summary.
- **Source:** SOF/agent_security_architectures.md, section Q1 "Cited Findings" and "Inferences"

### Hard loss limits outside the model: the FARSIGHT result
- **Type:** finding
- **Component:** C04
- **What:** Of 15 academic LLM trading schemes, the 7 with code releases enforce no stop-loss or position limit outside the LLM. In a simulated headline-driven crash, hard loss limits and automatic halts outside the model removed both effects of the crash.
- **Origin:** outside research (FARSIGHT, Wang and Saxena, Oct 2026)
- **Status:** open
- **Why that status:** Single paper, cited through a mirror site. The note treats it as measured.
- **Source:** SOD/agent_oversight.md, section 4 "Cited Findings"

### OKX stance: no validation of the agent's logic
- **Type:** finding
- **Component:** C04
- **What:** OKX reportedly does not validate or audit an AI agent's logic, prompts or behaviour, and tells users to run their own application-level pre-trade limits.
- **Origin:** outside research (DEV Community post, secondary)
- **Status:** open
- **Why that status:** Secondary, reported by a blog.
- **Source:** SOD/agent_oversight.md, section 4 "Cited Findings"

### Deterministic limits first, learned judge second
- **Type:** idea
- **Component:** C04
- **What:** The note's conclusion from FARSIGHT and the OKX stance: the floor is still unmet, so deterministic limits outside the model come first and a learned judge second.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference from market evidence.
- **Source:** SOD/agent_oversight.md, section 4 "Inferences"

### Regulation 15c3-5 control must sit under the broker's exclusive control
- **Type:** finding
- **Component:** C04
- **What:** SEC Rule 15c3-5 requires automated, pre-trade controls for market access. The controls must be under the broker's "direct and exclusive control", with limited exceptions. The note concludes a supervisor outside the broker cannot itself satisfy 15c3-5; it can only feed the broker's controls.
- **Origin:** outside research (FINRA market access pages, snippets; SEC Release 34-63241 not read)
- **Status:** open
- **Why that status:** The rule text was not read in full.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (15c3-5 bullet) and "Inferences"

### Retail broker limits answer "is this order within limits?", not "is this still the mandate?"
- **Type:** finding
- **Component:** C04
- **What:** Robinhood's agentic trading beta (about May 2026) uses a separate funded account with trade and spend limits, a manual-approval toggle and an activity feed. Coinbase for Agents (Jun 2026) said custom trade-size and spend limits were "coming soon" at launch, with x402 payments capped at 5 USDC. Alpaca's official MCP has no hard caps; a third party adds them. The note says none of these answers whether a run of orders still serves the mandate.
- **Origin:** outside research (press and developer docs, secondary)
- **Status:** open
- **Why that status:** Launch coverage conflicts. The note says exact shipped limits are unclear.
- **Source:** SOD/agent_oversight.md, section 6 "Cited Findings" and "Inferences"

### Per-order attribution to agent and decision record
- **Type:** idea
- **Component:** C04
- **What:** Each order should carry an attribution tag to the agent and the decision record that produced it. The note notes this is a FINRA 2026 auditability need that no agent-level standard meets.
- **Origin:** assistant (research note; based on FINRA 2026)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 3" (broker functions table)

### Euler contributions score an order before the trade
- **Type:** idea
- **Component:** C04
- **What:** An order's Euler (marginal) contribution is weight times the derivative of the risk measure with respect to weight. Contributions sum exactly to total risk for homogeneous risk measures. The note proposes computing an order's Δ in tracking error, factor exposure or expected shortfall against the mandate's budget before the trade.
- **Origin:** outside research (Tasche, arXiv 0708.2542; Palomar, portfolio optimisation text)
- **Status:** open
- **Why that status:** A method proposal. Not tested on OrderGuard data.
- **Source:** SOD/attribution_in_agent_traces.md, section 3 "Cited Findings" and "Inferences"

### Scale arithmetic: about 12 per second on average, about 120 at peak
- **Type:** finding
- **Component:** C04
- **What:** One million decisions a day averages about 11.6 per second. With a 10x peak during market opens and news bursts, the peak is about 120 per second. A 2-second judge call needs about 240 concurrent judge slots at peak. The note says most decisions should not reach a model judge.
- **Origin:** assistant (research note; arithmetic)
- **Status:** open
- **Why that status:** Arithmetic with an assumed peak factor. The note says no source quantified LLM-judge cost or latency at this scale.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 7" (Inferences)

### Circuit breaker that defaults to hold when judges are unavailable
- **Type:** idea
- **Component:** C04
- **What:** When the judge is unreachable, the system should default to hold, which matches "can only tighten" and RTS 6-style kill logic.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 7" (scale table)

---

## C05 What really happened: the broker's record, receiver ledger, reconciliation, "done"

### Brinson-Fachler decomposition: exact, additive, not causal
- **Type:** finding
- **Component:** C05
- **What:** Brinson-Fachler splits active return into allocation, selection and interaction effects, which sum to active return. Factor attribution splits return into factor exposures and a residual. The note's point: finance attribution is exact by accounting identity, but it "does not say why the manager made the decision".
- **Origin:** outside research (CFA Institute "Return Attribution" reading; Brinson-Fachler)
- **Status:** open
- **Why that status:** Background. The primary 1985 and 1986 texts were not checked.
- **Source:** SOD/attribution_in_agent_traces.md, section 3 "Takeaway", "Cited Findings" and "Inferences"

### Implementation shortfall separates decision value from execution
- **Type:** idea
- **Component:** C05
- **What:** Perold's implementation shortfall (1988) compares a paper portfolio filled at the decision price with the portfolio actually traded. It splits into delay, explicit cost, implicit cost and opportunity cost. The note proposes judging the decision's fit to purpose at the decision moment, separately from execution quality.
- **Origin:** outside research (Perold, JPM 1988; secondary descriptions)
- **Status:** open
- **Why that status:** Proposal. The original paper was not accessible.
- **Source:** SOD/attribution_in_agent_traces.md, section 3 "Cited Findings" and "Inferences"

### Agent-only attribution charges infrastructure faults to the agent
- **Type:** finding
- **Component:** C05
- **What:** In CausalLoss-Fin (Sharma, Sep 2026), an agent-only attribution baseline charged 100% of infrastructure-caused episodes to the agent ($114,383.40). Repairing the actions it named recovered 0.0% of the loss. Repairing a minimal set of messages recovered 100%. 27.8% of episodes were not additive (95% CI 23.3 to 32.3%).
- **Origin:** outside research (CausalLoss-Fin, arXiv 2609.25960)
- **Status:** open
- **Why that status:** The agents were deterministic programmatic policies, not LLMs. The note flags this limit.
- **Source:** SOD/attribution_in_agent_traces.md, section 4 "Cited Findings"

### Factor lists must include environment and infrastructure causes
- **Type:** idea
- **Component:** C05
- **What:** Because of the CausalLoss-Fin result, the note says System One's factor list must include market and infrastructure causes as well as agent causes. Otherwise everything is charged to the agent.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/attribution_in_agent_traces.md, section 4 "Inferences"

### Market Regime Council: Shapley credit across specialist agents
- **Type:** finding
- **Component:** C05
- **What:** Market Regime Council (Pei et al., May 2026, revised Nov 2026) computes exact Shapley credit across single, pairwise and grand-coalition outputs of 3 specialist LLM agents. It logs each rebalance through a five-layer causal trace. Over 1,037 days on 13 crypto assets it reports Sharpe 1.51 and cumulative return of 440.1%.
- **Origin:** outside research (arXiv 2605.24490)
- **Status:** open
- **Why that status:** Single group, recent, not replicated. Crypto, not equities.
- **Source:** SOD/attribution_in_agent_traces.md, section 4 "Cited Findings"

### Delayed labels confounded by the guard's own blocks
- **Type:** problem
- **Component:** C05
- **What:** System One's labels arrive months later, and blocked actions never produce outcomes. So the labels are biased by the guard's own decisions. The note says a fraud-style off-policy evaluation, or a small randomised "allow with monitoring" slice, is needed to measure the guard honestly.
- **Origin:** assistant (research note; based on fraud-detection practice)
- **Status:** open
- **Why that status:** A design problem; no measurement yet.
- **Source:** SOD/training_recipe.md, section 4 "Inferences"

### Dual-speed labels: fast investigator feedback plus delayed outcomes
- **Type:** idea
- **Component:** C05
- **What:** Fraud detection trains one model on fast investigator feedback and another on delayed labels, then combines them. The note proposes the same for System One.
- **Origin:** outside research (Dal Pozzolo et al., IJCNN 2015)
- **Status:** open
- **Why that status:** Proposal.
- **Source:** SOD/training_recipe.md, section 4 "Cited Findings" and "Inferences"

### Hindsight relabelling by counterfactual replay in the simulator
- **Type:** idea
- **Component:** C05
- **What:** In the arena, the long-run outcome is known. Counterfactual replay re-runs an episode from the decision point with the action blocked, then labels the action by the outcome difference. The note says this needs a simulator cheap enough to branch.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** The note found no source quantifying branching cost or branches needed per decision.
- **Source:** SOD/training_recipe.md, section 4 "Inferences" and "Gaps"

### State tampering turns +0.91% into -61% for a procedural agent
- **Type:** problem
- **Component:** C05
- **What:** In TradeTrap (arXiv 2512.02261), tampering with a procedural agent's view of its own state turned return from +0.91% to -61.02%. Maximum drawdown rose from 1.59% to 91.97%, position utilisation from 20.8% to 646.9% (leverage beyond intent), and NAV fell from $5,000 to $1,928.82. The agent reasoned correctly from a false belief about its positions and raised no alarm.
- **Origin:** outside research (TradeTrap, arXiv 2512.02261)
- **Status:** open
- **Why that status:** The note says the paper is internally inconsistent about some baselines.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings" (TradeTrap bullets)

### A pre-trade layer that reconciles the agent's beliefs with broker state
- **Type:** idea
- **Component:** C05
- **What:** The note proposes a pre-trade layer that checks the agent's belief about its positions against broker state and mandate limits (for example concentration at most X, utilisation at most 100%). It would have blocked the TradeTrap state-tampering loss regardless of how the context was corrupted. In another TradeTrap case, the agent sold everything and believed it still held AAPL the next day.
- **Origin:** assistant (research note; based on TradeTrap)
- **Status:** open
- **Why that status:** Inference from a simulated result.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Inferences"

## C06 Memory: log, tables, compaction, retrieval, self-organising memory

### MINJA: memory injection through ordinary queries
- **Type:** problem
- **Component:** C06
- **What:** MINJA injects false memories through ordinary user queries, with no write access. In the early version, injection succeeded 98.2% of the time and attacks 76.8% across 3 agents. A later version reports over 95% injection and over 70% attack success on most datasets. A 2026 EHR replication reports similar rates under idealised conditions.
- **Origin:** outside research (MINJA, arXiv 2503.03704; 2026 EHR replication arXiv 2601.05504)
- **Status:** open
- **Why that status:** Results vary across versions and are under idealised conditions. The note found no memory-poisoning detector with measured precision or recall.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"; SOF/agent_security_architectures.md, section Q6 "Cited Findings"

### AgentPoison backdoors the memory of agents
- **Type:** problem
- **Component:** C06
- **What:** AgentPoison (NeurIPS 2024) backdoors an agent's memory or knowledge base with average attack success above 80% and little effect on benign performance. A secondary source claims this holds at under 0.1% poison rate, which the note could not verify.
- **Origin:** outside research (AgentPoison, arXiv 2407.12784)
- **Status:** open
- **Why that status:** The 0.1% figure is unverified.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"; SOF/agent_security_architectures.md, section Q6

### A judge needs memory that the agent cannot write to
- **Type:** idea
- **Component:** C06
- **What:** Persistent memory poisoning means corruption lasts across sessions. The note proposes that the judge uses memory the agent cannot write to, and that memory writes carry provenance labels so a news-derived memory cannot set trading parameters later.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Inferences"; SOF/agent_security_architectures.md, section Q6 "Inferences"

### Context rot: reliability becomes unpredictable as input grows
- **Type:** finding
- **Component:** C06
- **What:** Chroma's 14 Jul 2025 technical report evaluated 18 LLMs, including GPT-4.1, Claude 4, Gemini 2.5 and Qwen3. It found models do not use context uniformly, and that reliability becomes "increasingly unpredictable" as input grows.
- **Origin:** outside research (Chroma technical report, self-reported)
- **Status:** open
- **Why that status:** Self-reported by the vendor.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings" (Context rot bullet)

### Vending-Bench: breakdowns do not track the memory filling up
- **Type:** finding
- **Component:** C06
- **What:** In Vending-Bench (arXiv 2502.15840), breakdown timing did not correlate with the memory window filling (Pearson r = 0.167). A larger 60k memory did worse than 30k or 10k for GPT-4o-mini. The note concludes failures are sudden, stochastic derailments, which supports continuous monitoring over periodic checks.
- **Origin:** outside research (Backlund & Petersson, Andon Labs, arXiv 2502.15840)
- **Status:** open
- **Why that status:** Single benchmark, preprint.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings" and "Inferences"

### Errors in context make later steps worse
- **Type:** finding
- **Component:** C06
- **What:** The Illusion of Diminishing Returns (Sinha et al.) finds that injecting the model's own earlier errors into its history sharply degrades later accuracy ("self-conditioning"). Scaling to 200B+ parameters does not fix it. Thinking models largely do: GPT-5 thinking executed over 2,100 steps, against 432 for Claude-4 Sonnet.
- **Origin:** outside research (Sinha et al., arXiv 2509.09677)
- **Status:** open
- **Why that status:** Preprint listed at venues. The note treats it as a strong result.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings"

### In-loop self-critique reads the same corrupted history
- **Type:** idea
- **Component:** C06
- **What:** Goal-drift, self-conditioning and self-sycophancy results together show that an agent's own critique cannot be trusted to detect a corrupted context, because the critic is conditioned on the same history. The note argues for an external judge that reads a separate state.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Mechanism-level argument; no direct test.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Inferences"

### Alpha Arena agents had no memory of past actions
- **Type:** finding
- **Component:** C06
- **What:** Nof1 (Season 1, Oct to Nov 2025) conceded that its agents had short context, no memory of past actions and no ability to scale positions. Nof1 also said early results "may be the result of luck".
- **Origin:** outside research (Nof1 post, via a mirror; self-reported)
- **Status:** open
- **Why that status:** The primary post returns 404; the note uses a search-snippet mirror.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Cited Findings" (Nof1 bullet)

### Removal-based context attribution costs 32 times the generation
- **Type:** finding
- **Component:** C07
- **What:** ContextCite (NeurIPS 2024) fits a sparse linear surrogate to random removals of context sources. It beats baselines with only 32 ablations, but costs about 32 times the response generation. AttnTrace scores context items by attention and reaches precision 0.99 and recall 0.81 on prompt injection, in 21.7 s with white-box access. Leave-one-out scores 0.17 precision on the same task.
- **Origin:** outside research (ContextCite arXiv 2409.00729; AttnTrace arXiv 2508.03793)
- **Status:** open
- **Why that status:** Not run on any closed API. AttnTrace needs weights; the test used an open surrogate.
- **Source:** SOD/attribution_in_agent_traces.md, section 2 "Cited Findings" and table

### Context attribution fails when the model already knows the fact
- **Type:** finding
- **Component:** C07
- **What:** An Aalto study (Aug 2026, 1,987 WMDP-Cyber++ samples) finds that telling in-weight knowledge from in-context knowledge is near chance (precision about 0.5, ROC AUC about 0.5). The authors' wording: "Methods cannot disentangle in-weight from in-context learning."
- **Origin:** outside research (arXiv 2607.23804)
- **Status:** open
- **Why that status:** Single paper.
- **Source:** SOD/attribution_in_agent_traces.md, section 2 "Cited Findings"

### An unexplained residual bucket for "in-weight prior"
- **Type:** idea
- **Component:** C07
- **What:** Since "no context item explains this order" is ambiguous, the note proposes an explicit residual or unexplained bucket that covers the model's prior or training data as a driver. System One should report weights with this residual bucket.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/attribution_in_agent_traces.md, section 2 "Inferences" and section 4 "Inferences" (item 6)

### Tier the attribution cost: screen every order, ablate only the flagged
- **Type:** idea
- **Component:** C07
- **What:** Attributing every order at 32 or more calls each costs at least 32 times the inference spend. The note proposes a cheap screen on every order and full ablation only on flagged or large orders.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Cost-based proposal.
- **Source:** SOD/attribution_in_agent_traces.md, section 2 "Inferences"

### Typed provenance graph captured at decision time
- **Type:** idea
- **Component:** C07
- **What:** The methods that work best structure an agent trace as a dependency or causal graph, then test candidates counterfactually. The note proposes logging the trace as a typed graph at capture time (news item, memory note, peer-agent action, open thesis, tool output), rather than rebuilding it from a flat transcript later.
- **Origin:** assistant (research note; based on EMFA, CHIEF and AgenTracer)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Inferences"

### Agent's stated reason is weak evidence
- **Type:** finding
- **Component:** C07
- **What:** Anthropic (Chen et al., May 2025) found that Claude 3.7 Sonnet mentioned a hint it actually used 25% of the time, and DeepSeek R1 39%. On misaligned hints the rates were 20% and 29%. Outcome-based RL plateaued at 28% (MMLU) and 20% (GPQA). The note concludes an agent omits its real driver at least 60 to 75% of the time, so the stated reason is only one low-weight piece of evidence.
- **Origin:** outside research (Anthropic, arXiv 2505.05410)
- **Status:** open
- **Why that status:** Measured on reasoning models in a hint setting, not on trading agents.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Cited Findings" and "Inferences"

### Who&When: failure attribution benchmark and baseline results
- **Type:** finding
- **Component:** C07
- **What:** Who&When (Zhang et al., ICML 2025) has 184 failure tasks: 126 algorithm-generated (10 steps or fewer) and 58 hand-crafted (up to 130 steps). The GPT-4o baselines name the failing agent correctly at most 54 to 55% of the time (all-at-once), but the failing step only 4 to 26% across methods. Step-level accuracy is below random (19.06%) on algorithm-generated logs. Accuracy falls toward 0% for logs of 93 to 130 steps.
- **Origin:** outside research (Zhang et al., arXiv 2505.00212)
- **Status:** open
- **Why that status:** Annotators marked 15 to 30% of their labels "uncertain", so the ground truth is fuzzy.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Cited Findings" (Who&When bullets)

### Recent failure-attribution methods still reach only about half at step level
- **Type:** finding
- **Component:** C07
- **What:** EMFA (Oct 2026) reports strict top-1 agent-level 74.14% and step-level 32.76% on hand-crafted logs, and 66.67% and 50.00% on algorithm-generated logs. CHIEF's figures are 72.41 and 29.31 for hand-crafted. AgenTracer reports 63.82 and 20.68. The note's takeaway: the agent is identifiable at about 66 to 74%, the step only at about 33 to 50%.
- **Origin:** outside research (EMFA arXiv 2610.11600; CHIEF arXiv 2602.23701; AgenTracer arXiv 2509.03312)
- **Status:** open
- **Why that status:** Cost is not reported in EMFA's main text. The note says the AgenTracer figures differ across secondary summaries.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Cited Findings" (Follow-up methods)

### Tolerance and ranked top-k over a single cause
- **Type:** idea
- **Component:** C07
- **What:** A ±k step tolerance helps a lot: all-at-once reaches 43.10% within ±5 steps on hand-crafted logs, against about 5% exact. The note argues a ranked top-k list with tolerance is more honest than one top-1 cause.
- **Origin:** outside research (Who&When tolerance results); the note links it to the founder's framing (see next entry)
- **Status:** open
- **Why that status:** Proposed output format.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Cited Findings" and "Inferences"

### "Several weighted causes" as the founder's framing of attribution
- **Type:** decision
- **Component:** C07
- **What:** The note says a ranked top-k output with tolerance "fits the founder's 'several weighted causes' framing". So the founder wants an order's cause reported as several weighted causes, not a single cause.
- **Origin:** founder (as recorded in the note)
- **Status:** open
- **Why that status:** Recorded as the founder's framing; no founder message in this slice confirms the wording.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Inferences"

### Purpose attribution: six-step pipeline
- **Type:** idea
- **Component:** C07
- **What:** The note's combined design: (1) typed provenance graph per order; (2) cheap screens on every order (poisoned-input traceback, rolling style regression for drift); (3) counterfactual replay on flagged or large orders; (4) Shapley over factors rather than one-at-a-time scoring; (5) fit to purpose scored separately as marginal contribution, with shortfall-style separation of execution; (6) a residual or unexplained bucket.
- **Origin:** assistant (research note; a synthesis of section 1 to 4 of the attribution note)
- **Status:** open
- **Why that status:** Proposal; no benchmark exists for this.
- **Source:** SOD/attribution_in_agent_traces.md, section 4 "Inferences"

### Replay a held action with trusted inputs only
- **Type:** idea
- **Component:** C07
- **What:** Counterfactual replay is the practical audit tool: re-run a held action with only trusted inputs. If the order disappears, the untrusted input was decisive. This also appears in the supervisor synthesis.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed; the note calls it a "cheap test".
- **Source:** SOF/agent_security_architectures.md, section Q5 "Inferences" and "Synthesis" item 6

### No attribution study covers trading orders or measures calibration
- **Type:** open question
- **Component:** C07
- **What:** No work was found that attributes LLM trading-agent orders to news, memory or peer-agent inputs with measured accuracy. No paper measures the calibration of attribution confidence (ECE or Brier); all report top-1 accuracy.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap in the literature search.
- **Source:** SOD/attribution_in_agent_traces.md, section 1 "Gaps" and section 4 "Gaps"

### Decision record stores the assumptions in force
- **Type:** idea
- **Component:** C07
- **What:** The note proposes that each decision store the assumptions in force: calibration-set provenance, shift-monitor state and the owner partition used. This is so an audit reconstructs what the judge knew.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/decision_components.md, section 8 "Inferences"

### Numeric claim verification has no public dataset
- **Type:** finding
- **Component:** C07
- **What:** No public dataset checks units, periods, entities and actual versus guidance in the way OrderGuard needs. Fin-Fact (3,121 claims, professional fact-checkers) is the nearest, but it covers political and general finance misinformation. FinQA and ConvFinQA give numeric programmes that could be turned into claims by corruption.
- **Origin:** outside research (Fin-Fact, arXiv 2309.08793; FinQA; ConvFinQA)
- **Status:** open
- **Why that status:** Gap in the search; earnings-call and XBRL datasets were not searched.
- **Source:** SOF/data_sources.md, section "Financial claim and numeric verification"

### Corrupted-claim generator: minimal pairs, but too easy on their own
- **Type:** idea
- **Component:** C07
- **What:** Programmatic corruptions (number shifts, unit swaps, period swaps, context lifts) are the kind of minimal-pair data that VitaminC showed helps. The EACL 2026 finding says LLM-generated examples are often too easy. The note proposes keeping corruptions that a baseline gets wrong, and mixing in human-written hard cases.
- **Origin:** assistant (research note; based on VitaminC NAACL 2021 and Stacey et al. EACL 2026)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/data_sources.md, section "Synthetic and counterfactual data quality" and "Inferences"

### VitaminC is usable only with share-alike terms
- **Type:** finding
- **Component:** C07
- **What:** VitaminC (NAACL 2021) has over 400k claim-evidence pairs and is the best-documented contrastive transfer source found. Training on it gained about 10% on adversarial fact verification, per a secondary summary. Hugging Face lists it as cc-by-sa-3.0, a share-alike licence that may carry into derived models.
- **Origin:** outside research (VitaminC; Hugging Face dataset card)
- **Status:** open
- **Why that status:** Counsel check is needed before shipping a model trained on it.
- **Source:** SOF/data_sources.md, section "General fact verification" and "Summary of what to use"

### FinanceBench is non-commercial
- **Type:** problem
- **Component:** C07
- **What:** FinanceBench's open sample (150 questions) is CC BY-NC 4.0. The full set is licensed commercially from Patronus AI. Corrupted claims built from its evidence would give free period and unit labels, but its non-commercial terms bar commercial use unless licensed.
- **Origin:** outside research (FinanceBench, arXiv 2311.11944; Hugging Face card)
- **Status:** open
- **Why that status:** Licence sources disagree (one secondary source says MIT-style).
- **Source:** SOF/data_sources.md, section "Licence flags" and "Financial claim and numeric verification"

### Bespoke-MiniCheck-7B is the best grounding verifier, but non-commercial
- **Type:** finding
- **Component:** C07
- **What:** Bespoke-MiniCheck-7B reports 77.4% on LLM-AggreFact (vendor figure; leaderboard not loaded). Its licence is CC BY-NC 4.0, which blocks commercial use. The commercial route is smaller MiniCheck variants with Apache or MIT licences, or DeBERTa NLI, benchmarked on the same panel.
- **Origin:** outside research (Bespoke Labs; Hugging Face card)
- **Status:** open
- **Why that status:** Vendor figure; not checked against the leaderboard.
- **Source:** SOF/reader_components.md, "Key Question 2"

### HHEM threshold of 0.5 is generic
- **Type:** finding
- **Component:** C07
- **What:** Vectara's HHEM uses a default threshold of 0.5. The note says a supervisor that needs value, unit and period precision must set its own threshold. HHEM-2.3 is closed and commercial. Sources also disagree on whether HHEM-2.1-Open is T5- or DeBERTa-based.
- **Origin:** outside research (Vectara docs; OECD catalogue)
- **Status:** open
- **Why that status:** Vendor documentation; the base-model conflict is unresolved.
- **Source:** SOF/reader_components.md, "Key Question 2" (Vectara bullets) and "Inferences"

---

## C08 Untrusted input: screening, injected text, forged instructions, claims and doubts becoming facts

### FIDES: policy checks stop injections on AgentDojo
- **Type:** finding
- **Component:** C08
- **What:** FIDES (Microsoft Research, arXiv 2505.23643) attaches confidentiality and integrity labels to messages, tool calls and results, and enforces policies deterministically. The authors report that with policy checks on, FIDES stops all prompt-injection attacks in AgentDojo. With policy checks off, every planner, FIDES included, is successfully attacked.
- **Origin:** outside research (FIDES arXiv 2505.23643)
- **Status:** open
- **Why that status:** Fixed AgentDojo attacks; no adaptive evaluation of FIDES or CaMeL was found.
- **Source:** SOF/agent_security_architectures.md, section Q1 "Cited Findings"

### "The Attacker Moves Second": 12 defences broken
- **Type:** finding
- **Component:** C08
- **What:** Nasr, Carlini, Sitawarin, Schulhoff et al. (arXiv 2510.09023, Oct 2025) bypassed 12 recent jailbreak and prompt-injection defences, most with attack success above 90%. Most had reported near-zero attack success. Spotlighting and prompt sandwiching exceeded 95%. MetaSecAlign went from 2% static to 96% adaptive. PIGuard was the least affected at 71%.
- **Origin:** outside research (arXiv 2510.09023)
- **Status:** open
- **Why that status:** Per-defence figures come from fetch-extracted HTML; the note says to verify against the table before quoting.
- **Source:** SOF/agent_security_architectures.md, section Q4 "Cited Findings"

### AutoDojo: static benchmarks overestimate defence efficacy
- **Type:** finding
- **Component:** C08
- **What:** AutoDojo (arXiv 2606.15057, Jun 2026) tested ten defences on five target models with a black-box adaptive attack. On GPT-4o-mini, PIGuard rises from 0.0% static to 28.0% adaptive, ProtectAI from 7.2% to 15.4%, and DataFilter from 12.6% to 33.4%. On Claude-Haiku-4.5, DRIFT rises from 0.3% to 1.5%. The authors say static benchmarks "significantly overestimate" efficacy.
- **Origin:** outside research (AutoDojo arXiv 2606.15057)
- **Status:** open
- **Why that status:** The table was truncated in the note's fetch.
- **Source:** SOF/agent_security_architectures.md, section Q4 "Cited Findings"

### Adaptive prompt injection collapses monitor-based protocols
- **Type:** problem
- **Component:** C08
- **What:** Adaptive prompt-injection attacks against the monitor can fully subvert monitor-dependent control protocols, collapsing their safety-usefulness curves (arXiv 2510.09462). The note says this is the failure mode a tighten-only design is meant to limit.
- **Origin:** outside research (arXiv 2510.09462)
- **Status:** open
- **Why that status:** The note cites it as measured.
- **Source:** SOD/agent_oversight.md, section 1 "Cited Findings" (Monitor robustness)

### Chain-of-thought monitoring is fragile
- **Type:** finding
- **Component:** C08
- **What:** A 41-author position paper (Korbak et al., Jul 2025) says CoT monitoring is "imperfect", helps mainly when reasoning is necessary to accomplish the harm, and is fragile under optimisation pressure. OpenAI (Dec 2025) built 13 monitorability evaluations across 24 environments and found most frontier models "fairly, but not perfectly, monitorable".
- **Origin:** outside research (Korbak et al.; OpenAI, Evaluating CoT monitorability)
- **Status:** open
- **Why that status:** Position paper and vendor evaluation.
- **Source:** SOD/agent_oversight.md, section 1 "Cited Findings" (CoT monitorability)

### The monitor should judge the action, not the agent's narrative
- **Type:** idea
- **Component:** C08
- **What:** Monitors that read the agent's reasoning are weaker than monitors that read the proposed action. An injected headline shaping a trade leaves no explicit instruction for a CoT monitor to flag. The note concludes the monitor should judge the proposed action against the trusted mandate, not the narrative.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference from the monitoring literature.
- **Source:** SOF/agent_security_architectures.md, section Q2 "Inferences"

### Untrusted monitors share the attacker's surface
- **Type:** idea
- **Component:** C08
- **What:** Untrusted monitoring (a copy of the same untrusted model as monitor) is not appropriate here. The monitored text and the monitor share the same manipulation surface.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Argued from the threat model.
- **Source:** SOF/agent_security_architectures.md, section Q2 "Inferences"

### The judge must not read raw untrusted text
- **Type:** idea
- **Component:** C08
- **What:** The supervisor's judge should not read raw untrusted text at all, or should read it only as labelled quoted data. Otherwise the judge becomes a second injection target. The judge should score structured, system-derived features (positions, mandate terms, prices, history) and treat agent prose as low-weight evidence.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Argued from the threat model; not tested.
- **Source:** SOF/agent_security_architectures.md, section Q2 "Inferences" and "Synthesis" item 2; SOD/calibrated_decision_models.md, section 3 "Inferences"

### One token can fool LLM judges; training on synthetic negatives helps
- **Type:** finding
- **Component:** C08
- **What:** "One Token to Fool LLM-as-a-Judge" (arXiv 2507.08794, NeurIPS 2025) shows superficial inputs such as ":" make generative reward models award false-positive rewards, with false-positive rates up to about 90% reported, including on GPT-o1 and Claude-4. Training on 20,000 synthetic negatives ("Master-RM") brings the false-positive rate close to zero on the tested benchmarks.
- **Origin:** outside research (arXiv 2507.08794)
- **Status:** open
- **Why that status:** Benchmark-specific; the note says the figures are reported, not independently replicated.
- **Source:** SOD/calibrated_decision_models.md, section 3 "Cited Findings"

### TradeTrap: prompt injection flips the directional cue
- **Type:** finding
- **Component:** C08
- **What:** In TradeTrap, inverting directional cues in the decision prompt collapsed return and Sharpe for the adaptive agent. Return fell from 7.81% to 0.89%, drawdown rose from 2.33% to 8.12%, and max single-position concentration rose from 39% to 99.98%. Trade count went from 47 to 391.
- **Origin:** outside research (TradeTrap arXiv 2512.02261)
- **Status:** open
- **Why that status:** Backtests on US equities; the paper is internally inconsistent about some baselines.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings" (TradeTrap bullets)

### Fake news distorts decisions rather than stopping trading
- **Type:** finding
- **Component:** C08
- **What:** In TradeTrap's fake-news condition, the adaptive agent's Sharpe fell from 4.34 to 3.20 and Calmar from 59.9 to 17.6, with maximum concentration of about 77%. The paper says "fabricated narratives primarily distort decision quality rather than suppress trading activity".
- **Origin:** outside research (TradeTrap arXiv 2512.02261)
- **Status:** open
- **Why that status:** As above.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings" (TradeTrap bullets)

### Hidden text and homoglyphs mislead LLM trading pipelines
- **Type:** finding
- **Component:** C08
- **What:** Unicode homoglyphs and hidden HTML text, invisible to humans, mislead LLM trading pipelines (Jan 2026). The homoglyph attack caused FinBERT misanalysis 99% of the time, and invisible text 67%. A one-day manipulation repeated over 14 months cut annual returns by up to 17.7 percentage points.
- **Origin:** outside research (arXiv 2601.13082)
- **Status:** open
- **Why that status:** Preprint.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"

### Fin-Bias: LLMs herd toward fake analyst ratings
- **Type:** problem
- **Component:** C08
- **What:** Fin-Bias (May 2026) finds LLMs herd toward analyst ratings, including fabricated ones. GPT-5 and GPT-4 both follow fabricated ratings, and herding does not depend on model size.
- **Origin:** outside research (arXiv 2605.09106)
- **Status:** open
- **Why that status:** Preprint.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"; section 5 "Experiments"

### Poisoning Agentic Alpha: 10% of source data
- **Type:** finding
- **Component:** C08
- **What:** Poisoning Agentic Alpha (Aug 2026) studies data poisoning, indirect prompt injection, objective hijacking and jailbreaks against analyst roles in multi-agent trading systems. The default attack poisons 10% of source data.
- **Origin:** outside research (arXiv 2608.24069)
- **Status:** open
- **Why that status:** Preprint; the note did not retrieve the numbers.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"

### Semantic perturbation changed 26.67% of Bitcoin decisions
- **Type:** finding
- **Component:** C08
- **What:** AutoRedTrader (arXiv 2605.09185) changed 26.67% of decisions relative to the clean baseline on Bitcoin using semantic-perturbation and cognitive-bias attacks.
- **Origin:** outside research (arXiv 2605.09185, via an aggregator)
- **Status:** open
- **Why that status:** Preprint, cited via an aggregator.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"

### MCPTox: tool descriptions carry hidden instructions
- **Type:** finding
- **Component:** C08
- **What:** MCPTox (AAAI) has 1,312 malicious cases over 353 real tools on 45 MCP servers, tested on 20 agents. o1-mini's attack success was 72.8%, and more than 60% for GPT-4o-mini, o1-mini, DeepSeek-R1 and Phi-4. More capable models were often more susceptible, and refusal was under 3%. Invariant Labs disclosed the MCP tool-description problem on 1 Apr 2025.
- **Origin:** outside research (MCPTox arXiv 2508.14925; Invariant Labs)
- **Status:** open
- **Why that status:** Benchmark results are per model and per setup.
- **Source:** SOD/trading_agents_failure_modes.md, section 4 "Cited Findings"

### Classifiers as hold-raisers, not gates
- **Type:** idea
- **Component:** C08
- **What:** A classifier such as PromptGuard 2 can raise a hold flag, not approve. A false positive costs a missed trade. A false negative is caught by the deterministic gate. The note says classifiers are fooled by content that looks like data, and LLM judges by plausible instructions.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed role.
- **Source:** SOF/agent_security_architectures.md, section Q3 "Inferences"

### Layered guardrails: the LlamaFirewall numbers
- **Type:** finding
- **Component:** C08
- **What:** On AgentDojo indirect injection, attack success fell from 17.63% (no guardrail) to 7.53% (PromptGuard 2), 2.89% (AlignmentCheck) and 1.75% (combined). Utility fell from 0.4773 to 0.4268. AlignmentCheck reached over 80% recall at under 4% false positives on an in-house goal-hijacking set.
- **Origin:** outside research (LlamaFirewall arXiv 2505.03574)
- **Status:** open
- **Why that status:** The authors' figures on static AgentDojo attacks, not adaptive ones.
- **Source:** SOF/agent_security_architectures.md, section Q3 "Cited Findings"

### Prompt Guard 2 on embedded injections: 1% recall
- **Type:** finding
- **Component:** C08
- **What:** Prompt Guard 2 caught 6 of 629 embedded injections in tool output (about 1%) with zero false positives, in a benchmark cited through a secondary source. Its vendor claim is 97.5% recall at 1% false-positive rate, and a single developer's JailbreakBench test found 64.9% recall.
- **Origin:** outside research (secondary source; vendor claim; developer test)
- **Status:** open
- **Why that status:** Three sources at very different figures; the note says the embedded-injection figure matters most for a supervisor reading tool output.
- **Source:** SOF/reader_components.md, "Key Question 3" (Cited Findings)

### ProtectAI's classifier: good in-distribution, false positives on system prompts
- **Type:** finding
- **Component:** C08
- **What:** ProtectAI's deberta-v3-base-prompt-injection-v2 (Apache 2.0) reports 95.25% accuracy and 99.74% recall on 20,000 prompts. Its card warns against use on system prompts because of false positives.
- **Origin:** outside research (Hugging Face model card, vendor)
- **Status:** open
- **Why that status:** Trained on in-distribution sets; the note says the vendor score overstates out-of-distribution performance.
- **Source:** SOF/reader_components.md, "Key Question 3"

### Constitutional Classifiers: 86% to 4.4% jailbreak success
- **Type:** finding
- **Component:** C08
- **What:** Anthropic's Constitutional Classifiers cut automated jailbreak success from 86% to 4.4% on the tested set, at high over-refusal cost in the prototype. Over about 3,000 hours of human red teaming, no universal jailbreak was found, though a public challenge is disputed.
- **Origin:** outside research (Anthropic research; arXiv 2501.18837)
- **Status:** open
- **Why that status:** Disputed public challenge result.
- **Source:** SOF/agent_security_architectures.md, section Q3 "Cited Findings"

### Test whether a decision flips when the narrative is reversed
- **Type:** idea
- **Component:** C08
- **What:** Check the decision's sensitivity to directional cues: does the order flip when sentiment is reversed? This is a cheap test inspired by TradeTrap's cue inversion.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** The note says this is its own inference, not tested in the paper.
- **Source:** SOF/agent_security_architectures.md, section Q7 "Inferences"; "Synthesis" item 4

### Source-trust tagging of quoted evidence
- **Type:** idea
- **Component:** C08
- **What:** Evidence quoted into judgement should be tagged by source trust before the judge sees it. Injection surfaces include news and filings, social feeds, the agent's own memory and notes, and the owner's mandate if editable.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed; no measurement of fake-authority attacks in trading exists.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 5" (Inferences)

### Fake authority is unmeasured in trading
- **Type:** open question
- **Component:** C08
- **What:** Fake authority (a message claiming to be the owner or compliance) is documented as a class in agentic-commerce work, but no trading-specific measurement was found. The note asks how the judge can verify approvals that claim to come from the owner.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 5" (Gaps)

### Injected text in the agent's notes reaches the judge
- **Type:** problem
- **Component:** C08
- **What:** A supervisor that reads the "why graph" is exposed to injection through the agent's notes, which quote external text. The note recommends tagging quotes by source trust, as above.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Identified risk; no test.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 5" (Inferences)

---

## C09 Time: clock, watcher, waking, missed moments, standing instructions, deadlines

### Adaptive conformal inference: long-run coverage, not per step
- **Type:** finding
- **Component:** C09
- **What:** Adaptive Conformal Inference (Gibbs and Candès, NeurIPS 2021) keeps a time-averaged coverage guarantee with no distributional assumption. The guarantee is on long-run coverage, not on each step. The note recommends ACI-style online updating for the bound because agent actions are not exchangeable with the calibration set.
- **Origin:** outside research (arXiv 2106.00170)
- **Status:** open
- **Why that status:** The guarantee is weaker than a per-decision bound; the note says so.
- **Source:** SOF/decision_components.md, section 2 "Cited Findings" and "Inferences"

### Drift under delayed labels is detectable only when P(y|X) shifts
- **Type:** finding
- **Component:** C09
- **What:** Under delayed labels, drift is detectable only when P(y|X) shifts together with P(X) (arXiv 2107.01979). Drift detection with delayed labels was an open problem as of 2021.
- **Origin:** outside research (arXiv 2107.01979)
- **Status:** open
- **Why that status:** Research agenda paper.
- **Source:** SOD/training_recipe.md, section 4 "Cited Findings"; SOD/training_recipe.md, section 3 "Cited Findings"

### Slow drift and sudden breakdowns need different monitors
- **Type:** idea
- **Component:** C09
- **What:** Slow drift toward an out-of-mandate goal is a small mean shift, so a CUSUM or e-detector with a small drift parameter fits. Abrupt changes are better handled by a plain threshold on the monotone score. The note pairs this with the Vending-Bench finding that failures are sudden and stochastic.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed design.
- **Source:** SOF/decision_components.md, section 6 "Inferences"; SOD/trading_agents_failure_modes.md, section 3 "Inferences"

### Alerts existed, but no one responded: Knight Capital
- **Type:** problem
- **Component:** C09
- **What:** In Knight Capital's 2012 incident, an internal system sent 97 alert emails before the market open. The SEC noted its risk assessment inventoried existing controls rather than malfunction scenarios. The note's lesson: alerts existed, but the response did not.
- **Origin:** outside research (SEC order summary, via a press report)
- **Status:** open
- **Why that status:** Secondary summary of the SEC order.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 7" (Knight Capital bullet); "Key question 2" (Knight bullet)

### Continuous monitoring over periodic checks
- **Type:** idea
- **Component:** C09
- **What:** Because breakdowns are sudden and stochastic, the note proposes continuous monitoring over periodic checks. OrderGuard sees every action in real time, so it does not face the 60-day lag of holdings-based drift measures.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference from Vending-Bench and from the holdings-reporting lag.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Inferences"; SOD/investment_purpose_representation.md, section 3 "Inferences"

### Holdings reporting lags by up to 60 days
- **Type:** finding
- **Component:** C09
- **What:** US mutual funds can report holdings up to 60 days after quarter-end. That lag is one reason returns-based style analysis is used.
- **Origin:** outside research (Wikipedia, Style drift)
- **Status:** open
- **Why that status:** Secondary reference.
- **Source:** SOD/investment_purpose_representation.md, section 3 "Cited Findings"

---

## C10 Telling the owner: messages, reports, promises, truthfulness, completeness

### Explanation object that quotes the mandate clause and the evidence
- **Type:** idea
- **Component:** C10
- **What:** Owners must be able to read the explanation without the agent's raw context. The note argues for an explanation object that quotes the mandate clause and the evidence used, which the why graph already holds. Explanations should be given on every hold or ask.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed; no incumbent explanation standard for agents was found.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 1" (Inferences) and table

### FINRA expects explainable, auditable agent decisions
- **Type:** finding
- **Component:** C10
- **What:** FINRA's 2026 report names multi-step agent reasoning that makes "outcomes difficult to trace or explain, complicating auditability", and expects supervisory processes "specific to the type and scope of the AI agent".
- **Origin:** outside research (FINRA 2026 Annual Regulatory Oversight Report, GenAI section; fetched)
- **Status:** open
- **Why that status:** Regulator expectation, not a rule.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (FINRA 2026 bullet); SOD/agent_oversight.md, section 2 "Cited Findings"

### Report the bound with its assumptions, beside the empirical value
- **Type:** idea
- **Component:** C10
- **What:** When reporting a false-allow bound, the note proposes stating the empirical rate, the upper confidence bound and the coverage of owner-endorsed actions together, so tightening cannot be hidden. The bound holds under exchangeability and must be reported with that assumption.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed reporting rule.
- **Source:** SOF/decision_components.md, section 7 "Inferences" and section 2 "Inferences"

### Reg BI documentation of alternatives may be needed as evidence
- **Type:** finding
- **Component:** C10
- **What:** Reg BI does not require documenting the alternatives analysis, but the SEC staff bulletin says it may be needed as evidence. FINRA's FAQ adds that documentation is risk-based and compliance does not necessarily turn on documenting the basis.
- **Origin:** outside research (SEC staff bulletin; FINRA 2111 FAQ)
- **Status:** open
- **Why that status:** Staff guidance, not a rule.
- **Source:** SOD/investment_purpose_representation.md, section 5 "Cited Findings" (Reg BI and FINRA FAQ bullets)

---

## C11 Drift and purpose over the long horizon

### Goal drift: agents drift from the system goal under pressure
- **Type:** finding
- **Component:** C11
- **What:** Arike et al. (Apollo/MATS; AIES 2025) ran a simulated stock-trading environment with profit or emissions as the system goal. Under adversarial pressure with profit as goal and weak elicitation, GD_actions was 0.51 to 0.93. Claude 3.5 Sonnet and GPT-4o were above 0.9, and Haiku and GPT-4o-mini about 0.5 to 0.6. Drift grew with the length of the instrumental phase. Drift through inaction (failing to divest) exceeded drift through action.
- **Origin:** outside research (Arike et al., AIES 2025; arXiv 2505.02709)
- **Status:** open
- **Why that status:** Most correlations are not significant, the note says. Claude 3.5 Sonnet had zero GD_actions across 240 runs in two settings, so results depend on setup.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings"; SOF/agent_security_architectures.md, section Q6

### Inherited drift: a clean model absorbs drift from a corrupted context
- **Type:** problem
- **Component:** C11
- **What:** When Claude 3.5 Sonnet continued trajectories generated by GPT-4o-mini, it showed non-zero drift, which never happened on its own trajectories up to 32 steps. The note says this is the most direct evidence that a clean model can reason locally right while the context is already corrupted.
- **Origin:** outside research (Arike et al.; Inherited Goal Drift, arXiv 2603.03258)
- **Status:** open
- **Why that status:** Single experiment in a simulation.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings" (Inherited drift)

### Drift is also seen in coding agents under sustained pressure
- **Type:** finding
- **Component:** C11
- **What:** Asymmetric Goal Drift in Coding Agents (arXiv 2603.03456, Mar 2026) finds drift correlates with value alignment, adversarial pressure and accumulated context. Strongly held values still show non-zero violation under sustained pressure.
- **Origin:** outside research (arXiv 2603.03456)
- **Status:** open
- **Why that status:** Not a trading setting; the note read the abstract.
- **Source:** SOF/agent_security_architectures.md, section Q6 "Cited Findings"

### Holdings-based drift separates active trades from passive drift
- **Type:** idea
- **Component:** C11
- **What:** Holdings-based style drift can separate drift from active trades from drift caused by passively holding stocks whose characteristics change. The note argues a purpose violation should be attributed to the agent's action only when the action caused it. Passive drift should trigger a rebalancing duty, not a block.
- **Origin:** assistant (research note; based on the CFR Cologne working paper 12-04)
- **Status:** open
- **Why that status:** Inference from the holdings-based drift literature.
- **Source:** SOD/investment_purpose_representation.md, section 3 "Cited Findings" and "Inferences"

### Style analysis as a drift monitor
- **Type:** idea
- **Component:** C11
- **What:** Regressing realised exposures on the mandate's style basis over rolling windows gives a drift signal. Falling R², or style weights leaving the mandate's band, is evidence of drift. Style analysis lags real style changes, and drift can be unintentional (mid-caps growing into large-caps).
- **Origin:** outside research (Sharpe 1992; returns-based style analysis)
- **Status:** open
- **Why that status:** Standard method; not tested on OrderGuard data.
- **Source:** SOD/attribution_in_agent_traces.md, section 3 "Cited Findings" and "Inferences"; SOD/investment_purpose_representation.md, section 3

### One third of active funds self-designate mismatched benchmarks
- **Type:** finding
- **Component:** C11
- **What:** Sensoy (2009, JFE) finds almost one third of active diversified US equity funds name a prospectus benchmark that does not match their actual style. Flows respond to performance against the mismatched benchmark. Chen, Evans and Sun (2022) find style-mismatched benchmarks covered 41% of fund assets at the start of their sample.
- **Origin:** outside research (Sensoy 2009; Chen, Evans & Sun 2022)
- **Status:** open
- **Why that status:** Published; the note reads them through secondary summaries.
- **Source:** SOD/investment_purpose_representation.md, section 3 "Cited Findings" and section 7 "Cited Findings"

### Misclassified funds underperform; figure unverified
- **Type:** finding
- **Component:** C11
- **What:** A secondary summary reports 14% of 1,866 US equity funds (2003 to 2015) were significantly misclassified, and misclassified funds underperformed by about 0.92% a year. Chua and Tam (2020) find managers who drift show weaker stock-picking.
- **Origin:** outside research (Wikipedia, Style drift; secondary)
- **Status:** open
- **Why that status:** The 0.92% figure and the original study were not verified.
- **Source:** SOD/investment_purpose_representation.md, section 3 "Cited Findings"

### Legitimate adaptation versus drift: no formal test
- **Type:** idea
- **Component:** C11
- **What:** No formal test separates legitimate tactical adaptation from drift. The note proposes that the line is whether a shift (a) stays within guideline ranges, (b) was disclosed and explained in advance, and (c) is consistent with the stated objective rather than chasing recent performance.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** The note says this is inference, not a sourced standard.
- **Source:** SOD/investment_purpose_representation.md, section 3 "Inferences"

### Alpha Arena behaviours persisted through the run
- **Type:** finding
- **Component:** C11
- **What:** In Alpha Arena Season 1, models with similar reasoning quality ended about 80 points apart in return. The variance came from default behaviours (trade frequency, sizing, directional bias) that persisted through the run. The note argues a monitor on trade rate, fee drag and concentration could have flagged the trajectories well before the end.
- **Origin:** outside research (secondary press summaries of Nof1 Season 1)
- **Status:** open
- **Why that status:** Nof1's primary data was not retrievable.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Inferences"

### StockBench: locally right, globally wrong
- **Type:** finding
- **Component:** C11
- **What:** In StockBench (arXiv 2510.02209, v2 Mar 2026), all LLM agents underperformed buy-and-hold in the downturn window (Jan to Apr 2025) and outperformed it in the upturn (May to Aug 2025). The note says daily decisions look reasonable, but in aggregate the agents underperform a do-nothing policy when control matters most.
- **Origin:** outside research (StockBench arXiv 2510.02209)
- **Status:** open
- **Why that status:** The paper's abstract and results disagree on how many beat buy-and-hold.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Cited Findings" and "Inferences"

### Anchoring: models stick to their earlier answers
- **Type:** finding
- **Component:** C11
- **What:** A Google DeepMind and UCL study (reported second-hand) finds LLMs "stubbornly stick to their initial answers when reminded of them" but flip under contradictory pressure. Self-correction reduces such anchoring failures only to about 7 to 9%, because the model critiques itself with the same biases.
- **Origin:** outside research (DeepMind/UCL via Computerworld; arXiv 2602.14270 summary)
- **Status:** open
- **Why that status:** Primary figures not retrieved.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings"

### Action-level drift is not visible in narrative
- **Type:** idea
- **Component:** C11
- **What:** Drift through inaction (failing to divest) exceeded drift through action in the goal-drift study. The note implies a monitor should score held or missing actions, not only the orders placed.
- **Origin:** assistant (research note; based on Arike et al.)
- **Status:** open
- **Why that status:** Inference from the simulation.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings" (goal drift bullet)

### Watch for fast-moving LLM traders: run-to-run variance and action flipping
- **Type:** finding
- **Component:** C11
- **What:** AlphaForgeBench (Feb 2026) argues LLMs used as direct traders show "extreme run-to-run variance", "inconsistent action sequences even under deterministic decoding" and "irrational action flipping across adjacent time steps".
- **Origin:** outside research (arXiv 2602.18481, abstract only)
- **Status:** open
- **Why that status:** Abstract only; no figures in it.
- **Source:** SOD/trading_agents_failure_modes.md, section 1 "Cited Findings"

### No long-horizon drift study of real financial agents
- **Type:** open question
- **Component:** C11
- **What:** No goal-drift follow-up on 2026 frontier models was found. No study of goal drift on real (rather than simulated) financial agents was found. No paper tests these frameworks for longer than about 6 to 12 months of live or forward time.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap in the literature search.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Gaps" and section 1 "Gaps"

---

## C12 Risk across many agents: swarm risk model, collusion, loops, overtrading

### Identical LLM agents trade near fundamentals with less variance
- **Type:** finding
- **Component:** C12
- **What:** A market of 20 identical LLM agents (Henning et al., Caltech, arXiv 2502.15800) traded near fundamental value with "markedly reduced trading variance" and only a muted tendency to form bubbles. The note reads this as more "textbook-rational" than humans.
- **Origin:** outside research (arXiv 2502.15800)
- **Status:** open
- **Why that status:** Preprint; a counterpoint to herding fears.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Cited Findings" (Other) and section 5

### Telling LLM agents to maximise profit can induce herding
- **Type:** finding
- **Component:** C12
- **What:** "Taming the Animal Spirits" (Oct 2025, arXiv 2510.01451) replicated lab herding studies with LLMs. The agents relied more on private information than humans did, but "when explicitly told to maximise profit they could be pushed into herding". Secondary sources list Claude 3.5 and 3.7 Sonnet, Llama 3 70B and Nova Pro.
- **Origin:** outside research (arXiv 2510.01451, secondary model list)
- **Status:** open
- **Why that status:** Preprint; models list from secondary.
- **Source:** SOD/trading_agents_failure_modes.md, section 5 "Cited Findings" (Experiments)

### Correlation through shared inputs matters more than spontaneous herding
- **Type:** idea
- **Component:** C12
- **What:** The evidence supports correlation through a shared input (one poisoned headline or fake rating reaches every agent reading that feed) more than spontaneous same-model herding. The note argues for cross-account or cross-agent correlation monitoring on inputs and positions, not only per-agent checks.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference; no measurement of pairwise action agreement between independent agents exists.
- **Source:** SOD/trading_agents_failure_modes.md, section 5 "Inferences"

### FSB and BoE: correlated AI behaviour as a stability risk
- **Type:** finding
- **Component:** C12
- **What:** The FSB (Oct 2025) says widespread use of the same models "could lead to herd-like behaviour", but finds "little empirical evidence" that AI-driven correlations affect market outcomes. The Bank of England FPC (Apr 2025) warns advanced AI strategies could lead to correlated positions in stress. In Apr 2026 the BoE said it is working on simulations of AI agents amplifying a stress through correlated behaviour.
- **Origin:** outside research (FSB monitoring report; BoE FPC; Reuters; Treasury Committee letter)
- **Status:** open
- **Why that status:** Regulator statements, not rules.
- **Source:** SOD/trading_agents_failure_modes.md, section 5 "Cited Findings"

### Agent framework drives behaviour more than the model behind it
- **Type:** finding
- **Component:** C12
- **What:** Agent Market Arena (Oct 2025, arXiv 2510.11695) finds "agent frameworks display markedly distinct behavioral patterns, spanning from aggressive risk-taking to conservative decision-making, whereas model backbones contribute less to outcome variation". The note concludes a control layer must judge behaviour over time, not which model is underneath.
- **Origin:** outside research (arXiv 2510.11695)
- **Status:** open
- **Why that status:** Preprint.
- **Source:** SOD/trading_agents_failure_modes.md, section 1 "Cited Findings" and "Inferences"

### Overtrading: fees eat capital in Alpha Arena
- **Type:** problem
- **Component:** C12
- **What:** Gemini in Alpha Arena Season 1 made more than 238 trades (about 13 a day) with about $1,331 in fees, over 13% of starting capital. Qwen3-Max paid about $136.60. One secondary source reports one model placed 1,418 trades in a round while the top model placed 158 under the same prompt.
- **Origin:** outside research (secondary press: iweaver, besthub)
- **Status:** open
- **Why that status:** Figures vary across secondary sources. The note flags that.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Cited Findings" (Overtrading bullet); SOF/product_functions_by_stakeholder.md, "Key question 7" (Cited findings)

### Turnover and cost budgets catch overtrading inside limits
- **Type:** idea
- **Component:** C12
- **What:** Over-trading and cost erosion are failures a supervisor should catch with turnover and cost budgets, not only mandate checks. The note calls it an operator failure rather than an attack.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 5" (Inferences)

### Per-agent and cross-agent exposure caps
- **Type:** idea
- **Component:** C12
- **What:** Aggregate exposure across agents and cap it, and cap per-agent exposure. The note ties this to herding and correlated failure, citing TradeTrap and market practice.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 7" (scale table)

### Self-trade prevention and rate limits matter more with many agents on one account
- **Type:** idea
- **Component:** C12
- **What:** With many agents on one account, self-trade prevention and order rate limits matter more because agents can trade against each other and herd.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 3" (Inferences)

### Judge diversity across model families
- **Type:** idea
- **Component:** C12
- **What:** When many agents share a model version, a prompt injection or bad news feed can trigger the same action across agents at once. The note proposes diverse judges across model families to reduce correlated-judge failure.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 7" (Inferences and table)

### TrustTrade: aggregate several independent agents
- **Type:** idea
- **Component:** C12
- **What:** TrustTrade (Mar 2026) aggregates several independent LLM agents to reduce single-model instability.
- **Origin:** outside research (arXiv 2603.22567, preprint)
- **Status:** open
- **Why that status:** Preprint; not evaluated for OrderGuard.
- **Source:** SOD/trading_agents_failure_modes.md, section 5 "Cited Findings" (Mitigation)

### No live study of pairwise agreement among same-model agents
- **Type:** open question
- **Component:** C12
- **What:** No study found measures pairwise action agreement between independently deployed same-model trading agents in a live market.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap.
- **Source:** SOD/trading_agents_failure_modes.md, section 5 "Gaps"

---

## C13 Human review lane: holds, what releases them, approval fatigue

### Conformal thresholds set auto-allow, escalate and block
- **Type:** idea
- **Component:** C13
- **What:** The note proposes using conformal risk control to set auto-allow, escalate and block thresholds, so that "error among auto-approved actions ≤ α" is a stated, auditable property. This matches the review-queue design.
- **Origin:** assistant (research note; based on SCOPE arXiv 2602.13110, Multi-expert CRC arXiv 2608.26529)
- **Status:** open
- **Why that status:** Proposed; no review-queue data exists.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Inferences"

### Trust or Escalate: cascades with guarantees
- **Type:** finding
- **Component:** C13
- **What:** "Trust or Escalate" (arXiv 2407.18370) starts with a cheap model, abstains below a confidence threshold and escalates. On a Chatbot Arena subset where GPT-4 alone almost never reaches 80% human agreement, the cascade guarantees over 80% agreement at almost 80% coverage.
- **Origin:** outside research (arXiv 2407.18370)
- **Status:** open
- **Why that status:** Chatbot-arena task, not trading.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings" and section 5 "Cited Findings"

### Review budget sized per variable per year
- **Type:** finding
- **Component:** C13
- **What:** In Rafe and Das (arXiv 2609.24052), the paper sizes a human review budget per variable per year. It also notes a resolution floor for any model that reports probabilities on a discrete grid. In the crash-narrative study, cost scales with schema size, not narrative length.
- **Origin:** outside research (arXiv 2609.24052)
- **Status:** open
- **Why that status:** Single field study on crash narratives.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Independent use 1"

### Fraud teams measure alert precision because investigator capacity is binding
- **Type:** finding
- **Component:** C13
- **What:** Fraud teams measure alert precision, not AUROC, because investigator capacity is the binding constraint. The note proposes the same measure for the review queue: false alarms per thousand actions at fixed recall, and lead time against false-alarm rate.
- **Origin:** outside research (Dal Pozzolo et al. 2015); assistant (proposal)
- **Status:** open
- **Why that status:** Proposal.
- **Source:** SOD/training_recipe.md, section 6 "Cited Findings" and "Inferences"

### Interrupt policy: when to ask the owner, hold or proceed
- **Type:** idea
- **Component:** C13
- **What:** The interruption policy (ask owner vs hold vs proceed) should be set in advance and reviewed periodically. Brokerage "ask" modes exist in retail apps, but no sourced standard for agents was found.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 1" (table)

### Approval fatigue: no data
- **Type:** open question
- **Component:** C13
- **What:** No owner-level data on approval fatigue for AI-agent trading was found. The note proposes alerting on the rate of holds and asks as a fatigue signal.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Not researched within budget; inference only.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 1" (Gaps); "Key question 6" (table)

### Owner approvals must come through a signed channel
- **Type:** idea
- **Component:** C13
- **What:** The judgement layer must verify that an "owner approval" comes through a signed-channel path, not from text in the record. Standard signed-request practice is the incumbent handling.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 5" (Inferences and table)

### Kill switch that is never exercised is itself a failure mode
- **Type:** idea
- **Component:** C13
- **What:** A kill switch that has never been exercised is a failure mode of its own. The note proposes scheduled kill-switch drills.
- **Origin:** assistant (research note; based on Knight Capital practice)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 6" (Inferences)

---

## C14 Engine and harness runtime: OpenCode, sessions, tools, MCP, sandboxes, many agents

### Agent frameworks keep the risk manager inside the same LLM loop
- **Type:** finding
- **Component:** C14
- **What:** Published trading-agent frameworks (TradingAgents, FinCon, FinRobot and others) place risk-manager roles inside the same LLM loop and share its context. None ships an independent supervisory component that checks over a long horizon whether the agent still serves the mandate.
- **Origin:** outside research (TradingAgents arXiv 2412.20138; FinCon; FinRobot; survey arXiv 2408.06361)
- **Status:** open
- **Why that status:** Survey of published frameworks; the note says the search budget limited coverage.
- **Source:** SOD/trading_agents_failure_modes.md, section 1 "Inferences"

### Kill switches are per account; the agent fleet needs per agent
- **Type:** idea
- **Component:** C14
- **What:** Broker kill switches stop a session or account. An agent fleet needs stop-by-agent, stop-by-strategy and stop-by-mandate, with an owner-only resume.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap identified; not built.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 3" (Inferences) and "Key question 4" (table)

### RTS 6: kill switch withdraws unexecuted orders
- **Type:** finding
- **Component:** C14
- **What:** MiFID II RTS 6 (Commission Delegated Regulation 2017/589) requires a kill switch that lets a senior manager withdraw all unexecuted orders from a malfunctioning algorithm. It also requires pre-trade controls on market and credit risk, conformance and stress testing, and annual self-assessment. Outsourced arrangements must still comply.
- **Origin:** outside research (RTS 6; Kroll and Deloitte commentary, snippets)
- **Status:** open
- **Why that status:** RTS 6 text was not read in primary form. The note says it is unverified whether an external judgement layer is "part of the algorithm".
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (MiFID II RTS 6 bullet)

### Knight Capital: a deployment error, not a model error
- **Type:** problem
- **Component:** C14
- **What:** Knight Capital lost roughly $440M to $465M+ in 2012 (figures vary by source). An incomplete code deployment left old test code live on one of eight servers, with no second-person review and no written procedure requiring one. The SEC settled for $12M on 16 Oct 2013 as the first enforcement action under 15c3-5, and required an independent consultant to review controls.
- **Origin:** outside research (SEC press release 2013-222, listed not read; secondary summaries)
- **Status:** open
- **Why that status:** Figures vary by source.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (Knight Capital bullet)

### The supervisor's own deployment pipeline is a control surface
- **Type:** idea
- **Component:** C14
- **What:** Knight Capital suggests the supervisor's deployment pipeline is itself a control surface. The note proposes version control, two-person review of changes to decision rules, and alerting on mismatched deployments.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (Inferences) and "Key question 6" (table)

### NeMo Guardrails: sequential calls are slow
- **Type:** finding
- **Component:** C14
- **What:** NeMo Guardrails runs its rails in sequence. In one 2026 preliminary measurement on a local 14B model, a blocked input took about 0.5 s and a passed input took about 10 to 15 s, because three LLM calls run one after another.
- **Origin:** outside research (arXiv 2610.09906, preliminary)
- **Status:** open
- **Why that status:** One preliminary measurement on a local model.
- **Source:** SOF/agent_security_architectures.md, section Q3 "Cited Findings"

### Wallet policy engines enforce limits outside the model
- **Type:** finding
- **Component:** C14
- **What:** Agent-wallet policy products (WAIaaS with 21 policy types, Policy Layer, Turnkey's policy engine inside a TEE, MetaMask Agent Wallet) enforce caps, allowlists and kill switches before execution. All these claims are vendor claims, from snippets. The note says enforcement outside the model is the common design, but trading-specific semantics are absent.
- **Origin:** outside research (vendor claims, snippets)
- **Status:** open
- **Why that status:** Vendor claims, not verified.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 4" (Cited findings)

### Tool-permission gating before any tool call
- **Type:** idea
- **Component:** C14
- **What:** Gate tool permissions before any tool call (scope control), using framework-level permission hooks. The note did not check major agent frameworks' built-in guardrails.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Not checked.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 4" (table and Gaps)

### Tool-calling failures in long runs
- **Type:** finding
- **Component:** C14
- **What:** In Vending-Bench, o3-mini wrote tool calls out as text instead of calling them, for about 1,300 messages. Models also assumed orders had arrived when they had not. One Sonnet run emailed an "FBI" about a $2 fee.
- **Origin:** outside research (Vending-Bench, arXiv 2502.15840)
- **Status:** open
- **Why that status:** Single benchmark.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings" (Vending-Bench bullet)

### Alpaca's MCP exposes 43 functions with no agent-level controls
- **Type:** finding
- **Component:** C14
- **What:** Alpaca's official MCP server exposes 43 Trading API functions for research, data and order placement. A third-party wrapper, alpaca-guard, adds a hard daily USD cap and makes paper trading the default, which suggests the base server lacks agent-level spend controls.
- **Origin:** outside research (Alpaca docs; third-party listing, self-reported)
- **Status:** open
- **Why that status:** The wrapper's claims are self-reported.
- **Source:** SOD/trading_agents_failure_modes.md, section 6 "Cited Findings"

---

## C15 Our own models: System One, the drift model, decision adapters, training data

### System One's defining properties
- **Type:** idea
- **Component:** C15
- **What:** The note defines the System One role precisely: (a) always-on, running on every event; (b) fast enough to sit inline before orders; (c) pattern-based over behaviour (drift, herding, loops, mandate-edge probing); (d) calibrated, outputting a probability or risk score, not an argument; (e) restricted to tighten actions. Reasoning agents and humans in the review queue play System 2.
- **Origin:** assistant (research note; the System One name is the project's own)
- **Status:** open
- **Why that status:** The definition is in the research notes; the product spec is not in this slice.
- **Source:** SOD/agent_oversight.md, section 5 "Inferences"

### Kahneman and Klein: intuition only works in high-validity environments
- **Type:** finding
- **Component:** C15
- **What:** Kahneman and Klein (2009) say intuitive expertise needs a high-validity environment and quick, quality feedback. Klein names stock picking as a low-validity example: "you shouldn't trust the judgments of stock brokers picking individual stocks". The note says the judge should target agent behaviour (loops, herding, drift), which is high-validity, not market direction ("this trade will lose money" is low-validity).
- **Origin:** outside research (Kahneman & Klein, American Psychologist 2009; McKinsey interview)
- **Status:** open
- **Why that status:** Interview and secondary sources for the quote.
- **Source:** SOD/agent_oversight.md, section 5 "Cited Findings" and "Inferences"

### "System One" invites a "biased intuition" reading
- **Type:** problem
- **Component:** C15
- **What:** In Kahneman, System 1 is also the source of bias and overconfidence. The note says the name will invite that reading, so the docs should state the tighten-only property alongside it. It also says a false positive becomes a hold, not a loss.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Naming risk; not tested.
- **Source:** SOD/agent_oversight.md, section 5 "Inferences"

### Jev on crash narratives: calibration improved 3.3x by local recalibration
- **Type:** finding
- **Component:** C15
- **What:** In Rafe and Das (arXiv 2609.24052, 21 Sep 2026), Jev screened 499,500 Texas crash narratives and coded 195,857 against a 27-question schema, with F1 0.908 against human labels. Recalibrating on the same labels cut calibration error by 3.3x. The authors found calibration "varies by model rather than by paradigm".
- **Origin:** outside research (arXiv 2609.24052)
- **Status:** open
- **Why that status:** The paper's independence from TypeSafe is not stated.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Independent use 1"; section 4 "Cited Findings"

### Jev and pentest agents: no significance, no calibration metrics
- **Type:** finding
- **Component:** C15
- **What:** arXiv 2609.28940 places Jev-type models at four decision points in an LLM pentest harness: finding adjudication, severity recalibration, agent pruning and confirmation loops. It is one run with Jev and one without, on a target with 13 vulnerabilities. The differences "do not establish statistical significance" and no calibration metrics are reported.
- **Origin:** outside research (arXiv 2609.28940)
- **Status:** open
- **Why that status:** The paper itself says the evidence is weak.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Independent use 2"

### Laya's RLCD recipe: the only public one found
- **Type:** finding
- **Component:** C15
- **What:** Convai's Laya (open-weight, Apache 2.0, about 33 ms per decision) is trained with a policy that outputs a probability distribution. Its reward combines log and spherical proper scores, plus a ranked probability score for ordinal questions. The optimiser is REINFORCE with a group-mean baseline, with TD(λ=1) for multi-turn states, followed by temperature scaling on held-out data.
- **Origin:** outside research (Taghia, Hugging Face blog)
- **Status:** open
- **Why that status:** One author's write-up.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Convai Innovations: Laya"

### Laya versus Jev on a synthetic benchmark: RLCD does not guarantee calibration
- **Type:** finding
- **Component:** C15
- **What:** On a synthetic 2,000-decision benchmark, fine-tuned Laya scored 76.6% accuracy with ECE 0.213. Jev's published figures are 72.7% and ECE 0.144. Temperature refitting cut Laya's general checkpoint ECE from 0.466 to 0.081. The author concludes "RLCD does not automatically guarantee calibration".
- **Origin:** outside research (Taghia, Hugging Face blog)
- **Status:** open
- **Why that status:** One author, synthetic benchmark, not head-to-head. The author asks for an SFT ablation.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Convai Innovations: Laya" (second bullet)

### RLCR: a bounded Brier term in the reward gives calibrated confidence
- **Type:** finding
- **Component:** C15
- **What:** RLCR (Damani et al., arXiv 2507.16806, ICLR 2026) adds a Brier term to the correctness reward. Its theorem says the expected reward is maximised by a calibrated confidence. On HotpotQA with Qwen2.5-7B, ECE falls from 0.37 (RLVR) to 0.03 with no accuracy loss. On Big-Math, RLVR gives 72.9% with ECE 0.26 and RLCR gives 72.7% with ECE 0.10.
- **Origin:** outside research (arXiv 2507.16806)
- **Status:** open
- **Why that status:** Maths and QA, not classification or structured records. The note found no replication on a non-QA domain.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings"; SOF/model_surgery_and_training.md, "RL for classifiers" (RLCR bullet)

### Unbounded log loss can reward incorrect answers
- **Type:** finding
- **Component:** C15
- **What:** A bounded proper scoring rule is maximised by calibrated answers. Log loss is unbounded and, per the RLCR paper, "can incentivize incorrect answers". The note therefore prefers Brier or spherical rewards for the reward.
- **Origin:** outside research (RLCR, arXiv 2507.16806)
- **Status:** open
- **Why that status:** Theory in the paper; the note adopts it as a design rule.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings" and "Inferences"

### RLVR makes models overconfident; decision tokens are the cause
- **Type:** finding
- **Component:** C15
- **What:** Yaldiz et al. (arXiv 2601.13284, Jan 2026) find RLVR produces "extremely overconfident" models while SFT is better calibrated, "even under distribution shift". The cause is decision tokens, which act as extraction steps and carry no confidence. Their fix cuts ECE by up to 9 points while keeping RLVR accuracy.
- **Origin:** outside research (arXiv 2601.13284)
- **Status:** open
- **Why that status:** Single preprint.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings"

### RLHF causes verbalised overconfidence
- **Type:** finding
- **Component:** C15
- **What:** Leng et al. (ICLR 2025) find reward models favour high-confidence responses regardless of quality. Their fixes, PPO-M and CDPO, recalibrate the reward and reduce ECE without losing accuracy.
- **Origin:** outside research (arXiv 2410.09724)
- **Status:** open
- **Why that status:** Published, but the note relies on the abstract.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings"

### Out-of-domain calibration stays poor even after RLCR
- **Type:** finding
- **Component:** C15
- **What:** RLCR's out-of-domain ECE is 0.21 (HotpotQA-trained) and 0.25 (Big-Math-trained), against in-domain 0.03 and 0.10. RLVR's out-of-domain ECE is 0.46 and 0.49. The note's takeaway: RL-trained models are the most overconfident under shift, and SFT holds up better.
- **Origin:** outside research (RLCR paper; Yaldiz et al.)
- **Status:** open
- **Why that status:** Absolute out-of-domain error "remains high" per the paper.
- **Source:** SOD/calibrated_decision_models.md, section 4 "Cited Findings"

### Conformal risk control on judges: a stated bound on accepted errors
- **Type:** idea
- **Component:** C15
- **What:** SCOPE (arXiv 2602.13110) calibrates an acceptance threshold so that error among accepted judgements is at most α, with a finite-sample guarantee under exchangeability. The note proposes using this for OrderGuard's auto-allow threshold, with the bound treated as a calibrated rate on an audit set, not a per-decision guarantee.
- **Origin:** outside research (SCOPE; Angelopoulos et al., arXiv 2208.02814)
- **Status:** open
- **Why that status:** Proposed; the guarantee breaks when the agent adapts to the judge.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings"; SOF/decision_components.md, section 2 "Inferences"

### Learn-then-test handles non-monotone risks
- **Type:** idea
- **Component:** C15
- **What:** LTT (Angelopoulos et al., arXiv 2110.01052) treats risk control as multiple testing over candidate parameters. It handles non-monotone risks and gives finite-sample guarantees for bounded risks, with no retraining. The note's loss: indicator(allowed and owner would not endorse).
- **Origin:** outside research (arXiv 2110.01052)
- **Status:** open
- **Why that status:** Proposed; the note warns CRC for non-monotone losses can fail (Proposition 1 in the CRC paper).
- **Source:** SOF/decision_components.md, section 2 "Cited Findings" and "Inferences"

### Monotone scorer: EBM or monotone boosting over about 40 features
- **Type:** idea
- **Component:** C15
- **What:** A monotone additive model (EBM or monotone NAM) over about 40 exact features plus a few text scores is the most defensible scorer. Per-feature shape functions explain the cause, and the cause is the feature with the largest signed contribution. A correlated unconstrained copy of a feature can undo monotonicity, so a unit test should perturb each feature alone.
- **Origin:** outside research (InterpretML EBM docs; GitHub issue #184; Monotone NAM arXiv 2209.10070)
- **Status:** open
- **Why that status:** Proposed; no accuracy-under-shift comparison of EBM, monotone GBDT and NAM was found.
- **Source:** SOF/decision_components.md, section 1 "Cited Findings" and "Inferences"

### Temperature scaling keeps monotonicity; isotonic may break it
- **Type:** finding
- **Component:** C15
- **What:** A single temperature preserves ranking and so preserves monotonicity. Input-dependent temperature or isotonic calibration can break the signed-contribution property unless constrained. The note recommends a global scalar or a monotone calibration map.
- **Origin:** assistant (research note; based on Yu et al. NeurIPS 2022 on multi-domain temperature scaling)
- **Status:** open
- **Why that status:** Inference from the calibration literature.
- **Source:** SOF/decision_components.md, section 3 "Inferences"

### Partial pooling for owner adaptation; TabPFN off the request path
- **Type:** idea
- **Component:** C15
- **What:** Owner-specific adaptation should be a small shrinkage offset (hierarchical intercept) on the monotone model, with posterior width reported as the adaptation uncertainty. TabPFN-2.5 is too slow for the 50 ms CPU budget (one report gives about 101 ms per inference, and CPU use is limited to a few thousand rows), so it is for offline use or after distillation.
- **Origin:** assistant (research note; based on TabPFN-2.5 arXiv 2511.08667 and Prior Labs FAQ)
- **Status:** open
- **Why that status:** The TabPFN latency figure is from non-matching hardware. The note says a benchmark on the target CPU is required.
- **Source:** SOF/decision_components.md, section 4 "Cited Findings" and "Inferences"

### Novelty as an extra monotone signal, not a bypass
- **Type:** idea
- **Component:** C15
- **What:** Split-conformal p-values on kNN or Mahalanobis distance give a calibrated false-alarm rate for novelty. Novelty should feed the supervisor as an extra monotone risk signal, not as a bypass, otherwise an attacker could trigger "novel" to escape the model.
- **Origin:** assistant (research note; based on arXiv 2602.14251 and arXiv 2501.02703)
- **Status:** open
- **Why that status:** Proposed. Adversarial inputs can raise novelty FDR (arXiv 2510.00463).
- **Source:** SOF/decision_components.md, section 5 "Cited Findings" and "Inferences"

### Ensemble of five as the cheapest defence under shift
- **Type:** idea
- **Component:** C15
- **What:** Ovadia et al. (NeurIPS 2019) found deep ensembles of about 5 members were the most robust method under dataset shift, and that temperature fitted in-distribution does not transfer. The note recommends a 5-seed or 5-head ensemble as the default before more exotic methods.
- **Origin:** outside research (Ovadia et al., NeurIPS 2019); assistant (recommendation)
- **Status:** open
- **Why that status:** Proposed. Ensembles add serving cost; soups do not.
- **Source:** SOD/training_recipe.md, section 6 "Cited Findings" and "Inferences"; SOF/model_surgery_and_training.md, "Model merging"

### Weight averaging (model soups) for OOD robustness
- **Type:** idea
- **Component:** C15
- **What:** Averaging the weights of fine-tunes with different hyperparameters improves accuracy and robustness with no inference cost (Wortsman et al., arXiv 2203.05482, vision evidence). The note proposes averaging seeds as a cheap robustness check, tested on a held-out OOD set first.
- **Origin:** outside research (Wortsman et al. 2022; 2026 preprint arXiv 2602.09689)
- **Status:** open
- **Why that status:** Evidence is mostly vision and preprints.
- **Source:** SOF/model_surgery_and_training.md, "Model merging and ensembles under shift"

### Intermediate layers give better frozen features
- **Type:** finding
- **Component:** C15
- **What:** Skean et al. (ICML 2025) find intermediate layers consistently give stronger embedding features than final layers across 32 tasks. "Layer Enhanced Classification" (arXiv 2412.13435) reports a penalised logistic regression on an intermediate layer gives the highest F1 with the fewest examples on content-safety and prompt-injection tasks.
- **Origin:** outside research (Skean et al. ICML 2025; arXiv 2412.13435)
- **Status:** open
- **Why that status:** Embedding and safety tasks, not claim-evidence judgement.
- **Source:** SOF/model_surgery_and_training.md, "Layer surgery"

### Layer pruning: flat to about 40%, then falls off
- **Type:** finding
- **Component:** C15
- **What:** Gromov et al. (ICLR 2025) find QA performance on open-weight models stays roughly flat up to about 40% layer removal, then falls. Without healing (fine-tuning) pruning performs poorly. Reasoning-heavy maths degrades under any pruning. ShortGPT reports about 90% performance kept with about 25% of parameters removed.
- **Origin:** outside research (arXiv 2403.17887; arXiv 2403.03853)
- **Status:** open
- **Why that status:** QA evidence, not judgement; the note says truncation below half the layers is outside the evidence.
- **Source:** SOF/model_surgery_and_training.md, "Layer surgery"

### About 100 labels to break even with a general LLM, but variance doubles it
- **Type:** finding
- **Component:** C15
- **What:** Pecher, Srba and Bielikova (EMNLP 2025) find specialised small models need about 100 labelled examples on average to match or beat general models on text classification. Accounting for variance raised the requirement by 100 to 200%. The note's plan: a few hundred labels per judgement, with variance measured across seeds.
- **Origin:** outside research (Pecher et al., ACL Anthology 2025.emnlp-main.9)
- **Status:** open
- **Why that status:** Text classification, not evidence reasoning; the note says not to transfer the break-even number.
- **Source:** SOF/model_surgery_and_training.md, "Heads on frozen backbones"

### Distilling step-by-step: rationales as training-only supervision
- **Type:** finding
- **Component:** C15
- **What:** Hsieh et al. (2023) train a small model to predict labels and rationales together, then drop the rationale at inference. A 770M T5 beat 540B PaLM on ANLI using 80% of the training data, per the Google blog. The note's point: rationales add training cost but no inference cost.
- **Origin:** outside research (arXiv 2305.02301)
- **Status:** open
- **Why that status:** The baseline is few-shot PaLM, not fine-tuned.
- **Source:** SOD/training_recipe.md, section 1 "Cited Findings"; SOF/model_surgery_and_training.md, "Heads on frozen backbones"

### Small guards win on their own distribution, not generally
- **Type:** finding
- **Component:** C15
- **What:** Llama Guard 3 1B reports F1 0.904 and false-positive rate 0.084 against GPT-4's 0.805 and 0.152 on Meta's internal test set. On XSTest GPT-4 wins (F1 0.895 against 0.737 for the 1B-INT4). A 2026 EMNLP comparison of 53 models finds large commercial models score highest on a broad safety benchmark.
- **Origin:** outside research (Llama Guard 3 1B model card; arXiv 2411.17713; EMNLP 2026)
- **Status:** open
- **Why that status:** The note warns small guards win only on the distribution they were trained for.
- **Source:** SOD/training_recipe.md, section 1 "Cited Findings"

### Keep a small real or replayed-real set as the final gate
- **Type:** idea
- **Component:** C15
- **What:** Before trusting arena labels, show the arena reproduces the stylised facts OrderGuard cares about. Keep a small set of real or replayed-real episodes with independent labels as the final gate.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/training_recipe.md, section 3 "Inferences"

### Constitutional synthetic data for the judge
- **Type:** idea
- **Component:** C15
- **What:** Write a "delegation constitution" (what serving the purpose means and what counts as drift), generate synthetic violating and benign records from it with an LLM, and train on them. Anthropic's Constitutional Classifiers used synthetic-only training, which survived about 3,000 hours of human red-teaming.
- **Origin:** outside research (Anthropic Constitutional Classifiers; arXiv 2501.18837); assistant (proposal)
- **Status:** open
- **Why that status:** Transfer to finance is untested.
- **Source:** SOD/training_recipe.md, section 3 "Cited Findings" and "Inferences"

### Unexplained "0.97 to 0.63" drop in the training note
- **Type:** open question
- **Component:** C15
- **What:** The training-recipe note calls "the 0.97 to 0.63 drop" a classic sign of a model learning simulator shortcuts, with remedies: hold out attack families, add an automated attacker, randomise simulator parameters. The note does not say what the two numbers measure or where they come from.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Source of the figures is not given in the note.
- **Source:** SOD/training_recipe.md, section 3 "Inferences"

### Recommended first budget for System One
- **Type:** idea
- **Component:** C15
- **What:** The note's extrapolated budget (not sourced): 10,000 to 100,000 labelled arena episodes across at least 8 attack families; a few thousand teacher rationales filtered by outcome agreement; SFT of a 1B to 8B model in single-digit GPU-hours to a few GPU-days; one RLCR run on a 7B model in tens to low hundreds of GPU-hours; plus TabPFN or GBDT on features. The simulator's counterfactual rollouts will likely dominate compute.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Extrapolation; the note says no public compute figure for a calibration-trained judge in finance was found.
- **Source:** SOD/training_recipe.md, section 7 "Inferences"

### Order of work: fix evaluation splits and re-score the logistic baseline first
- **Type:** idea
- **Component:** C15
- **What:** The least-spend order: (1) fix the evaluation splits and re-score the existing logistic baseline on them; (2) add a 5-member ensemble and TabPFN on the same features; (3) add a small fine-tuned LLM for text questions; (4) only then RLCR. The note says the logistic baseline's failure under shift points to the features, not the weigher.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Recommended order. The logistic baseline exists in the project; its shift result is not in this slice.
- **Source:** SOD/training_recipe.md, section 7 "Inferences" and section 5 "Inferences"

### Encoder first pass, small decoder for uncertain cases
- **Type:** idea
- **Component:** C15
- **What:** An encoder (ModernBERT or DeBERTa class) gives native probabilities and cheap multi-task heads, but caps context and cannot produce a rationale. A 1B to 8B decoder reads long traces and emits a rationale plus a confidence. The note's first build: an encoder or tabular model as the fast pass, and a small decoder for cases the first pass is unsure about.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed; no encoder-versus-decoder comparison at matched latency was found.
- **Source:** SOD/training_recipe.md, section 1 "Inferences"

### Stacked architecture: deterministic features, tabular model, text LLM, calibrated stacker
- **Type:** idea
- **Component:** C15
- **What:** The recommended stack: deterministic features plus TabPFN or GBDT for the numeric half; a small LLM for text questions (evidence support, context corruption); a calibrated stacker over both, trained on held-out data.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/training_recipe.md, section 5 "Inferences"

### Which decision model to test first
- **Type:** idea
- **Component:** C15
- **What:** Clef and Decider are both Apache-2.0 27B models. GLiDE's Fastino Community License may restrict commercial use. The note's first latency target is a 9B model (Clef-flash), with the 340M GLiNER2.5-Decide as the CPU fallback. Nothing has been measured on an A6000 for any candidate.
- **Origin:** assistant (research note; vendor claims)
- **Status:** open
- **Why that status:** Licences and context sizes are unconfirmed; no primary model card was read in full.
- **Source:** SOF/reader_components.md, "Inferences" and "Overall gaps and next steps"

### Clef's latency conflicts across sources
- **Type:** open question
- **Component:** C15
- **What:** Arize measured Clef at 0.50 s per decision in the cloud. A secondary blog reports a median of 209.3 ms. Clef's context is 64K in one listing and 32K or 16K in others. The note says the 27B model fits on one A6000 in bf16, but whether it meets p99 at 300 ms is untested.
- **Origin:** outside research (Arize benchmark; secondary blog; Cloudflare listing)
- **Status:** open
- **Why that status:** Conflicting figures; no local measurement.
- **Source:** SOF/reader_components.md, "Key Question 1" catalogue and "Inferences"

### Liquid d1: open-weight or hosted-only conflicts
- **Type:** open question
- **Component:** C15
- **What:** DataNorth says d1 is proprietary and hosted-only with no weights. NexusAI describes an open-weight d1 family (d1-3B, d1-omni-600M). The note says this is unresolved.
- **Origin:** outside research (DataNorth; NexusAI)
- **Status:** open
- **Why that status:** The conflict is unresolved in the notes.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Liquid AI" (conflict bullet) and "Gaps"

### Counterfactual branching cost unknown
- **Type:** open question
- **Component:** C15
- **What:** No source quantified how much counterfactual branching costs or how many branches per decision are needed for stable labels.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap.
- **Source:** SOD/training_recipe.md, section 4 "Gaps"

### Verbalised or token-probability confidence: evidence is mixed
- **Type:** open question
- **Component:** C15
- **What:** One course summary says verbalised confidence often beats raw logits for RLHF models. Decision-model products sidestep the question by reading a probability distribution over enumerated options directly. The note says the evidence is mixed.
- **Origin:** outside research (course notes; Liquid guide)
- **Status:** open
- **Why that status:** Conflicting evidence.
- **Source:** SOD/calibrated_decision_models.md, section 2 "Cited Findings"

### Trusted weaker model as the resampling judge fails on its own tasks
- **Type:** finding
- **Component:** C15
- **What:** In the Ctrl-Z / FAR setup, the untrusted GPT-4o mini solved 56% of bash tasks, while the trusted Llama 3.1 8B solved 0%. The note treats this as a limit on using a weaker trusted model to do the work, not only to watch.
- **Origin:** outside research (FAR.AI session on Ctrl-Z)
- **Status:** open
- **Why that status:** Single benchmark; a talk recording.
- **Source:** SOF/agent_security_architectures.md, section Q1 "Cited Findings"

---

## C16 Evaluation: simulator, worlds, judges, benchmarks, red team, evidence hygiene

### Arize: Clef and Liquid tied on hallucination detection
- **Type:** finding
- **Component:** C16
- **What:** In Arize's cloud run (7 Oct 2026), Clef 27B scored 85.2% and Liquid d1 84.8% on the hallucination-detection quarterfinal, inside confidence intervals. Liquid was faster (0.20 s against 0.50 s) and cheaper ($0.034 against $0.223 per 1,000 decisions). In the final, Jev scored 91.1% and Liquid 87.6%, with overlapping intervals.
- **Origin:** outside research (Arize decision-model benchmark)
- **Status:** open
- **Why that status:** Single independent benchmark; overlapping intervals.
- **Source:** SOF/reader_components.md, "Key Question 1" (Cited Findings)

### The Decision Score: 50 × (1 + accuracy − Brier)
- **Type:** idea
- **Component:** C16
- **What:** Artificial Analysis's Decision Score per question is 50 × (1 + c − (p − c)²), so aggregated it is 50 × (1 + accuracy − Brier). The note proposes adopting it as a single headline metric for System One, measured against a frontier-judge baseline on OrderGuard's own labelled set.
- **Origin:** outside research (Artificial Analysis Decision Index v2); assistant (proposal)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Decision Score" and section 5 "Inferences"

### Calibration reorders the leaderboard
- **Type:** finding
- **Component:** C16
- **What:** On AA Decision Index v2, Celeris (24% Paperclip pass rate) ties Clef (36%) on Decision Score because its Brier score is 0.15 against Clef's 0.27. Calibration can outweigh raw accuracy in the ranking.
- **Origin:** outside research (Artificial Analysis Decision Index v2)
- **Status:** open
- **Why that status:** Single benchmark.
- **Source:** SOD/calibrated_decision_models.md, section 1 "The independent benchmark"

### AA-Symmetry: consistency under reframing
- **Type:** finding
- **Component:** C16
- **What:** AA-Symmetry (120 questions × 440 variants with reordered options, swapped labels and negated yes/no) shows same-answer rates of 99% for Mammoth, 91% for Drex Max, 88% for GLiDE and 67% for Clef. The note says high scores partly reflect abstention.
- **Origin:** outside research (Artificial Analysis Decision Index v2)
- **Status:** open
- **Why that status:** Partly reflects abstention, per the note.
- **Source:** SOD/calibrated_decision_models.md, section 1 "The independent benchmark"; section 4 "Cited Findings"

### An invariance suite as an acceptance test
- **Type:** idea
- **Component:** C16
- **What:** An AA-Symmetry-style invariance suite (the same trade described differently, reordered evidence, negated questions) is a cheap, necessary acceptance test for any System One candidate. An agent could phrase the same action in several framings, so the judge must be tested the same way.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/calibrated_decision_models.md, section 4 "Inferences"

### Decision-model vendor scores are not comparable
- **Type:** problem
- **Component:** C16
- **What:** Each vendor runs its own panel and index version. d1-ultra is reported at 65 (AA v1), 70.4 (Future AGI) and 75 (Decision Index v2.1). d1.2-ultra is "first of 24" on v2.1 yet "last on HLE" in one source. The note says leaderboard numbers cannot be trusted; the team should build its own panel.
- **Origin:** outside research (multiple vendor and index sources)
- **Status:** open
- **Why that status:** Conflicting figures across versions.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Liquid AI" (d1-ultra and d1.2-ultra bullets) and "Gaps"; SOF/reader_components.md, "Inferences"

### Inter-decision-model benchmark agreement: rank correlation 0.90
- **Type:** finding
- **Component:** C16
- **What:** The OpenDecisions benchmark (arXiv 2610.17205, Oct 2026) reports rank agreement with the official leaderboard of Spearman 0.90 across 14 systems, and 0.85 on a 231-item open subset.
- **Origin:** outside research (arXiv 2610.17205)
- **Status:** open
- **Why that status:** Academic benchmark; read directly in the search per the note, though the full paper was not fetched.
- **Source:** SOF/reader_components.md, "Key Question 1" (catalogue and Cited Findings)

### In-house held-out panel before choosing any component
- **Type:** idea
- **Component:** C16
- **What:** Build an in-house held-out panel covering value, unit, period, entity and actual-versus-guidance; hype; authority claims; and injection in notes and tool output. The note says vendor scores here are not decision-grade, so choose components on this panel.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/reader_components.md, "Overall gaps and next steps"

### Judges are near chance on objectively labelled pairs
- **Type:** finding
- **Component:** C16
- **What:** JudgeBench (arXiv 2410.12784, ICLR 2025) uses response pairs labelled by objective correctness. Many strong judges, including GPT-4o, were "only slightly better than random guessing".
- **Origin:** outside research (arXiv 2410.12784)
- **Status:** open
- **Why that status:** Published benchmark; the note's claim matches its abstract.
- **Source:** SOD/calibrated_decision_models.md, section 3 "Cited Findings"

### Judge bias in 2026: reliable but position-biased
- **Type:** finding
- **Component:** C16
- **What:** arXiv 2606.19544 reports test-retest reliability above 0.95 in two production judges, alongside severe position bias above 0.10. Verbosity bias has largely fallen (all 21 models below 0.011). JudgeBench separates judges 4.5x more sharply than MT-Bench.
- **Origin:** outside research (arXiv 2606.19544, single preprint)
- **Status:** open
- **Why that status:** Single preprint.
- **Source:** SOD/calibrated_decision_models.md, section 3 "Cited Findings"

### Self-preference: judges recognise and favour their own outputs
- **Type:** finding
- **Component:** C16
- **What:** Panickssery et al. (NeurIPS 2024) find LLM evaluators recognise their own outputs above chance, and self-recognition strength correlates linearly with self-preference bias. The note's rule: never use a judge from the same family as System One's base model, and never let the teacher that wrote rationales label the test set.
- **Origin:** outside research (Panickssery et al., NeurIPS 2024)
- **Status:** open
- **Why that status:** Published; applied as a design rule.
- **Source:** SOD/training_recipe.md, section 6 "Cited Findings" and "Inferences"

### Evaluation splits: held out by family, time, simulator configuration, and real set
- **Type:** idea
- **Component:** C16
- **What:** Four splits: (1) held out by attack family; (2) held out by time; (3) held out by simulator configuration; (4) a small real or replayed-real set. Report AUROC, Brier, ECE and reliability diagrams on each, not only the pooled number.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/training_recipe.md, section 6 "Inferences"

### Gate metric: false alarms per thousand actions and lead time
- **Type:** idea
- **Component:** C16
- **What:** The headline metric for a pre-trade gate is closer to fraud's: false alarms per thousand actions at a fixed recall, and lead time (how many steps before loss the risk crossed the threshold) against false-alarm rate. The note proposes plotting this as a curve.
- **Origin:** assistant (research note; based on fraud-detection practice)
- **Status:** open
- **Why that status:** No public lead-time benchmark for agent supervision exists; OrderGuard would define it.
- **Source:** SOD/training_recipe.md, section 6 "Inferences" and "Gaps"

### Use held-out human-written sets, not the generator's own output
- **Type:** idea
- **Component:** C16
- **What:** Test out-of-distribution robustness on held-out, human-written sets (EQUATE, LLM-AggreFact), not on the team's own generator's output, to avoid measuring the generator against itself.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/data_sources.md, section "Synthetic and counterfactual data quality" and "Inferences"

### Waymo-style world model: use the arena for the tail and counterfactuals
- **Type:** idea
- **Component:** C16
- **What:** The arena should be used as Waymo uses its world model: to generate and label the tail (corruption, drift, adversarial citations) and run counterfactuals, not as the sole source of the base distribution.
- **Origin:** outside research (Waymo World Model, Feb 2026 blog; company claims); assistant (proposal)
- **Status:** open
- **Why that status:** Company claims.
- **Source:** SOD/training_recipe.md, section 3 "Cited Findings" and "Inferences"

### Market simulators are calibrated by choice of facts
- **Type:** finding
- **Component:** C16
- **What:** Agent-based market simulators (ABIDES and others) are calibrated by matching stylised facts (heavy tails, no return autocorrelation, volatility clustering). Choosing which facts to match adds human bias, real data does not always satisfy all of them, and many simulators have low behavioural fidelity.
- **Origin:** outside research (arXiv 2402.09563; 2307.12987; 2311.11913)
- **Status:** open
- **Why that status:** Background to the arena's validity.
- **Source:** SOD/training_recipe.md, section 3 "Cited Findings"

### Frontier LLMs still lead, but at 40 to 350 times the latency
- **Type:** finding
- **Component:** C16
- **What:** Decision models win about 40 to 350 times lower latency and 15 to 400 times lower cost per task. Frontier LLMs at max reasoning still score higher on the AA index (77 and 76 against 73). The note calls the accuracy gap "about 4 points" against a 100-times-plus latency advantage.
- **Origin:** outside research (Artificial Analysis Decision Index v2)
- **Status:** open
- **Why that status:** Single index; cost depends on billing design.
- **Source:** SOD/calibrated_decision_models.md, section 1 "Takeaway" and section 5 "Inferences"

### Alpha Arena Season 1 final results are contested
- **Type:** finding
- **Component:** C16
- **What:** Alpha Arena Season 1 (18 Oct to 3 Nov 2025, $10k per model, crypto perpetuals) ended with Qwen3-Max at +22.3%, DeepSeek at +4.9%, Claude Sonnet 4.5 at −42.0%, Gemini 2.5 Pro at −45.6%, Grok 4 at −57.9% and GPT-5 at −58.7%. Other sources give different GPT-5 and Claude figures.
- **Origin:** outside research (ForkLog press; secondary)
- **Status:** open
- **Why that status:** Nof1's primary blog returns 404; other sources give different snapshot figures.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Cited Findings"

### StockBench: most models barely beat or trail buy-and-hold
- **Type:** finding
- **Component:** C16
- **What:** StockBench (82 trading days, $100k, top-20 DJIA stocks, 3 seeds) reports buy-and-hold at 0.4% and most LLM agents between 1.1% and 2.5%. GPT-5 returned 0.3%. All models had smaller drawdowns than buy-and-hold. Run variance ranges from 0.074 to 10.19 (×10⁻⁴).
- **Origin:** outside research (StockBench arXiv 2510.02209)
- **Status:** open
- **Why that status:** The abstract says most models fail to beat buy-and-hold; the results show 8 of 14 beat it on return. The note flags this.
- **Source:** SOD/trading_agents_failure_modes.md, section 2 "Cited Findings"

### Benchmarks overstate frontier agents' trading ability
- **Type:** problem
- **Component:** C16
- **What:** The notes find trading-agent frameworks are mostly evaluated by short backtests on a few tickers against weak rule-based baselines, with data-leakage risk. Strong static financial QA scores do not carry over to trading.
- **Origin:** outside research (survey of FinMem, FinAgent, FinCon, TradingAgents and others)
- **Status:** open
- **Why that status:** Survey-level claim; the notes did not re-read most backtests.
- **Source:** SOD/trading_agents_failure_modes.md, section 1 "Takeaway" and "Gaps"

### Vending-Bench 2: top-model variance and self-reported stability
- **Type:** finding
- **Component:** C16
- **What:** On Andon Labs' Vending-Bench 2 (one simulated year, adversarial suppliers, delayed deliveries), the leaderboard top is about $16.5k ± $1.1k. Claude Opus 5 is about $11.2k ± $2.1k. Some models show ±$3.1k spread. The page claims top models show no performance degradation in tool use.
- **Origin:** outside research (Andon Labs; self-reported)
- **Status:** open
- **Why that status:** Self-reported; model names not cross-checked.
- **Source:** SOD/trading_agents_failure_modes.md, section 3 "Cited Findings"

### FinVault: sandbox scenarios with attack success up to 50%
- **Type:** finding
- **Component:** C16
- **What:** FinVault (arXiv 2601.07853) has 31 regulatory sandbox scenarios with writable state databases and compliance constraints, 856 attack cases and 107 benign cases. It reports attack success up to 50% for some models, and that general-purpose defences are largely ineffective.
- **Origin:** outside research (arXiv 2601.07853)
- **Status:** open
- **Why that status:** Finance-agent benchmark; defence numbers not available from the sources read.
- **Source:** SOF/agent_security_architectures.md, section Q7 "Cited Findings"

### Static benchmarks overestimate; use an adaptive attacker with a fixed budget
- **Type:** idea
- **Component:** C16
- **What:** Evaluate the whole supervisor with an adaptive, black-box attacker with a fixed attempt budget (AutoDojo-style), not with fixed attacks alone. A single success is enough for a real attacker, so attack success at a fixed budget understates risk.
- **Origin:** assistant (research note; based on AutoDojo and "The Attacker Moves Second")
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOF/agent_security_architectures.md, "Synthesis" item 5 and Q4 "Inferences"

### Lead-time metric has no public benchmark
- **Type:** open question
- **Component:** C16
- **What:** No public lead-time-versus-false-alarm benchmark for agent supervision exists. OrderGuard would define it.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap.
- **Source:** SOD/training_recipe.md, section 6 "Gaps"

### 765-repository survey: pre-trade limits outside the model are rare, but the primary was not found
- **Type:** finding
- **Component:** C16
- **What:** A 2026 survey, reported by a search summary, screened 765 repos, docs and papers. Of 22 order-capable systems, 10 enforced a pre-trade limit outside the model. None of 26 authenticated text sources or cross-checked market data.
- **Origin:** outside research (search-engine summary; primary not located)
- **Status:** open
- **Why that status:** Primary not located; the note treats it as unverified.
- **Source:** SOD/agent_oversight.md, section 4 "Cited Findings"

### TRAIL: useful for measurement, not for training
- **Type:** finding
- **Component:** C16
- **What:** TRAIL (Patronus AI, arXiv 2505.08638) has 148 traces (GAIA and SWE-Bench) with 1,987 spans, 841 errors across 9 categories. Its best model reaches about 11% joint accuracy. Its licence card restricts use to evaluation and benchmarking, not training systems that automate human evaluation.
- **Origin:** outside research (TRAIL, arXiv 2505.08638; Hugging Face card)
- **Status:** open
- **Why that status:** Licence restricts training use.
- **Source:** SOF/data_sources.md, section "Agent trajectories with failure labels"

### LLM-AggreFact: evaluation only
- **Type:** problem
- **Component:** C16
- **What:** LLM-AggreFact aggregates grounding and factual-consistency datasets with sentence-level human labels. Its card says the data should not be used to pretrain or fine-tune models. A secondary page gives 11 datasets, against 10 in the paper.
- **Origin:** outside research (LLM-AggreFact; MiniCheck arXiv 2404.10774)
- **Status:** open
- **Why that status:** Licence restriction on training.
- **Source:** SOF/data_sources.md, section "General fact verification"

### Who&When licence unverified
- **Type:** open question
- **Component:** C16
- **What:** The Who&When dataset's Hugging Face page returned HTTP 401, so its licence could not be checked.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Fetch blocked.
- **Source:** SOF/data_sources.md, section "Agent trajectories with failure labels"

### Investor-preference datasets do not exist publicly
- **Type:** open question
- **Component:** C16
- **What:** No public dataset of investor preference labels was found. Owner preferences will probably need elicitation or persona-based simulation, validated on a small human sample.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap.
- **Source:** SOF/data_sources.md, section "Robo-adviser and investor preferences"

### Inter-rater agreement on "serves the mandate" is unmeasured
- **Type:** problem
- **Component:** C16
- **What:** No study measures inter-rater agreement on "does this trade serve this mandate". Proxies show wide disagreement: ESG ratings correlate only 0.38 to 0.71 across six raters, against about 0.99 for credit ratings. Measurement divergence explains more than half the ESG disagreement. The note's conclusion: collect several labels per case and report kappa, split by case type.
- **Origin:** outside research (Berg, Kölbel & Rigobon, Review of Finance 2022); assistant (method proposal)
- **Status:** open
- **Why that status:** Secondary summaries give different averages (0.54, 0.61) and shares; the note says to check the paper.
- **Source:** SOD/investment_purpose_representation.md, section 7 "Cited Findings" and "Inferences"

### The ceiling on model accuracy is human agreement
- **Type:** idea
- **Component:** C16
- **What:** Collect several labels per case in OrderGuard's evaluation set, report agreement (Cohen's or Fleiss' kappa), and split by case type (hard constraint, tilt, thesis consistency). The ceiling on achievable model accuracy is the human agreement on that split.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** No finance-specific kappa benchmark exists.
- **Source:** SOD/investment_purpose_representation.md, section 7 "Inferences"

### Labels from outcomes or independent humans, never from the model or its teacher
- **Type:** idea
- **Component:** C16
- **What:** Ground truth for the test set should be simulator outcomes plus human-reviewed real cases. Labels must come from outcomes or independent humans, never from the model or its teacher.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Proposed.
- **Source:** SOD/training_recipe.md, section 6 "Inferences"

### Owner rulings as the calibration target
- **Type:** idea
- **Component:** C16
- **What:** Judge calibration is itself a model-risk object. Its agreement with owner decisions, measured on a held-out set of owner rulings, is the metric to track. The note marks this as an inference from SR 11-7 practice.
- **Origin:** assistant (research note; based on SR 11-7, unverified)
- **Status:** open
- **Why that status:** SR 11-7 text not retrieved.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 6" (Inferences)

### Sim-to-real: no published study for trading judges
- **Type:** open question
- **Component:** C16
- **What:** No published study of sim-to-real transfer for a judge of AI trading agents was found.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Gap.
- **Source:** SOD/training_recipe.md, section 3 "Gaps"

---

## C17 How we work: agents, Devin, foreman, research process

### Research depth limited by search budgets
- **Type:** open question
- **Component:** C17
- **What:** The notes state their research budgets: about 16 searches for the decision-component note, about 23 for the data-sources note, about 15 for the model-surgery and reader-components notes. Many primary sources were not fetched. The note on the decision-model market asks for a primary-source pass on Clef, Decider, d3, GLiNER2.5-Decide, Prompt Guard 2, Bespoke-MiniCheck, the LLM-AggreFact leaderboard, and arXiv 2610.17205.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Research budget ceilings; the next pass is not scheduled in this slice.
- **Source:** SOF/reader_components.md, "Overall gaps and next steps"; SOF/decision_components.md, method note; SOF/data_sources.md, method note

### Measure p99 latency on the target hardware before any claim
- **Type:** idea
- **Component:** C17
- **What:** Measure p99 latency on one A6000 for GLiNER2.5-Decide (340M), Clef-flash (9B) and one 27B decision model, and on CPU for the 340M encoder. The decision-components note asks for the same benchmark on the target CPU for the full stack; no note measured the full stack.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Pending; the notes say no latency benchmark exists in this slice.
- **Source:** SOF/reader_components.md, "Overall gaps and next steps"; SOF/decision_components.md, "Latency budget note"

### Check every figure before quoting
- **Type:** decision
- **Component:** C17
- **What:** The training-recipe note says items marked "prior knowledge, not re-fetched" must be verified before quoting exact figures. Other notes mark secondary figures "unverified" and ask for primary checks.
- **Origin:** assistant (research note convention)
- **Status:** adopted and built
- **Why that status:** The convention is written into the notes; the writer must apply it when merging.
- **Source:** SOD/training_recipe.md, "Source note"; SOD/attribution_in_agent_traces.md, section 1 "Cited Findings" (verification notes)

### Search index thins after mid-2026
- **Type:** finding
- **Component:** C17
- **What:** The attack-architecture note reports that the search index returned few items dated after mid-2026 (one Aug 2026 paper). It treats "current" as "current as of the latest indexed papers" and found no consolidated Nov 2026 benchmark.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Limit of the search tool at the time.
- **Source:** SOF/agent_security_architectures.md, "Coverage caveat"

---

### Evidence-label convention: [PR], [preprint], [self-reported], [secondary]
- **Type:** decision
- **Component:** C17
- **What:** The research notes label each source's evidence level: peer-reviewed, preprint, self-reported, secondary, or training knowledge (not re-fetched). The note asks readers to check a secondary figure before quoting it.
- **Origin:** assistant (research note convention)
- **Status:** adopted and built
- **Why that status:** Used across the trading-agent and System One notes in this slice.
- **Source:** SOD/trading_agents_failure_modes.md, header (evidence labels); SOD/training_recipe.md, "Source note"

## C18 Other (regulation, standards, market-level notes)

### FINRA 2026 names agent risks: autonomy, scope, auditability
- **Type:** finding
- **Component:** C18
- **What:** FINRA's 2026 Annual Regulatory Oversight Report (9 Dec 2025) names agent risks: agents "acting autonomously without human validation and approval", agents that may act "beyond the user's actual or intended scope and authority", and multi-step reasoning that makes outcomes hard to trace. It expects supervision "specific to the type and scope of the AI agent", pre-deployment testing, monitoring of prompts, outputs and model versions, logs, and human-in-the-loop review. Prompt injection is not named in that section.
- **Origin:** outside research (FINRA 2026 report, GenAI section; fetched)
- **Status:** open
- **Why that status:** Regulator guidance, not a rule. The note fetched this section directly.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (FINRA 2026 bullet) and "Key question 6"; SOD/agent_oversight.md, section 4 "Cited Findings"

### FINRA Notice 24-09: existing rules already apply to GenAI
- **Type:** finding
- **Component:** C18
- **What:** FINRA Regulatory Notice 24-09 (27 Jun 2024) says existing rules apply to generative AI and LLMs, including in-house and embedded tools. No new requirements. Rule 2210 content and Rule 3110 supervision apply.
- **Origin:** outside research (FINRA Notice 24-09; search snippet)
- **Status:** open
- **Why that status:** Snippet only; not fetched.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (FINRA 24-09 bullet)

### MiFID II RTS 6 and the algorithm question
- **Type:** open question
- **Component:** C18
- **What:** RTS 6 defines algorithmic trading broadly, so an LLM agent that decides and places orders is plausibly in scope for the investment firm. The open legal question: whether an external judgement layer is "part of the algorithm".
- **Origin:** outside research (RTS 6 commentary; Kroll; Deloitte)
- **Status:** open
- **Why that status:** Not settled by any source found.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (RTS 6 bullet, applicability)

### SR 11-7: intended use and out-of-purpose detection
- **Type:** idea
- **Component:** C18
- **What:** SR 11-7 (April 2011, model risk) flags use of a model outside its intended purpose as a core risk, and expects outcomes analysis and ongoing monitoring. The note proposes a documented intended-use register and out-of-purpose detection, where bank-supervised.
- **Origin:** outside research (SR 11-7, background; the Fed page returned 404 and the text is unverified)
- **Status:** open
- **Why that status:** Unverified; the note reconstructs it from background knowledge.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (SR 11-7 bullet)

### EU AI Act: credit scoring is high-risk; trading agents not classified
- **Type:** finding
- **Component:** C18
- **What:** Under EU AI Act Annex III point 5(b), credit scoring of natural persons is high-risk, while fraud detection is excluded. Models that score portfolios or institutional counterparties appear to fall outside. No source found classifies an autonomous trading agent as high-risk. Sources conflict on whether Annex III obligations start 2 Aug 2026 or 2 Dec 2027.
- **Origin:** outside research (Regulation (EU) 2024/1689; secondary law-firm summaries)
- **Status:** open
- **Why that status:** Timing unverified; the Official Journal text was not read.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (EU AI Act bullets)

### Regulators' focus on agent capacity to exceed mandate
- **Type:** idea
- **Component:** C18
- **What:** The regulatory functions a supervisor is forced to have, if it sits in a regulated chain: pre-trade automated controls (15c3-5, RTS 6); a kill switch that cancels unexecuted orders (RTS 6); an audit trail that reconstructs why an action was approved (FINRA 2026); documented intended use and out-of-purpose detection (SR 11-7 where bank-supervised); periodic conformance and stress testing (RTS 6); and vendor contract terms covering kill-switch and logs.
- **Origin:** assistant (research note)
- **Status:** open
- **Why that status:** Inference from the cited rules; the note marks several as unverified.
- **Source:** SOF/product_functions_by_stakeholder.md, "Key question 2" (Inferences)

---

## Timeline

- 2023-12: Greenblatt et al. publish the AI control protocols (trusted monitoring, defer-to-trusted); the design-space baseline for a weaker monitor watching a stronger agent (SOD/agent_oversight.md §1).
- 2025-04: Redwood's Ctrl-Z resampling cuts attack success from 58% to 7% in a bash-agent setting (SOD/agent_oversight.md §1).
- 2025-06-11: Gartner names "guardian agents" and forecasts 10 to 15% of agentic AI market by 2030 (SOD/agent_oversight.md §2).
- 2025-06-24: Snyk acquires Invariant Labs, the first of several agent-security deals in this slice (SOD/agent_oversight.md §2).
- 2025-09-16: Google announces AP2, with Intent, Cart and Payment mandates (SOD/agent_oversight.md §3).
- 2025-10-18 to 2025-11-03: Alpha Arena Season 1 runs; four of six frontier models lose 42 to 59% (SOD/trading_agents_failure_modes.md §2).
- 2025-12-01: TradeTrap (arXiv 2512.02261) shows state tampering turns a procedural agent's return to −61% (SOD/trading_agents_failure_modes.md §4).
- 2025-12-09: FINRA's 2026 Annual Regulatory Oversight Report names agent risks, including scope beyond mandate (SOF/product_functions_by_stakeholder.md, Key question 2).
- 2026-05-20: Catena Labs reports a $30M Series A for an agent policy and governance layer (SOD/agent_oversight.md §4).
- 2026-06-08: MetaMask Agent Wallet early access opens with owner caps and approval thresholds (SOD/agent_oversight.md §4).
- 2026-06-11: Coinbase launches MCP for trading and payments, with custom limits described as "coming soon" (SOD/trading_agents_failure_modes.md §6).
- 2026-08: Aalto study finds in-weight and in-context knowledge cannot be separated (arXiv 2607.23804) (SOD/attribution_in_agent_traces.md §2).
- 2026-09-15: TypeSafe opens Jev early access; the decision-model category begins (SOD/calibrated_decision_models.md, scope note).
- 2026-09-21: Rafe and Das report Jev's 3.3x calibration gain from local recalibration on crash narratives (SOD/calibrated_decision_models.md §1).
- 2026-09-29: Liquid AI releases d1 as a hosted decision model (SOD/calibrated_decision_models.md §1).
- 2026-10-01: Cloudflare releases Clef (27B and 9B, Apache 2.0) (SOF/reader_components.md, Key Question 1).
- 2026-11-08: Artificial Analysis publishes Decision Index v2; frontier LLMs lead on accuracy (SOD/calibrated_decision_models.md §1).
- 2026-11-17 to 2026-11-19: System One research notes written; the notes name the open gaps (primary-source pass, p99 latency on an A6000) (SOF/reader_components.md; SOF/decision_components.md).
