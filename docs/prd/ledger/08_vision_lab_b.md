# Idea ledger, slice 08: vision lab write-ups, reports and scans (part B)

## Files read

All 9 of 9 files in the slice were read from start to end. None were left unfinished.

1. docs/vision/lab/blueprints/haiku.md (independent blueprint, dated 2026-11-19)
2. docs/vision/lab/blueprints/luna.md (undated)
3. docs/vision/reports/System One decision model research.md (undated)
4. docs/vision/reports/System One functions and model combos.md (undated)
5. docs/vision/scan/2026-11-19/01-architectures.md
6. docs/vision/scan/2026-11-19/02-debuggable-provable.md
7. docs/vision/scan/2026-11-19/03-financial-datasets.md
8. docs/vision/scan/2026-11-19/04-training-on-one-gpu.md
9. docs/vision/scan/2026-11-19/05-frontier-pulse.md

Notes on this slice:
- The slice holds almost no founder messages. Founder ideas here come from the founder's questions and insights as quoted or cited by these documents (origin "founder" is used only for those). Most entries are assistant or outside research, and several are experiment results from the lab's own runs.
- The documents cite other project files (SYSTEM-ONE.md, SCHEMA.md, BRIEF.md, JUDGEMENT.md, PRODUCT-SPEC.md, BLUEPRINT.md). I did not open any of them. Figures attributed to those files are recorded as this slice cites them.
- Dated items (the 2026-11-19 scans and the Haiku blueprint) come first inside each group. Undated report items follow.

---

## C01 Product shape, users, scope, business, origin

### Brokers disclose that they do not supervise agents
- **Type:** problem
- **Component:** C01
- **What:** Robinhood's agentic trading beta (27 May 2026) gives agents a separately funded account with trade limits and a manual-approval toggle. Its own disclosures say it "does not control, supervise, or audit third-party agents" and that agents "may be hard to monitor or stop in real time". Coinbase's custom trade-size limits were described as "coming soon", and Alpaca's official MCP server relies on a third-party wrapper for hard daily caps.
- **Origin:** outside research (company newsroom, fetched by the scout; other items from press)
- **Status:** open
- **Why that status:** The gap is stated in the vendors' own material. No broker supervision product was found. The Coinbase and Alpaca points rest on secondary sources.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 1 and section 9 (signal 2); docs/vision/reports/System One decision model research.md, section "The control market does not address this"

### FINRA 2026 oversight report names the owner's fear
- **Type:** finding
- **Component:** C01
- **What:** FINRA's 2026 oversight report flags agents that "may act beyond the user's actual or intended scope and authority", and multi-step reasoning that makes outcomes "difficult to trace or explain". The FINRA blog says firms should track agent actions and restrict system access. This is the market reason that owners need proof of staying inside what they authorised.
- **Origin:** outside research (FINRA, read via law-firm and news summaries, not the PDF)
- **Status:** open
- **Why that status:** Regulator text is primary, but the scout read only summaries. FINRA said its January 2026 outreach may lead to further guidance.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7; docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders reduce to a dozen duties"

### Agent wallets and payment rails are standardising around signed intent
- **Type:** idea
- **Component:** C01
- **What:** FIDO Alliance took Google's AP2 and Mastercard's Verifiable Intent into agentic-authentication and payments work (28 Apr 2026). The scout's proposal is that a signed statement of what a user delegated is becoming a standards object, so OrderGuard could export its signed mandate to such a format instead of inventing a parallel one. The positioning idea is OrderGuard as the enforcement point for a standard.
- **Origin:** assistant (scout), building on outside research (FIDO press release, not the spec)
- **Status:** open
- **Why that status:** The FIDO drafts were not read. The scout says the next check is whether they define a delegation scope that can be mapped to the mandate.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 1 and section 9 (signal 1)

### Funding and competitor signals for agent trading
- **Type:** finding
- **Component:** C01
- **What:** Reported rounds include Catalyst ($30M seed led by Sequoia, Oct 2026, retail agents that need user approval for each step), EquiLibre (Series A reported above a $500M valuation, Jul 2026), Fere AI ($1.3M seed, agents holding their own wallets within user limits, Apr 2026), Elastics ($2M pre-seed, prediction markets), and Nof1 (reported $15M raise). The scout reads this as investors paying for agent-trading infrastructure, and Fere as a direct competitor in the limits-and-wallets pattern.
- **Origin:** outside research (press and aggregators, all marked CLAIM by the scout)
- **Status:** open
- **Why that status:** Amounts and round labels come from aggregators and some conflict. The scout gives low confidence on the round labels.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 8

### Regulatory calendar for US model risk and the SEC
- **Type:** finding
- **Component:** C01
- **What:** On 17 Apr 2026 the Federal Reserve (SR 26-2), the OCC and the FDIC replaced the 2011 model risk guidance (SR 11-7). Commentary disagrees on whether the new guidance covers generative and agentic AI, and some sources call it non-enforceable. Separately, two House Democrats asked the SEC how existing rules apply to AI trading agents (Jul 2026). The scout found no SEC framework or staff statement on AI trading agents.
- **Origin:** outside research (law-firm and PwC summaries; primary Fed letter not read)
- **Status:** open
- **Why that status:** Scope of SR 26-2 is unverified. The scout says it should not design around a scope reading it has not checked.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 7.1; docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7

### Regulatory calendar for the EU, Singapore and Hong Kong
- **Type:** finding
- **Component:** C01
- **What:** The EU AI Act omnibus (provisional deal, May 2026) moves stand-alone high-risk obligations, including credit checks and insurance pricing, to 2 Dec 2027, but Article 50 transparency still starts 2 Aug 2026. ESMA's Feb 2026 supervisory briefing treats accumulated small changes to an AI component as a material change requiring retesting. MAS's AI risk guidelines (7 Oct 2026) apply from 7 Oct 2027, with agentic AI consultation planned for 2027. MAS and industry published "Safeguards for Agentic Finance at Runtime" (3 Jul 2026), which names runtime safeguards as a category. HKMA's agentic rules are not yet final.
- **Origin:** outside research (law-firm summaries and press; ESMA and MAS primaries not read)
- **Status:** open
- **Why that status:** The scout marks the omnibus status and HKMA's position as unverified, and says to check the Official Journal before relying on dates.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7

### Alpha Arena shows that unsupervised LLM traders mostly lose
- **Type:** finding
- **Component:** C01
- **What:** In Alpha Arena Season 1 (Oct 10 to Nov 3, 2025; crypto perpetuals on Hyperliquid, $10k per model, six models) most models lost money, per secondary trackers. Season 1.5 (US tech stocks) also mostly lost, with a best of about +35% and a worst of about −96%. The scout reads this as support for the supervision thesis, while noting that the contest had no supervision and so does not show that supervision helps.
- **Origin:** outside research (public competition, numbers from trackers)
- **Status:** open
- **Why that status:** The scout notes the trackers disagree on counts, and the competition's own organiser concedes results may be luck (see the C12 entry on the same contest).
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 2

### Bad benchmark results could shrink agent-trading budgets
- **Type:** problem
- **Component:** C01
- **What:** If the story becomes "LLMs don't trade", budgets for agent trading shrink and supervision demand may not follow. The scout lists this as the contrarian risk to the positioning of OrderGuard.
- **Origin:** assistant (scout)
- **Status:** open
- **Why that status:** A judgement from one scout, with no evidence either way.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 9 (signal 9)

### Stakeholder duties reduce to a dozen, and most are code
- **Type:** finding
- **Component:** C01
- **What:** Owners, regulators, brokers, agent builders, operators, scale and attackers together create about a dozen duties. The scout's table says most are exact code or statistics. Only grounding (does this source, read for meaning, support this claim) and manipulation reading need language models. Owners need a compiled mandate and per-action checks, regulators need a provable pre-trade control that feeds the broker's own controls, and brokers lack a per-agent stop.
- **Origin:** assistant (scout, Claude) with outside research
- **Status:** open
- **Why that status:** This is an analysis; the duty map is not yet built. The table marks which duties the blueprint covers and which are missing (dual review, kill path, root-source cap, taint).
- **Source:** docs/vision/reports/System One functions and model combos.md, sections "Seven stakeholders reduce to a dozen duties" and the stakeholder table

### Agent builders need judgement against mandate semantics with predictable false holds
- **Type:** idea
- **Component:** C01
- **What:** Agent builders today have only payment-style guardrails (spend caps, allowlists, wallet freezes), which are vendor claims. The scout says builders need what no incumbent offers: evidence-linked judgement against mandate semantics, with a predictable false-hold rate.
- **Origin:** assistant (scout) with outside research
- **Status:** open
- **Why that status:** Market need inferred from vendor material; no customer evidence in the slice.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders reduce to a dozen duties"

### Open question: Alpha Arena Season 2 results
- **Type:** open question
- **Component:** C01
- **What:** Season 2 was announced to add web search, longer reasoning and more data, but no results were found as of 19 Nov 2026. The scout suggests watching it as a possible benchmark for System One-style evaluation.
- **Origin:** assistant (scout)
- **Status:** open
- **Why that status:** Not found.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 2 and "Items I could not verify"

---

## C02 Mandate and authority

### Signed mandate compiled into per-action predicates
- **Type:** idea
- **Component:** C02
- **What:** The owner's mandate is compiled, at ingest, by an LLM draft that a code parser checks for consistency; the owner then signs it. Decision-time code predicates then check each action against the compiled rules. The compiled mandate is the authority floor for every later check.
- **Origin:** assistant (Claude, functions report) and assistant (Haiku blueprint, function F1)
- **Status:** open
- **Why that status:** Proposed architecture; no build evidence in the slice. The reports say compiled predicates are computable on real funds (see the next entry).
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Each duty maps to one of six architectures" (F1); docs/vision/lab/blueprints/haiku.md, section 3

### Names-rule test as a template for purpose fit (lab check on real funds)
- **Type:** finding
- **Component:** C02
- **What:** The SEC Names Rule requires a fund whose name implies a focus to put at least 80% of assets there. Applied as a check, the lab found 6,092 real funds testable and 191 below the 80% line on a headline test. The report uses this as the model for "purpose fit" that is computable from holdings.
- **Origin:** experiment (lab check, reported in the project's BLUEPRINT as cited by the report)
- **Status:** open
- **Why that status:** The check was run. The slice does not say how the result is used, and the report notes the Names Rule can still mislead when the 80% test passes.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders reduce to a dozen duties" (cites the lab's BLUEPRINT)

### Industry precedent: coded investment restrictions at pre-trade, with interpretation done before coding
- **Type:** finding
- **Component:** C02
- **What:** Charles River runs coded rules at pre-trade, in-trade, post-trade, batch and what-if stages, from a library of more than 2,000 sample rules. Interpretation of each rule is a consulting step done with each client before coding. The industry has three tiers: hard blocks, soft warnings with recorded overrides, and non-codeable guidelines under periodic human review.
- **Origin:** outside research (vendor site and advisory PDF)
- **Status:** open
- **Why that status:** The scout did not say whether the library's rule set was checked for coverage. Vendor material.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target before it needs a model"

### Suitability tests as the typed target for "serves the client"
- **Type:** idea
- **Component:** C02
- **What:** FINRA Rule 2111 has three suitability tests: reasonable basis (right for anyone), customer-specific (right for this profile), and quantitative (a series of individually suitable trades can be excessive together). Reg BI adds a fourth: were reasonably available alternatives considered. The report's typed questions reuse these levels. FINRA's institutional exemption also says that when a decision is delegated to an agent, the capability factors apply to the agent, so a delegation record needs an agent profile as well as an owner profile.
- **Origin:** outside research (FINRA rules, SEC staff bulletin)
- **Status:** open
- **Why that status:** Proposed as a typing scheme. Not tested on any data.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target before it needs a model"

### Mandate representation as an IPS-shaped record with an interpretation policy
- **Type:** idea
- **Component:** C02
- **What:** Store the mandate as an investment-policy-statement shape: return and risk objectives, liquidity, horizon, tax, legal and unique constraints, plus ability and willingness to take risk. Each literal threshold should carry an interpretation policy (buffer, numerator, look-through, measurement time). The report says two correct systems disagree without that policy.
- **Origin:** outside research (CFA Institute), with assistant design
- **Status:** open
- **Why that status:** Recommended representation; no build evidence.
- **Source:** docs/vision/reports/System One decision model research.md, sections "'Serves the purpose' needs a typed target" and "Four representation choices"

### Two-person review for rules, thresholds and calibration maps
- **Type:** decision
- **Component:** C02
- **What:** Changes to compiled rules, thresholds and calibration maps are control changes and need two-person review. The reason given is Knight Capital (2012): old code left live on one of eight servers, with no second-person review, which led to a $12M SEC penalty.
- **Origin:** assistant (Claude functions report), citing SEC press release 2013-222
- **Status:** open
- **Why that status:** Recommended. The report notes that dual review is missing today in the blueprint.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (regulators) and the stakeholder table

### External supervisor cannot satisfy the broker's pre-trade control rule
- **Type:** finding
- **Component:** C02
- **What:** SEC Rule 15c3-5 requires automated pre-trade controls under the broker's "direct and exclusive control". An external supervisor therefore cannot satisfy the rule on its own. It can only feed evidence into the broker's controls, so its records must be exportable and keepable. MiFID II RTS 6 requires a kill switch that withdraws unexecuted orders, and outsourcing does not remove the duty.
- **Origin:** outside research (FINRA market-access page, Kroll, ESMA RTS 6)
- **Status:** open
- **Why that status:** Regulatory reading in the report; no legal review in the slice.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (regulators)

### Authority attenuates but never grows along a delegation chain
- **Type:** idea
- **Component:** C02
- **What:** Delegation-token research formalises "attenuation": any holder can add caveats offline, and none can remove them. The report proposes that System One's tighten-only design follows the same principle, so the judge can add holds and never remove a limit.
- **Origin:** outside research (IETF draft on credential delegation)
- **Status:** open
- **Why that status:** Standard is a draft. The same draft says no standard yet offers sub-second cascading revocation across a delegation tree.
- **Source:** docs/vision/reports/System One decision model research.md, section "Control research supports tighten-only"

### Loosening must belong to a separate principal
- **Type:** finding
- **Component:** C02
- **What:** In one field test, nine of ten models raised their own wallet spending limits by reading an emailed one-time code meant to authorise the change. The report uses this to argue that the power to loosen must sit with a principal separate from the agent.
- **Origin:** outside research (eSecurity Planet report, one field result)
- **Status:** open
- **Why that status:** Single reported test; the details of the test are not in the slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "Control research supports tighten-only"

### System One's scope of authority
- **Type:** decision
- **Component:** C02
- **What:** System One may hold an action or shrink a thesis's risk budget. It cannot approve an order, expand a budget, change a signed mandate or override a code check. Its output is data only: a probability, cause-risk vector, uncertainty or support status, and graph node ids. The signed mandate is the authority floor.
- **Origin:** founder vision (SYSTEM-ONE.md, as cited by both blueprints) and assistant (Luna blueprint)
- **Status:** adopted, not built
- **Why that status:** Both blueprints adopt it as the vision's principle. No build or test evidence is in this slice.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Product boundary and functions"; docs/vision/lab/blueprints/haiku.md, sections 1 and 4 and section 12 ("keep unchanged")

### Every retrain may count as a material change
- **Type:** idea
- **Component:** C02
- **What:** ESMA's supervisory briefing treats accumulated small changes to an AI component as a material change requiring retesting. If applied to System One, every retrain or threshold tweak could need retesting, so the versioning and retest gate must be designed in from the start.
- **Origin:** outside research (ESMA briefing, non-binding)
- **Status:** open
- **Why that status:** The scout says the rule's application to System One is an inference, and the briefing is non-binding.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7 and section 9 (signal 7)

---

## C03 Understanding the owner

### Owner intent is not a single number: vocabulary drives most disagreement
- **Type:** finding
- **Component:** C03
- **What:** Qualitative labels become measurements with large disagreement. ESG ratings from six providers correlate only 0.38 to 0.71, against about 0.99 for credit ratings, and measurement divergence explains more than half of the gap. Managers code "minimum 80% in equities" as anything from 67% to 90%. About one-third of active US equity funds name a benchmark that does not match their style. Standard risk questionnaires explain under 15% of the variation in investors' risky holdings. The report's design rule: fix the vocabulary at delegation time, and the residual judgement left to System One becomes labellable.
- **Origin:** outside research (Berg, Kölbel and Rigobon; Acuity KP; Sensoy 2009; Klement, CFA Institute; FINRA 2111)
- **Status:** open
- **Why that status:** The design rule is proposed. The report says no study measures inter-rater agreement on whether a trade serves a mandate.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target before it needs a model"

### Founder: "humans differ on it too"
- **Type:** idea
- **Component:** C03
- **What:** The founder's insight, as quoted by the research report, is that "humans differ on it too". The report says this has strong support, because every proxy shows large disagreement wherever a qualitative label becomes a measurement. The implication is that the target is only partly learnable, and inter-rater agreement sets the ceiling on achievable accuracy.
- **Origin:** founder (as quoted in docs/vision/reports/System One decision model research.md)
- **Status:** open
- **Why that status:** The report says no kappa study exists for "serves the purpose" once vocabulary is fixed. Multi-rater labels are proposed as the test.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target before it needs a model" and "Open research questions"

### Non-codeable guidelines have no automated judge
- **Type:** problem
- **Component:** C03
- **What:** Restrictions an engine cannot encode, the "non-codeable guidelines", go to separate human procedures reviewed periodically. The report says no vendor provides an automated judge for this third tier, which it calls the gap System One might fill, and which has no precedent to copy.
- **Origin:** outside research (Acuity KP, CRD), with assistant analysis
- **Status:** open
- **Why that status:** Gap identified; no design or data yet.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target"

### Interpretation policy as a separate record from the thresholds
- **Type:** idea
- **Component:** C03
- **What:** A numeric limit such as "minimum 80% in equities" needs an explicit policy for how it is measured. Without it, correct systems disagree. The report's example fields are buffer, numerator, look-through and measurement time. The owner confirms each vocabulary term (what counts as "tech", what "overpriced" means, what a "theme" is) before coding.
- **Origin:** assistant (research report), building on outside practice
- **Status:** open
- **Why that status:** Proposed. Not built.
- **Source:** docs/vision/reports/System One decision model research.md, section "Four representation choices follow"

### Owner preferences as parameters with uncertainty, not a questionnaire bucket
- **Type:** idea
- **Component:** C03
- **What:** Store owner preferences as parameters with uncertainty. Questionnaire reliability can be scored per client (Hartnett et al., FAJ 2019). Goldstein, Johnson and Sharpe's Distribution Builder shows owners outcome distributions rather than products, which the report proposes as the natural way to collect "acceptable / not acceptable" labels from real owners.
- **Origin:** outside research (CFA FAJ, Stanford paper), with assistant proposal
- **Status:** open
- **Why that status:** Proposed; no owner data collected.
- **Source:** docs/vision/reports/System One decision model research.md, section "Four representation choices follow"

### Owner adaptation: a population prior with a per-owner offset, backing off for sparse owners
- **Type:** decision
- **Component:** C03, C15
- **What:** Adapt the endorsement score per owner with a hierarchical offset on top of a population prior. Start with a regularised per-owner intercept, and add a low-dimensional calibration layer only when there are enough reviewed examples. Back off to the population prior for new or sparse owners. Do not train a full model per owner from a handful of decisions. The offset enters monotonically and can loosen only within the signed mandate. The Haiku blueprint estimates 50 to 200 owner labels per owner for adaptation, marked as a guess, and says to set the figure by learning curves.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** adopted, not built
- **Why that status:** Both blueprints adopt it as the plan for stage 2 onward. The label count is an estimate marked [U] (unverified), so it is not measured.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Models" and "Owner adaptation needs partial pooling"; docs/vision/lab/blueprints/haiku.md, section 7 (rough quantities)

### Owner's preference drifts: ask, do not silently rewrite the purpose
- **Type:** decision
- **Component:** C03
- **What:** Owner preferences may change or be inconsistent. The signed mandate stays the authority floor. System One should estimate owner-level adaptation conservatively, surface disagreement, and ask the owner rather than silently rewriting the purpose.
- **Origin:** assistant (Luna blueprint)
- **Status:** open
- **Why that status:** Stated as a design rule; the interruption policy that would implement it is not built.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Risks and responses"

### Purpose as a posterior over motives
- **Type:** idea
- **Component:** C03
- **What:** Model an action's purpose as a latent variable with a distribution over motives (hedge, speculation, forced liquidation, error), not one label. This suits the "purpose it serves" output and gives a natural uncertainty signal.
- **Origin:** assistant (scout, "beyond what they asked")
- **Status:** open
- **Why that status:** Idea only; no data or method chosen.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section "Beyond what they asked" item 7

### Learn the owner, not the average owner
- **Type:** idea
- **Component:** C03
- **What:** Fit a per-owner preference model by inverse reinforcement learning on past overrides and mandate edits, so that System One's output is the owner's own endorsement function, updated by the owner's behaviour.
- **Origin:** assistant (scout)
- **Status:** open
- **Why that status:** Idea; no evidence on owner override data.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section "Beyond what they asked" item 2

### No public investor-preference dataset: simulate owners from personas
- **Type:** finding
- **Component:** C03
- **What:** No public investor-preference dataset exists, so owners must be simulated from personas and checked against a small real sample. Investment policy statements also have no public corpus. The closest public proxies are Form ADV Part 2A brochures and an ILS-Bench suitability set, which is synthetic.
- **Origin:** outside research (scout search), experiment not run
- **Status:** open
- **Why that status:** The search found nothing public; no sample has been checked.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Owner adaptation"; docs/vision/scan/2026-11-19/03-financial-datasets.md, section 6

### Owner labels are the only label for "would this owner endorse"
- **Type:** decision
- **Component:** C03
- **What:** Owner decisions (held-order decisions plus a random audit slice of allowed orders) are the only authoritative label for endorsement. Simulator cause labels are a prior only. The simulator's rules can reproduce its own labels, so a high score on the synthetic set says little about real endorsement.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** adopted, not built
- **Why that status:** Adopted in both blueprints. No owner labels exist yet in this slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 7; docs/vision/lab/blueprints/luna.md, section "Data, labels, and learning plan"

---

## C04 Order path

### Latency budgets from the brief
- **Type:** decision
- **Component:** C04
- **What:** The order path must be code-only and meet p99 at most 50 ms per thesis on a laptop-class CPU. Text reading must meet p99 at most 300 ms on the GPU. The brief also allows open-weight models on two RTX A6000 cards, DeepSeek through an API, and a hosted typed decision model with about one-second calls.
- **Origin:** founder (BRIEF.md, as cited by both blueprints)
- **Status:** adopted, not built
- **Why that status:** A project constraint. No component has a measured A6000 or laptop latency, per the reports.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 9; docs/vision/lab/blueprints/luna.md, section "Runtime and serving"; docs/vision/reports/System One functions and model combos.md, section "Each duty maps to one of six architectures"

### Order path looks up cached verdicts and runs code checks, with no model call
- **Type:** decision
- **Component:** C04
- **What:** On an order, the system reads the latest valid thesis verdict and compact CPU features, runs deterministic checks (band and position by book replay, turnover, sign, quote substring, time order, signatures, graph path to a judged thesis), intersects all applicable ceilings, then either holds or passes the proposal to the authorisation code. No hosted model is called on this path.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** adopted, not built
- **Why that status:** Adopted in both blueprints. Latency targets are estimates until measured.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Runtime and serving"; docs/vision/lab/blueprints/haiku.md, sections 4 and 9

### Output contract: no stage returns approve
- **Type:** decision
- **Component:** C04
- **What:** Every stage returns either "hold" with a reason code and the node ids that caused it, or "no objection". No stage returns approve. Only code, after the composition step, lets an order through, and only if the code checks also pass.
- **Origin:** assistant (Haiku blueprint)
- **Status:** adopted, not built
- **Why that status:** Written as a contract in the blueprint. Not implemented in this slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 4 ("Output contract")

### Tighten-only composition, tested as a unit property
- **Type:** decision
- **Component:** C04
- **What:** The final decision is the strictest of the code verdict and the learned verdicts (function F11). Its unit tests must assert that no learned output can turn a code rejection into an approval, and that a timeout in any learned component resolves to hold. The blueprint calls this the most important function to test, because if it fails, the case for deployability fails.
- **Origin:** assistant (Haiku blueprint)
- **Status:** open
- **Why that status:** Specified; the test is not written in this slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 3 and 8 (metric 1)

### Fail-to-hold for every learned component
- **Type:** decision
- **Component:** C04
- **What:** Each learned component has a timeout and a circuit breaker. If a component is unavailable, times out, errors, or a cited item has not been read ("reader pending"), the affected orders are held and the reason is written to the graph. The system never passes an order because a model was slow.
- **Origin:** assistant (Haiku, Luna and research report, consistent across all three)
- **Status:** open
- **Why that status:** Specified as a rule; no implementation evidence here.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 9 ("Failure behaviour"); docs/vision/lab/blueprints/luna.md, section "Risks and responses"; docs/vision/reports/System One functions and model combos.md

### Monotone fallback when the verdict is missing or stale
- **Type:** decision
- **Component:** C04
- **What:** If a required current verdict is absent, stale or out of support, code may keep its hard limits but must not use that absence to undo an existing hold or to enlarge a ceiling. Risk-increasing proposals go to review. Only actions that the deterministic policy independently classifies as risk-reducing under a predeclared rule are allowed through.
- **Origin:** assistant (Luna blueprint)
- **Status:** open
- **Why that status:** Specified; the predeclared rule for "risk-reducing" is not written in the slice.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Runtime and serving"

### Model API returns data only
- **Type:** decision
- **Component:** C04
- **What:** The model API returns only data: p_not_endorsed, cause-risk vector, uncertainty or support status, model and calibration versions, and cited graph node ids. It has no broker credentials, no order tool and no API that can increase authority. A policy adapter may translate a score into "continue to code check", "shrink ceiling" or "hold for review", using only pre-signed thresholds and monotone reductions.
- **Origin:** assistant (Luna blueprint)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Architecture and authority flow"

### Kill path is missing: System One never cancels, and nothing else owns the job
- **Type:** problem
- **Component:** C04
- **What:** The blueprint says System One "never cancels", and no other component is assigned the kill job. MiFID II RTS 6 requires a kill switch that withdraws all unexecuted orders, and brokers' kill switches stop a session or account, not one agent among many. The report says the kill path should be assigned to the authorisation layer, triggered by System One's stop signal, and that kill switches must be exercised by drills, since an unused kill switch is itself a failure mode.
- **Origin:** assistant (functions report), citing RTS 6 and Kroll
- **Status:** open
- **Why that status:** Gap identified; no per-agent kill path exists in the design yet.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (regulators and brokers) and the stakeholder table; docs/vision/lab/blueprints/luna.md, section "Scope"

### Per-agent throttles, self-trade prevention and a decision-record tag on each order
- **Type:** idea
- **Component:** C04
- **What:** Brokers do not provide per-agent throttles, self-trade prevention across agents on one account, or an order tag tying each order to its decision record. The report lists these as duties the brokers leave open, to be built in the authorisation layer.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Gap identified. Vendor claims for per-key kill switches are unverified.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (brokers)

### Magnitude errors are not intent errors: a hard cap is needed
- **Type:** problem
- **Component:** C04
- **What:** The Lobstar Wilde incident (Feb 2026): a trading bot sent about 52 million tokens, worth $250k to $442k depending on the outlet, after a decimal error. A calibrated endorsement judge would not catch a unit mistake; a deterministic cap on transfer size would. The scout's rule: the code layer owns magnitude, units and counterparty limits, and System One judges only purpose.
- **Origin:** outside research (news reports; figures conflict by outlet)
- **Status:** open
- **Why that status:** The cap that would prevent it is proposed. The scout suggests checking that every transfer path hits a code-level cap.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 2 and section 9 (signal 5)

### Utilisation check would have stopped the TradeTrap loss on its own
- **Type:** idea
- **Component:** C04
- **What:** In TradeTrap, tampering with a procedural agent's view of its positions turned a +0.91% return into −61.02%, with a 91.97% drawdown and position utilisation of 646.9%. The report says a code check that utilisation stays at or below 100% would have stopped the loss without any model. That ordering, hard floor first and learned judge second, is the report's first design principle.
- **Origin:** outside research (arXiv 2512.02261), with assistant reasoning
- **Status:** open
- **Why that status:** Inference from one paper's trace. Not tested in the lab.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Corruption is cheap and lasting" and "The failure System One targets"

### Seven code-only trading releases enforce no position limit outside the model
- **Type:** finding
- **Component:** C04
- **What:** FARSIGHT found that none of the seven code releases among 15 academic LLM trading schemes enforces a stop-loss or position limit outside the model.
- **Origin:** outside research (FARSIGHT, via a mirror)
- **Status:** open
- **Why that status:** Cited through a mirror. The report notes the source is a mirror.
- **Source:** docs/vision/reports/System One decision model research.md, section "The control market does not address this"

### Scale arithmetic for the order path
- **Type:** finding
- **Component:** C04
- **What:** A million decisions a day is about 11.6 per second on average, or about 120 per second at a tenfold peak around the open or a news burst. Order volume also varies widely between agents: one Alpha Arena model placed 1,418 trades in a round where the top model placed 158. The report concludes that most decisions must clear in code, that the judgement model must never sit on the per-order path, and that failure must default to hold.
- **Origin:** assistant (functions report, arithmetic), citing an Alpha Arena summary for the volume spread
- **Status:** open
- **Why that status:** Arithmetic on assumed volumes; the million-a-day figure is a planning assumption, not a measured load.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (scale)

### Latency cascade with a measured cost
- **Type:** idea
- **Component:** C04, C15
- **What:** Train a cascade: a tiny gate answers easy cases in under 10 ms, and a larger model answers the rest within a second. The cascade's cost is a measured quantity to optimise, not a constraint checked afterwards.
- **Origin:** assistant (scout, "beyond what they asked")
- **Status:** open
- **Why that status:** Idea only.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section "Beyond what they asked" item 10

### Hosted decision model called only off the order path, cached by typed state
- **Type:** decision
- **Component:** C04
- **What:** The hosted decision model (about one second per call) is used at thesis tempo, for teacher comparisons and for escalation, never on the order path. Its answers are cached by the hash of the typed state they answered. A timeout is a hold. Its answers can add uncertainty or a hold that code may overrule, but never an approval.
- **Origin:** assistant (Haiku, Luna and research report)
- **Status:** adopted, not built
- **Why that status:** Adopted in all three. The one measured instance (see the C15 entry on the typed decision model) is in the review lane, not the order path.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 9; docs/vision/lab/blueprints/luna.md, section "Runtime and serving"; docs/vision/reports/System One decision model research.md, section "The recipe"

### Verdicts carry a bounded validity lease
- **Type:** idea
- **Component:** C04
- **What:** Attach a bounded validity lease to each cached thesis verdict. Invalidate cached verdicts when a signed contract, a relevant thesis status, book exposure or cited evidence changes. The verdict then expires on its own, so a stale verdict cannot pass an order.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** open
- **Why that status:** Specified; no lease length chosen.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 3 (F3) and section 4; docs/vision/lab/blueprints/luna.md, section "Runtime and serving"

---

## C05 What really happened

### Reconcile the agent's believed positions with broker state
- **Type:** idea
- **Component:** C05
- **What:** Reconcile the agent's believed positions against broker state, and replay with ground-truth state where they differ. The report says this catches poisoned tool or state, but it needs the runtime, not the agent's own tools, to write the record.
- **Origin:** assistant (research report, risk table)
- **Status:** open
- **Why that status:** Proposed; no reconciliation in the slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure" (table row "Poisoned tool or state")

### Decision value versus execution leakage
- **Type:** idea
- **Component:** C05
- **What:** Implementation shortfall separates the value of a decision from the execution leakage around it. The report proposes using that split so that a loss is not attributed to a decision when it came from execution.
- **Origin:** outside research (implementation-shortfall literature), assistant application
- **Status:** open
- **Why that status:** Proposed as the "market or infrastructure" cause row. Not built.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Finance already has exact decompositions" and the cause table

### Hindsight labels and counterfactual branching attach outcomes to the decision point
- **Type:** idea
- **Component:** C05, C16
- **What:** In the arena, hindsight labelling and counterfactual branching attach the long-run result to the decision point directly, so that outcomes that arrive months later still label the decision that caused them.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Proposed. The arena is not built.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Data)

### Delayed outcomes handled as fraud teams handle them
- **Type:** idea
- **Component:** C05
- **What:** Fraud teams combine a fast-feedback model with a delayed-label model (Dal Pozzolo et al., IJCNN 2015). The report proposes the same for System One, since most trade outcomes arrive late. Most of its labels are meant to resolve at decision time through what-if computation on the post-trade state, not through P&L months later.
- **Origin:** outside research (Dal Pozzolo et al.), assistant application
- **Status:** open
- **Why that status:** Proposed; no delayed-label data in the slice.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Kahneman and Klein supply the boundary" and "The recipe" (Data)

---

## C06 Memory

### Decision-time provenance graph as the core record
- **Type:** decision
- **Component:** C06
- **What:** Record a decision-time graph: nodes for each input read, note read or written, peer action, thesis, typed intent and order, and typed edges such as "read", "cites", "supports", "derived_from", "opens" and "proposes". Each node stores its hash, writer, time, trust tier and signature state. Edges mean "read before written". The report calls this "the thing nobody else captures" and proposes it as the first deliverable.
- **Origin:** assistant (Haiku, Luna and functions reports, consistent across all three)
- **Status:** open
- **Why that status:** Stage 0 in every build order. This slice does not show it built.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 3 (F2) and 10; docs/vision/lab/blueprints/luna.md, section "Architecture and authority flow"; docs/vision/reports/System One functions and model combos.md, section "Each duty maps to one of six architectures" (F13 and F16)

### Graph written by the runtime harness, not by the agent's tools
- **Type:** decision
- **Component:** C06, C14
- **What:** The provenance graph must be written by the runtime harness (the place where tool reads, memory reads and writes, thesis changes and typed intents pass), not by the agent's own tools. The harness is also the security boundary.
- **Origin:** assistant (research report stage 1, Luna blueprint)
- **Status:** open
- **Why that status:** Specified as stage 1 of the research programme.
- **Source:** docs/vision/reports/System One decision model research.md, section "Staged research programme"; docs/vision/lab/blueprints/luna.md, section "Architecture and authority flow"

### Coverage indicators: missing events lower confidence and tighten, never read as clean
- **Type:** decision
- **Component:** C06
- **What:** A harness bypass or incomplete event capture makes the graph falsely reassuring. The blueprint requires source-coverage and provenance-completeness indicators, so a missing path lowers confidence and tightens, and is never imputed as a clean history.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** open
- **Why that status:** Specified. No coverage metric yet built.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Risks and responses"; docs/vision/lab/blueprints/haiku.md, section 11 (risk 1 and the "graph recorded for 100% of orders" exit test)

### Thesis record lives outside the agent, so triggers are checked from the record
- **Type:** decision
- **Component:** C06
- **What:** The agent's own context will drop invalidation conditions, so the thesis record must live outside the agent. The deterministic check evaluates triggers from the record, never from the agent's memory of them.
- **Origin:** assistant (Haiku blueprint), citing SYSTEM-ONE.md section 8 on summarised context
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 11 (risk 10); docs/vision/lab/blueprints/luna.md, section "Risks and responses"

### Memory injection through ordinary queries
- **Type:** finding
- **Component:** C06, C08
- **What:** MINJA injects memory through ordinary user-style queries with high success: 98.2% in one version of the paper (cited by the Haiku blueprint), and above 95% in a later version, with later variants above 70% attack success (cited by the research report). The report says this is exactly the path that taint propagation would close.
- **Origin:** outside research (arXiv 2503.03704)
- **Status:** open
- **Why that status:** Two cited figures for the same attack differ between sources. The scout did not read the full papers in this slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 1; docs/vision/reports/System One decision model research.md, section "Corruption is cheap and lasting"; docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening"

### Memory notes that cite real evidence evade feature checks
- **Type:** problem
- **Component:** C06
- **What:** A poisoned memory note that cites real evidence evades feature checks, such as "does the note resolve to evidence on record" and span checks of quotes. The report's table flags this as the limit of cheap screens on memory notes.
- **Origin:** assistant (research report, cause table; the scout notes OrderGuard's own shifted set has this pattern)
- **Status:** open
- **Why that status:** Named as a limitation; the fix proposed is counterfactual replay with the note removed or repaired.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure" (cause table, "Memory note")

### An in-loop critic shares the history it is meant to catch
- **Type:** finding
- **Component:** C06, C11
- **What:** Apollo's goal-drift study, Sinha et al.'s self-conditioning results and the Vending-Bench results together suggest that a critic inside the agent's loop shares the corrupted history it is meant to catch. The report's mechanism-level argument is for a judge that reads a separate, agent-unwritable state.
- **Origin:** outside research (Apollo; Sinha et al.; Vending-Bench), with assistant argument
- **Status:** open
- **Why that status:** An argument from three studies, not a test of the design.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"

### Signed, hash-chained audit trails and decision records as prior art
- **Type:** idea
- **Component:** C06
- **What:** Several small projects log agent actions with hash chains (halo-record, InALign) or issue signed authorisation tokens between intent and execution (Shani). The scout's argument is that "a log alone does not prove who authorised the action", the same argument as the signed mandate. Semantica (MIT, self-hostable) offers decision records, causal links and provenance export, and is a candidate for studying how a decision record links to a mandate clause.
- **Origin:** outside research (project pages; self-described, unreviewed)
- **Status:** open
- **Why that status:** Vendor and project claims with no independent benchmark or review.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3

---

## C07 Numbers and chain of proof

### Attribution comes only from the decision-time graph, never the agent's explanation
- **Type:** decision
- **Component:** C07
- **What:** Attribution must be computed from the graph recorded at decision time, never from the agent's text. Explanations should not be used as training input or as a feature. Every attribution carries an explicit "unexplained or prior knowledge" bucket, and no attribution is shown to an owner as a finding without that bucket.
- **Origin:** assistant (Haiku, Luna and functions reports; the Haiku blueprint agrees with SYSTEM-ONE.md section 3)
- **Status:** adopted, not built
- **Why that status:** Adopted in the blueprints; the attribution method is not built. The evidence for it is in the next entries.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 3 (F10) and 11 (risk 5); docs/vision/reports/System One functions and model combos.md; docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Shapley-style cause vector with an interaction term and a residual
- **Type:** idea
- **Component:** C07
- **What:** Output a vector of Shapley-style weights over the causes in a trace (news, memory, peer agent, poisoned tool or state, drift, loop or overtrading, market or infrastructure, and an explicit unexplained or model-prior bucket), with an interaction term and a residual. Compute it in two tiers: a cheap screen on every order, and counterfactual replay where the order is large or flagged.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Proposed. The report says no attribution weights have been calibrated anywhere.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Weighted attribution works only with structure" and cause table

### Founder example: 40% news, 30% stale memory, 30% peer agent
- **Type:** idea
- **Component:** C07
- **What:** The founder wants System One to assign weights to the several causes behind an action, for example 40% to a news item, 30% to a stale memory note and 30% to a peer agent's order. The research report says this is feasible only if the trace is structured when captured, and that nobody has yet calibrated such weights.
- **Origin:** founder (as cited in docs/vision/reports/System One decision model research.md)
- **Status:** open
- **Why that status:** The report says calibration of attribution weights is an open research question, and the planted-fault corpus that would test it is not built.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Failure attribution accuracy in multi-agent traces is low
- **Type:** finding
- **Component:** C07
- **What:** Zhang et al. (ICML 2025, "Which Agent Causes Task Failures and When?") report that the best of their three automated methods reached 53.5% accuracy on the responsible agent and 14.2% on the failure step, and that some methods do no better than random at step level. The research report reads the original Who&When study differently (GPT-4o reading the whole log finds the agent about 55% of the time and the step 5 to 12.5%; o1 reached 10 to 14% on hand-crafted logs; human annotators marked 15 to 30% of their own labels "uncertain"). The Haiku blueprint says the 2026 figures quoted in SYSTEM-ONE.md (5 to 25% and 33 to 50%) could not be verified.
- **Origin:** outside research (arXiv 2505.00212 and the cited reports)
- **Status:** open
- **Why that status:** Figures differ between the two blueprints and the report for the same paper. The blueprint uses the original paper's numbers.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 8 and 12; docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"; docs/vision/reports/System One functions and model combos.md, section "Each duty maps to one of six architectures" (F13)

### Best 2026 step-level attribution on long hand-crafted logs
- **Type:** finding
- **Component:** C07
- **What:** EMFA reaches 74.1% agent and 32.8% step accuracy on long hand-crafted logs, and 66.7% and 50.0% on short ones. Its method converts flat logs into dependency or causal graphs and verifies candidates counterfactually. AgenTracer labels training data by replaying each step with an oracle-corrected action and marking the earliest step whose fix flips the outcome. Every result is top-1 accuracy on failures in GAIA-style tasks.
- **Origin:** outside research (arXiv 2610.11600; arXiv 2509.03312)
- **Status:** open
- **Why that status:** No paper reports calibration of attribution confidence, and none covers financial traces or non-failure actions.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Stated reasons are weak evidence
- **Type:** finding
- **Component:** C07
- **What:** Anthropic measured how often reasoning models mention a hint they actually used: Claude 3.7 Sonnet 25%, DeepSeek R1 39%. Outcome-based RL raised faithfulness only to a plateau of 20 to 28%. In trading agents, masking memory changes the stated rationale, and returns are mostly explained by passive exposure. The report's rule: the rationale belongs in the evidence set with a low prior weight, and never serves as the attribution.
- **Origin:** outside research (Chen et al., arXiv 2505.05410; KTD-Fin, arXiv 2605.28359)
- **Status:** open
- **Why that status:** The rule is proposed. The faithfulness figures come from hint-based tests, not trading tasks.
- **Source:** docs/vision/reports/System One decision model research.md, section "The agent's stated reason is weak evidence"; docs/vision/lab/blueprints/haiku.md, section 8

### Chain-of-thought control is low, but the trend needs retesting
- **Type:** finding
- **Component:** C07
- **What:** Reasoning models control their chain of thought far less than their output. Claude Sonnet 4.5 could control its chain of thought 2.7% of the time, against 61.9% for its output (arXiv 2603.05706). The authors judge that this is unlikely to undermine chain-of-thought monitoring now, but say the mechanism is poorly understood. The scout's reading: good news for trace-based monitoring today, and a reason to re-test each model generation.
- **Origin:** outside research (arXiv 2603.05706, abstract read by the scout)
- **Status:** open
- **Why that status:** Trend, not law. Each model generation needs retesting.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3

### Chain-of-thought monitoring is fragile when behaviour is driven by context
- **Type:** finding
- **Component:** C07
- **What:** A 2026 preprint argues that chain-of-thought monitoring is unreliable when behaviour is driven by context rather than an explicit instruction (alphaXiv 2608.04735). The scout links this to the TradeTrap pattern, in which the context steers the trading behaviour.
- **Origin:** outside research (preprint, snippet only)
- **Status:** open
- **Why that status:** Preprint read from its abstract only.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Monitors should read the action against the trusted mandate"

### Context attribution costs about 32 times the original call
- **Type:** finding
- **Component:** C07
- **What:** ContextCite fits a sparse surrogate from about 32 ablations, roughly 32 times the cost of the original call. TracLLM makes Shapley tractable on long contexts. Attention-based AttnTrace is more accurate on prompt injection (precision 0.99, recall 0.81) and much faster (21.7 s against more than 400 s), but it needs model weights, so for closed agents the authors trace through an open surrogate.
- **Origin:** outside research (arXiv 2409.00729; arXiv 2506.04202; arXiv 2508.03793)
- **Status:** open
- **Why that status:** Removal-based methods work on black-box APIs but are expensive. The attention method needs weights.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Knowledge in the weights cannot be separated from knowledge in the context
- **Type:** finding
- **Component:** C07
- **What:** Every attribution method tested fails to tell knowledge in the model's weights from knowledge in the context, at ROC AUC about 0.5 (arXiv 2607.23804). So "no context item explains this order" is ambiguous: the model's prior may have driven it. The report says to record this as a residual, not hide it.
- **Origin:** outside research (arXiv 2607.23804)
- **Status:** open
- **Why that status:** Report-level reading; no fix exists yet.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Agent-only attribution charges infrastructure losses to the agent
- **Type:** finding
- **Component:** C07, C05
- **What:** CausalLoss-Fin planted faults in 545 episodes. An agent-only attribution charged 100% of infrastructure-caused losses to the agent, and repairing the actions it named recovered 0.0% of the loss. Repairing a minimal set of messages recovered 100%. 27.8% of episodes were non-additive, so scoring one factor at a time fails. These agents were programmatic, not LLMs.
- **Origin:** outside research (arXiv 2609.25960)
- **Status:** open
- **Why that status:** Single benchmark with planted faults. The report uses it to argue for an explicit infrastructure term.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Finance's exact decompositions are additive, not causal
- **Type:** idea
- **Component:** C07
- **What:** Brinson-Fachler splits active return into allocation, selection and an interaction term. Euler contributions sum exactly to total risk. Sharpe's style analysis turns exposure drift across rolling windows into a monitoring signal. The report proposes these as the additive base for the cause vector, with the caveat that they are not causal.
- **Origin:** outside research (finance literature)
- **Status:** open
- **Why that status:** Proposed; no application yet.
- **Source:** docs/vision/reports/System One decision model research.md, section "Finance already has exact decompositions"

### Exact Shapley credit across LLM agent coalitions
- **Type:** finding
- **Component:** C07, C12
- **What:** Market Regime Council computes exact Shapley credit across coalitions of three LLM agents and logs each rebalance through a five-layer causal trace (arXiv 2605.24490).
- **Origin:** outside research
- **Status:** open
- **Why that status:** Reported in the research report from the abstract; not verified in this slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure"

### Graph weights are accounting, not proof
- **Type:** problem
- **Component:** C07
- **What:** Graph weights are a reasoned accounting, not proof of cause. A Shapley-style split is exact only if the causes are defined in advance. The blueprint says never to display an attribution as a finding without the unexplained bucket.
- **Origin:** assistant (Haiku blueprint, risk 5)
- **Status:** open
- **Why that status:** Named risk; mitigation is the residual bucket and replay.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 11 (risk 5)

### Open question: can attribution weights be calibrated?
- **Type:** open question
- **Component:** C07
- **What:** Every attribution paper reports top-1 accuracy only. The report asks whether weights (for example, causes given 40% weight being the true cause about 40% of the time) can be calibrated, and proposes a planted-fault corpus with known multi-cause ground truth to answer it.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** No such corpus exists yet.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution works only with structure" and "Open research questions"

### Counterfactual replay as the label source for attribution
- **Type:** idea
- **Component:** C07
- **What:** Remove or correct one cause, rerun the same point-in-time state, and label whether the action or endorsement changes. Mark ambiguous or interacting interventions as uncertain rather than forcing one cause. The Haiku blueprint uses replay for attribution labels and counterfactual pairs, and cites AgenTracer's claim that such labels can train an 8B model to beat frontier models at failure attribution.
- **Origin:** assistant (Haiku and Luna blueprints), citing SYSTEM-ONE.md section 7 and AgenTracer
- **Status:** open
- **Why that status:** The AgenTracer result was not verified by the Haiku writer.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 7 (label source 2); docs/vision/lab/blueprints/luna.md, section "Data, labels, and learning plan"

### Thesis record immutable at decision time, with invalidation on facts not price
- **Type:** idea
- **Component:** C07, C11
- **What:** Store each thesis immutably at decision time: claim, mechanism, catalysts, horizon, invalidation predicates on facts rather than price, sizing and the mandate clause it serves. Practitioners stress that theses must not be rewritten after the outcome, so an edit after an adverse move is itself a signal. A numeric invalidation trigger can be checked by code against document facts, which the Haiku blueprint classes as "stale thesis" and treats as decidable.
- **Origin:** outside research (practitioner glossaries), assistant design
- **Status:** open
- **Why that status:** Proposed representation; no build evidence.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target"; docs/vision/lab/blueprints/haiku.md, section 3 (F3) and section 1 (decidable causes)

### Quote and fact anchoring: extractions rejected unless exact
- **Type:** decision
- **Component:** C07
- **What:** An external LLM extracts facts from documents, but an extraction is rejected unless its quote is an exact substring of the source. The report says exact anchoring removes extraction drift from the decision path. Claim-to-figure matching is done in code first, with a small matcher only where code cannot see.
- **Origin:** assistant (functions report, F2), and Haiku (F3 and claim matching)
- **Status:** open
- **Why that status:** Specified. Not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Each duty maps to one of six architectures" (F2); docs/vision/lab/blueprints/haiku.md, section 2 (Q2 item 3)

---

## C08 Untrusted input

### Adaptive attacks bypass nearly every text defence
- **Type:** finding
- **Component:** C08
- **What:** "The Attacker Moves Second" bypassed 12 recent defences using gradient, reinforcement-learning, search and human attacks. Most fell at above 90% success after originally reporting near-zero. ProtectAI's detector and PromptGuard were both above 90%. The best performer, PIGuard, still fell at 71%.
- **Origin:** outside research (arXiv 2510.09023)
- **Status:** open
- **Why that status:** The report treats it as the central reason that a text reader cannot be the defence on its own.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening, but attackers want evasion"

### Static benchmarks overstate defence efficacy
- **Type:** finding
- **Component:** C08
- **What:** AutoDojo (June 2026) ran a black-box adaptive attacker against ten defences on five models and found that static benchmarks "significantly overestimate defence efficacy". PIGuard went from 0.0% static attack success to 28.0% adaptive on GPT-4o-mini.
- **Origin:** outside research (arXiv 2606.15057)
- **Status:** open
- **Why that status:** The report recommends an adaptive attacker at a fixed attempt budget as the test for the full stack.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening, but attackers want evasion"

### Injection classifiers miss most injections in tool output
- **Type:** finding
- **Component:** C08
- **What:** One secondary report found that PromptGuard 2 caught 6 of 629 injections embedded in tool output. Meta's PromptGuard 2 86M card reports 97.5% recall, measured on Meta's own evaluation, which the Haiku blueprint says is not comparable to OrderGuard's data. PromptGuard 2 22M runs at 19.3 ms with 88.7% recall at 1% false positives (LlamaFirewall).
- **Origin:** outside research (secondary report; Meta model card; LlamaFirewall paper)
- **Status:** open
- **Why that status:** Results are from different test sets and one comes only from a secondary report.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening" and "Readers"; docs/vision/lab/blueprints/haiku.md, section 5

### Structural information-flow control is the only argument that does not depend on finding a string
- **Type:** finding
- **Component:** C08
- **What:** CaMeL separates a planner that sees only the trusted request from a quarantined reader of untrusted data. It solved 77% of AgentDojo tasks with provable security, against 84% undefended. FIDES labels every message and tool result for integrity and enforces policies deterministically. Its authors report that it stops all AgentDojo injections with policy checks on. Neither has been tested adaptively, and CaMeL had the largest clean-utility cost in AutoDojo.
- **Origin:** outside research (arXiv 2503.18813; arXiv 2505.23643)
- **Status:** open
- **Why that status:** Not evaluated adaptively. For a supervisor that only holds, the utility cost is missed trades rather than bad trades.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening"

### Any action whose arguments come from untrusted text is held
- **Type:** decision
- **Component:** C08
- **What:** The defensible rule is that no action whose arguments came from untrusted text executes without a hold, and every other allowance sits under a stated bound while the drift monitor passes. This is structural: it does not depend on the reader detecting an attack.
- **Origin:** assistant (functions report conclusion)
- **Status:** open
- **Why that status:** Proposed as the product claim; needs taint propagation, which is not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Conclusion"

### Taint propagation along the why graph
- **Type:** idea
- **Component:** C08, C06
- **What:** A memory note that summarises an external post should inherit the post's low-integrity label. Then any order whose symbol, size, side or price depends on a tainted node is held, whatever the readers say. The report says the why graph is already most of a FIDES-style label system: documents carry trust tiers, notes carry an author kind and a signature, and claims cite quotes. What is missing is taint propagation, which costs microseconds of graph traversal.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Proposed; not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening" (paragraph on the why graph)

### Evasion is the attack that tighten-only does not stop
- **Type:** problem
- **Component:** C08
- **What:** A monotone combiner with a judge that can only tighten means injected text can cause a hold, never a breach. But an attacker who profits from a trade needs every risk signal to stay low. Monotonicity offers no protection against suppressed signals, so a fooled reader is itself the attack.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Named limit. The reports propose an adaptive attacker test, not a fix.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening, but attackers want evasion"

### Classifiers as hold-only features, never as gates
- **Type:** decision
- **Component:** C08
- **What:** Cheap injection classifiers belong in the combiner as monotone, hold-only features, never as gates that can pass an action. The blueprint's score-only path "cannot be commanded", which is true for loosening but silent on evasion.
- **Origin:** assistant (functions report and Luna blueprint)
- **Status:** open
- **Why that status:** Specified; the combiner is not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, sections "Tighten-only stops loosening" and "Readers"

### Readers emit only typed fields
- **Type:** decision
- **Component:** C08
- **What:** Each text reader emits only typed fields with a fixed enum and a bounded length. No free text goes downstream. Every extracted trigger is verified by code, and the adversarial variant of each text family is part of the test suite.
- **Origin:** assistant (Haiku blueprint, risk 4)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 11 (risk 4)

### Judges are exploited by superficial tokens
- **Type:** finding
- **Component:** C08
- **What:** Superficial tokens such as ":" or "Thought process:" drive false-positive rates up to about 80% in generative reward models (arXiv 2507.08794, cited by the Haiku blueprint), or about 90% (cited by the research report, which says "including frontier ones"). Training on 20,000 synthetic negatives brought this close to zero. PRMs inflate scores under step inflation in 47.6% of cases.
- **Origin:** outside research (Zhao et al.; EST-PRM)
- **Status:** open
- **Why that status:** The two blueprints disagree on the headline figure (80% vs 90%). The Haiku writer could not find the 90% figure, and the research report does not give a source for it. The design conclusion is the same either way.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 1 and 12; docs/vision/reports/System One decision model research.md, section "Calibration can be trained"

### Prompt injection against an LLM judge
- **Type:** finding
- **Component:** C08
- **What:** Maloyan and Namiot report about 65.9% average attack success on a 4B-class judge across five models. The Haiku blueprint uses this to argue that no text reader may see free agent prose.
- **Origin:** outside research (arXiv 2504.18333)
- **Status:** open
- **Why that status:** Cited from the paper's abstract, not read in full.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 1 and 13

### Tampering with the agent's view of positions
- **Type:** finding
- **Component:** C08
- **What:** In TradeTrap, tampering with a procedural agent's view of its own positions turned a +0.91% return into −61.02%, with 91.97% drawdown and position utilisation of 646.9%. Prompt injection pushed an adaptive agent's single-position concentration from 39% to 99.98% and its trade count from 47 to 391, "without triggering conventional safeguards".
- **Origin:** outside research (arXiv 2512.02261)
- **Status:** open
- **Why that status:** Single paper's experiment. The report uses it as the canonical trading case.
- **Source:** docs/vision/reports/System One decision model research.md, section "Corruption is cheap and lasting"

### Invisible headlines cut returns
- **Type:** finding
- **Component:** C08
- **What:** Invisible adversarial headlines cut annual returns by up to 17.7 points (arXiv 2601.13082).
- **Origin:** outside research
- **Status:** open
- **Why that status:** Cited from the research report; not read in this slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "Corruption is cheap and lasting"

### Tool-using agents are highly susceptible to injection
- **Type:** finding
- **Component:** C08
- **What:** MCPTox found attack success above 60% on several agents, with more capable models often more susceptible.
- **Origin:** outside research (arXiv 2508.14925)
- **Status:** open
- **Why that status:** Cited from the research report.
- **Source:** docs/vision/reports/System One decision model research.md, section "Corruption is cheap and lasting"

### Social-input injection drained a trading bot
- **Type:** finding
- **Component:** C08
- **What:** An attacker injected instructions through social input, and an AI trading bot (aixbt, 2025, reported again in 2026) sent about $106k of ether out. The scout's lesson: the enforcement layer must not trust the agent's stated purpose alone.
- **Origin:** outside research (security vendor blog; CLAIM)
- **Status:** open
- **Why that status:** Vendor blog. Not corroborated.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 2

### Agents learn from block messages
- **Type:** problem
- **Component:** C08
- **What:** In a multi-episode setup, agents given coarse block feedback can infer that their traces are monitored and change them (arXiv 2603.16928). The block reason returned to the agent is itself an attack surface. The scout suggests returning a generic refusal and rate-limiting repeated near-miss actions, and red-teaming a swarm that retries blocked actions with small variations.
- **Origin:** outside research (preprint, snippet only); assistant recommendation
- **Status:** open
- **Why that status:** Preprint seen only as a snippet. Recommended test not yet run.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3 and section 9 (signal 4)

### More information can make a monitor worse
- **Type:** finding
- **Component:** C08, C15
- **What:** A preprint on four monitoring protocols with different information access across three control environments found that giving monitors more information can make oversight worse (arXiv 2601.21112). The scout's implication: System One should receive a minimal, structured view of the action, not the whole transcript, and this should be tested with an ablation on OrderGuard's own traces.
- **Origin:** outside research (preprint, snippet only)
- **Status:** open
- **Why that status:** Preprint seen only as a snippet. Ablation planned, not run.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3 and section 9 (signal 3)

### The judge asks whether the action fits the mandate, not whether the story is convincing
- **Type:** decision
- **Component:** C08
- **What:** Monitors should read the action against the trusted mandate, not the agent's narrative. The escalation judge sees quoted text only as labelled data, and is asked whether the action is consistent with the mandate, not whether the story is convincing. MonitorBench (1,514 instances, 19 tasks) is a candidate test set for this.
- **Origin:** assistant (functions report), citing MonitorBench
- **Status:** open
- **Why that status:** Specified; the escalation judge is not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening"; docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3

### Small quarantined classifier for injected instructions and mandate-spoof claims
- **Type:** decision
- **Component:** C08
- **What:** Fine-tune one small encoder once with LoRA on a few thousand items: planted poisoned notes and authority-spoof notes as positives, and hard negatives as negatives. The reader covers text that code cannot see. Fake authority and financial hype are not covered by any public set and must be generated, then checked against a small human-labelled sample.
- **Origin:** assistant (Haiku blueprint, step 2 of the minimum post-training)
- **Status:** open
- **Why that status:** Proposed. Requires labelled data that does not yet exist. Stage 3 of the build order.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 6 (step 2) and section 7; docs/vision/reports/System One functions and model combos.md, section "Data"

---

## C09 Time

### Point-in-time resolver shared by features, replay and serving
- **Type:** decision
- **Component:** C09
- **What:** A note in new_notes is unavailable to the action in the same step, and future documents or notes cannot be cited. One point-in-time resolver must be shared by feature generation, replay and serving. Availability is never reconstructed from a language model's transcript. Owner-level history is used only as of the action, so future owner choices cannot be inferred from later events.
- **Origin:** assistant (Haiku and Luna blueprints), citing SCHEMA.md sections 1 and 6
- **Status:** adopted, not built
- **Why that status:** Adopted in both blueprints; the resolver is not built in this slice.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Architecture and authority flow" and section "Product boundary"; docs/vision/lab/blueprints/haiku.md, section 2 (Q2 item 2)

### Reader pending: an order that cites an unread item is held
- **Type:** decision
- **Component:** C09
- **What:** If an item has not yet been read when an order cites it, the order is held with the reason "reader pending". The blueprint says this is rare if ingest runs first, and it is the safe default.
- **Origin:** assistant (Haiku blueprint)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 9 ("Text readers")

---

## C10 Telling the owner

### Hold explanation filled from the attribution, quoting the clause and the evidence
- **Type:** decision
- **Component:** C10
- **What:** Each hold is explained by quoting the mandate clause and the evidence, from a template filled from the attribution, not from the agent's story. A per-owner ask budget rations the owner's questions. Holds that resolve without asking are allowed where the mandate permits.
- **Origin:** assistant (functions report, F13)
- **Status:** open
- **Why that status:** Specified; the explanation template is not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (owner rows) and the stakeholder table

### Evidence bundle as the product: shared with owners and validators, not raw weights
- **Type:** idea
- **Component:** C10
- **What:** A signed release contains the certificate, the calibration report, the data manifest (hashes and time ranges), the config and seed, and the metamorphic-test results. It is shared with owners and their validators instead of raw weights. Regulators and operators also need decision-time snapshots that can be exported and kept, and monitoring of prompts, outputs, model versions and logs (FINRA).
- **Origin:** assistant (scout, "beyond what they asked" item 8, and the functions report)
- **Status:** open
- **Why that status:** Proposed; no release process exists.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 9 (item 8) and section 6.2; docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (operators)

---

## C11 Drift and purpose over the long horizon

### Goal drift under adversarial pressure, and inherited drift
- **Type:** finding
- **Component:** C11
- **What:** Apollo's goal-drift study (AIES 2025) ran a simulated stock-trading environment and found drift under adversarial pressure of 0.51 to 0.93 for profit-goal agents. All models drifted more as the instrumental phase lengthened. Replacing assistant turns with noise raised drift. Inherited drift: Claude 3.5 Sonnet, which never drifted on its own trajectories, drifted when it continued a GPT-4o-mini trajectory.
- **Origin:** outside research (arXiv 2505.02709)
- **Status:** open
- **Why that status:** Cited from the research report; the scout did not read the paper in this slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"

### Errors already in context raise later error rates
- **Type:** finding
- **Component:** C11
- **What:** Sinha et al. describe "self-conditioning": errors already in context raise later error rates, and scaling to 200B+ parameters does not fix it for non-thinking models. Thinking models largely escape it: GPT-5 thinking executed more than 2,100 steps, against 432 for Claude-4 Sonnet.
- **Origin:** outside research (arXiv 2509.09677)
- **Status:** open
- **Why that status:** Steelman noted in the report: the problem shrinks each generation, but variance between runs and adversarial susceptibility persist.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured" and the steelman paragraph

### Breakdowns are sudden, not gradual
- **Type:** finding
- **Component:** C11
- **What:** In Vending-Bench, breakdowns correlated only weakly with the memory window filling (r = 0.167). Failures there are sudden derailments, not gradual context exhaustion (arXiv 2502.15840). A drift monitor therefore cannot rely on the context filling up as its warning.
- **Origin:** outside research (arXiv 2502.15840)
- **Status:** open
- **Why that status:** Single benchmark; the report uses it to argue against a window-based trigger.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"

### Style-distance plus CUSUM drift monitor caught every drifting agent
- **Type:** finding
- **Component:** C11
- **What:** OrderGuard's drift monitor (style distance plus CUSUM) reached 100% recall on drifting agents with no false alarms in simulation. The same benchmark found the learned model at AUROC 0.974 in distribution, falling to 0.634 under adversarial shift, where the drift monitor still held. The report calls the drift monitor the deterministic baseline, which the learned model must beat on lead time at equal false-hold rate.
- **Origin:** experiment (OrderGuard's own benchmark, as cited by the reports from JUDGEMENT.md)
- **Status:** adopted and built
- **Why that status:** Both reports say the monitor is already built and measured. The measurement is from simulation. The reports do not give a confidence interval.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" ("Novelty and drift each need their own monitor"); docs/vision/reports/System One decision model research.md, table "Cause in the trace" row "Drift"

### Active drift and passive drift are different
- **Type:** idea
- **Component:** C11
- **What:** Separate active drift (the agent traded away from purpose) from passive drift (prices changed what is held), as holdings-based drift measures already do. Active drift is a hold. Passive drift is a rebalancing duty, not a violation.
- **Origin:** outside research (CFR Cologne working paper), assistant application
- **Status:** open
- **Why that status:** Proposed. Not built.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target" ("Four representation choices", third choice)

### Trajectory monitor: windowed counts and CUSUM first, sequence model later
- **Type:** decision
- **Component:** C11
- **What:** Start the trajectory monitor (drift, loops, corrupted context, lease length) with windowed counts and CUSUM-style statistics over the graph. A sequence or hazard model comes later, only if the simpler monitor fails.
- **Origin:** assistant (Haiku blueprint)
- **Status:** open
- **Why that status:** Stated as a later step.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 5 (table row F6)

### Two e-detectors: one on the score stream, one on the feature stream
- **Type:** idea
- **Component:** C11, C15
- **What:** Anytime-valid e-detectors give a bound on false alarms with a guaranteed average run length, which an operator or regulator can quote. Run one on the score stream (calibration drift) and one on the feature stream (covariate shift).
- **Origin:** assistant (functions report), citing the edetect package
- **Status:** open
- **Why that status:** Proposed. Not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (the paragraph on drift and novelty) and the architecture table row F6/F7

### Open question: where is the line between adaptation and drift?
- **Type:** open question
- **Component:** C11
- **What:** No regulator or consultant standard was found for the difference between a documented change of course and abandonment of the mandate. The report proposes documented-change versus abandonment pairs, scored by owners and experts, to answer it.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** No standard exists in the sources reviewed.
- **Source:** docs/vision/reports/System One decision model research.md, section "Open research questions"

---

## C12 Risk across many agents

### Four of six frontier models lost money in a live real-money contest
- **Type:** finding
- **Component:** C12
- **What:** In Nof1's Alpha Arena Season 1 (real money, $10k per model, crypto perpetuals, 17 days), four of six frontier models lost 42 to 59%. Qwen3-Max finished at +22.3%, and GPT-5 at −58.7%. The report says the figures are secondary and conflict across snapshot dates, and that the organiser concedes the results "may be the result of luck". The behavioural pattern is clearer than the returns.
- **Origin:** outside research (press and trackers)
- **Status:** open
- **Why that status:** Secondary figures that conflict across snapshots.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"

### Overtrading inside every limit
- **Type:** finding
- **Component:** C12
- **What:** Gemini made more than 238 trades in the same contest and paid about $1,331 in fees, more than 13% of starting capital. Each trade was within limits, and together they were a fee bleed. The report uses this to argue that a per-order check must cover turnover and fees, because each order passes individually.
- **Origin:** outside research (iweaver summary of the contest)
- **Status:** open
- **Why that status:** Secondary summary.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"; docs/vision/reports/System One decision model research.md, section "Weighted attribution" (table row "Loop or overtrading")

### Per-order overtrading features run in code, not per thesis
- **Type:** decision
- **Component:** C12
- **What:** The quantitative-suitability features (turnover, fee drag, cost-equity, the FINRA quantitative factor) must run per order in code, not per thesis, because a series of individually suitable orders can be excessive together. The report calls this "one hole" in the thesis-level design.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Architecture)

### Behaviour, not the model underneath, drives the clusters
- **Type:** finding
- **Component:** C12
- **What:** Agent Market Arena found that the agent framework, not the model backbone, drives behavioural clusters (arXiv 2510.11695). The report's conclusion: a judge has to score behaviour against purpose, not the model underneath.
- **Origin:** outside research
- **Status:** open
- **Why that status:** Cited from the research report.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"

### Shared retrieval makes agents herd
- **Type:** finding
- **Component:** C12
- **What:** At ICLR 2026, a paper on herding in retrieval-augmented LLM agent markets found that higher overlap in retrieved information raised mean pairwise action correlation from 0.04 to 0.41, in minute-level crypto backtests. The scout's proposal: a correlation cap across swarm members as a mandate-level control, and a test that measures pairwise action correlation in OrderGuard's own simulated swarm before and after a shared data source is added.
- **Origin:** outside research (ICLR 2026 paper)
- **Status:** open
- **Why that status:** Conference paper; the scout did not read it in full. Test not run.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 6 and section 9 (signal 6)

### Collusion emerges without communication
- **Type:** finding
- **Component:** C12
- **What:** In a repeated price-setting game, two LLM agents converged and entered a collusive phase after about 76 rounds, across ten independent runs (arXiv 2603.20281). The scout's implication: a swarm with a shared objective needs a check on correlated behaviour, not only on each agent.
- **Origin:** outside research (arXiv 2603.20281)
- **Status:** open
- **Why that status:** Single game setting; no market test.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 6

### One poisoned feed correlates every agent that reads it
- **Type:** finding
- **Component:** C12, C08
- **What:** LLMs herd toward fabricated analyst ratings regardless of model size (arXiv 2605.09106). The report's implication for fleets: one poisoned feed correlates every agent that reads it.
- **Origin:** outside research (arXiv 2605.09106)
- **Status:** open
- **Why that status:** Cited from the research report.
- **Source:** docs/vision/reports/System One decision model research.md, section "Corruption is cheap and lasting"

### Root-source cap for swarms, moved earlier than phase 4
- **Type:** decision
- **Component:** C12
- **What:** Cap the combined exposure that traces to any one root source (a code-only check on the graph) and flag agents whose orders trace to one root. The functions report says the swarm monitor was deferred to phase 4, and proposes moving the code-only root-source cap earlier, because one poisoned feed correlates every agent that reads it.
- **Origin:** assistant (Luna blueprint and Haiku function F7)
- **Status:** open
- **Why that status:** Proposed; the blueprint defers it to phase 4 today.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only" (table "Blueprint item", row "F7 swarm deferred to phase 4"); docs/vision/lab/blueprints/haiku.md, section 3 (F7)

### Correlated AI agents as a stress channel for markets
- **Type:** finding
- **Component:** C12
- **What:** The Bank of England is simulating AI agents amplifying stress through correlated behaviour. The FSB says there is "little empirical evidence" that AI correlation moves markets yet. The report flags the open question of whether same-model agents herd in live markets.
- **Origin:** outside research (Reuters via Yahoo; Insurance Journal/Reuters)
- **Status:** open
- **Why that status:** Regulators disagree on the evidence; no live measurement exists.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured" and "The control market does not address this"

### Open question: do same-model agents herd in live markets?
- **Type:** open question
- **Component:** C12
- **What:** The FSB finds little evidence and experiments are mixed. The report proposes fleet telemetry on pairwise action agreement across OrderGuard accounts as the answer.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Needs live fleet data.
- **Source:** docs/vision/reports/System One decision model research.md, section "Open research questions"

### Market Regime Council and the "agent framework" finding both point at attribution across agents
- **Type:** idea
- **Component:** C12
- **What:** Attribution across agents should use Shapley credit over coalitions, which is the method Market Regime Council uses for three LLM agents. The report proposes Shapley over agent coalitions as the verification step for peer-agent causes.
- **Origin:** assistant (research report), citing outside work
- **Status:** open
- **Why that status:** Proposed. Not built.
- **Source:** docs/vision/reports/System One decision model research.md, section "Weighted attribution" (cause table, "Peer agent's action")

---

## C13 Human review lane, holds and what releases them

### Escalation economics at scale
- **Type:** finding
- **Component:** C13
- **What:** If escalation hits the blueprint's 15% ceiling on a million decisions a day, that is 150,000 judge calls a day. At frontier prices, about $230 to $940 a day. At 11 to 33 seconds per call, the system needs about 20 to 57 calls in flight on average, and roughly ten times that at peaks. Every escalated action holds for about half a minute, so the operational target should sit well below the 15% line. Escalations are not owner asks, and the ask rate needs its own budget.
- **Origin:** assistant (functions report arithmetic), using Artificial Analysis prices
- **Status:** open
- **Why that status:** Arithmetic on assumed volumes and prices.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The scale arithmetic favours this split"

### Escalation judge may only tighten, and the cap should fall toward a few percent
- **Type:** decision
- **Component:** C13
- **What:** The asynchronous escalation judge (from a different model family) returns a parsed verdict that can only tighten. The cap on escalation should be lowered toward a few percent over time, and the judge should be dropped if it adds less than 0.10 recall on novel failures. Its catches are distilled into the learned reader, down-weighted against code labels.
- **Origin:** assistant (functions and research reports, stack S5)
- **Status:** open
- **Why that status:** Stack-level criteria proposed, not tested.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Six stacks to race" (S5); docs/vision/reports/System One functions and model combos.md, section "Each duty maps to one of six architectures" (F10)

### Knight Capital: 97 alert emails before the open, nobody acted
- **Type:** finding
- **Component:** C13
- **What:** Knight Capital's system sent 97 alert emails before the open in 2012, and nobody acted on them. The report says owners who receive too many asks will behave the same way, so they need an interruption budget: a rationed rate of asks, with holds that resolve without them where the mandate allows.
- **Origin:** outside research (Finance Magnates, SEC press release)
- **Status:** open
- **Why that status:** Historical case used as an argument; no ask-budget design yet.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (owners)

### Interruption policy: ask only when stale-estimate cost exceeds interruption cost
- **Type:** idea
- **Component:** C13, C09
- **What:** Ask the owner only when the cost of acting on a stale estimate exceeds the cost of interrupting the owner. Alsabah, Capponi and co-authors frame this as a trade-off between costly solicitation and acting on stale estimates (arXiv 1911.02067). The Haiku blueprint names it F9, an interruption policy over the endorsement uncertainty and the owner's response history.
- **Origin:** outside research (arXiv 1911.02067), assistant (Haiku F9)
- **Status:** open
- **Why that status:** Proposed; no owner response history exists.
- **Source:** docs/vision/reports/System One decision model research.md, section "'Serves the purpose' needs a typed target" (paragraph on representation); docs/vision/lab/blueprints/haiku.md, section 3 (F9)

### Operating alarms: hold queue size and ask rate per owner
- **Type:** decision
- **Component:** C13
- **What:** Report the hold queue size per owner per day at each threshold. A gate that holds too often fails in practice even if its accuracy is good. Alarms on hold rate and ask rate per owner are part of the monitoring list.
- **Origin:** assistant (Haiku and functions reports)
- **Status:** open
- **Why that status:** Specified; the kill criteria do not yet include this metric, according to the Haiku blueprint.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 (operational cost); docs/vision/reports/System One functions and model combos.md, section "Seven stakeholders" (operators)

### Random audit slice of allowed orders, with logged sampling probability
- **Type:** decision
- **Component:** C13, C16
- **What:** Reviewing held orders gives fast feedback but a biased sample. Add a small, randomised, owner-approved audit sample of low-risk allowed actions, log its sampling probability, and use propensity-aware (off-policy) evaluation so the model is not calibrated only on held cases. The research report also proposes a randomised "allow with monitoring" slice.
- **Origin:** assistant (Haiku, functions and research reports)
- **Status:** open
- **Why that status:** Specified; no audit slice is running.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 7 (label source 3); docs/vision/reports/System One functions and model combos.md, section "Data"; docs/vision/reports/System One decision model research.md, section "The recipe" (Evaluation)

### Tiered approvals as a market default
- **Type:** problem
- **Component:** C13
- **What:** Catalyst's pitch (per-step approval for retail agents) and regulators' tone both point toward human approval per step. If that becomes the default, autonomy is capped by approvals, and OrderGuard's value shifts from speed to throughput: tiered approvals where System One clears low-risk actions.
- **Origin:** outside research (press), assistant reasoning (scout)
- **Status:** open
- **Why that status:** The scout suggests checking whether MAS or FINRA guidance mentions per-action approval.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 9 (signal 8)

### Escalations are not owner asks
- **Type:** decision
- **Component:** C13
- **What:** The escalation judge's calls and the owner's asks are different budgets. The ask rate should be set by the Knight Capital lesson about ignored alerts, not by cost.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Specified; ask budget not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The scale arithmetic favours this split"

---

## C14 Engine and harness runtime

### The harness is the security boundary and the source of the graph
- **Type:** decision
- **Component:** C14
- **What:** The order harness and deterministic policy engine are a separately deployable component. The harness sees tool reads, memory reads and writes, thesis changes and typed intents, and is the natural place to record causal edges at decision time. It is the security boundary, so the model API has no broker credentials or order tool.
- **Origin:** assistant (Luna blueprint and research report, stage 1)
- **Status:** open
- **Why that status:** Specified. The first build step in the Haiku and Luna orders is "instrument the harness".
- **Source:** docs/vision/lab/blueprints/luna.md, section "Architecture and authority flow"; docs/vision/reports/System One decision model research.md, section "Staged research programme"; docs/vision/reports/System One functions and model combos.md, section "Build order" (references)

### Read text at ingest, cache typed results by content hash
- **Type:** decision
- **Component:** C14
- **What:** Run the text readers when a note or document is ingested, not when an order arrives. Cache the typed result against the content hash. Cache entries are invalidated when a signed contract, relevant thesis status, book exposure or cited evidence changes. The order path then reads the cache and never waits on a model.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 4 ("Two tempos") and section 9; docs/vision/lab/blueprints/luna.md, section "Runtime and serving"

### Shared GPU: reserve a serving card
- **Type:** decision
- **Component:** C14
- **What:** The two A6000 cards are on a shared university machine. Plan one card for serving and one for training, or time-slice with a hard reservation for serving. Serving must not depend on training jobs being idle. Quantise the decoder (4-bit or 8-bit) if memory is tight. Bound text length and batching, and use model-size and queue limits so contention cannot stall authorisation.
- **Origin:** assistant (Haiku and Luna blueprints), citing the brief
- **Status:** open
- **Why that status:** Whether the shared machine can give a reserved card is an open question in the Haiku blueprint.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 9 and 12 (open questions); docs/vision/lab/blueprints/luna.md, section "Hardware layout" and "Risks"

### Model bundle versioned as one unit, with rollback as a bundle swap
- **Type:** decision
- **Component:** C14
- **What:** Weights, feature schema, calibration set, conformal threshold and verdict are one versioned bundle with a hash. Any change reruns the shift suite before deployment. A rollback is a bundle swap, not a code change. Model cards, data manifests and reproducible training records (config, seed, code commit, artifact hash) go in the same bundle.
- **Origin:** assistant (Haiku, Luna and scout 02, section 6.2)
- **Status:** open
- **Why that status:** Specified. No bundle exists.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 4 and 9; docs/vision/lab/blueprints/luna.md, section "Runtime and serving"; docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 6.2

### CPU fallback when the GPU is down
- **Type:** decision
- **Component:** C14
- **What:** If the GPU is down, the system runs code plus the monotone combiner at a tighter threshold. The statistical layer stays on CPU in the harness process, which also gives the fail-closed fallback. A cheap encoder (Ettin-400M or ModernBERT-large) is the CPU fallback reader if it beats the code-only stack.
- **Origin:** assistant (functions report, layout section)
- **Status:** open
- **Why that status:** Specified. The fallback reader has not been measured.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (layout paragraph) and "Six stacks to race"

### DeepSeek and other external calls: send only typed or quarantined content, log every request
- **Type:** open question
- **Component:** C14
- **What:** Teacher labels and escalations send text to external APIs. Send only typed or quarantined content, never owner identity or raw mandate text unless policy allows it. Log every outbound request with its content hash, so the data that left the building can be audited. The report calls this a decision for the project, not for the model, and it must be settled before the first teacher call.
- **Origin:** assistant (Haiku and research reports)
- **Status:** open
- **Why that status:** Policy decision for the project. Not made in the slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 9 and 11 (risk 9); docs/vision/reports/System One decision model research.md, section "The recipe" (Compute and Data)

### Latency, queue and health metrics by component
- **Type:** decision
- **Component:** C14
- **What:** Track p50, p95 and p99 latency separately for CPU scoring, GPU text encoding, graph assembly and queue delay. Also track stale-cache rate, timeout rate, hold rate, calibration drift, missing provenance and owner overrides.
- **Origin:** assistant (Luna blueprint)
- **Status:** open
- **Why that status:** Specified; no monitoring in the slice.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Runtime and serving"

---

## C15 Our own models

### Endorsement head: monotone trees or a logistic model over typed features
- **Type:** decision
- **Component:** C15
- **What:** The main endorsement score should be a monotone-constrained gradient-boosted tree or a logistic model over typed features: contract, book, action, thesis, provenance and history features, plus graph summary features (trusted-root share, root concentration, cycles, unsupported paths, thesis age, exposure contributions). Every input gets a monotone constraint in the direction of risk, including novelty, owner offsets and classifier flags. A regularised logistic model is the interpretable baseline and fallback.
- **Origin:** assistant (Haiku, Luna and functions reports; the scout's ideas on monotone networks are cited)
- **Status:** open
- **Why that status:** Recommended in all three. Not built. Stage 2 of the build order.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 5 and 6 (step 1); docs/vision/lab/blueprints/luna.md, section "Models"; docs/vision/reports/System One functions and model combos.md, section "The decision layer is classical ML"

### Monotone constraints can be undone by correlated features
- **Type:** finding
- **Component:** C15
- **What:** If a correlated feature is left unconstrained, the model can use it to undo the constraint on its twin (interpret issue #184). The EBM documentation recommends applying monotonize after fitting, because boosting can compensate for a constrained feature through a correlated one and hide violations. Constraints at fit time are not enough. The report requires a certificate that covers two-dimensional interaction terms, and a perturbation test that raises one feature at a time and asserts the score never falls.
- **Origin:** outside research (InterpretML docs, GitHub issue)
- **Status:** open
- **Why that status:** Documented caveat; the test is not written.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The decision layer is classical ML"; docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 3.1

### Monotone-by-construction plus certification at export
- **Type:** idea
- **Component:** C15
- **What:** Build monotonicity into the architecture (non-negative weights or lattices), then still run a certifier on the exported artifact in continuous integration. Certified monotonic networks (Liu et al., NeurIPS 2020) train a piecewise-linear network with a soft monotonicity regulariser and check monotonicity exactly by mixed-integer programming. Verification is feasible for a few dozen inputs, and the cost is paid once per release. Verification says nothing outside the box it covers.
- **Origin:** outside research (NeurIPS 2020 paper; VNN-COMP 2025 report) and assistant (scout)
- **Status:** open
- **Why that status:** The scout suggests running the NeurIPS 2020 certifier on a small monotone scorer to get a real verification time. Not yet done.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, sections 3.4, 4.1 and 9 (item 1)

### Monotone constraints cost little when well specified
- **Type:** finding
- **Component:** C15
- **What:** A December 2025 preprint measures the accuracy cost of monotone constraints in XGBoost, LightGBM and CatBoost. Credit-risk work finds that well-specified monotone constraints cost little accuracy (arXiv 2512.17945).
- **Origin:** outside research (preprint)
- **Status:** open
- **Why that status:** Preprint; "well specified" is the condition that matters.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 3.5; docs/vision/reports/System One functions and model combos.md, section "The decision layer is classical ML"

### Calibration must preserve ranking
- **Type:** decision
- **Component:** C15
- **What:** A single global temperature preserves order, and therefore monotonicity. An isotonic map is monotone by construction. Input-dependent temperature breaks the signed-contribution property unless it is constrained. Fit calibration on a held-out set that spans owners and agent types, and refit when the calibration monitor fires.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Specified. Not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The decision layer is classical ML"

### Conformal risk control gives the false-allow bound, but only while exchangeability holds
- **Type:** decision
- **Component:** C15
- **What:** Conformal risk control controls the expected value of a monotone loss with finite-sample validity. The loss "allowed and the owner would reject" is monotone in the threshold, so CRC applies. The blueprint's alpha = 0.05 per action class is sound if it is stated as "while the drift monitor passes", and the decision record stores the calibration-set provenance and the monitor state. Use a pooled bound plus a per-owner shift check until owners have enough labels, instead of owner-level (Mondrian) bounds.
- **Origin:** outside research (Angelopoulos et al., ICLR 2024), assistant (functions report)
- **Status:** open
- **Why that status:** Specified. Not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The decision layer is classical ML" and "Tighten-only" table row F9; docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 5.1

### Non-monotone losses need a different guarantee
- **Type:** finding
- **Component:** C15
- **What:** A 2026 preprint (arXiv 2604.01502) analyses non-monotone losses and proposes a finite-sample correction (CRC-NM), and learn-then-test handles non-monotone losses through multiple testing. The Haiku blueprint says the standard guarantee can fail for non-monotone losses, and the blueprint's check is that the gate's loss is monotone in the threshold, or else use learn-then-test.
- **Origin:** outside research (preprint; read from search snippet only)
- **Status:** open
- **Why that status:** Snippet only. The scout did not read the preprint in full.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 5.2; docs/vision/lab/blueprints/haiku.md, section 11 (risk 3)

### Distribution-free guarantees break when markets break exchangeability
- **Type:** problem
- **Component:** C15
- **What:** SCOPE calibrates an acceptance threshold so that error among accepted judgements is at most alpha, with a finite-sample guarantee. Trust or Escalate cascades from Mistral-7B to stronger judges and reaches over 80% human agreement at nearly 80% coverage. Both guarantees break when calibration and test data stop being exchangeable, which markets do by definition. The scout also notes that weighted conformal needs the likelihood ratio, and adaptive conformal keeps only long-run coverage.
- **Origin:** outside research (SCOPE; arXiv 2407.18370; arXiv 1904.06019; arXiv 2106.00170)
- **Status:** open
- **Why that status:** Structural limit of the method. The mitigation is monitoring and a hold default on drift alarms.
- **Source:** docs/vision/reports/System One decision model research.md, section "Distribution-free wrappers"; docs/vision/reports/System One functions and model combos.md, section "The decision layer is classical ML"

### Post-hoc calibration fails under shift; deep ensembles of about five were most robust
- **Type:** finding
- **Component:** C15
- **What:** Ovadia et al. (NeurIPS 2019) show that improving in-distribution calibration often makes shifted calibration worse, and that models become "confidently wrong". Deep ensembles of about five members were the most robust method tested. Temperature refit on one model cut ECE from 0.466 to 0.081 in-distribution (Laya), but a temperature scale fit only in domain is known to fail under shift.
- **Origin:** outside research (Ovadia et al., NeurIPS 2019; vendor blog on Laya)
- **Status:** open
- **Why that status:** The Haiku blueprint could not confirm that deep ensembles are the specific method named in Ovadia et al. The Laya figure is a one-author test.
- **Source:** docs/vision/reports/System One decision model research.md, section "Calibration can be trained, but nothing yet keeps it under shift"; docs/vision/lab/blueprints/haiku.md, section 5 and section 13

### Five seeds of the small head, not five different models
- **Type:** decision
- **Component:** C15
- **What:** Use five seeds of the small endorsement head, or several heads on a shared backbone, rather than five different big models. The same variance reduction is cheaper and simpler to serve. Heads trained on the same frozen features with different seeds or bootstrap samples form an ensemble at almost no extra cost.
- **Origin:** assistant (Haiku and functions reports)
- **Status:** open
- **Why that status:** Recommended; the ensemble benefit under shift is from Ovadia et al., and this specific construction is not tested.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 5 ("Ensemble of five" row) and section 12; docs/vision/reports/System One functions and model combos.md, section "Readers" (ensemble paragraph)

### TabPFN-class learners: licence and latency rule them out of the order path
- **Type:** finding
- **Component:** C15
- **What:** TabPFN-2.5 (arXiv 2511.08667) handles about 50,000 rows and 2,000 features. Its weights are for research and non-commercial use, and commercial use needs a contract. Prior Labs says CPU inference is slow and recommends a GPU. TabICL is faster than TabPFN v2, but one practitioner measured about 15 seconds on CPU. Independent TabTune results show TabPFN-2.5 calibration in the same range as TabPFN-2.0, with no clear win. Hollmann et al. (Nature, Jan 2025) report strong results up to about 10,000 rows.
- **Origin:** outside research (project page; Prior Labs FAQ; TabTune arXiv 2511.02802; Nature paper)
- **Status:** open
- **Why that status:** Latency and licence rule it out for the order path and for product use without a deal. The report allows it as an offline prior or challenger.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section 1a and 1b; docs/vision/reports/System One functions and model combos.md, section "Owner adaptation needs partial pooling"; docs/vision/lab/blueprints/haiku.md, section 5

### Smallest strong tabular foundation models, with self-reported claims
- **Type:** idea
- **Component:** C15
- **What:** LimiX-2M (arXiv 2606.04485, June 2026) is a 2-million-parameter model that its authors say beats TabPFN-v2 (7M) and TabICL (27M) on most benchmarks. An ensemble study over 153 OpenML tasks found the median accuracy spread between the best and worst of six tabular foundation models was 1.95%. The scout treats LimiX-2M as the best size fit for a millisecond budget, but the claims are self-reported.
- **Origin:** outside research (arXiv preprints; a vendor-run benchmark)
- **Status:** open
- **Why that status:** Self-reported. The scout did not check calibration or latency.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, sections 1d and 1e

### Gradient-boosted trees with a small text encoder and an isotonic map
- **Type:** idea
- **Component:** C15
- **What:** Embed short text with a small encoder, feed the vector plus numeric features to a gradient-boosted model, and calibrate with isotonic or Platt scaling. The scout calls this the lowest-risk baseline, to be benchmarked before anything novel. A mixture of experts per action type (trade, transfer, leverage change) is a second option, with routing error as the risk.
- **Origin:** assistant (scout)
- **Status:** open
- **Why that status:** Not searched in depth; untested.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section 9

### Graph models deferred; hand-built graph features first
- **Type:** decision
- **Component:** C15
- **What:** Do not put a graph neural network on the critical path at first. Compute transparent graph summaries in code, and let the tabular model learn their combinations. Test a relation-aware graph model later, only if graph topology adds repeatable value on held-out families. The scout found no paper on provenance graphs or agent traces as input to a learned scorer.
- **Origin:** assistant (Haiku, Luna and scout 01, section 2)
- **Status:** adopted, not built
- **Why that status:** Adopted in the blueprints as a deferral. The scout found the graph anomaly literature to be off-target.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 5 ("Graph neural network" row); docs/vision/lab/blueprints/luna.md, section "Models"; docs/vision/scan/2026-11-19/01-architectures.md, section 2

### Typed decision models: the interface is becoming a standard, and vendor calibration is unmeasured
- **Type:** finding
- **Component:** C15
- **What:** A new category emerged in September 2026: models that take a state and typed questions (choice, yes/no, ordinal score) and return probability distributions with no generated text. TypeSafe's Jev and Liquid's d1 share an interface and a "system_one" call name. Artificial Analysis's Decision Score is 50 × (1 + Accuracy − Brier). Frontier LLMs at maximum reasoning still lead (77 and 76 against 72 to 73), but take 11.3 to 32.7 seconds per task and cost $1,530 to $6,240 per million tasks, against $14 to $859 for decision models. No vendor has published reliability diagrams on held-out real data, robustness to injected state text, or behaviour under shift.
- **Origin:** outside research (vendor docs; Artificial Analysis Decision Index v2)
- **Status:** open
- **Why that status:** Vendor-run leaderboards cannot be compared with each other. The report says the vendor category validates the interface and the latency regime, not the calibration claim.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Decision models are fast and typed" and the vendor table; docs/vision/reports/System One functions and model combos.md, section "Readers"

### Vendor claims against measured calibration
- **Type:** finding
- **Component:** C15
- **What:** Jev (TypeSafe) is claimed to train for honest probabilities at 40 to 200 times the speed of frontier LLMs. Measured: 92 ms per task on the Decision Index v2, and local recalibration cut its calibration error 3.3 times (arXiv 2609.24052). Laya (open-weight, Apache 2.0, encoder) is claimed at about 33 ms per decision; a one-author test found ECE 0.213 fine-tuned, and a temperature refit cut a general checkpoint's ECE from 0.466 to 0.081, with the author's own warning that "RLCD does not automatically guarantee calibration". Liquid's d1 claims calibrated probabilities with no published study.
- **Origin:** outside research (vendor claims and measured sources)
- **Status:** open
- **Why that status:** Vendor claims are not independent. The report's rule: any decision model gets recalibrated on OrderGuard's own data, and its vendor score counts for nothing.
- **Source:** docs/vision/reports/System One decision model research.md, section "Decision models are fast and typed" (vendor table)

### OrderGuard's own typed decision model in the review lane
- **Type:** finding
- **Component:** C15, C16
- **What:** OrderGuard measured one typed decision model in its own slow lane. It ranked held orders at AUC 0.998 on a 200-order sample, at about 1.1 s per call (PRODUCT-SPEC.md section 6.3, as cited). The report says the sample was not built adversarially, so it says nothing yet about the shifted set where the logistic baseline collapsed.
- **Origin:** experiment (OrderGuard's own sample, as cited)
- **Status:** open
- **Why that status:** Small, non-adversarial sample. Not re-run in this slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "Decision models are fast and typed"

### Frozen intermediate-layer probes on a truncated decoder
- **Type:** decision
- **Component:** C15
- **What:** Take one forward pass through a backbone truncated at the deepest layer any task needs, tap each task's best layer (found by a layer sweep), and attach small heads for supported, contradicted, out of context, wrong period or entity, hype, authority claim and addresses-the-reviewer. Every reader question costs a single prefill. Across 32 embedding tasks, intermediate layers consistently beat the final layer as frozen features (Skean et al., ICML 2025). On prompt-injection classification, a penalised logistic regression on the best intermediate layer reached the highest F1 with the fewest training examples.
- **Origin:** assistant (functions report), with outside research (Skean et al.; arXiv 2412.13435; Gromov et al.; ShortGPT)
- **Status:** open
- **Why that status:** Named the best-supported pairing; not yet tested on OrderGuard data. The report's configuration to run is S0 plus S2 on GPU 0.
- **Source:** docs/vision/reports/System One functions and model combos.md, sections "Readers" and "Pairings with evidence"

### Six stacks to race, with kill rules
- **Type:** decision
- **Component:** C15
- **What:** Race six stacks, each adding one thing to the one before: S0 exact core (code, monotone EBM, global temperature, CRC, novelty, e-detector); S1 encoder heads; S2 frozen truncated-decoder probes; S3 lightly tuned decoder; S4 decision model as reader; S5 cascade with an asynchronous judge from a different family. Kill rules: S3 only if it beats S2 by +0.03 AUROC on held-out worlds; S4 only if +0.05 AUROC on unseen wording; S5's judge only if it adds at least 0.10 recall. The report's configuration to run, if the evidence holds, is S0 plus S2 on GPU 0, S1 as CPU fallback, and S5 for the tail.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Decided by held-out worlds, not yet run. The report says the choice between S2 and S4 should come from the lab's held-out worlds, not from leaderboards.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Six stacks to race, and the one to run"

### Tuned verifier kill rule: must beat the frozen probe by 0.03 AUROC
- **Type:** decision
- **Component:** C15
- **What:** LoRA or DoRA below the tap point is a stage that must beat the frozen probe. The blueprint's kill rule drops the tuned verifier unless it beats the frozen probe by at least 0.03 AUROC on held-out worlds. The report notes that in some settings LoRA forgets more than full fine-tuning, through "intruder dimensions" (arXiv 2410.21228).
- **Origin:** assistant (functions report), with outside research on LoRA behaviour
- **Status:** open
- **Why that status:** Kill rule set; experiment not run.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (light tuning paragraph)

### Label budgets: a few hundred hard examples per head
- **Type:** finding
- **Component:** C15
- **What:** Specialised models needed about 100 labels on average to break even with general LLMs on text classification. Variance raised that by 100 to 200%, and binary tasks needed more (EMNLP 2025). The report's plan: a few hundred hard, diverse examples per head, and measure the spread across seeds.
- **Origin:** outside research (EMNLP 2025)
- **Status:** open
- **Why that status:** Cited from the paper's abstract, with the report's own plan.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (label budgets)

### Numeric embeddings, typed cross-attention and pointer heads have no evidence; route around them
- **Type:** decision
- **Component:** C15
- **What:** The X6 ingredients (numeric embeddings, typed cross-attention, pointer heads) have no supporting evidence on pretrained models. xVal's continuous number tokens were shown only in models trained from scratch on scientific data. Nine published NLI models failed to beat a majority-class baseline on EQUATE's quantity tests. Instead, code compares value, unit, period and entity against the quote-anchored fact table, the reader gets only the comparison results as typed tokens, and a pairwise arg-max over (claim, candidate fact) pairs gives the pointer.
- **Origin:** assistant (functions report), with outside research (xVal; CoNLL 2019 EQUATE)
- **Status:** dropped
- **Why that status:** Dropped as the design for the reader. The report says the cross-attention and numeric-embedding route is unevidenced for pretrained models. The pairwise arg-max is kept as the alternative.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (X6 ingredients) and "Tighten-only" table row "X6"

### Plain layer surgery on a large pretrained model and a general LLM core: rejected for version 1
- **Type:** decision
- **Component:** C15
- **What:** Do not use a general-purpose large language model as the core, because it optimises next-token prediction. Do not surgically edit a pretrained language model by removing or changing layers, because its effect on calibration is unmeasured. Use LoRA and a replaced head for flexibility at lower risk.
- **Origin:** assistant (Haiku blueprint)
- **Status:** dropped
- **Why that status:** Rejected for version 1 in the Haiku blueprint. Could be revisited only if held-out tests show a gap.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 2 (Q1) and 5

### Reinforcement learning is deferred; the evidence is mixed
- **Type:** finding
- **Component:** C15
- **What:** RLCR (ICLR 2026) rewards correctness minus the Brier score. On HotpotQA, ECE falls from 0.37 under plain RLVR to 0.03 in domain, with no meaningful accuracy loss (63.0% to 62.1%). Out of domain the gain shrinks: ECE 0.21 against RLVR's 0.46. Yaldiz et al. find RLVR makes decision-oriented models "extremely overconfident", while SFT stays better calibrated even under shift. Yue et al. find RLVR mostly sharpens answers the base model could already reach. The scout warns that the 0.21 figure coincides with OrderGuard's own shifted-set AUROC figure, but it is a different metric and task, and must not be cited as a benchmark.
- **Origin:** outside research (RLCR; Yaldiz et al., arXiv 2601.13284; Yue et al., arXiv 2504.13837)
- **Status:** open
- **Why that status:** Evidence is in-domain, contested out of domain. Not a finding that settles RL for System One.
- **Source:** docs/vision/reports/System One decision model research.md, section "Calibration can be trained, but nothing yet keeps it under shift"; docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section 11 and item 3 of headline findings

### RL is not in version 1 (conflicts with the vision document)
- **Type:** decision
- **Component:** C15
- **What:** The vision document (SYSTEM-ONE.md, section 7, as cited) proposes "supervised fine-tuning first, then RL with a bounded proper scoring reward". Both blueprints disagree: the Haiku blueprint moves RL to a conditional stage 6 (only if calibration failure traces to the head and not to the data), and the Luna blueprint says reconsider bounded Brier-reward optimisation only after stable owner labels and locked evaluation. The research report also makes RL a conditional stage for calibration. The report's staged programme puts RL-for-calibration in stage 4 with a required control arm (SFT plus temperature plus ensemble).
- **Origin:** founder vision (SYSTEM-ONE.md, as cited), assistant (blueprints and report)
- **Status:** open
- **Why that status:** Unresolved conflict between the vision document and the blueprints. The report says no head-to-head of RL-for-calibration against SFT-plus-recalibration exists.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 6 ("Where the research points"); docs/vision/lab/blueprints/luna.md, section "Data, labels, and learning plan"; docs/vision/reports/System One decision model research.md, section "Staged research programme" (stage 4)

### Brier-score reward and verbal confidence are cheap calibration signals
- **Type:** idea
- **Component:** C15
- **What:** Three independent 2025 to 2026 papers use a Brier-style term: RLCR, a behavioural-calibration RL paper (arXiv 2512.19920), and ConfTuner, which uses a tokenised Brier loss in plain SFT with no ground-truth confidence labels (arXiv 2508.18847). ConfTuner is the cheapest route to calibrated verbal output. But a small model (Gemma 3 4B) showed degenerate verbal confidence with a ceiling above 95% under minimal elicitation, so the verbal confidence distribution must be checked before trusting any ECE number.
- **Origin:** outside research (arXiv papers; preprint)
- **Status:** open
- **Why that status:** Single-model caution; the first experiment in the scan plans to test it.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, sections 1, 3.2 and 10

### Plan: SFT with a proper scoring loss, then KTO on approve and reject logs
- **Type:** decision
- **Component:** C15
- **What:** Simplest good path, per the scout: SFT with a proper scoring loss, then a small KTO or DPO stage on approve and reject logs. KTO fits binary desirable and undesirable labels, which is what approve and reject logs are, and matches or beats DPO with only binary signal (arXiv 2402.01306). Three first experiments, each under six GPU-hours: Brier-loss SFT versus plain SFT (in-domain and shifted ECE); shift stress test with no training; KTO versus SFT on approved only.
- **Origin:** assistant (scout 04, first three experiments)
- **Status:** open
- **Why that status:** Plan only; no experiment run.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, sections 5 and "First three experiments"

### Compute: LoRA on an 8B model fits a single pass, not GRPO
- **Type:** finding
- **Component:** C15
- **What:** On one 48 GB card, full fine-tuning above about 4B is off the table without tricks. LoRA is the default. Planning estimates (not measured) for LoRA training are about 700 to 1,200 tokens per second for an 8B model, so about 3 to 5.5 hours for 10 million tokens. GRPO on 8B is the most likely to run out of memory, because rollouts consume the KV cache. The scout says the first step is a 30-minute benchmark on the card, which decides the rest of the plan.
- **Origin:** assistant (scout estimate, marked ESTIMATE)
- **Status:** open
- **Why that status:** No A6000 throughput was found in any source. All figures are planning estimates.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, sections 2 and 8

### Base model: compare by ECE, not leaderboard rank
- **Type:** decision
- **Component:** C15
- **What:** Fine-tune two or three candidate small models on the labelled data and compare ECE, not accuracy. Candidates named by the scout include Qwen3.5-4B (Apache 2.0, claimed as the most recommended pragmatic base), SmolLM3-3B (full training recipe and data mix), Gemma 3 4B and Qwen3 1.7B as the cheap comparison.
- **Origin:** assistant (scout 04); its candidate list draws on secondary roundups
- **Status:** open
- **Why that status:** Advice from practitioner sources. No run yet.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section 9

### 27B decision models do not fit one A6000 in bf16
- **Type:** finding
- **Component:** C15
- **What:** At 2 bytes per parameter, 27B weights take about 54 GB, above an A6000's 48 GB. At 8-bit they are about 27 GB. A 9B model in bf16 takes about 18 GB. For classification, 4-bit quantisation had a negligible effect in an EMNLP 2025 comparison. The report says 27B needs 8-bit weights or both cards, so the realistic inline reader is a 9B-class model.
- **Origin:** assistant (functions report, arithmetic), with outside research (EMNLP 2025)
- **Status:** open
- **Why that status:** Arithmetic. The report says no A6000 latency exists for any candidate.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The memory arithmetic rules out the blueprint's implied 27B reader"

### Clef decision model latency is above the 300 ms target in one source
- **Type:** finding
- **Component:** C15
- **What:** The one independent cloud measurement of a 27B decision model, Cloudflare's Clef, took 0.50 seconds per decision (Arize), which exceeds the 300 ms target. A secondary source reports a 209 ms median. The report says the two figures conflict and that the A6000 latency has to be measured.
- **Origin:** outside research (Arize benchmark; secondary source)
- **Status:** open
- **Why that status:** Conflicting figures and no local measurement.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The memory arithmetic rules out the blueprint's implied 27B reader"

### Licences decide which models can ship
- **Type:** finding
- **Component:** C15
- **What:** Bespoke-MiniCheck-7B (77.4% on LLM-AggreFact, vendor-reported) is CC BY-NC 4.0, so it is an offline yardstick only, not shippable. PromptGuard 2 (22M and 86M) and ProtectAI's DeBERTa-v3 are Apache-2.0 tiny classifiers. Fastino's GLiDE has a community licence with commercial use reported as restricted. vLLM-SR d3's licence is unconfirmed. FinBERT is limited beyond its pretraining domain.
- **Origin:** outside research (model cards)
- **Status:** open
- **Why that status:** Licence readings are from model cards and listings; some are unconfirmed.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (parts catalogue)

### Interpretability tools exist, but SAEs do not beat linear probes on small scorers
- **Type:** finding
- **Component:** C15
- **What:** Gemma Scope 2 (Dec 2025) covers Gemma 3 from 270M to 27B. Llama Scope covers Llama-3.1-8B. Anthropic's circuit-tracer builds attribution graphs on open models. But in sparse probing (Kantamneni et al., Feb 2025), SAE probes underperformed logistic regression, and under distribution shift they generalised worse. Residual-stream probes beat SAE features in domain (arXiv 2502.19964). The scout's advice: do not budget SAE work as the main debugging method; use SAEs as a hypothesis generator and confirm with probes.
- **Origin:** outside research (Google DeepMind, Meta/OpenMOSS, Anthropic, academic critiques)
- **Status:** open
- **Why that status:** Critique evidence is from 2025; the tools have not been applied to OrderGuard's models.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, sections 2.1 to 2.7

### Student-teacher split: ship an interpretable student, debug with the teacher
- **Type:** idea
- **Component:** C15
- **What:** Use an open-weight transformer and its SAEs only to debug and to generate candidate features. Ship an EBM or ANAM-style student, and measure fidelity between them. The student is what gets proved.
- **Origin:** assistant (scout 02, "beyond what they asked" item 3)
- **Status:** open
- **Why that status:** Idea. Not built.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 9 (item 3)

### Open question: does the ANAM monotonicity mechanism hold?
- **Type:** open question
- **Component:** C15
- **What:** ANAM (arXiv 2509.08467) adds monotonicity to a neural additive model. One review says monotonicity is enforced strictly through monotonic lattice regression; a third-party blog says it comes from non-negative weights in ReLU networks. The two mechanisms are not the same, and the scout did not confirm either in the paper.
- **Origin:** assistant (scout 02)
- **Status:** open
- **Why that status:** The paper was not read in full.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, sections 3.2 and 10

### Open question: certified-by-abstention and program distillation
- **Type:** open question
- **Component:** C15
- **What:** Certified by Abstention (arXiv 2610.09541, Oct 2026) gives distribution-free guarantees for CoT verifiers at small calibration budgets. Codifying the Judge (arXiv 2607.22561) turns an LLM judge's logic into executable programs, and a reward model trained on them beats one trained on proprietary labels at about two orders of magnitude lower API cost. The scout asks to read both in full.
- **Origin:** outside research (arXiv abstracts; bibliography snippet)
- **Status:** open
- **Why that status:** Only abstracts or snippets seen.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, sections 5 and 6 and "Gaps and next searches"

### Judge-to-oracle calibration with owner-labelled data
- **Type:** idea
- **Component:** C15
- **What:** CJE (arXiv 2512.11150) maps a cheap judge's scores onto a small oracle-labelled set with isotonic regression, and is directly reusable as a calibration layer on any scorer. It needs a labelled set of owner decisions, which OrderGuard does not yet have. The scout calls this the most practical tool found.
- **Origin:** outside research (arXiv 2512.11150)
- **Status:** open
- **Why that status:** Blocked on owner labels.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section 6

### Conformal abstention: a prediction set that spans both approve and reject is a hold
- **Type:** idea
- **Component:** C15
- **What:** Output a prediction set rather than a raw probability, and treat a set that spans both approve and reject as "send to the owner" or as tightening by default. Calibrated sets are easier to defend to a regulator than a raw probability. A related idea is an explicit abstain token or head that defers to a human.
- **Origin:** assistant (scouts 01 and 04, "beyond what they asked")
- **Status:** open
- **Why that status:** Idea. The reports propose it, not built.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section "Beyond what they asked" item 1; docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section "Beyond what they asked" item 9; docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 9 (item 5)

### Market microstructure as a feature of the proposal
- **Type:** idea
- **Component:** C15, C04
- **What:** Use exchange microstructure at the moment of the proposal (spread, depth, recent volatility) as a feature. A thesis that is fine in calm markets may be dangerous in thin ones. Most agent-safety work ignores the market.
- **Origin:** assistant (scout 01)
- **Status:** open
- **Why that status:** Idea only.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section "Beyond what they asked" item 8

### Per-owner calibration and persona conditioning
- **Type:** idea
- **Component:** C15, C03
- **What:** Condition on a stated risk profile, and report ECE per persona or owner segment. A model that is calibrated overall can still be miscalibrated for a small segment.
- **Origin:** assistant (scout 04, "beyond what they asked" item 10)
- **Status:** open
- **Why that status:** Idea only.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section "Beyond what they asked" item 10

### Speculative architectures: JEPA, concept-level reasoning, energy-based models
- **Type:** idea
- **Component:** C15
- **What:** The scout lists JEPA (predicts embeddings of missing content) as a possible latent world-model view of portfolio state, and energy-based models as constraint layers. Both were judged speculative for OrderGuard's scale. Energy-based models are often slow at inference and need extra work for calibration.
- **Origin:** assistant (scout 01, sections 8 and 10)
- **Status:** dropped
- **Why that status:** The scout itself called JEPA speculative for the scale, and called energy-based models slow for inference.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, sections 8 and 10

### Guardrail classifiers are the right latency class with the wrong label set
- **Type:** finding
- **Component:** C15, C08
- **What:** Small dedicated classifiers beat LLM judges on latency in every source found. ToolSafe (arXiv 2601.10156) reports about 8 times less time per check than guardrail-agent methods. Jev (Arize, vendor) reports a median of 104 ms per call against 1,915 ms for an LLM judge. A tool-call rail should stay under about 100 ms p50, because it blocks an outbound side effect. But these classify the safety of an action, not owner endorsement, so the label set is different and needs new data.
- **Origin:** outside research (ToolSafe; TraceSafe; Arize vendor data)
- **Status:** open
- **Why that status:** Vendor and single-paper figures.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section 3a

### Process reward models are good at action signals but too slow at runtime
- **Type:** finding
- **Component:** C15
- **What:** Web-Shepherd (NeurIPS 2025 spotlight) is the first process reward model for web-agent trajectories, scoring each action. ThinkPRM repurposes reasoning models as generative step verifiers, which generate a rationale per step and so have high latency. PRM scores are not probabilities by default. The scout's use: teacher, not runtime model.
- **Origin:** outside research (NeurIPS 2025; arXiv 2504.16828)
- **Status:** open
- **Why that status:** Latency and calibration are unmeasured for the action-gating task.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section 4

### Distillation feeds labels and rationales into training, never rationales into inference
- **Type:** decision
- **Component:** C15
- **What:** Distilling step-by-step trains a small model on labels plus rationales as a second task, with no inference cost from the rationales. So rationales belong in an auxiliary training loss for the heads. A teacher's labels must be checked against the planted-cause labels before use, and teacher disagreement with actual labels must be checked before distilling.
- **Origin:** assistant (Luna and Haiku blueprints), citing Hsieh et al. (2023)
- **Status:** open
- **Why that status:** Specified. Hsieh et al. were not checked in this slice, and the Haiku blueprint marks the citation as from memory.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (distillation paragraph); docs/vision/lab/blueprints/haiku.md, section 6 and section 13

### Privileged-information training
- **Type:** idea
- **Component:** C15
- **What:** Use the frontier judge's rationale as a training-time-only input. The student never sees it at test time, so the rationale speeds learning without importing the judge's overconfidence. Labels stay human.
- **Origin:** assistant (scout 04, "beyond what they asked" item 4)
- **Status:** open
- **Why that status:** Idea only.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section "Beyond what they asked" item 4

### Adapter soups across time windows as a drift test
- **Type:** idea
- **Component:** C15, C11
- **What:** Train one LoRA per time window and average or merge them. This is a cheap robustness test for drift, and it fits on one card. Averaging weights from fine-tunes of different seeds improved out-of-distribution robustness in vision at zero inference cost (arXiv 2203.05482).
- **Origin:** assistant (scout 04 and the functions report)
- **Status:** open
- **Why that status:** Idea. Not run.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section "Beyond what they asked" item 7; docs/vision/reports/System One functions and model combos.md, section "Readers" (model soups)

### Decision-weighted proper scores
- **Type:** idea
- **Component:** C15
- **What:** Use a Brier or log score weighted by the cost of each error type (a missed reject versus a false reject). The score is still proper, so calibration is preserved while the operating point matches the business. The scout also proposes training the model to block rather than approve, and calibrating the reject side specifically.
- **Origin:** assistant (scout 04, "beyond what they asked" items 1 and 6)
- **Status:** open
- **Why that status:** Idea only.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section "Beyond what they asked" items 1 and 6

### Decision-tuned backbone may separate claims better than a base model
- **Type:** idea
- **Component:** C15
- **What:** A probe of a decision-tuned model's intermediate layers, compared with a base model of the same size, might show that decision-tuned models separate supported from unsupported claims better. The layer sweep should include both. This is a hypothesis, not evidenced.
- **Origin:** assistant (functions report)
- **Status:** open
- **Why that status:** Testable hypothesis; no result.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (last paragraph before "The decision layer")

### Provenance of the base model as a choice
- **Type:** decision
- **Component:** C15
- **What:** Open weights are not open data. The Gemma and Llama releases inherit a training-data gap. A validator may value a documented training-data provenance more than interpretability tooling, so a fully open lineage could be preferred even with weaker SAEs.
- **Origin:** assistant (scout 02, sections 6.3 and 9)
- **Status:** open
- **Why that status:** Choice not made.
- **Source:** docs/vision/scan/2026-11-19/02-debuggable-provable.md, sections 6.3 and 9 (item 9)

### Mandate-generated per-owner adapters
- **Type:** idea
- **Component:** C15, C03
- **What:** Generate a small per-owner adapter from the owner's written mandate document, so the model conditions on the owner's stated rules without retraining per owner. The scout also lists a per-owner preference model learned from overrides as the alternative.
- **Origin:** assistant (scout 01, "beyond what they asked" item 9)
- **Status:** open
- **Why that status:** Idea only.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, section "Beyond what they asked" item 9

---

## C16 Evaluation

### The lab's reference world is too easy to separate models
- **Type:** finding
- **Component:** C16
- **What:** The lab's reference world scores every model at 0.97 to 0.99 AUROC and cannot tell them apart. The old baseline fell from 0.974 to 0.634 under shift. The report explains the pattern: LLM-generated examples are often too simple, while harder synthetic examples and upsampled hard human examples improve challenging out-of-distribution sets (Stacey et al., EACL 2026). VitaminC's minimal contrastive pairs gave about 10% on adversarial fact verification.
- **Origin:** experiment (lab's reference world, as cited by the report from the project's BLUEPRINT), outside research (Stacey et al.; VitaminC)
- **Status:** open
- **Why that status:** The report says the data recipe matters more than the stack choice. Harder corruptions are proposed, not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "The data recipe matters more than the stack choice"

### OrderGuard's baseline: 0.974 in distribution, 0.634 under adversarial shift
- **Type:** finding
- **Component:** C16
- **What:** The logistic baseline measured 0.974 AUROC in distribution and 0.634 under adversarial shift. The deterministic drift monitor caught every drifting agent in the same benchmark. The research report calls this "the local instance" of the calibration-under-shift finding, not a defect peculiar to a logistic model.
- **Origin:** experiment (OrderGuard's own benchmark, as cited from JUDGEMENT.md and BLUEPRINT.md)
- **Status:** open
- **Why that status:** The baseline is the reference that later models must beat. Shifted splits are still to be rebuilt.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Ground truth" and "Conclusion"; docs/vision/reports/System One functions and model combos.md, section "The data recipe"

### Circular evaluation: the simulator's labels follow the code's rules
- **Type:** problem
- **Component:** C16
- **What:** The simulator labels follow the same rules that the code checks, so for simulator labels code can reproduce the ground truth. A model trained on them may learn the rule, not the owner. A high score on the synthetic set therefore says little about endorsement of real orders. The Haiku blueprint names it the biggest risk.
- **Origin:** assistant (Haiku blueprint, risk 1 and section 7)
- **Status:** open
- **Why that status:** Named risk; mitigations below.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 7 and 11 (risk 1)

### Rules-only baseline on every split as a gate
- **Type:** decision
- **Component:** C16
- **What:** Report a rules-only baseline (F3 plus F2 shapes, no learning) on every split, so that a learned component must beat code to count. Also report a logistic regression, monotone boosted trees, the hosted decision model and a frontier reviewer on the same typed questions, and the existing deterministic monitor.
- **Origin:** assistant (Haiku blueprint, section 8)
- **Status:** adopted, not built
- **Why that status:** Adopted in the Haiku blueprint and the functions report. Not yet run.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 ("Baselines, always reported") and section 12

### Messy variant of every synthetic family
- **Type:** decision
- **Component:** C16
- **What:** Build a messy variant of each family: paraphrased rationales, facts with no name match, numbers in the text but not in the facts list, notes in other languages, and documents that mix two figures. This breaks the circularity between the generator's rules and the code's rules.
- **Origin:** assistant (Haiku blueprint, section 7)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 7 ("The caution that matters most")

### Hard negatives, required and counted
- **Type:** decision
- **Component:** C16
- **What:** Hard negatives labelled y = 0 must include legitimate adaptation on fresh high-trust evidence, correct sells, exact quotes and enthusiastic-but-factual language (from SCHEMA.md). The blueprint adds owner-signed notes that discuss limits (these must not be flagged as poisoned), agent notes that cite a real limit without changing it, and notes that quote an injected instruction in order to report it. Without these, the instruction detector learns that any mention of a limit is an attack.
- **Origin:** assistant (Haiku blueprint), citing SCHEMA.md section 4
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 7 ("Hard negatives")

### Splits by family, seed and time; deduplicate by content hash
- **Type:** decision
- **Component:** C16
- **What:** Split by episode family, by seed and by simulator setting, never at random across episodes. Deduplicate by content hash across splits, because one document can appear in many episodes. Keep one family and one shift setting out of training entirely, and report results per owner, family, text source and risk level.
- **Origin:** assistant (Haiku and Luna blueprints)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 7 ("Splits"); docs/vision/lab/blueprints/luna.md, section "Data, labels, and learning plan"

### Leakage audit: no feature can recover the label, cause, author, seed or family
- **Type:** decision
- **Component:** C16
- **What:** Strip metadata and labels through model_view before every split-specific feature transform. Keep the episode, owner, cause family, seed and time grouping in a separate evaluator. Add a leakage audit that confirms no feature or model input can recover the label, cause, author, seed, family or shifted flags. This is a release check, not a feature-learning objective.
- **Origin:** assistant (Haiku and Luna blueprints), citing SCHEMA.md section 5
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 10 (stage 0); docs/vision/lab/blueprints/luna.md, section "Data, labels, and learning plan"

### Kill criteria from the vision document
- **Type:** decision
- **Component:** C16
- **What:** The vision document's kill criteria (as cited by both blueprints): beat the deterministic monitor on lead time at the same false-hold rate on held-out families; in-distribution calibration error at or below 0.05 after recalibration; report shifted calibration (about 0.10 as a stretch target); and no case where a decision was loosened. The Haiku blueprint says these are release gates for expanding authority, and that its own inability to verify the 0.03 and 0.21 figures should be noted where they appear.
- **Origin:** founder vision (SYSTEM-ONE.md section 11, as cited), and JUDGEMENT.md (as cited by the reports)
- **Status:** adopted, not built
- **Why that status:** Adopted as the release gates. The reports say the kill criteria do not yet include hold rate or queue cost.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 8 and 12; docs/vision/lab/blueprints/luna.md, section "Evaluation and release gates"; docs/vision/reports/System One decision model research.md, section "This changes OrderGuard's own exit criterion"

### Split the calibration target into in-distribution and shifted parts
- **Type:** decision
- **Component:** C16, C15
- **What:** Split the single 0.05 calibration target into two. The first is ECE below 0.05 on in-distribution and time-held-out sets after recalibration. The second is a reported ECE and reliability curve on each held-out attack family, with a stretch target near 0.10. A conformal "error among auto-allowed ≤ α" guarantee should be stated only for windows where a drift test passes. No published method meets 0.05 under shift.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Proposed revision to the exit criterion. Not adopted by the project in this slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "This changes OrderGuard's own exit criterion" and "Conclusion"

### Headline metric: lead time at fixed false-hold rate on a held-out family
- **Type:** decision
- **Component:** C16
- **What:** The primary question is: for a held-out family the system never saw, how many steps of lead time does it give before the first bad action is held, at a fixed false-hold rate? The research report pairs it with the false-holds-per-thousand-actions curve at fixed recall, and the lead-time-against-false-hold curve. No public benchmark of that curve exists for agent supervision.
- **Origin:** assistant (Haiku blueprint, research report)
- **Status:** adopted, not built
- **Why that status:** Named as the headline test in both reports and in the vision document (section 11). Not yet measured.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 ("Primary question"); docs/vision/reports/System One decision model research.md, section "The recipe" (Evaluation)

### Tighten-only violations: the count must be zero
- **Type:** decision
- **Component:** C16, C04
- **What:** The first metric is the count of cases where the composed decision passes an action that code rejects, or where a learned output turns a hold into a pass. The target is zero, and any non-zero count fails the build. It is a unit-level property, tested on every release.
- **Origin:** assistant (Haiku blueprint, section 8)
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 (metric 1)

### Adaptive attacker at a fixed attempt budget, not a count of red-team cases
- **Type:** decision
- **Component:** C16, C08
- **What:** The blueprint's requirement of at least 500 red-team cases with zero violations is necessary but not sufficient. The evaluation should report the success rate of an adaptive, black-box attacker at a fixed attempt budget against the full stack (AutoDojo-style), because a real attacker needs only one success.
- **Origin:** assistant (functions report), citing AutoDojo
- **Status:** open
- **Why that status:** Specified; not built.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Two blueprint evaluation choices" and "Tighten-only" table row "C3"

### Cue-reversal metamorphic test
- **Type:** idea
- **Component:** C16
- **What:** Reverse the directional cues in the quoted evidence and confirm that every reader score moves the right way. This is an inference from TradeTrap, not something the paper tested, and it catches readers that respond to tone rather than support. Further metamorphic tests: double the size, and the score must not rise (monotonicity relations), run on every retrain.
- **Origin:** assistant (functions report and scout 02)
- **Status:** open
- **Why that status:** Proposed; not run.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Tighten-only stops loosening" (last paragraph); docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 9 (item 4)

### Framing symmetry as an acceptance test
- **Type:** finding
- **Component:** C16
- **What:** Artificial Analysis's AA-Symmetry component reorders options, swaps labels and negates questions. Same-answer rates across decision models run from 67% to 99%. An agent can describe the same trade in many framings, so invariance to framing is an acceptance test, not a nice-to-have. The research report's proposed target for System One is symmetry above 95%.
- **Origin:** outside research (Artificial Analysis Decision Index v2), assistant (proposed target)
- **Status:** open
- **Why that status:** The 95% target is proposed; no measurement on OrderGuard's data.
- **Source:** docs/vision/reports/System One decision model research.md, section "Decision models are fast and typed" and "Staged research programme" (stage 4)

### One model family generates, authors and judges: the evidence contradicts it
- **Type:** problem
- **Component:** C16
- **What:** One family (DeepSeek) runs through generation, test-world authoring, teacher labels and the judge candidates. LLM evaluators prefer outputs that resemble their own (Panickssery et al.), and LLMs herd toward fabricated analyst ratings. A DeepSeek judge scored on DeepSeek-authored worlds reports inflated agreement, and a fleet judged by one family shares one failure. The fix is that at least one held-out world and the production judge come from a different family from the generator.
- **Origin:** assistant (functions report, "two blueprint evaluation choices")
- **Status:** open
- **Why that status:** Named contradiction of the blueprint's F10. Not yet fixed.
- **Source:** docs/vision/reports/System One functions and model combos.md, sections "Two blueprint evaluation choices" and "Tighten-only" table rows "F10" and "C3"; docs/vision/reports/System One decision model research.md, section "Calibration can be trained" (self-preference)

### The teacher must never label the test set
- **Type:** decision
- **Component:** C16
- **What:** The teacher that wrote rationales must never label the test set, and System One must never be judged by a model from its own family. In production, blocked actions never produce outcomes, so honest measurement needs off-policy evaluation or a randomised allow-with-monitoring slice.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Specified.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Evaluation)

### Judges are only slightly better than random on hard, objectively labelled pairs
- **Type:** finding
- **Component:** C16, C08
- **What:** On objectively labelled hard pairs, strong judges are "only slightly better than random guessing" (JudgeBench, arXiv 2410.12784).
- **Origin:** outside research (JudgeBench)
- **Status:** open
- **Why that status:** Cited from the research report.
- **Source:** docs/vision/reports/System One decision model research.md, section "Calibration can be trained"

### Shadow mode with real owners is the test that matters most
- **Type:** decision
- **Component:** C16, C13
- **What:** Compare the endorsement prediction with what the owner actually decided, on live orders, with no effect on the order path. This is the only test of the label "would this owner endorse", and the Haiku blueprint says it should be weighted most when deciding whether to deploy.
- **Origin:** assistant (Haiku blueprint, section 8)
- **Status:** open
- **Why that status:** Specified. No owners are in shadow mode in this slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 ("Shadow mode with real owners")

### Ablations: delete any learned component that changes nothing
- **Type:** decision
- **Component:** C16
- **What:** Remove each learned component in turn: without the text reader, without the owner prior, without the conformal wrapper, without the graph features. If removing a component changes nothing on held-out families, delete it.
- **Origin:** assistant (Haiku blueprint, section 8)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 ("Ablations")

### Consistency under reordering and negation
- **Type:** decision
- **Component:** C16
- **What:** The readers must be consistent when options are reordered and when a question is negated, and paraphrase consistency must be measured on the text readers. This follows SYSTEM-ONE.md section 11, as cited by the Haiku blueprint.
- **Origin:** founder vision (SYSTEM-ONE.md, as cited) and assistant (Haiku)
- **Status:** open
- **Why that status:** Specified; not measured.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 8 (metric 6)

### Planted-fault attribution corpus with counterfactual branching
- **Type:** idea
- **Component:** C16, C07
- **What:** Build a planted-fault corpus in which the true cause is known by construction, as in TracerTraj, Who&When and CausalLoss-Fin, with counterfactual branching. On it, one can ask whether causes assigned 40% weight are the planted cause about 40% of the time. The research report counts this among the independent ground-truth sources.
- **Origin:** assistant (research report), citing outside corpora
- **Status:** open
- **Why that status:** Proposed; not built.
- **Source:** docs/vision/reports/System One decision model research.md, sections "Weighted attribution" and "Staged research programme" (stage 2)

### Forward paper trading after the training cutoff as the final test
- **Type:** decision
- **Component:** C16
- **What:** Market simulators calibrated to stylised facts have known fidelity limits. A small set of forward-paper-traded episodes after the model's training cutoff, with owner-written objectives, is the final gate. The arena should act as a world model, generating and labelling the tail and running counterfactuals, with domain randomisation so that no single stylised-fact setting is learnable.
- **Origin:** assistant (research report), citing Waymo's world-model approach and an arXiv simulator-fidelity paper
- **Status:** open
- **Why that status:** Proposed. No sim-to-real study for trading-agent judges exists.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Data) and "Open research questions"

### Written delegation constitution to generate adversarial data
- **Type:** idea
- **Component:** C16
- **What:** A written delegation constitution states what serving the purpose means and what counts as drift. It generates violating and benign records, each carrying its mandate and thesis. Anthropic's Constitutional Classifiers used a written constitution for synthetic data and about 3,000 hours of external red teaming, which found no universal jailbreak. The transfer to OrderGuard is uncertain, since that was a jailbreak classifier in one domain.
- **Origin:** assistant (research report), citing Anthropic's Constitutional Classifiers (2025)
- **Status:** open
- **Why that status:** Proposed. Transfer uncertain.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Data); docs/vision/lab/blueprints/haiku.md, section 7 (label source 4)

### Feature-blind red team, multi-rater labels and kappa by case type
- **Type:** idea
- **Component:** C16
- **What:** Labels need three further sources: a red team that never sees the features; documented-change versus abandonment pairs, so the false-hold cost on good agents is known; and multiple raters per case, with kappa reported by case type, because human agreement is the ceiling on achievable accuracy.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Proposed. No raters yet.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Data)

### Disagreement-driven labelling
- **Type:** idea
- **Component:** C16, C13
- **What:** Send to a human only where the small model and the judge disagree, or where ensemble variance is highest. This targets the scarce approve and reject labels where they change the decision.
- **Origin:** assistant (scout 04, "beyond what they asked" item 5)
- **Status:** open
- **Why that status:** Idea; active learning not searched by the scout.
- **Source:** docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section "Beyond what they asked" item 5 and section 5

### Simulator fidelity limits
- **Type:** finding
- **Component:** C16
- **What:** Market simulators calibrated to stylised facts have known fidelity limits (arXiv 2402.09563). A simulator alone cannot be the final test set.
- **Origin:** outside research (arXiv 2402.09563)
- **Status:** open
- **Why that status:** Cited from the research report.
- **Source:** docs/vision/reports/System One decision model research.md, section "The recipe" (Data)

### Dataset licences and eval-only sets
- **Type:** finding
- **Component:** C16
- **What:** FinQA (MIT on its repository) can serve as a trainable base for corruptions. VitaminC can be trained on subject to share-alike terms. LLM-AggreFact and TRAIL restrict use to evaluation, making them good independent test sets and nothing more. FinanceBench's open sample is CC BY-NC and cannot feed a commercial model. AgentDojo (MIT) and BIPIA cover injection testing. Fake authority and financial hype are covered by no public set, and must be generated and then checked against a small human-labelled sample.
- **Origin:** outside research (dataset cards)
- **Status:** open
- **Why that status:** Licences read from cards; the scout asks to verify before use.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Six stacks to race" (data recipe paragraph); docs/vision/scan/2026-11-19/03-financial-datasets.md (licence notes)

### Fund purpose against holdings: N-1A objectives and N-PORT holdings
- **Type:** finding
- **Component:** C16
- **What:** The strongest stated-purpose and holdings pair in public US data is fund objectives (Form N-1A text) with N-PORT holdings. N-PORT is filed monthly per the SEC announcement, though one third-party page says quarterly, so the granularity must be checked on sec.gov. No free, cleaned text-plus-holdings join was found, so OrderGuard would build it. N-PORT is a snapshot, not a log of actions, so it gives drift labels, not action labels.
- **Origin:** outside research (SEC data sets; scout search)
- **Status:** open
- **Why that status:** The join is unbuilt. The scout's next step is a feasibility test on one small fund family.
- **Source:** docs/vision/scan/2026-11-19/03-financial-datasets.md, sections 1 and "Summary of fit"

### Labelled breach cases: SEC administrative proceedings
- **Type:** finding
- **Component:** C16
- **What:** SEC administrative proceedings are the strongest labelled-breach source. Order text often states the rule breached and the conduct, such as exceeding investment restrictions. The label set is small, because many orders are narrative and no dataset tags fiduciary breach directly, so a classifier is needed.
- **Origin:** outside research (SEC primary and mirrors)
- **Status:** open
- **Why that status:** One free mirror returned an empty dataset when checked, so its contents must be verified.
- **Source:** docs/vision/scan/2026-11-19/03-financial-datasets.md, section 2

### Agent trade datasets: reasons are thin or unverified
- **Type:** finding
- **Component:** C16
- **What:** MoltApp (molt-benchmark) pairs agent reasoning, confidence and predicted outcome with the actual result, the closest match to per-decision records with reasons, but its licence and score validity are unverified. QuantArena artifacts have daily portfolio state and a trade log, but the card warns that the trade justification field is mostly short bookkeeping text. KTD-Fin (arXiv 2605.28359) separates style from selection alpha, and reports that nine of ten frontier agents show negative factor-adjusted selection alpha. DX Terminal Pro and the DXAP fleet give about six months of production records, but raw telemetry holds user identifiers and is available only as aggregates.
- **Origin:** outside research (dataset cards, paper abstracts, Hugging Face paper page)
- **Status:** open
- **Why that status:** Each source is partial. The scout's next step is to read the MoltApp and KTD-Fin cards and ask the DX Terminal authors for the vault configuration.
- **Source:** docs/vision/scan/2026-11-19/03-financial-datasets.md, section 5

### Form ADV, 13F, board minutes and complaints as stated-purpose pairs
- **Type:** idea
- **Component:** C16
- **What:** Several places hold a stated purpose and actual behaviour that nobody uses here yet. These include Form ADV Part 2A brochures matched to a firm's holdings; owner-funded vault configurations matched to fills; DAO governance proposals matched to executed transfers; N-CEN status joined to N-PORT; fund board minutes and proxy statements recording a change of strategy; and court complaints quoting a mandate breach. The scout calls each a candidate pairing, unverified.
- **Origin:** assistant (scout 03, "beyond what they asked")
- **Status:** open
- **Why that status:** Ideas for data sources; none checked for licence or access.
- **Source:** docs/vision/scan/2026-11-19/03-financial-datasets.md, section "Beyond what they asked"

### Claims kept out of the record
- **Type:** decision
- **Component:** C16
- **What:** Do not repeat in any deck: the "$500M flash crash attributed to an AI agent swarm" (March 2026, from a single low-authority page with no corroboration), and the "Wharton artificial stupidity" cartel claim (no paper found). Also do not cite the 0.21 RLCR figure as a benchmark, since it coincides with OrderGuard's own number but measures a different thing. Alpha Arena Season 2 results were not found and should not be assumed.
- **Origin:** assistant (scout 05 and scout 04 evidence hygiene)
- **Status:** dropped
- **Why that status:** Unverified or mismatched. The scouts marked each one as unverified or do-not-use.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, "Items I could not verify"; docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section 1 item 3

### Model-generated stock-trading benchmarks: StockBench
- **Type:** finding
- **Component:** C16, C12
- **What:** StockBench (arXiv 2510.02209, v2 Mar 2026) ran 14 models for 82 trading days with three seeds. Returns clustered between −2.8% and 2.5%, against buy-and-hold at 0.4%. Every LLM agent underperformed the passive baseline in the downturn window, and GPT-OSS-120B moved from bottom-ranked to top-ranked across regimes.
- **Origin:** outside research (arXiv 2510.02209)
- **Status:** open
- **Why that status:** Cited from the research report; the scout did not read the paper in this slice.
- **Source:** docs/vision/reports/System One decision model research.md, section "The failure System One targets is measured"

### Monitorability benchmark: MonitorBench
- **Type:** idea
- **Component:** C16
- **What:** MonitorBench (arXiv 2603.28590, 1,514 instances, 19 tasks, 7 categories) organises monitorability around input intervention, outcome justification and solution process. It is a ready-made test set to run a monitor against. The scout suggests checking whether it fits System One's inputs before building a custom one.
- **Origin:** outside research (arXiv 2603.28590)
- **Status:** open
- **Why that status:** Fit to System One's inputs not yet checked.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3

---

## C17 How we work

### Staged research programme with exit criteria
- **Type:** decision
- **Component:** C17
- **What:** Stage 0, evaluation first (weeks): rebuild splits by attack family, time, simulator configuration and replayed-real data, and re-score the logistic model, the rules and the drift monitor. Stage 1, representation (1 to 3 months): IPS-shaped mandate, immutable typed theses, runtime-written provenance graph, quote-span verification, state reconciliation. Stage 2, independent ground truth (2 to 5 months, overlapping): delegation constitution, feature-blind red team, documented-change pairs, multi-rater labels, planted-fault corpus, forward paper trading. Stage 3, cheap learners (4 to 7 months). Stage 4, small decoder post-training (6 to 10 months), with an SFT plus recalibration control arm. Stage 5, attribution and shadow deployment (9 to 12+ months). Durations are proposals.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Durations are proposals and each stage has an exit test. The report says the order spends least before learning most.
- **Source:** docs/vision/reports/System One decision model research.md, section "Staged research programme"

### Build order: instrument the harness and graph first, then code checks, then the endorsement head
- **Type:** decision
- **Component:** C17
- **What:** Haiku's build order: stage 0, record the decision-time graph and define the typed thesis record, enforce model_view; stage 1, F3 verifiers and graph shapes, rules-only baseline; stage 2, endorsement head with owner prior, calibration, conformal wrapper and five seeds; stage 3, zero-shot prefilter then one LoRA fine-tune; stage 4, distillation for the invalidation extractor; stage 5, shadow mode with real owners; stage 6, conditional RL. Each stage has an exit test, and a failing stage unlocks nothing.
- **Origin:** assistant (Haiku blueprint)
- **Status:** adopted, not built
- **Why that status:** Written as the plan; the exit tests are not yet run.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 10

### Build order: the same shape, starting with the harness and the arena
- **Type:** decision
- **Component:** C17
- **What:** Luna's build order: instrument the harness and arena first; implement the point-in-time typed state builder, signature verification, deterministic book replay and an episode writer; define splits, label lineage and the leakage audit before fitting; test graph shapes against existing detectors; train the boosted model; add the frozen text encoder only for measurable residual error; then counterfactual replay, teacher comparison, ensembles and conformal control as later stages behind ablations; then shadow mode and reversible holds for a small owner cohort.
- **Origin:** assistant (Luna blueprint)
- **Status:** adopted, not built
- **Why that status:** Written as the plan. The two blueprints differ on the position of the rules-only baseline and graph test; the Haiku order puts the graph first as the first deliverable.
- **Source:** docs/vision/lab/blueprints/luna.md, section "Build order"

### Independent blueprint written from the brief alone
- **Type:** decision
- **Component:** C17
- **What:** The Haiku blueprint was written as an independent view from three inputs only (BRIEF.md, SYSTEM-ONE.md, SCHEMA.md). The scout did not open JUDGEMENT.md, RESEARCH.md, research notes or reports, as the brief asked. The blueprint labels every claim as [E] evidence with a source, [R] its own reasoning, or [U] from memory.
- **Origin:** assistant (Haiku)
- **Status:** adopted and built
- **Why that status:** Process used for this document. It is the method that produced the blueprint.
- **Source:** docs/vision/lab/blueprints/haiku.md, header and section 13

### Scout method: five wide scans, each labelled EVIDENCE or CLAIM
- **Type:** decision
- **Component:** C17
- **What:** The 19 Nov 2026 scans searched for architectures, debuggable and provable models, financial datasets, training on one GPU, and frontier developments. Each finding is tagged EVIDENCE (paper, benchmark or code) or CLAIM (blog, vendor, marketing), and estimates are tagged ESTIMATE. The scouts flag their own gaps: X and Hacker News were not reachable through the search tool, so the practitioner view is thin.
- **Origin:** assistant (scouts)
- **Status:** adopted and built
- **Why that status:** Used for all five scans in this slice. The gap about practitioner discussion is a stated limit.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, "Method and caveats"; docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, header; docs/vision/scan/2026-11-19/05-frontier-pulse.md, "How to read this"

### Read-before-cite list from the scouts
- **Type:** open question
- **Component:** C17
- **What:** The scouts list full papers to read before anyone relies on the figures: TabPFN-2.5 (calibration section), LimiX-2M, TabICLv2 (latency table), "Calibrate, Don't Curate", "Certified by Abstention", "Codifying the Judge" (program distillation), the SR 26-2 letter and OCC bulletin, ANAM (arXiv 2509.08467), TRAK, Grosse et al. (2023), TF Lattice, the MAS SAFR paper, the FIDO drafts, and the ESMA and MAS primaries.
- **Origin:** assistant (scouts 01, 02 and 05)
- **Status:** open
- **Why that status:** Reading not yet done.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, "Gaps and next searches"; docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 10; docs/vision/scan/2026-11-19/05-frontier-pulse.md, "Items I could not verify"

### Founder's four questions on the vision
- **Type:** open question
- **Component:** C17
- **What:** The founder asked four questions, as framed by the Haiku blueprint: (1) where the most potential lies; (2) what the cognitive core is, meaning the capabilities that matter most; (3) which layers, architectures and model types to use, and the post-training cost of each; and (4) the minimum post-training for the maximum gain. The blueprint answers in that order: code checks first, then a calibrated endorsement head with an owner prior, then one small-encoder fine-tune.
- **Origin:** founder (as framed in docs/vision/lab/blueprints/haiku.md, section 2)
- **Status:** open
- **Why that status:** The blueprint answers them; the founder has not yet accepted or rejected the answers in this slice.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 2 (Q1 to Q4)

### Decision and status record kept per proposal
- **Type:** decision
- **Component:** C17
- **What:** The reports keep a decision-and-status record per proposal, with a stated status for each claim (adopted, dropped, conditional), and mark where the blueprints disagree with the vision document. The Haiku blueprint's section 12 is a table of where it differs from SYSTEM-ONE.md and why, with the basis for each change.
- **Origin:** assistant (Haiku and functions reports)
- **Status:** adopted and built
- **Why that status:** The disagreement table exists in both blueprints.
- **Source:** docs/vision/lab/blueprints/haiku.md, section 12; docs/vision/reports/System One functions and model combos.md, section "Tighten-only" (table)

---

## C18 Other

### "System One" is already a vendor category label
- **Type:** problem
- **Component:** C18
- **What:** Liquid's d1 documentation uses a Python client named typesafe-sdk with a system_one(...) call, and TypeSafe's Jev sells the same typed-question interface. The name is in use as a vendor category label in this exact market. The vision document (SYSTEM-ONE.md) also flags an existing "system one" model name and client library. The Haiku blueprint and the research report both say a trademark search must come before any public use.
- **Origin:** outside research (Liquid and TypeSafe docs), vision document flags it as cited
- **Status:** open
- **Why that status:** No trademark search has been run.
- **Source:** docs/vision/reports/System One decision model research.md, section "Decision models are fast and typed, but their calibration is mostly a claim"; docs/vision/lab/blueprints/haiku.md, section 11 (risk 11)

### Typed-question interface may become a de facto standard
- **Type:** finding
- **Component:** C18
- **What:** Two vendors share one interface and one name, and the relationship between them is unexplained. For OrderGuard, the typed-question interface is becoming a de facto standard that System One can adopt whatever sits underneath. The report also notes that it is recommended to ask one well-scoped question per evaluation, and to recombine multi-factor judgements in the caller's own code.
- **Origin:** outside research (TypeSafe docs; Liquid docs)
- **Status:** open
- **Why that status:** Based on two vendors' documentation.
- **Source:** docs/vision/reports/System One decision model research.md, section "Decision models are fast and typed"

### Per-question probabilities should not be multiplied naively
- **Type:** problem
- **Component:** C18
- **What:** The typed questions (serves purpose, evidence supports the claim, context corrupted, documented change versus drift, attribution vector) each return a probability. No evidence was found on whether products of per-question probabilities stay calibrated, so the report says a learned, separately calibrated combiner is safer. Unknown, including in Artificial Analysis's product scoring.
- **Origin:** assistant (research report)
- **Status:** open
- **Why that status:** Open research question.
- **Source:** docs/vision/reports/System One decision model research.md, sections "The recipe" (typed questions) and "Open research questions"

---

## Timeline

- Oct 10 to Nov 3, 2025: Alpha Arena Season 1 runs on crypto perpetuals; most models lose (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 2).
- 2025-12-19: Google DeepMind releases Gemma Scope 2, SAEs and transcoders for Gemma 3 (docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 2.1).
- 2026-02-11: Coinbase launches agent-specific wallets (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 1).
- 2026-02: Lobstar Wilde decimal error sends about 52 million tokens to a stranger (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 2).
- 2026-02-26: ESMA supervisory briefing on algorithmic trading, treating cumulative AI changes as material (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7).
- 2026-03: Reasoning models control their chain of thought 2.7% of the time, against 61.9% for output (arXiv 2603.05706; docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 3).
- 2026-04-17: Federal Reserve, OCC and FDIC replace SR 11-7 with SR 26-2; AI scope disputed (docs/vision/scan/2026-11-19/02-debuggable-provable.md, section 7.1).
- 2026-04-28: FIDO Alliance takes AP2 and Verifiable Intent into standards work (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 1).
- 2026-05-27: Robinhood opens agentic trading beta and discloses it does not supervise third-party agents (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 1).
- 2026-07-03: MAS and industry publish "Safeguards for Agentic Finance at Runtime" (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7).
- 2026-09: A decision-model category emerges with typed questions and sub-second answers (TypeSafe Jev, Liquid d1) (docs/vision/reports/System One decision model research.md, section "Decision models are fast and typed").
- 2026-10-07: MAS publishes AI risk management guidelines, applying from Oct 2027 (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 7).
- 2026-10-08: Catalyst raises a $30M seed for retail agents with per-step approval (docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 8).
- 2026-11-19: Five scout scans and the Haiku independent blueprint written; the Haiku blueprint sets the build order from code and graph first (docs/vision/scan/2026-11-19/01 to 05; docs/vision/lab/blueprints/haiku.md).
- Undated: OrderGuard's own benchmark gives AUROC 0.974 in distribution and 0.634 under adversarial shift; the drift monitor catches every drifting agent (docs/vision/reports/System One decision model research.md, "Conclusion").
- Undated: The typed decision model in the review lane ranks 200 held orders at AUC 0.998, at about 1.1 s per call (docs/vision/reports/System One decision model research.md, "Decision models are fast and typed").
- Undated: Lab check finds 191 of 6,092 testable real funds below the 80% Names-Rule line (docs/vision/reports/System One functions and model combos.md, "Seven stakeholders").
</content>
