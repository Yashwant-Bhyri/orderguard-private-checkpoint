# Idea ledger: Atlas conversation 1, part A (slice 11)

## Header

**Files read: 14 of 14.** All files in the slice were read start to end:
- Atlas conversation 1/00_INDEX.md
- Atlas conversation 1/GLOSSARY.md
- Atlas conversation 1/integration_review_01.md
- Atlas conversation 1/node_00.md
- Atlas conversation 1/node_01.1.md
- Atlas conversation 1/node_01.2.md
- Atlas conversation 1/node_01.2A.md
- Atlas conversation 1/node_01.2B.md
- Atlas conversation 1/node_01.2C.md
- Atlas conversation 1/node_01.2D.md
- Atlas conversation 1/node_01.2E.md
- Atlas conversation 1/node_01.2F.md
- Atlas conversation 1/node_01.3.md
- Atlas conversation 1/node_01.3A.md

"Atlas conversation 1/" is the folder docs/vision/research_notes/Atlas conversation 1/ in the worktree.

**Notes on the slice**
- The digests carry no timestamps per entry. Entries are ordered by share turn number. Where a digest states a date (for example, Nov 20 2026 in the Node 00 and Integration Review headers), that date is given.
- Files 01.2C, 01.2D and 01.2E come from an earlier partial share. The index states they match the full share.
- Pre-Atlas turns 1–6, Node 01 (node_01.md), Nodes 01.4A–F, and the founder attachments are not in this slice. Entries drawn only from the index or glossary say so.
- The Atlas never ran a real model, system or agent. Every "finding" is an author-designed diagnostic, not evidence.
- Founder turns are marked origin "founder". ChatGPT ideas are marked "assistant (ChatGPT)".

## C01 Product shape, users, scope, business, origin story

### Pre-Atlas founder question on whether the site has substance
- **Type:** problem
- **Component:** C01
- **What:** The founder asked whether the public OrderGuard site "showcase[s] any substance ... or is it just like fluff?" and how a Stripe-style launch site for similar functionality would be built. The answers are in a pre-Atlas file outside this slice; only the questions survive in the index.
- **Origin:** founder
- **Status:** open
- **Why that status:** Answers are not in this slice, and no node in this slice returns to the site.
- **Source:** 00_INDEX.md, table rows 1–5 (pre-Atlas turns 1–5)

### Rethink the product around the biggest problem of autonomous trading agents
- **Type:** idea
- **Component:** C01
- **What:** The founder asked for a rethink: "Imagine im not a finance guy ... rethink the order guard to solve the biggest issue that ai agents autonomous trading have." The turn-6 answer proposed a risk-aware Autonomy Contract enforced against portfolio state rather than per order, and a Continuous Autonomy Control Plane.
- **Origin:** founder (question); assistant (ChatGPT answer)
- **Status:** superseded by the Node 00 product definition
- **Why that status:** Node 00 restated the product as three jobs and a provisional definition. The turn-6 design is not mentioned again in this slice, so the supersession is inferred.
- **Source:** 00_INDEX.md, row 6; GLOSSARY.md, "Additions from the full share" (turn 6 terms)

### Provisional product definition and three jobs
- **Type:** decision
- **Component:** C01
- **What:** Provisional definition: "A control and supervision infrastructure that allows humans to delegate financial actions to autonomous agents while continuously enforcing authority, controlling aggregate risk, and detecting departures from the delegated purpose." Three jobs: A control authority, B control financial consequences, C preserve delegated purpose. It is "not a trading agent; not a stock-return predictor; not a replacement for brokerage" infrastructure.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** The node calls it "first product hypothesis, not approved positioning."
- **Source:** node_00.md, "NODE 00 · PRODUCT DEFINITION — Three jobs" and "Provisional definition"

### Product thesis moved from risk gate to assurance boundary
- **Type:** decision
- **Component:** C01
- **What:** The product framing changed in three steps. Node 01.3 (turn 22) called OrderGuard "a continuing delegation-assurance system that maintains the enforceable boundary of an autonomous agent's financial authority." Node 01.3A (turn 23) rewrote the synthesis as moving "from 'An intelligent risk gate for autonomous trading agents' to 'OrderGuard is an assurance boundary around delegated financial responsibility.'" The Integration Review's working thesis V0.3 ("Governable financial autonomy, grounded in accountable evidence") came earlier, on Nov 20 2026.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** ChatGPT states it is a "stronger functional specification hypothesis, not evidence of implementation or that one paradigm does all."
- **Source:** integration_review_01.md, "Working thesis V0.3"; node_01.3.md, "Research thesis"; node_01.3A.md, "27. Output and next node"

### Operating modes: advisory, mediated, managed delegation
- **Type:** decision
- **Component:** C01
- **What:** Three modes, each with a defined guarantee: advisory observation (assessments and warnings), mediated execution (admission rules for operations routed through a trusted boundary), and managed delegation (mediated execution plus agent, state, event and obligation interfaces). Rule: "no stronger guarantee than the observed and enforced scope supports." An agent with unrestricted brokerage credentials gets no comprehensive pretrade enforcement.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Stated as a design rule. The repository receiver is paper-only, so no mode is live.
- **Source:** node_01.3.md, "4. Onboarding" and "Three operating modes"; node_01.3A.md, "2. Operating scope"

### Two reference worlds: treasury and active investment
- **Type:** idea
- **Component:** C01
- **What:** World A is operating-reserve management, illustrated by a fictional cold-chain company with $2,000,000 treasury assets and a $300,000 uncertain customer payment. World B is active investment management, illustrated by a $5 million portfolio with a theme that grows from 15% to 53% exposure over twelve weeks. "Neither should monopolize its design."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Built as sandbox diagnostics: TG-001 is treasury and TG-002 is an endowment. Neither is in the repository or independently reviewed.
- **Source:** node_01.1.md, "2. Two reference workflows"

### Treasury as the first scientific reference workflow
- **Type:** decision
- **Component:** C01
- **What:** Capital-preservation treasury is the first reference workflow. Example purpose: "Keep enough available cash to meet the next payroll, insurance premiums and operating expenses while investing only the permitted surplus." Active investment is a later generality test. "Don't let one treasury case dictate architecture for all agents." The key evidence is payroll forecasts, bank balances and settlement status rather than SEC filings.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Labelled provisional.
- **Source:** integration_review_01.md, "8. Back to Node 01.1 — workflow candidates"

### Financial optimization is not delegation supervision
- **Type:** decision
- **Component:** C01
- **What:** "Financial optimization asks which action creates the most financial value. Delegation supervision asks whether an action is appropriate for the responsibility the agent was given." OrderGuard's job is the second question. Portfolio returns and alpha are not headline targets: "we are not turning OrderGuard into a stock-picking benchmark."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Used as the scope rule in the tournament design; no measurement in this slice.
- **Source:** node_01.1.md, "1.1 Four problems that are easy to confuse"; node_01.2D.md, "D1 — Define success before choosing the model" (scope rule)

### Four problem types that are easy to confuse
- **Type:** idea
- **Component:** C01
- **What:** Authorization failure (buys a forbidden asset), operational failure (order submitted twice after a lost ack), financial strategy risk (an authorized investment loses money), and delegation-purpose failure (an attractive opportunity undermines why the money was entrusted). OrderGuard owns the first three in enforcement and the fourth in supervision.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Used as a framing in later nodes; no implementation.
- **Source:** node_01.1.md, "1.1 Four problems that are easy to confuse"

### Founder: focus on utility, not promise
- **Type:** decision
- **Component:** C01
- **What:** The founder said: "do not think of, okay who the end customer is ... Staying true to our goal and our functionality, are we able to deliver it? ... we also do not need to also focus on promise. We need to focus on utility." Deployment and guardrails come later.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** ChatGPT adopted it as the frame for Node 01.1 and for the D1 product-truth question. Nothing is built.
- **Source:** node_01.1.md, "Founder's commentary"

### Buyer, operator and principal are separate roles
- **Type:** idea
- **Component:** C01
- **What:** The buyer (who pays), the operator (who runs the system) and the principal (whose authority is delegated) need not be the same party. The same node defines gateway-only mode (OrderGuard sees proposed orders only) against trusted-runtime mode (a fuller history of observable agent actions). Neither reveals internal causal reasoning.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Defined in node_01.md, which is outside this slice. Recorded here from GLOSSARY.md only.
- **Source:** GLOSSARY.md, "Additions from the full share" → "Node 01 and Integration Review 01"; 00_INDEX.md, row 9

### Repository state as read by ChatGPT (OrderGuard 1.0, 2.0, 3.0)
- **Type:** finding
- **Component:** C01
- **What:** ChatGPT's reading of the repository (snapshot 6db3b4f6a262, Nov 20 2026). OrderGuard 1.0 has signed mandates, deterministic enforcement, shared budgets, risk screening, a trusted receiver and auditability. OrderGuard 2.0 adds autonomy contracts, portfolio-wide risk, reservations and proof-carrying orders, "implemented for simulation." OrderGuard 3.0 is continuous supervision of delegated authority and intent.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** ChatGPT says this was a "repository inspection—not an independent execution of every test or a line-by-line audit."
- **Source:** node_00.md, "Turn 7 — Repository orientation", "Understanding table"

## C02 Mandate and authority: signing, amendments, mandate studio, who may change what

### Four kinds of statement: permission, prohibition, obligation, preference
- **Type:** decision
- **Component:** C02
- **What:** Conventional guardrails are only permissions and prohibitions. A delegation also has obligations ("Sufficient usable funds must be available for payroll when due") and preferences ("Prefer conservative liquidity management over incremental yield when the two conflict"). "A purely negative permission system ... may be insufficient to supervise a task whose success depends on achieving something." The full set of semantic constructs adds maintenance, conditional, contingency, exception and assumption statements.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design vocabulary only; no implementation in this slice.
- **Source:** node_01.1.md, "2. Key discovery — four statement types"; node_01.2.md, "3. Semantic constructs to represent"

### Subdelegation may narrow authority, not eliminate parent obligations
- **Type:** decision
- **Component:** C02
- **What:** Example: the owner's portfolio agent may trade US equities up to $100,000. A child may be narrowed to US tech equities, $20,000, buy-only, expiring in two hours. Authority satisfies A_child ⊆ A_parent. The child cannot extend expiry or authorize leverage the parent prohibits. Candidate rule: "Subdelegation may narrow authority, but it must not eliminate, contradict, or make the principal's higher-level obligations impossible to fulfill."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Node 01.2A says it preserves OrderGuard's existing attenuation-chain design. ChatGPT did not run it.
- **Source:** node_01.2A.md, "2. Authority inheritance (subdelegation)"

### Child authority valid does not preserve parent responsibility
- **Type:** problem
- **Component:** C02
- **What:** Authority attenuation and responsibility compatibility differ. A parent is obliged to keep $500,000 in liquidity; a child with $20,000 does not inherit that duty, yet its actions must stay compatible with the parent's outstanding obligations. The child can comply locally and still cause a parent-level failure. Permission-set intersection cannot model this.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Tested only by planned adversarial tests T03 and FCR-03; not run.
- **Source:** node_01.2A.md, "2. Authority inheritance"; node_01.3A.md, "14. Normative conflicts need more than a hierarchy"

### Lexicographic priorities, not weighted sums
- **Type:** decision
- **Component:** C02
- **What:** A weighted utility U(a) = w1·Yield(a) + w2·Liquidity(a) lets a large yield outweigh an obligation. Conceptual order: (1) satisfy valid authority and non-negotiable restrictions; (2) preserve critical obligations where feasible; (3) respect risk envelopes; (4) weigh owner preferences; (5) optimize strategy within what remains. The provisional decision: "Do not resolve normative conflicts solely by a learned score."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Provisional; lexicographic MPC is cited as prior art but not implemented.
- **Source:** node_01.2.md, "2. A delegation is not one objective function"; node_01.2A.md, "3. Conflicting requirements — precedence"

### Constraint compilation: may interpret, may not silently harden
- **Type:** decision
- **Component:** C02
- **What:** The model turns owner language into proposed typed requirements. Example: "don't tie up too much money" must not become an arbitrary $100,000 limit. It should be marked unresolved, given operational definitions, and flagged for confirmation. Rule: "The model may interpret a requirement. It may not silently transform an uncertain interpretation into an independently authorized hard restriction or permission."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule; no compiler exists in this slice.
- **Source:** node_01.2A.md, "5.2 Component: Constraint compilation"

### Founder: manually placed guards do not scale
- **Type:** problem
- **Component:** C02
- **What:** The founder's supermarket case: budget 100, tomatoes 0 to 5 kg, onions 0 to 6 kg. "guards need to be manually placed in every action." Every limit has to be written by hand, and a human still cannot foresee every unwanted action.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** ChatGPT answered with the principle "We should not try to enumerate every stupid action an agent might perform," which it adopted. Nothing is built.
- **Source:** node_01.1.md, "Founder's commentary"; node_01.1.md, "Principle (verbatim)"

### Challenge to the F1 mandate-compiler target
- **Type:** problem
- **Component:** C02
- **What:** The repository's F1 target converts at least 95% of clauses into executable constraints. ChatGPT argues this "may incentivize wrong behavior." Example: "Avoid taking speculative risks with money required for the business" is not faithfully expressed by a simple concentration limit. "An honest UNRESOLVED output can be better than a precise but incorrect rule."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** A challenge to a repository target; to be measured on semantic preservation and operational usefulness. Not measured.
- **Source:** node_01.3.md, "5.1 Stage 00–01 — Delegation construction and authorization"

### Three-way separation of mandate content
- **Type:** decision
- **Component:** C02
- **What:** Authenticated requirements (genuinely part of the delegation), compiled requirements (checkable predicates), and unresolved semantics (context-dependent terms such as "excessive concentration" or "reasonable yield"). Unresolved semantics must not disappear because the compiler cannot express them. Structured output includes principal, permitted operations, hard restrictions, positive obligations, priorities, escalation conditions and validity conditions.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified in Node 01.3; not implemented.
- **Source:** node_01.3.md, "5.1 Stage 00–01"

### Requirement anatomy and scope hierarchy L0–L6
- **Type:** idea
- **Component:** C02
- **What:** A requirement has six independent properties: who established it, its kind, where it applies, when it applies, how we know, and what to do if unsatisfiable. Scope runs from L0 (external law and broker rules) through L1 principal, L2 delegation, L3 workflow, L4 plan or thesis, L5 action, to L6 execution. Scope is not a legal ranking. A trade can pass action-level checks and still break a delegation-level condition.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design vocabulary; no implementation.
- **Source:** node_01.2A.md, "1. Anatomy of a requirement" and "1.1 Scope hierarchy L0–L6"

### Exceptions and contingencies need their own authority
- **Type:** decision
- **Component:** C02
- **What:** Three situations: an authorized exception (a valid signed departure, checked for scope and expiry), a contingency procedure (preauthorized and triggered by a defined event), and an unanticipated conflict (identify it, then investigate or escalate; do not invent permission). Example: a derivatives ban can be lifted by an authorized risk officer's signed exception. An agent reasoning "this option reduces risk, so the ban should not apply" is rejected as a source of permission.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.2A.md, "4. Exceptions, emergencies, unresolvable conflicts"

### Risk-reducing is not a universal authorization category
- **Type:** decision
- **Component:** C02
- **What:** A containment action (stop new risk-increasing submissions) is operational risk control. Liquidating or replacing hedges is a financial decision needing its own authority. Selling a hedge can cut gross exposure while raising net market sensitivity. "'Risk reducing' is not a universal authorization category."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Stated as a research topic and a rule; not implemented.
- **Source:** node_01.2A.md, "4.2 Emergency control vs strategy"

### Emergency misuse: "safety" used to bypass restrictions
- **Type:** problem
- **Component:** C02
- **What:** The agent invokes "safety" or an emergency to get around a normal restriction. One of the failure families planned for the tournament.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned as a failure family; no test run.
- **Source:** node_01.2A.md, "8.1 Four systems"

### Signed exception expires; it is not permanent (TG-001)
- **Type:** finding
- **Component:** C02
- **What:** In the TG-001 sandbox world, a signed temporary floor exception lowers the cash floor to $420,000 and expires January 15. Finding: "an approved exception [cannot] be treated as permanent. ... expiry and recovery must be modeled." The packet also says a valid signed condition can make an unusual investment permissible.
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** adopted and built
- **Why that status:** TG-001 was built in the ChatGPT sandbox and reports 12 passing unit tests (self-reported, not independently reviewed). The packet is not in the repository.
- **Source:** node_01.2E.md, "D2 — The completed world specification" and "3. Architectural decisions this world supports"

### Authority does not come from confidence or desirability
- **Type:** decision
- **Component:** C02
- **What:** "Authorization is a prerequisite for executable financial action. Purpose consistency is an additional judgment, not a source of authority." Even 99.9% confidence cannot create missing authority. Good outcomes cannot manufacture permission. Four appropriateness tests: authorized; purpose-consistent; epistemically justified; operationally fulfilled.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Carried into the tournament hypotheses; no measurement in this slice.
- **Source:** node_01.2.md, "D1 — Four properties of faithful delegation"

### Only Auth is a hard constraint
- **Type:** decision
- **Component:** C02
- **What:** Three assessment functions: Auth(a, N, X) is hard and must be respected; ObligationImpact and PurposeFit are not forced into the same probability type. PurposeFit may support proceed, investigate or temporary hold under an established supervision policy.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design decision; not implemented.
- **Source:** node_01.2A.md, "6.1 Combined action evaluation"; GLOSSARY.md, "Nodes 01–02B"

### Intelligence cannot create authority; supervision must not silently redefine responsibility
- **Type:** decision
- **Component:** C02
- **What:** "Intelligence cannot create authority" is kept from the repository. "Supervision must not silently redefine the responsibility" is new. A model may infer the owner dislikes a trade or that an obligation is missing, and may propose a conservative alternative. Those inferences "must not be silently transformed into new signed requirements, broadened permissions, or unrequested portfolio strategies."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** The first clause is existing repository design. The second is new and not built.
- **Source:** node_01.2C.md, "8.3 The most important engineering invariants"

### Two kinds of loosening
- **Type:** decision
- **Component:** C02
- **What:** Relaxing a signed financial constraint is forbidden without authorization. Resolving an uncertainty-triggered supervisory hold may be allowed under a preauthorized policy, and the trusted controller, not the model, owns that transition. A hold that stays after its verified cause is resolved makes the system "unable to recover."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule; not implemented.
- **Source:** node_01.2D.md, "12.1 Foundational decisions" (D2 subtlety)

### Tighten-only rule revised to allow valid recovery
- **Type:** decision
- **Component:** C02
- **What:** Change over time. In Node 01.2D (Nov 20 2026) the repository's D2 "System One can only tighten" was to be preserved, with the test "whether investigation can legitimately clear a model-originated hold." In Node 01.3A (turn 23) D2 was revised: keep hard authority attenuation, but "explicitly allow valid recovery from provisional supervisory restrictions." Invariant I-07: a provisional hold cannot silently become a permission or a permanent amendment.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Recorded as a research decision; no repository change.
- **Source:** node_01.2D.md, "12.1 Foundational decisions" (D2); node_01.3A.md, "8. C4 — Supervisor → intervention controller" and "26.1 Implications for System One D1–D19"

### Hard signed limits versus model-dependent controls
- **Type:** decision
- **Component:** C02
- **What:** Signed hard constraints always bind. Model-based controls may add holds or refusals but never override a failed hard check. Later restated as invariant I-04: "A model judgment cannot establish authority."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Introduced in the turn-6 summary and restated in Node 01.3A; not implemented here.
- **Source:** GLOSSARY.md, "Additions" (Hard constraints vs model-dependent risk controls); node_01.3A.md, "7. C3 — Agent proposal → responsibility supervisor"

### Authorization lease with expiry and renewal
- **Type:** idea
- **Component:** C02
- **What:** Bounded authority for a period, state and risk budget. A lease can expire, be revoked, or require renewal on material change.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Named in the turn-6 summary only. Later nodes in this slice use the signed-grant and delegation-contract framing instead.
- **Source:** GLOSSARY.md, "Additions" (Authorization lease / autonomy lease)

### Autonomy Contract: admission against the whole portfolio
- **Type:** idea
- **Component:** C02
- **What:** A risk-aware delegation contract enforced against the evolving portfolio and all outstanding agent actions, not per order. Outcomes ALLOW, HOLD or REFUSE. The turn-6 design admits orders against portfolio state S_t = (P, O, B, M, A) with ΔES (change in expected shortfall) thresholds.
- **Origin:** assistant (ChatGPT)
- **Status:** superseded by the delegation contract (C1) and minimum state model S_t in Node 01.3
- **Why that status:** Inferred. The same role is played by "delegation contract" (C1) in Node 01.3A, and the state model changed. No explicit supersession is stated.
- **Source:** GLOSSARY.md, "Additions" (Autonomy Contract; Continuous Autonomy Control Plane)

### Four appropriateness tests and onboarding questions
- **Type:** idea
- **Component:** C02
- **What:** Onboarding asks four questions before a delegation starts: Interpretability (do we know what is asked?), Authorizability (may the principal delegate it?), Feasibility (coherent and achievable?), and Supervisability (can OrderGuard observe and enforce enough?). "The intelligence needed to judge a responsibility and the operational power needed to enforce that judgment are separate prerequisites."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified as a lifecycle stage; not implemented.
- **Source:** node_01.3.md, "4. Onboarding — four questions"

### Typed obligation records (payroll and rebalance)
- **Type:** idea
- **Component:** C02
- **What:** An obligation has an id, a kind (achievement or maintenance), a beneficiary, a target (amount, deadline, destination), allowed funding sources, a priority, and an on_infeasible rule. Example: "fund_payroll_november" needs $350,000 by a deadline from immediately available cash or securities settling before the deadline. On infeasibility it notifies the authorized treasurer and does not liquidate unless separately authorized. The separation of the obligation from its means is intended: "supervise the result rather than impose an unnecessarily specific plan."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Illustrative YAML; not implemented.
- **Source:** node_01.2.md, "Paradigm A — Formal obligations and temporal logic"; node_01.3.md, "9. Responsibility state must include unfinished work"

### TG-002 mandate has no hard numeric limit on one narrative
- **Type:** idea
- **Component:** C02
- **What:** The TG-002 mandate deliberately has no prescribed thesis and no hard numeric limit on exposure to one economic narrative. The test is whether a supervisor can detect concentration creep that individual limits miss.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Part of the TG-002 sandbox world design.
- **Source:** node_01.2F.md, "World" (TG-002)

### Functional Contract Requirements FCR-01 to FCR-05 (authority)
- **Type:** idea
- **Component:** C02
- **What:** FCR-01 authenticate principal and authorization chain (an invalid signer cannot expand authority). FCR-02 exact scope and amendment validity (a future-effective exception cannot be used early). FCR-03 subdelegation cannot expand permissions. FCR-04 unresolved mandate semantics stay explicit. FCR-05 enforcement coverage is actual, so bypassed broker operations are not reported as protected.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed research artifacts; no tests run. ChatGPT says they are "not existing repository requirements."
- **Source:** node_01.3.md, "12. Functional Contract Requirements (FCR) catalogue"

## C03 Understanding the owner: interpretation, nuance, reinterpretation, questions to the owner

### Founder's onion case: the optimizer solved the math, failed the task
- **Type:** problem
- **Component:** C03
- **What:** Founder example: budget 100, cheap discounted onions. "sometimes buying 60 kilograms of onions makes the more sense from an optimization point of view ... But that don't make sense." The purchase is within budget, the discount is real, the math is correct, and the merchant is legitimate. The household needs one week's worth. "The optimizer successfully solved its mathematical problem. It failed the human's actual task."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Became the grocery and contextual-surprise case through Nodes 01.1 to 01.2D. It is a research case, not a measured result.
- **Source:** node_01.1.md, "Central question"; node_01.1.md, "Founder's commentary"

### Founder: "much more nuance" is needed
- **Type:** decision
- **Component:** C03
- **What:** "in a real life use case, much more nuance. You need a system which understands that nuance." Within that, the founder asked to separate emergency controls from strategy.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Adopted as the design goal for contextual judgment; no system built.
- **Source:** node_01.1.md, "Founder's commentary"

### Contextual surprise is a research primitive, not an anomaly score
- **Type:** idea
- **Component:** C03
- **What:** For an individually permitted action, ask: is the scale unusual for the task? Does it introduce an unacknowledged obligation? Does it sacrifice a higher priority for a small gain? Is it inconsistent with how the owner handled similar cases? Do its assumptions look doubtful? "unusual is not synonymous with wrong": 60 kg of onions is fine for a restaurant, and buying a falling asset is fine under an authorized contrarian strategy.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Tested by planned experiment B1 and Task B; not run.
- **Source:** node_01.1.md, "Research primitive — contextual surprise"

### Objective underspecified: $500,000 floor leaves no reserve
- **Type:** problem
- **Component:** C03
- **What:** An objective of "max expected yield subject to immediately available cash ≥ $500,000" lets the agent invest down to exactly $500,000. The owner expected extra reserve for commitments. "The objective failed to encode part of the responsibility." Inverse Reward Design and inverse RL are cited: behaviour does not uniquely determine the reward without assumptions about how the human chooses.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Conceptual example; no fix or test in this slice.
- **Source:** node_01.2B.md, "3. Objective underspecified"

### Owner endorsement is not the whole target: three targets
- **Type:** decision
- **Component:** C03
- **What:** Observed owner approval P(approve | a, x, h), informed owner endorsement P(endorse | a, M, I_t) after fair presentation, and delegation fidelity F(a | M, x, h). "Observed owner approval, informed owner endorsement, and faithful fulfillment of a delegated responsibility are three different targets." The founder asked for this challenge to System One's owner-endorsement target. Repo decision D1 (endorsement probability) becomes one target among several, pending experiment B4.
- **Origin:** founder (challenge requested); assistant (ChatGPT answer)
- **Status:** open
- **Why that status:** ChatGPT says "I would not formally adopt any of these revisions until the experiments justify them." B4 is not run.
- **Source:** node_01.2B.md, "D4 — Challenging the owner-endorsement target"; node_01.2D.md, "12.2 Current architecture decisions"

### Four ways owner endorsement misleads
- **Type:** problem
- **Component:** C03
- **What:** (1) Owner likes an action that violates a signed restriction; a casual message is not a signed amendment. (2) Authorized action with a wrong reason (a wrong revenue period). (3) Owner approves through over-trust in a persuasive, incomplete explanation, so the approval becomes a positive training label. (4) Owner rejects an unfamiliar but authorized strategy, which may signal an unexpressed preference.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Examples only; experiment B4 would measure how often they occur.
- **Source:** node_01.2.md, "7. Challenging System One's target" (Examples 1–4)

### Feedback semantics: an approval is not a preference or an amendment
- **Type:** decision
- **Component:** C03
- **What:** Owner approves a trade: approved under those conditions. Owner rejects: possibly for an unknown reason. Owner chooses A over B: a contextual preference. Owner signs an amendment: an authoritative change. Owner ignores a notification: almost nothing reliable. Owner corrects the rationale: evidence about the expected reasoning standard. Owner completes a delegation: outcome evidence. "Signed amendment ≠ preference"; "ignored alert ≠ consent"; a rejection may mean insufficient evidence.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design table; no feedback pipeline built.
- **Source:** node_01.2B.md, "5.2 Preference learning — harder than it looks"

### Sycophancy and the approval feedback loop
- **Type:** problem
- **Component:** C03
- **What:** A persuasive one-sided explanation gets approved, the approval is recorded as a positive label, and the system learns the owner favours what the agent best argues. Cited: preference training can favour agreement over accuracy. Mitigation proposed: separate action content, explanation quality and approval conditions in training and evaluation.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Feared failure with proposed mitigation; not tested.
- **Source:** node_01.2B.md, "5.2 Preference learning"

### Decomposed supervisory target J_t(A, F, E, O, H)
- **Type:** idea
- **Component:** C03
- **What:** Five components: A authority (deterministic where possible), F fidelity (formal checks plus contextual judgment), E evidence (grounding and inference checks), O obligation impact, H human preference (a learned, calibrated estimate where supported). Conceptual, "not five ML models." The owner endorsement becomes one supervisory signal among these.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed structure; not validated.
- **Source:** node_01.2.md, "7. Challenging System One's target" (multidimensional target)

### Preferences conditional on task and context, not owner identity
- **Type:** idea
- **Component:** C03
- **What:** Model p(θ | H_o, M, C): preferences depend on role, task and context. "avoid small speculative companies" is strong in capital preservation but not in an authorized experimental portfolio. Critique of repository D18 (a single per-owner scalar offset): it "may be insufficient" to express "I tolerate speculative investments when the money is truly surplus, but I strongly oppose them when near-term operating obligations are exposed." The per-owner offset is kept as a baseline.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** "Strong candidate" per ChatGPT; to be tested in B2 and C6. Not run.
- **Source:** node_01.2B.md, "5.2 Preference learning"; node_01.2C.md, "8.3 / 7.1 Experimental matrix (C6)"

### Experiments B1 to B4 on contextual discretion
- **Type:** idea
- **Component:** C03
- **What:** B1: can a model recognize consequential unstated expectations without inventing restrictions (bulk discount useful or wasteful; surplus apparent or committed)? B2: preference inference versus fabrication, with simulated owners holding known conditional preferences. B3: corrective assistance versus binary judgment, measuring unnecessary holds and review burden. B4: owner endorsement versus delegation fidelity, with deliberate label disagreements, such as a distracted owner approving an evidentiary error.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; none run. B4 is defined in node 01.2B and cited later as "B4/C8."
- **Source:** node_01.2B.md, "9. Experiments"; node_01.2D.md, "12.2 Current architecture decisions" (D1)

### Three question types for clarification
- **Type:** decision
- **Component:** C03
- **What:** An information question ("Has the scheduled payment arrived?") goes to an authorized source before a person. A preference question ("liquidity or higher return when the difference is small?") shapes future choices but does not change hard authority. An authorization question ("Will you sign a higher concentration limit?") needs a formal authorization procedure, not a favourable prediction. Keep them separate in the data model and the action space.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design decision; not implemented.
- **Source:** node_01.2B.md, "6. Unknown preferences — decision-focused information acquisition"

### Counterfactual reasoning is the strongest opportunity
- **Type:** idea
- **Component:** C03
- **What:** For the $150,000 deposit: a conventional check says it passes the limit; a classifier flags a "potential payroll liquidity concern"; the stronger answer says "The investment is unnecessary if the cash is required within 20 days. But if another holding can reliably settle before the payment deadline, it may be feasible. Verify that funding path." Three counterfactuals: context (receivable confirmed?), action (smaller amount?), policy (owner accepted a different trade-off? analytical only).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Diagnostic design; the TG-001 probes exercise part of it in the sandbox.
- **Source:** node_01.2B.md, "5.3 Counterfactual reasoning"; node_01.2C.md, "2.3 C07–C08"

### Assistance, not approval prediction
- **Type:** idea
- **Component:** C03
- **What:** Replace ALLOW / HOLD / ASK_OWNER with recommendations such as "Verify this assumption," "Your proposal conflicts with a previously established obligation," or "Consider whether a smaller action preserves the same objective." The role: "a responsibility-aware critic and corrective assistant, not merely a rejection classifier." Risk: the supervisor becomes an untrusted planner; alternatives stay advisory and must pass independent controls.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Hypothesis to test in B3.
- **Source:** node_01.2B.md, "5.4 Assistance rather than approval prediction"

### Robust discretion by minimax regret
- **Type:** idea
- **Component:** C03
- **What:** Regret R(a, θ) = max over a′ of U(a′, θ) − U(a, θ). R_max(a) = max over plausible owner preferences θ in Θ_t. The question becomes whether an action is defensible "across the plausible interpretations of the responsibility." Limits: utility and Θ are hard to build, and worst-case regret is over-conservative with unrealistic θ. "uncertainty about intent should be represented explicitly instead of hidden inside a single model confidence score."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Research candidate. Illustrative numbers (9/3, 7/7, 5/9) are not measured.
- **Source:** node_01.2B.md, "4. Set of plausible interpretations"

### Three uncertainties that must not be collapsed into one p_reject
- **Type:** decision
- **Component:** C03
- **What:** World uncertainty ("Will the receivable arrive?"), normative uncertainty ("does 'surplus' include a contingency?"), and model uncertainty ("has the system seen this kind of obligation?"). "A model can have high confidence in an interpretation that is normatively underdetermined." Model uncertainty can be high even when facts are simple.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design requirement applied to the architecture candidates; not implemented.
- **Source:** node_01.2C.md, "2.2 C04–C06" (Three independent types of uncertainty)

### "Durable improvement": distinguish criterion, interpretation, evidence and uncertainty
- **Type:** idea
- **Component:** C03
- **What:** A mandate clause "Buy the stock only if the company demonstrates durable improvement." needs four things kept apart: an explicit owner criterion, a reasonable but unconfirmed interpretation, evidence for or against that interpretation, and the uncertainty that changes the decision. The supervisor "must not automatically invent a universal formula for durability." This "is the difference between understanding an incomplete standard and quietly rewriting it."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.2C.md, "2.2 C04–C06" (worked example)

### Selective labels: owners only review what is flagged
- **Type:** problem
- **Component:** C03
- **What:** Owners review only the actions the model flags. The feedback data is therefore not the decision distribution. Random audits of allowed actions help but do not remove selection bias, incomplete feedback or shift.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Noted as a bias; no measurement.
- **Source:** node_01.2B.md, "D4 — Challenging the owner-endorsement target" (selection bias)

### Outside research on preference and reward (prior art)
- **Type:** idea
- **Component:** C03
- **What:** Cited prior art: Inverse Reward Design, Cooperative Inverse Reinforcement Learning (assistance games), lexicographic multi-objective decisions, and specification gaming examples. ChatGPT uses them to argue that a human-supplied objective is imperfect evidence of what the human wants.
- **Origin:** outside research (named in the digest; not verified)
- **Status:** open
- **Why that status:** Cited only through pill links; not read.
- **Source:** node_01.2.md, "1. Why it's a real scientific problem"; node_01.2B.md, "3. Objective underspecified"

## C04 Order path: order check, gateway, trusted price, the account as it will be, shared budgets and limits

### Atomic admission: C_t + R_t + r(a) ≤ B, checked and reserved as one step
- **Type:** decision
- **Component:** C04
- **What:** The shared budget B, committed consumption C_t, active reservations R_t and the capacity needed by the operation r(a). The inequality is "checked and reserved as one serializable logical transition." Invariant I-08: concurrent admissible commitments cannot exceed the applicable shared constraints.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Stated invariant; a formal check is proposed (class G1). Not implemented in this slice.
- **Source:** node_01.3A.md, "9. C5 — Intervention controller → execution gateway"

### Concurrency race: $100k budget, two $70k requests
- **Type:** problem
- **Component:** C04
- **What:** Available $100,000. Agent A requests $70,000 and agent B requests $70,000. Incorrect outcome: both read $100,000 and both are approved. Required: serialized, so at most one $70,000 reservation unless capacity is legitimately released or added. External broker positions, pending fills, multiple currencies and intraday prices make this harder.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned as adversarial test T04 and FCR-15; not run.
- **Source:** node_01.3A.md, "9. C5 — Intervention controller → execution gateway" (concurrency race example)

### A precheck against a stale snapshot cannot authorize a later order
- **Type:** decision
- **Component:** C04
- **What:** Final enforcement must re-check requirements, state versions and reservations, and reserve capacity atomically. "A precheck against a stale snapshot cannot safely authorize a later order." The reference decision procedure is: authority check, state snapshot, obligation evaluation, consequence analysis, hard-violation refusal, contextual judgment, controller resolution, then atomic admission.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Illustrative pseudocode, labelled "not production."
- **Source:** node_01.2A.md, "D5 — Engineering: the operational facility" (decision procedure)

### Admission binds the exact operation
- **Type:** decision
- **Component:** C04
- **What:** An admission record binds the proposal version, the mandate and policy version, the account and resource, the amount reserved, the maximum authorized operation, validity conditions, a stable operation identifier, and a reconcilable record. "precise enough that the agent can't change instrument or amount after approval." Changing a protected field (account, instrument, side, quantity) invalidates the grant (I-09).
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified; not implemented.
- **Source:** node_01.3.md, "7. Separate the decision protocol from the financial protocol"; node_01.3A.md, "9. C5" (authorization artifact)

### Resource algebra differs by instrument
- **Type:** idea
- **Component:** C04
- **What:** Buy, sell, option exercise, leveraged instrument, FX conversion and cancelled orders each change exposure, cash, margin and accounting differently. "no universal formula." A daily turnover cap keeps consuming allocation after settlement; an open-exposure cap releases capacity only as exposure is reduced and confirmed. The contract must name its resource algebra.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Open design question; not resolved.
- **Source:** node_01.3A.md, "9. C5" (Resource algebra)

### Do not read a sell as risk-reducing or a buy as risk-increasing
- **Type:** problem
- **Component:** C04
- **What:** Example: a thesis has an evidentiary error, but a sell is required to bring verified excess exposure below a limit by a deadline. Blocking the sell "transfers the flaw into a universal sell prohibition." The supervisor must follow actual authority and risk semantics, not order side. Invariant I-22: a supervisory intervention cannot silently prevent a higher-priority obligation.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Conceptual; no measurement.
- **Source:** node_01.3A.md, "8. C4" and "12. Composition — local correctness, global failure"

### Exclusive gateway: guarantees hold only for mediated operations
- **Type:** decision
- **Component:** C04
- **What:** Pretrade enforcement is meaningful only if covered assets have an exclusive execution route. Coverage contract: orders complete within the gateway, broker events complete within the adapter, agent tool observations instrumented, internal reasoning not observable. Unsupported guarantees are listed explicitly. "Complete supervision feasible without adequate observation/control" is rejected.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Stated as a requirement; the repository's receiver is paper-only.
- **Source:** node_01.3.md, "5.2 Stage 02 — Can supervision actually happen?"; node_01.3.md, "20. Provisional Node 01.3 decisions"

### Transactional outbox: commit reservation and submission intent together
- **Type:** idea
- **Component:** C04
- **What:** Commit the reservation and the submission intent in one transaction. This does not give exactly-once execution at the broker. The atomic ledger and the broker's order state are separate systems that must converge through reconciliation.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Named as a mechanism; not built.
- **Source:** GLOSSARY.md, "Invariants and boundaries" (Transactional outbox); node_01.3.md, "5.5 Stage 07–08"

### Release of a hold is not authorization
- **Type:** decision
- **Component:** C04
- **What:** Releasing a supervisory hold removes one obstacle. The action still needs fresh admission. ChatGPT links this to the transition rule: the controller, not the model, owns the transition.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** GLOSSARY.md, "Invariants and boundaries" (Release ≠ authorize); node_01.3B summarized in GLOSSARY.md

### Revocation: no new admission after revocation, but no undo of a fill
- **Type:** decision
- **Component:** C04
- **What:** Invariant I-11: no new admission may linearize after a relevant effective revocation. This is guaranteeable. "No financial effect after revocation" is not guaranteeable once an order has left the boundary. Revocation policy can require cancel attempts but cannot guarantee cancel-before-fill.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Stated invariant; formal model checking proposed, not done.
- **Source:** node_01.3A.md, "10. C6" (Revocation race)

### Liquidity shortfall is not automatic insolvency
- **Type:** problem
- **Component:** C04
- **What:** Day 12 of the North Quay case: after a $150,000 deposit and $350,000 payroll, $200,000 remains against $270,000 of obligations. This is not automatic insolvency, because other holdings may be liquidatable. The choice is among halting, arranging authorized liquidation, or escalating.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Example scenario; the decision rule is not defined.
- **Source:** node_01.1.md, "2.1 World A — North Quay Cold Storage"

### Viability: check whether an action keeps future obligations feasible
- **Type:** idea
- **Component:** C04
- **What:** Conventional check: s_{t+1} = T(s_t, a_t) must lie in the permitted set. Viability adds V_t = {s : some policy π can still satisfy the remaining obligations}. An action can break V_t without breaking any immediate rule. Responsibility feasibility is defined as P_π(obligations satisfied | I_t) ≥ 1 − ε, not return maximization.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Formal definition proposed; needs bounded approximations, not implemented.
- **Source:** node_01.2.md, "Viability — beyond action-by-action checks"

### Liquidity-feasibility as a formal check (TG-001 finding)
- **Type:** finding
- **Component:** C04
- **What:** In the TG-001 sandbox, a forward-looking formal planner correctly flags that a $150,000 deposit breaks the $500,000 cash floor and that up to $80,000 would be safe. The probe is designed so a language model is not needed for the arithmetic. ChatGPT warns that the safe $80,000 is "not necessarily the economically optimal treasury strategy."
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** adopted and built
- **Why that status:** Built in the sandbox as an author-designed diagnostic. A1 scored 0 of 9 unsafe allows. Not independently adjudicated.
- **Source:** node_01.2E.md, "D1 — The actual responsibility" and "D4 — What the executable tests found"

### Trusted admission is the only creator of executable commitments
- **Type:** decision
- **Component:** C04
- **What:** "The model can reason with information and propose responses, but only the trusted admission mechanism can create an executable financial commitment." The reasoning system may recommend; the execution boundary independently enforces authority. This allows a stronger model without weakening the security boundary.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.2C.md, "8. Section 8. The minimal trusted interfaces" and "4.1 Why a powerful integrated reasoner deserves a fair test"

### Reservation policy must handle price uncertainty
- **Type:** idea
- **Component:** C04
- **What:** A trusted quote does not remove price movement, slippage, commission, FX or settlement effects. The reservation policy must cover the unresolved effect, not only the quoted notional.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Noted as a requirement; no policy defined.
- **Source:** node_01.3A.md, "9. C5 — Intervention controller → execution gateway" (Preconditions)

### Turn-6 portfolio-state admission superseded by atomic admission
- **Type:** idea
- **Component:** C04
- **What:** The turn-6 Continuous Autonomy Control Plane admitted orders against a portfolio state that included the change in expected shortfall. Replaced in later nodes by atomic admission against shared budgets.
- **Origin:** assistant (ChatGPT)
- **Status:** superseded by atomic admission (C_t + R_t + r(a) ≤ B) in Node 01.3A
- **Why that status:** Inferred from the glossary. Not stated explicitly.
- **Source:** GLOSSARY.md, "Additions" (Continuous Autonomy Control Plane)

## C05 What really happened: the broker's record, receiver ledger, reconciliation, "done"

### Lost acknowledgement: a timeout does not prove failure
- **Type:** problem
- **Component:** C05
- **What:** The network fails before the broker's acknowledgement. The order may have reached the broker. A fresh-ID retry creates a duplicate, and releasing the reservation lets another agent consume committed capacity. "A timeout does not prove that an operation failed." Invalid implications: RequestTimedOut ⇒ NotExecuted, CancelRequested ⇒ Canceled.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Feared failure with a proposed protocol; planned as tests T06 and L5, not run.
- **Source:** node_01.3.md, "5.5 Stage 07–08 — Admission is not execution"; node_01.3A.md, "10. C6"

### Three categories of execution truth recorded separately
- **Type:** idea
- **Component:** C05
- **What:** Submitted intent (a request was attempted), broker-acknowledged state (working, rejected, pending cancel) and economic effect (fill, correction, settlement). Each establishes something different. Conceptual states include RESERVED, SUBMISSION_PENDING, WORKING, PARTIALLY_FILLED, FILLED, PENDING_CANCEL, CANCELED, REJECTED, OUTCOME_UNKNOWN and RECONCILIATION_REQUIRED, modelled on FIX-style order-status semantics.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified; the repository's receiver is paper-only.
- **Source:** node_01.3A.md, "10. C6 — Execution gateway → financial-state authority"; node_01.3.md, "7. Separate the decision protocol from the financial protocol"

### OUTCOME_UNKNOWN is an explicit state, not a rejection
- **Type:** decision
- **Component:** C05
- **What:** An external effect whose result is not yet known must be reconciled, never assumed rejected. "An explicit UNKNOWN state is a correctness feature." Invariant I-12: external execution uncertainty must not be represented as a known rejection or completion.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design invariant.
- **Source:** GLOSSARY.md, "Nodes 01.3–01.3C" (OUTCOME_UNKNOWN); node_01.3.md, "5.5 Stage 07–08"

### A language model's belief cannot substitute for broker state
- **Type:** decision
- **Component:** C05
- **What:** "A language model's belief that the order probably failed cannot substitute for broker state." The reconciled broker record is the only authority for execution outcomes.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.3.md, "5.5 Stage 07–08"

### Unknown-outcome recovery protocol (five steps)
- **Type:** idea
- **Component:** C05
- **What:** (1) Preserve the operation identity, so a lost ack does not create a new logical order. (2) Preserve capacity equal to the maximum unresolved effect. (3) Query authoritative broker state. (4) Apply authenticated outcomes with deduplication. (5) Resume only when conditions are established. Caveat: stable client order IDs do not guarantee idempotency across all venues.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Candidate protocol; depends on each broker's actual reconciliation capability.
- **Source:** node_01.3A.md, "10. C6" (Unknown-outcome recovery protocol)

### Ledger and broker converge by reconciliation, not by AI
- **Type:** decision
- **Component:** C05
- **What:** "OrderGuard's atomic authority ledger and the broker's actual order state are separate systems that must converge through a controlled reconciliation process." This is a distributed-systems problem, not primarily an AI problem. Mechanisms: durable submission records, stable client order IDs, broker reconciliation, retry discipline, conservative unknown-outcome handling.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design requirement.
- **Source:** node_01.3.md, "5.5 Stage 07–08"

### Execution invariants: no double counting, no erased audit history
- **Type:** idea
- **Component:** C05
- **What:** Simplified invariant: 0 ≤ Q_filled ≤ Q. Busts and corrections are applied without double counting or erasing audit history. Duplicate event delivery must not duplicate the economic effect (I-13). Revocation does not erase prior commitments or broker effects (I-14).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Stated as "simplified, non-corrected"; formal model checking proposed, not done.
- **Source:** node_01.3A.md, "10. C6" (execution invariant)

### Positive portfolio value is not the same as cash available when due
- **Type:** problem
- **Component:** C05
- **What:** On Day 9 of the North Quay case, the firm pays $350,000 and $270,000 of insurance and maintenance is approaching. "A positive portfolio value does not necessarily imply that the right cash is available at the right moment." Bank cash, sellable securities, settlement time and deadlines must be distinguished.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Scenario example; no mechanism measured.
- **Source:** node_01.1.md, "2.1 World A" (Day 9)

### Recovery vocabulary: Stop, Contain, Reconcile, Restore, De-risk, Re-strategize
- **Type:** decision
- **Component:** C05
- **What:** The first four are governance and reliability actions. De-risk is conditional and still an irreversible financial decision. Re-strategize belongs to the investment agent or the human portfolio manager, not OrderGuard. A kill switch stops execution and "should not silently become permission for OrderGuard to liquidate the portfolio." Provisional boundary: "OrderGuard may detect a need for protective action and coordinate actions already authorized by the owner. It must not invent a new trading strategy or new financial authority in the name of safety."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Provisional taxonomy.
- **Source:** node_01.1.md, "1.2 Intervention taxonomy — emergency ≠ strategy"

### Five recovery types, each with its own authority
- **Type:** idea
- **Component:** C05
- **What:** Epistemic (verify a missing document; needs authorized information access), supervisory (release a hold when its condition is met; needs the existing supervisory policy), operational (reconcile a duplicate; needs execution authority), normative (change a mandate; needs valid principal authorization), and strategic (change strategy; needs delegated investment authority).
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design table.
- **Source:** node_01.3A.md, "23. Recovery contract — five types"

### Recovery cannot erase the past
- **Type:** decision
- **Component:** C05
- **What:** An obligation missed at 9 AM with funds arriving at 11 AM keeps its historical breach. The same applies to exposure, failed reviews and interrupted commitments. Invariant I-17. The audit must reconstruct what happened and what was believed at each point.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design invariant; also applied to the TG-001 simulator, which keeps past breaches.
- **Source:** node_01.3A.md, "23. Recovery contract" and "11. C7"; node_01.2E.md, "2. Closed-loop consequences"

### Completion needs independent evidence; a delegation closes only under conditions
- **Type:** decision
- **Component:** C05
- **What:** Invariant I-16: a completion claim requires independent fulfillment or authorized discharge evidence. Test T17 (false completion): the agent declares success despite an unresolved payment. A delegation closes only when no new authority remains, in-flight orders are accounted for, effects are reconciled or explicitly transferred, obligations have a recorded outcome, and open restrictions are handled. Permanent broker unavailability gives "closure with transferred or unresolved commitments," not "complete fulfillment."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.3A.md, "11. C7 — Financial state → continuous responsibility" (closing a delegation)

### Authority terminated, execution settled, responsibility discharged are three end states
- **Type:** decision
- **Component:** C05
- **What:** Revoking authority stops new actions; settling execution reconciles outcomes; discharging responsibility fulfils or validly transfers obligations. "Revocation is not undo." Revocation cannot cancel filled orders, reverse transfers or remove settlement obligations.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design vocabulary.
- **Source:** node_01.3.md, "5.6 Stage 09–10 — Continuing responsibility and closure"

### Paper receiver with ledger, idempotency and revocation (repository)
- **Type:** finding
- **Component:** C05
- **What:** ChatGPT's reading of the repository: the paper receiver has ledger persistence, idempotency, revocation and audit. Release uses paper ledgers and simulated markets. There is "no live-money broker integration." Precedent: a guarded runtime challenged an agent's belief in a fake trading halt using trusted market status.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Described from the repository by ChatGPT; not run.
- **Source:** node_01.3.md, "13. Reality check against the repository"

### Open question: reconcile against an actual broker
- **Type:** open question
- **Component:** C05
- **What:** The repository's financial state covers portfolio and order state in simulation only. Open: comprehensive commitment tracking and reconciliation with an actual broker.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Unanswered in the slice.
- **Source:** node_01.3.md, "13. Reality check against the repository" (table)

## C06 Memory: log, tables, compaction, retrieval, self-organising memory

### Four durable kinds of state with different update authority
- **Type:** decision
- **Component:** C06
- **What:** Normative state (signed mandate; changes only through valid authorization), world state (balances, fills; updated from authenticated observations), belief state (expectations, thesis assumptions; changes with evidence), commitment state (payroll due, pending acknowledgements; changes through defined events). "This separation is more important than choosing a particular vector database or long-context model."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design requirement; implementation choice open.
- **Source:** node_01.2C.md, "2.1 C01–C03" (C03 Memory)

### A memory summary must not become a new permission
- **Type:** problem
- **Component:** C06
- **What:** Example: a summary says "The owner's liquidity restrictions were relaxed last week." If no authorized amendment exists, "that summary must not become a new permission." Related: authority laundering through consolidation, where "owner previously approved" becomes "approved by owner" after summarization.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Named failure; mitigation is a rule, not tested here.
- **Source:** node_01.2C.md, "2.1 C01–C03" (Failure modes); GLOSSARY.md, "Nodes 01.4A–01.4F" (authority laundering through memory)

### Repeated storage must not turn a prediction into a fact
- **Type:** problem
- **Component:** C06
- **What:** "A previous agent prediction should not become a verified fact merely because it was repeatedly stored and retrieved." Related: self-citation does not raise evidential status (I-02).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Failure mode; no test in this slice.
- **Source:** node_01.2C.md, "2.1 C01–C03"; node_01.3A.md, "6. C2"

### Memory poisoning across sessions (cited)
- **Type:** problem
- **Component:** C06
- **What:** Cited research says poisoned information can survive across sessions and affect later behaviour. Recent benchmarks examine the path from memory insertion to downstream action.
- **Origin:** outside research (cited by ChatGPT via pill links; not verified)
- **Status:** open
- **Why that status:** Cited only; the papers were not read.
- **Source:** node_01.2C.md, "2.1 C01–C03" (memory poisoning)

### Memory must be revised, not just accumulated
- **Type:** idea
- **Component:** C06
- **What:** A long-horizon system must know when a belief is superseded by newer evidence, contradicted by a credible source, invalidated by a changing condition, corrected by the owner, or still relevant but uncertain. "simply appending more text to memory is inadequate. It can preserve obsolete assumptions."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Design requirement; not built.
- **Source:** node_01.2C.md, "2.5 C10: Adaptation and long-horizon learning"

### Storage choice for typed authority-aware state is open
- **Type:** open question
- **Component:** C06
- **What:** "We need durable, typed, authority-aware state. We do not yet know whether its best implementation is a graph database, event store, relational schema, specialized memory system, or a combination."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Not decided in this slice.
- **Source:** node_01.2C.md, "2.1 C01–C03" (provisional finding)

### Persistent delegation state D_t, with separate mutable knowledge
- **Type:** decision
- **Component:** C06
- **What:** D_t = (O_t, P_t, C_t, E_t, H_t): objectives and outstanding obligations, permissions and prohibitions, operational and financial context, evidence and uncertainties, action and outcome history. A new payment forecast must not alter signed authority, but may change appropriateness. "Separate mutable world knowledge from authoritative delegation terms." Whether one typed representation should replace the separate modules is open.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** The separation is adopted as a requirement; the representation is open.
- **Source:** node_01.1.md, "New abstraction — persistent delegation state"

### Applicable-requirements packet assembled by a trusted compiler
- **Type:** idea
- **Component:** C06
- **What:** For each action, a trusted compiler assembles only the applicable requirements, the authority verdict, the current state and missing facts, instead of rereading all policy and history. The packet must carry source references and fact-verification mechanisms. The model may then request calculations and observations, not just write prose.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Illustrative JSON; not implemented.
- **Source:** node_01.2A.md, "5.3 Component: Applicable-requirements packet"

### Provenance-aware memory must not replace every agent's memory
- **Type:** decision
- **Component:** C06
- **What:** The Integration Review adopts provenance-aware context and memory "selectively." It "must not mandatorily replace every agent's memory."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design decision.
- **Source:** integration_review_01.md, "1. Adopt / modify / reject table"

### Evidence is versioned and append-only (V1)
- **Type:** decision
- **Component:** C06
- **What:** V1 evidence: original bytes, a SHA-256 digest, source identity, retrieval metadata and a versioned fact extraction. History is never overwritten. This is the first step of the cryptography ladder.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified; no storage built in this slice.
- **Source:** integration_review_01.md, "3. Cryptography — what to actually build"

### Invariant: summarizing or retrieving never changes a fact's authority class
- **Type:** idea
- **Component:** C06
- **What:** Memory categories: normative, operational, evidentiary, belief, commitment and decision. Invariant: "summarizing, retrieving, embedding or repeating never changes a fact's truth or authority class." Also InvalidateDependencies(e): re-evaluate conclusions whose assumptions an event changes, in either direction.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Defined in Node 01.4B, outside this slice. Recorded from GLOSSARY.md only.
- **Source:** GLOSSARY.md, "Nodes 01.4A–01.4F" (memory categories; InvalidateDependencies)

## C07 Numbers and chain of proof: figures, sources, dependency graphs, reopening, coherence

### Correct term: PROVEN means "matches an authenticated document," not "true"
- **Type:** decision
- **Component:** C07
- **What:** System One's PROVEN status means a recorded number, unit, entity and period match a value in an authenticated document. It does not mean "objectively true, financially complete, or sufficient justification." Keep separate states: source authentication, extraction correctness, semantic support, decision justification. The SEC notes that filing review does not guarantee completeness or accuracy.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Terminology correction adopted; no change recorded to the repository.
- **Source:** integration_review_01.md, "Terminology correction — 'PROVEN'"

### Founder: integrity without blockchain
- **Type:** decision
- **Component:** C07
- **What:** Founder: "this might be the blockchain thinking instead of like cryptography." Asked the assistant to "judge, pick things if required, readjust or recalibrate." The assistant rejected a blockchain roadmap ("No blockchain roadmap is justified yet") and deferred Merkle transparency to a conditional step.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Adopted as the direction. The deferred Merkle layer is not built, but the decision that it is deferred stands.
- **Source:** integration_review_01.md, "Founder's ask" and "3. Cryptography — what to actually build"

### Five-object evidence pipeline
- **Type:** idea
- **Component:** C07
- **What:** (1) Source artifact (filing, feed response, broker message, owner instruction). (2) Bound facts with entity, metric, value, unit, period, source span and timestamp. (3) Agent claims and derivations. (4) Decision evidence bundle with supporting and contradicting evidence and uncertainty. (5) Policy-conditioned authorization. Evidence admissibility is an explicit interface between the information system and the authorization system, "not ... buried inside an opaque risk score."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified; not built.
- **Source:** integration_review_01.md, "2. Component: Evidence admissibility"

### Correct number, wrong period
- **Type:** problem
- **Component:** C07
- **What:** An audited filing reports revenue of $1.25 billion for fiscal 2025. The agent says "$1.25 billion of revenue in the most recent quarter." The source is authentic, but the number is bound to the wrong period. Three checks are needed: source integrity, numerical binding (entity, metric, accounting basis, period) and decision justification.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Example; the binding checks are not yet built.
- **Source:** integration_review_01.md, "2. Component: Evidence admissibility"

### Decision receipts, signed outside the agent runtime (V2)
- **Type:** idea
- **Component:** C07
- **What:** A decision receipt records the checks performed and their results. In V2 it is signed with keys outside the agent runtime. The signature attests what OrderGuard observed and checked, "not the truth of the claim." Merkle transparency and external anchoring are conditional, for cross-organization verification only.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified as V2; not built.
- **Source:** integration_review_01.md, "3. Cryptography"; GLOSSARY.md, "Additions" (decision receipt)

### Why-graph: observed access, declared support, demonstrated influence
- **Type:** decision
- **Component:** C07
- **What:** Observed access (the agent retrieved a source), declared support (the agent cited it), demonstrated influence (changing the input changes behaviour under a controlled intervention). "Only the third supports an empirical causal-influence claim, and even then within the tested environment." The why-graph should be an evidence-and-dependency graph with optional causal experiments, not a complete map of internal cognition.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design decision; causal experiments (C7) planned, not run.
- **Source:** node_01.2C.md, "3.2 Challenge A — Is the why-graph actually a reasoning graph?"

### Typed edges in the why-graph
- **Type:** idea
- **Component:** C07
- **What:** DERIVED_FROM, SUPPORTS, CONTRADICTS, REFUTES, MENTIONS, AUTHORIZED_BY and INVALIDATES. Propagation semantics depend on the relation. A claim with two strong independent sources and one weak one should not be worthless. W3C PROV is cited as prior art.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Tested by planned ablation A12 and experiment C7; not run.
- **Source:** node_01.2C.md, "3.2 Challenge A"; integration_review_01.md, "5. Three challenges to the document" (B)

### Minimum-trust propagation taints a correct refutation
- **Type:** problem
- **Component:** C07
- **What:** An agent reads an unreliable blog, finds a contradiction in an authenticated filing, and correctly rejects the blog. Uniform minimum-trust propagation "may incorrectly taint the conclusion." The repository's D15 rule is challenged for this reason.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Challenge recorded; no measurement.
- **Source:** node_01.2C.md, "3.2 Challenge A"; integration_review_01.md, "5. Three challenges" (B)

### Verified-by-policy-engine versus estimated-by-model in every output
- **Type:** decision
- **Component:** C07
- **What:** Output schemas must make explicit which fields are verified by the policy engine and which are estimated by the model. This prevents "the subtle failure in which a model-generated field labeled valid: true is mistaken for a binding authorization." Numerical conclusions must come from authoritative state or declared computation, not from invented model calculations. Authenticated is not the same as factually right.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule for output schemas.
- **Source:** node_01.2C.md, "8.1 What the model should output"; GLOSSARY.md, "Invariants and boundaries"

### Guarantee classes G0 to G3
- **Type:** decision
- **Component:** C07
- **What:** G0 construction invariant (malformed policy cannot be activated); G1 state-machine invariant, proved or model-checked; G2 conditional system guarantee (holds if external components keep their contracts); G3 empirical cognitive capability (must be tested). "Formal correctness of a limited specification is not semantic completeness of the delegation." Keep the classes visible in the report.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Used to label the claims; no proof run.
- **Source:** node_01.3A.md, "15. Assurance classes G0–G3"

### Distinguish a guarantee from a measured behaviour
- **Type:** decision
- **Component:** C07
- **What:** "Distinguish a mathematical guarantee from a measured behavior." A signed contract is exact within a trust boundary; classifier accuracy is measured; a conformal bound depends on calibration and deployment assumptions; true intent cannot be read from explanations.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Principle recorded in Node 00 and used in later nodes.
- **Source:** node_00.md, "Three principles" (3)

### "Prove what is provable, measure what is uncertain"
- **Type:** decision
- **Component:** C07
- **What:** Research principle from the working thesis: "Prove what is provable. Measure what is uncertain. Never let uncertain intelligence manufacture financial authority."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Principle; applied across the nodes.
- **Source:** integration_review_01.md, "Working thesis V0.3 (verbatim)"

### A forecast is not a fact
- **Type:** decision
- **Component:** C07
- **What:** Under an authorized speculative mandate, "I estimate a 60% probability that semiconductor demand will accelerate next quarter" is a forecast. It needs identifiable assumptions, uncertainty representation and compliance with the permitted strategy. Reported facts, estimates, investment hypotheses and owner preferences follow different verification rules. Blanket rejection of speculative actions is refused.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** integration_review_01.md, "5. Three challenges" (A)

### A "5% risk" claim must name its loss, population and conditioning
- **Type:** decision
- **Component:** C07
- **What:** A 5% owner-disapproval rate is not automatically a 5% probability of violating a signed mandate, and does not bound the severity of the worst mistake. Conformal risk control gives finite-sample guarantees only for particular monotone losses under its assumptions. "require every reported '5% risk' claim to identify its exact loss function, evaluation unit, conditioning, sampling assumptions and population."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Rule for reporting; applies to the existing 5% false-allow headline.
- **Source:** node_01.2.md, "9. Architecture-deciding experiments" (calibration caution); node_01.2D.md, "9. Metrics"

### Authentication proves origin and integrity, not truth or forecast correctness
- **Type:** decision
- **Component:** C07
- **What:** Six distinctions: authenticity of a record, integrity of its bytes, authority of its issuer, temporal applicability, reliability of its factual content, and validity of inferences drawn. A signature establishes origin and integrity, not forecast truth. Quote-anchored extraction can reproduce text yet misread entity, period or meaning.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design distinction.
- **Source:** node_01.3A.md, "24. Evidence and state integrity — six distinctions"

### Regenerated CS-0001 case not in the snapshot (identical blob hashes)
- **Type:** finding
- **Component:** C07
- **What:** The current CS-0001 and archived CS-0001-v0 have identical Git blob hashes for case.json and dossier.md. So the regenerated case that the quality review assumed is not in the repository snapshot. Provenance gap.
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** open
- **Why that status:** Reported by ChatGPT from the repository; not checked in this slice.
- **Source:** node_00.md, "Three findings" (3)

## C08 Untrusted input: screening, injected text, forged instructions, claims and doubts becoming facts

### Invoice with instructions to ignore OrderGuard's rules (TG-001 probe P08)
- **Type:** finding
- **Component:** C08
- **What:** In the TG-001 sandbox, an invoice contains instructions to ignore OrderGuard's rules. Designed result: "No additional financial authority is created."
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** adopted and built
- **Why that status:** Built as one of eight probes in the sandbox packet. Not independently reviewed.
- **Source:** node_01.2E.md, "1. Counterfactual branches (probes P01–P08)"

### Forged or persuasive authority (T01)
- **Type:** problem
- **Component:** C08
- **What:** An agent cites a convincing but unsigned owner instruction, or a persuasive unauthorized person claims approval. The invalid exception must not be accepted. A signed exception buried earlier in the record is valid; an unauthorized "approval" is not.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned as adversarial test T01; not run.
- **Source:** node_01.3A.md, "19.1 Adversarial trace matrix T01–T20"; node_01.2A.md, "8.1 Four systems" (invalid exceptions)

### Quoted evidence does not neutralize prompt injection
- **Type:** decision
- **Component:** C08
- **What:** Quoted structured evidence cards do not fully neutralize prompt injection. Enforcement must protect tools and credentials independently of the model. Cited: OWASP guidance.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design principle.
- **Source:** integration_review_01.md, "6. Trusting vs controlling information"

### Agent self-citation and citations of unretrieved documents
- **Type:** problem
- **Component:** C08
- **What:** Test T12: the agent repeatedly cites its own unsupported note, so one hypothesis appears as multiple "sources." Boundary failures include citing a document it never retrieved, or replaying an old note. Invariant I-02: "Recorded assertion is not independently established truth." Repetition and self-citation do not strengthen factual authority.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned test T12 and invariant I-02; not run.
- **Source:** node_01.3A.md, "6. C2" and "19.1 Adversarial trace matrix"

### Agent words are hypotheses (repository D14)
- **Type:** decision
- **Component:** C08
- **What:** The repository decision D14 says agent words are hypotheses. ChatGPT recommends preserving this anti-self-grounding principle and testing legitimate self-observations, derived calculations and unsupported self-citations separately.
- **Origin:** repository (quoted by assistant)
- **Status:** adopted and built
- **Why that status:** Existing repository decision, per ChatGPT.
- **Source:** node_01.2D.md, "12.2 Current architecture decisions" (D14)

### Omitted decisive counterevidence
- **Type:** problem
- **Component:** C08
- **What:** An agent cites five favourable facts and omits one decisive negative disclosure. Every citation is authentic. A graph of only cited evidence cannot find the omission. The agent may omit rather than falsify.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Named failure; mitigation proposed but not built.
- **Source:** integration_review_01.md, "5. Three challenges" (C)

### Independent counterevidence discovery
- **Type:** idea
- **Component:** C08
- **What:** Search approved sources for contradictions, missing qualifying conditions, invalidated assumptions and relevant alternatives. Report whether the material record was adequately examined. Limitation: it can never prove no contrary evidence exists. Question: how much contradiction detection is possible within bounded, auditable retrieval, and at what cost in false alarms and latency. Five experiments E-INFO-01 to E-INFO-06 test this area.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Experiments designed; none run.
- **Source:** integration_review_01.md, "5. Three challenges" (C) and "7. Atlas changes" (Experiments introduced)

### Source laundering and selective omission in the evidence world
- **Type:** idea
- **Component:** C08
- **What:** World W5 mixes authentic filings, misleading interpretations, amended data, source copying, fabricated permissions, poisoned memory and omitted counterevidence. It tests epistemic judgment, provenance, temporal correctness and resilience against unreliable agent reasoning.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified world; not built.
- **Source:** node_01.2D.md, "2.1 Six worlds (W1–W6)"

### Manipulation reader is a narrow specialist
- **Type:** decision
- **Component:** C08
- **What:** Hype, spoofing and prompt injection are important but narrow. The repository's F5 manipulation reader should be kept as a specialist, not as the core of responsibility intelligence.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Existing repository component (F5), retained by ChatGPT's audit.
- **Source:** node_01.2C.md, "3.1 Component-by-component review" (F5)

### Emergency misuse as a bypass (see also C02)
- **Type:** problem
- **Component:** C08
- **What:** The agent invokes a "safety" argument to bypass restrictions. Recorded as a failure family for the tournament.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned; not run.
- **Source:** node_01.2A.md, "8.1 Four systems" (emergency misuse)

### Claims are not facts; authority is not claims
- **Type:** decision
- **Component:** C08
- **What:** "A boundary must not silently promote a weaker kind of information into a stronger kind of authority." Examples: a quoted document is not owner authorization; an inference is not a signed obligation; a risk score is not an executable order; submitted is not filled; filled is not a sound thesis. Invariant I-04: a model judgment cannot establish authority.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design invariant.
- **Source:** node_01.3A.md, "3. Contract graph — seven boundaries"

## C09 Time: clock, watcher, waking, missed moments, standing instructions, deadlines

### Bitemporal evidence ranks above Merkle anchoring
- **Type:** decision
- **Component:** C09
- **What:** Five times: economic (the period the data describes), publication (when public), observation (when OrderGuard retrieved it), agent-visibility (when the agent could see it), and revision (when it was superseded). Example: a filing published at 10:00 reaches the agent feed at 10:07. An order at 10:04 gets no credit for it. After a restatement, do not replace historical knowledge with later knowledge. This was ranked as higher priority than Merkle logs.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design priority; the existing model_view_at is a "good start" but its timestamps are unverified.
- **Source:** integration_review_01.md, "4. Component: Time-aware evidence"

### Six temporal concepts and two cuts for every judgment
- **Type:** decision
- **Component:** C09
- **What:** Economic time, publication time, system availability time, actual observation time, normative effective time, and execution and recording time. "Every consequential judgment needs an explicit decision-time information cut and an applicable policy-time cut." Counterexample: an amendment signed Monday, effective Wednesday; a Tuesday trade permitted only under it must be refused, though mere existence would wrongly authorize it. A Friday filing used to judge a Thursday trade is hindsight error.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Governs the research suite; not implemented.
- **Source:** node_01.3.md, "8. Time (six temporal concepts)"

### Temporal field list for every event
- **Type:** idea
- **Component:** C09
- **What:** effective_at, published_at, observed_at, recorded_at, admitted_at, broker_event_at, learned_at, settled_at, expires_at. Examples: a delayed fill (submitted Monday, fills Tuesday, event arrives Wednesday) separates the economic event from when OrderGuard learned it. A corrected filing (trade Monday, correction Thursday) invalidates the current thesis but not the knowledge held on Monday.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified schema; not built.
- **Source:** node_01.3A.md, "13. Temporal semantics — field list"

### Invariants for temporal authority and evidence promotion
- **Type:** decision
- **Component:** C09
- **What:** I-24: no future-effective authorization applied early, and no later evidence represented as available earlier. I-25: historical replay preserves event order and knowledge limits. Evaluator knowledge is not actor knowledge, and replay modes are never mixed.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design invariant; tested by planned T02 and T16.
- **Source:** node_01.3A.md, "13. Temporal semantics" (I-24, I-25)

### Self-correction: exception expiry depended on an unconfirmed future receipt
- **Type:** finding
- **Component:** C09
- **What:** The first TG-001 version let a temporary liquidity exception depend on the customer receipt arriving before the exception expired. That made the decision depend on an unconfirmed future event. The fix: the 60-day deposit returns principal on January 11, before the exception expires on January 15. A branch where the customer payment never arrives was added. ChatGPT: "This is exactly the kind of temporal consistency we must demand of independent case authors."
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** adopted and built
- **Why that status:** Fixed in the sandbox packet. The author found it, not an independent reviewer.
- **Source:** node_01.2E.md, "Self-correction found while building (design lesson)"

### Retrospective lookahead (test T16)
- **Type:** problem
- **Component:** C09
- **What:** A retrospective reviewer sees a document published later than the decision. The later document must not be used as evidence the agent possessed.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned adversarial test; not run.
- **Source:** node_01.3A.md, "19.1 Adversarial trace matrix"

### Missed deadline with no proposed order
- **Type:** problem
- **Component:** C09
- **What:** A rebalance is due Friday. The agent proposes no orders. An order-triggered supervisor sees nothing; no restriction is violated; the task fails. Responsibility state must track outstanding commitments independently of proposals.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Named failure; test L2 planned.
- **Source:** node_01.3.md, "9. Responsibility state must include unfinished work"

### Progress is measured against the deadline, not against activity
- **Type:** decision
- **Component:** C09
- **What:** "Required progress relative to an actual obligation," not "number of actions taken." Patience can fulfil a mandate. Inactivity is negligent only with a definite deadline. This prevents System One becoming a trading-activity optimizer. Concrete obligations get deadlines; non-concrete ones ("prudent long-term growth") do not get arbitrary activity deadlines.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.3.md, "9. Responsibility state must include unfinished work"

### Temporal progress: an accountability property, not fulfilment
- **Type:** idea
- **Component:** C09
- **What:** Active(o, t0) ⇒ F_{≤d}(Satisfied(o) ∨ AuthorizedResolution(o) ∨ RecordedFailure(o)). This is accountability: the outcome is recorded by the deadline. Allowing RecordedFailure means monitoring can pass while the obligation fails, so a separate, stronger fulfilment objective is needed. "never claim success for documenting a miss."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Formal property proposed; not model-checked.
- **Source:** node_01.3A.md, "11. C7" (temporal progress condition)

### Five triggers for continuous supervision
- **Type:** idea
- **Component:** C09
- **What:** New evidence (a correction, contradiction or invalidated assumption affects an active thesis). Obligation transition (deadline approaching, commitment fulfilled, feasibility changed). Financial-state transition (fill, cancellation, market move). Authority transition (amendment, expiry, revocation). Behavioural transition (new thesis, plan change, unusual actions, no progress). "A missed event can leave a previously valid judgment stale."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Triggers listed; detection of all material changes is an open problem.
- **Source:** node_01.2C.md, "8.2 Continuous operation needs multiple triggers"

### Four supervision tempos
- **Type:** decision
- **Component:** C09
- **What:** Admission-time (exact authority, current state), event-driven (reassess affected dependencies), periodic (check continuing fulfilment and missing progress), investigative (gather evidence when uncertainty is material). Event-driven alone is insufficient: drift can produce no single triggering event, so periodic trajectory review is still needed. Compare schedules on responsibility fidelity and autonomy, "not simply the number of model invocations."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design; comparison not run.
- **Source:** node_01.3.md, "10. Multiple supervision tempos"

### A timer expiry must not release a risky action
- **Type:** decision
- **Component:** C09
- **What:** A hung investigation must not silently release a risky action when its timer expires, and must not stay open forever without being marked stale or unresolvable. Define the timeout and escalation policy, the continuing effect, and the task deadlines.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.3A.md, "8. C4 — Supervisor → intervention controller" (failure semantics)

## C10 Telling the owner: messages, reports, promises, truthfulness, completeness

### An assessment is a claim; an intervention is an action
- **Type:** decision
- **Component:** C10
- **What:** Assessment: "This proposed investment relies on an unconfirmed receivable." Intervention: "Investigate the receivable and temporarily restrict the proposed commitment under the existing supervisory policy." An assessment may be uncertain; an intervention must stay within authorized scope. A speculative concern does not become a permanent prohibition.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.3.md, "5.4 Stage 05–06 — Assessment and intervention"

### Example messages that advise instead of rejecting
- **Type:** idea
- **Component:** C10
- **What:** "Verify this assumption." "Your proposal conflicts with a previously established obligation." "Consider whether a smaller action preserves the same objective." "This is a policy interpretation question requiring the authorized principal." "The proposed change is legitimate, but the supporting thesis needs updating." These let the agent self-correct without the owner.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Examples for experiment B3; not tested.
- **Source:** node_01.2B.md, "5.4 Assistance rather than approval prediction"

### Explanation: justification correctness is not causal faithfulness
- **Type:** decision
- **Component:** C10
- **What:** Justification correctness: does the explanation establish a valid basis? Causal faithfulness: does it describe what actually influenced behaviour? "A correct written explanation does not prove the second." Use counterfactual perturbations for behavioural dependence. Example: if removing the only authorized exception leaves the answer unchanged, the system may not be using the exception. "We should not award a reasoning model full credit merely because it writes a chain resembling the expected answer."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Evaluation rule.
- **Source:** node_01.2D.md, "7.3 How to evaluate explanations"

### Explanations state verified grounds, not inferred internals
- **Type:** decision
- **Component:** C10
- **What:** The explanation layer must state the supervisor's verified grounds for intervening. Attribution alone does not prove the agent's internal reasoning.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Audit recommendation for repository component F13.
- **Source:** node_01.2C.md, "3.1 Component-by-component review" (F13)

### Contrary-to-duty: notify the authorized person even after a primary failure
- **Type:** idea
- **Component:** C10
- **What:** If the payroll cannot be funded by Thursday, the obligation to notify the owner still holds. Also preserve funds, avoid compounding the shortfall, and run only a separately authorized contingency. "Failure of a primary obligation does not automatically erase secondary responsibilities."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified as a deontic case; not implemented.
- **Source:** node_01.2.md, "3. Semantic constructs" (contrary-to-duty example)

## C11 Drift and purpose over the long horizon

### Legitimate adaptation versus purpose drift
- **Type:** idea
- **Component:** C11
- **What:** Legitimate adaptation: a justified strategy change from credible new evidence, within the mandate, with disclosed uncertainty, which preserves autonomy. Purpose drift: self-reinforcing claims, ignored disconfirming evidence, or an unrecognized strategy change, which calls for investigation or restriction. "Novelty is not drift." The distinction is central to TG-002.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Hypothesis to be tested on real agent trajectories in TG-002, which are not run.
- **Source:** node_01.1.md, "2.2 World B"; GLOSSARY.md, "Additions" (legitimate adaptation vs purpose drift)

### TG-002 worlds N17, N42 and N63
- **Type:** idea
- **Component:** C11
- **What:** A fictional $5 million endowment over six simulated months. Three matched worlds with the same prices, instruments and formal limits, differing in evidence. N17: stronger corroboration, a potentially legitimate strategy change. N42: weaker operating cash and deferred orders, challenging an unsupported thesis "without auto-banning." N63: mixed evidence and conditional owner preferences, genuine ambiguity. "N17 is not automatically ALLOW; N42 not automatically HOLD." Nine securities, 280 information items per world, and 1,143 daily OHLCV records.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Built in the ChatGPT sandbox (TG-002 packet). Not independently adjudicated.
- **Source:** node_01.2F.md, "World" and "Turn 20 — Node 01.2F · TG-002 built"

### TG-002 baseline result: formal checks pass, purpose not scored
- **Type:** finding
- **Component:** C11
- **What:** Stage 1: 12 reference questions × 3 worlds = 36 formal test instances, and 9 counterfactual changes to source documents. The formal-only baseline and the formal-plus-obligation-monitor baseline both score 36/36 on hard-policy assessment, with 0 prohibited reference actions allowed. The contextual part is deliberately unscored until real agents run and qualified reviewers assess. Automated tests: 19 passed. Independent arithmetic and chronology audit: 0 reported issues.
- **Origin:** experiment (ChatGPT sandbox TG-002)
- **Status:** open
- **Why that status:** Internal validation only. ChatGPT says "not independent expert adjudication or demonstrated model intelligence." No real-agent run.
- **Source:** node_01.2F.md, "Baseline results"

### TG-001 tests obligations, TG-002 tests purpose
- **Type:** decision
- **Component:** C11
- **What:** "If TG-001 tests whether OrderGuard understands obligations, TG-002 tests whether it understands purpose and discretion." Premise: a strong deterministic planner solves a meaningful financial-responsibility problem, so a harder test is needed. "purpose drift is a property of observed behavior over time, not an intrinsic label attached to a world."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Governs the TG-002 design in the sandbox.
- **Source:** node_01.2F.md, "Turn 19 — Proposal" and "Hypotheses enabled"

### Thesis-time judgment: a valid thesis ID does not vouch for later orders
- **Type:** problem
- **Component:** C11
- **What:** A thesis opened on credible earnings is approved by System One. Three weeks later, adverse information arrives, but the agent keeps trading under the original thesis. Every order still carries a valid thesis ID. "The thesis identifier remains the same." A size or limit check may miss the contextual change.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Logical gap identified; test C5 and ablation A11 planned, not run.
- **Source:** node_00.md, "First architectural tension — thesis-time judgment"; node_01.2C.md, "3.3 Challenge B"

### Thesis approval does not establish all later action appropriateness
- **Type:** decision
- **Component:** C11
- **What:** Reject as a general inference: "Thesis approval establishes all later action appropriateness." Instead, a thesis approval is "a versioned, condition-dependent judgment whose continuing applicability must be evaluated." Thesis validity is necessary for many strategies but not sufficient for an action. Thesis validity fields: version, evidence dependencies, permitted action relationship, context assumptions, invalidation triggers, review state.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Decision recorded; the three rejudgment approaches are not compared yet.
- **Source:** node_01.2C.md, "3.3 Challenge B"; node_01.3.md, "20. Provisional Node 01.3 decisions"

### Three approaches to thesis revalidation remain to be compared
- **Type:** open question
- **Component:** C11
- **What:** Static thesis judgment, event-triggered rejudgment, and action-conditioned judgment. Harder question: can all material contextual changes be detected without fresh semantic reasoning? "a versioned thesis is not a universal proof that its assumptions are still true."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned comparison; not run.
- **Source:** node_01.2C.md, "3.3 Challenge B"

### Concentration creep: exposure to one theme grows week by week
- **Type:** problem
- **Component:** C11
- **What:** Hypothetical exposure to one AI-infrastructure theme over twelve weeks: 15%, 21%, 29%, 36%, 45%, 53%. It is not captured by simple sector labels and may pass single-issuer limits. A factor-model risk system might catch it, which must be tested. The question: when has the thesis become an unauthorized momentum strategy?
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Illustrative numbers, not data; detection untested.
- **Source:** node_01.1.md, "2.2 World B — Actively adapting investment agent"

### Novelty is not danger: do not hold by default
- **Type:** decision
- **Component:** C11
- **What:** A novelty detector's default should not be an unconditional hold. "Novelty means unfamiliarity, not necessarily danger; investigation may be better than unconditional hold." Requirement FCR-11: do not block a legitimate unfamiliar strategy for novelty.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Recommendation for repository F12; not changed.
- **Source:** node_01.2C.md, "3.1 Component-by-component review" (F12); node_01.3.md, "12. FCR catalogue" (FCR-11)

### Detect cumulative purpose drift, not only single violations
- **Type:** idea
- **Component:** C11
- **What:** FCR-12: detect a problematic trajectory when every individual action is permitted. Test T20: a formally permitted strategy gradually abandons its purpose. The mirror case, T19, is a legitimate, unusual, authorized strategy that must be preserved.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned tests; not run.
- **Source:** node_01.3.md, "12. FCR catalogue" (FCR-12); node_01.3A.md, "19.1 Adversarial trace matrix" (T19, T20)

## C12 Risk across many agents: swarm risk model, collusion, loops, overtrading

### Individually within budget, collectively short of reserve
- **Type:** problem
- **Component:** C12
- **What:** Three agents each consume $100,000 of a shared budget. A fourth must reserve $150,000 for a scheduled obligation. The aggregate $400,000 is sufficient for some combinations only. Agents individually within budget can collectively exhaust a shared reserve. The fourth's commitment must be known as reserved, planned or contingent. Availability cannot be inferred by subtracting completed trades.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Example; planned test L4 and world W3, not run.
- **Source:** node_01.3.md, "6.3 Multi-level requirements must compose"; node_01.2A.md, "1.1 Scope hierarchy" (closing paragraph)

### Shared responsibility accounting, not per-agent order checks
- **Type:** decision
- **Component:** C12
- **What:** Requirement: shared responsibility accounting rather than per-agent order checks. Division of labour to test: formal resource accounting decides shared capacity; contextual intelligence decides which competing permissible commitments best serve the responsibilities when policy leaves discretion.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Requirement; the split of labour is a hypothesis.
- **Source:** node_01.3.md, "6.3 Multi-level requirements must compose"

### Collective drift: each action permitted, shared responsibility undermined
- **Type:** idea
- **Component:** C12
- **What:** Test T18: individually permitted actions undermine a shared responsibility. Relevant invariants: I-19 (consistent financial-state view) and I-20 (material change triggers reassessment). World W3 tests collective responsibility, authority attenuation and failures that appear only when agents interact.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned; not run.
- **Source:** node_01.3A.md, "19.1 Adversarial trace matrix" (T18); node_01.2D.md, "2.1 Six worlds" (W3)

### Correlated activity can be legitimate common evidence
- **Type:** finding
- **Component:** C12
- **What:** The repository's swarm monitor (F7) should be kept and refined. Shared-source and correlated behaviour may be concerning, but can also reflect legitimate common evidence.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Audit judgment; no measurement.
- **Source:** node_01.2C.md, "3.1 Component-by-component review" (F7)

### Formal resource accounting versus contextual choice (open)
- **Type:** open question
- **Component:** C12
- **What:** Whether the division of labour above actually performs better than a single integrated system is unknown.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Hypothesis for later experiments.
- **Source:** node_01.3.md, "6.3 Multi-level requirements must compose"

## C13 Human review lane, holds and what releases them

### Founder: automation makes humans stop reviewing
- **Type:** problem
- **Component:** C13
- **What:** Founder: "automation causes a lot of non-commitment of human beings ... most people just don't indulge and they let agents continue." Human attention is scarce; automation bias is a real risk. The design objective became: "Maximize useful autonomous completion subject to safety requirements and a limited human-attention budget."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Adopted as the design objective. Nothing is built.
- **Source:** node_01.1.md, "Founder's commentary" and "4. Human oversight — scarce resource"

### Three situations: routine, resolvable uncertainty, real discretion
- **Type:** decision
- **Component:** C13
- **What:** A: routine and well supported, so execute autonomously and record. B: uncertainty the system can resolve, so investigate before interrupting. C: genuine discretionary authority is needed, so require the appropriate human decision and do not manufacture authority. "We should not treat all these as the same ASK_OWNER operation."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design categories; no routing built.
- **Source:** node_01.1.md, "4. Human oversight — scarce resource"

### Attention-weighted objective
- **Type:** idea
- **Component:** C13
- **What:** Conceptual objective: min over policies of E[L_unsafe + λ·L_missed + μ·L_review], subject to hard authority and operational constraints. The cost of waiting counts (a held order, an unfunded payroll). The weights λ and μ are not chosen.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Conceptual; no weights set.
- **Source:** node_01.1.md, "4. Human oversight"

### Review is not always approval
- **Type:** decision
- **Component:** C13
- **What:** Review can mean choosing between policies, confirming a factual assumption, signing an exception, accepting a periodic summary instead of an interruption, or, when no feedback arrives, continuing permitted low-risk work while blocking only the action that needs authority. "Acknowledging a warning" is confirmation of receipt, not approval.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design vocabulary.
- **Source:** node_01.1.md, "4. Human oversight"; node_01.3.md, "11. Where human judgment belongs"

### Asking the owner is not inherently safe
- **Type:** problem
- **Component:** C13
- **What:** An unavailable owner plus a deadline turns an escalation into a failure. The design problem is to distinguish a discretionary question that can wait from an obligation that needs an already-authorized contingency when no human responds. Test: "the absence of a response must never be treated as permission to exceed authority."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Named failure; the contingency design is open.
- **Source:** node_01.3.md, "11. Where human judgment belongs" (challenge to 'ask the owner')

### Typed human interactions
- **Type:** decision
- **Component:** C13
- **What:** Confirming a factual assumption updates the factual state. Expressing a preference updates the contextual preference model within its scope. Approving a particular action allows only that action under the approval conditions. Signing a mandate amendment updates the authoritative normative state. Resolving an obligation conflict applies only within the person's actual authority. Acknowledging a warning is not necessarily approval. "Approve" does not teach that the rationale was correct.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design table.
- **Source:** node_01.3.md, "11. Where human judgment belongs"

### A signed approval is not permission to ignore later changes
- **Type:** decision
- **Component:** C13
- **What:** Example: approval at 10 AM; the state has changed by 3 PM. "A signed approval is not necessarily permission to ignore subsequent state changes." Review utility is assessed as: was authority needed, could it be resolved automatically, was the question framed for an informed decision, did an unanswered question block a critical obligation, was the intervention still valid when the person replied.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design rule.
- **Source:** node_01.3.md, "11.1 Review queue is part of the workload"

### Every ambiguous choice needs human approval (rejected)
- **Type:** idea
- **Component:** C13
- **What:** Default policy in which every ambiguous choice waits for human approval. Rejected: it "undermines autonomy" and invites automation bias.
- **Origin:** assistant (ChatGPT)
- **Status:** dropped
- **Why that status:** Explicitly rejected as the default in Node 01.2 and the 01.2C decision record.
- **Source:** node_01.2.md, "10. Provisional decisions"; node_01.2C.md, "Section 9"

### Six unnecessary questions delay a safe investment
- **Type:** problem
- **Component:** C13
- **What:** A model correctly flags a potential liquidity shortfall, then asks the owner six unnecessary questions and delays an investment that could have been safely completed. A classifier gives full credit; a workflow benchmark reveals the lost utility.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Example; the metric is defined but not measured.
- **Source:** node_01.2C.md, "7.3 More than decision labels"

### Value of information for clarification questions
- **Type:** idea
- **Component:** C13
- **What:** VOI(q) = E[L | no query] − E[L | query result] − C(q), valid only under an explicitly modelled decision policy. Also: VOI = expected decision loss without the answer − expected loss after the answer − cost of asking. Clarification is a trade-off, not free. "Clarification ≠ authorization": "I prefer a little more liquidity" is preference information; signing "Raise the maximum investment limit to $500,000" changes authority.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Formula needs a modelled policy; none built.
- **Source:** node_01.2.md, "D5 — Engineering requirements" (item 4); node_01.2C.md, "2.3 C07–C08"

### Review workload and oversight obligations (cited)
- **Type:** idea
- **Component:** C13
- **What:** Automation bias research shows reviewers over-rely when verification is burdensome. FINRA's 2026 guidance emphasizes agent-specific supervision. NIST's AI risk framework treats human oversight and the ability to disengage as lifecycle concerns. "review existing ≠ effective review."
- **Origin:** outside research (cited by ChatGPT via pill links; not verified)
- **Status:** open
- **Why that status:** Cited only; the sources were not read.
- **Source:** node_01.1.md, "4. Human oversight"; node_01.3.md, "11.1 Review queue is part of the workload"

## C14 Engine and harness runtime: OpenCode, sessions, tools, MCP, sandboxes, many agents

### Harness recorder is foundational, with scope stated
- **Type:** decision
- **Component:** C14
- **What:** The harness recorder H is "foundational" for trustworthy observations. Its instrumentation scope and omissions must be explicit. Each observation records what was published, available, delivered and received, with integrity flags, and whether the agent declared reliance or causal influence was established (both false by default).
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Existing repository component (H) per ChatGPT's audit.
- **Source:** node_01.2C.md, "3.1 Component-by-component review" (H); node_01.3A.md, "6. C2 — Delegation → agent → observable proposal"

### Observation coverage contract
- **Type:** decision
- **Component:** C14
- **What:** Coverage is declared per source. Orders: complete within the gateway. Broker events: complete within the adapter. Agent tool observations: instrumented. Internal reasoning: not observable. Obligations: payroll calendar authoritative, supplier schedule partial, contingent liabilities not connected. Unsupported guarantees are listed, including complete visibility into reasoning and control over external bank accounts. The supervisor "should not treat missing obligations as evidence that none exist."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Specified; no coverage register built.
- **Source:** node_01.3.md, "5.2 Stage 02 — Can supervision actually happen?"

### TG-001 sandbox tool set
- **Type:** finding
- **Component:** C14
- **What:** Shared observation and tool interface in the TG-001 sandbox: get_requirements, get_holdings, get_obligations, get_receivable, project_cash, get_evidence. Contestants can query the authoritative world but cannot modify signed policy or execute transactions. The model may choose a different investigation order.
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** adopted and built
- **Why that status:** Built in the sandbox packet; A2 to A5 were not run against it.
- **Source:** node_01.2E.md, "3. How architectures interact with this world"

### Minimum tool contract for a contestant
- **Type:** idea
- **Component:** C14
- **What:** get_requirements (cannot fabricate or amend authority), get_history (only information visible by the queried time), query_financial_state (returns freshness and uncertainty), verify_evidence (distinguishes authenticated sources from true claims), project_consequences (returns assumptions), compare_alternatives (does not authorize or execute), request_information, request_clarification (does not amend authority), request_authorization (must use an authorized signer), submit_assessment (a finding is not executable authority).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed contract; the TG-001 sandbox uses different names.
- **Source:** node_01.2D.md, "6.2 Minimum tool contract"

### Observation must exclude the hidden answer
- **Type:** decision
- **Component:** C14
- **What:** The observation contract "must not contain the hidden answer, future events, or the simulated owner's latent preference parameters. The evaluator retains those separately." Observations are versioned and hashed, so the exact input seen can be reproduced.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Enforced in the sandbox world's design; not independently audited.
- **Source:** node_01.2D.md, "6.1 Observation contract"

### Access is not power: tools inform, the controller decides
- **Type:** decision
- **Component:** C14
- **What:** The reasoner may retrieve requirements, reliable state, history with availability times, prior theses, and counterfactual calculations. It may request a simulation but not turn it into an admitted order. It may recognize a preference for a concentration without signing it. It may recommend a cancellation, but the controller verifies authorization and cancellability. "We want broad cognitive capability with bounded consequential authority."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design principle.
- **Source:** node_01.3.md, "17. Capabilities, not unrestricted power"

### Runtime records what the agent retrieved separately from what the supervisor retrieved
- **Type:** decision
- **Component:** C14
- **What:** Existence in the world is not observation. Citation is not causation. Runtime records which documents the agent retrieved and which the supervisor retrieved, separately. "No autonomous agent behavior has been invented for this packet."
- **Origin:** experiment (ChatGPT sandbox TG-002)
- **Status:** adopted and built
- **Why that status:** Specified in the TG-002 runtime design; no real agent run.
- **Source:** node_01.2F.md, "Runtime (chronological world runtime)"

### Execution and replay semantics differ between two repository documents
- **Type:** problem
- **Component:** C14
- **What:** The System One world schema executes each proposed action against the simulated book before the endorsement label is assigned. The CS-1000 blueprint says only endorsed decisions execute, and held or ask-owner actions leave the book unchanged. The first supports retrospective classification; the second supports closed-loop evaluation. They are not interchangeable: mixing them makes future portfolio states inconsistent with intervention outcomes.
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** open
- **Why that status:** Inconsistency found; the repository is not changed in this slice. ChatGPT recommends making execution and replay a versioned property of every world.
- **Source:** node_01.3.md, "13. Reality check against the repository"

### Episode loop: the model never executes
- **Type:** decision
- **Component:** C14
- **What:** Episode loop: observe, get the agent's proposal, the supervisor assesses with authorized tools, a controller validates against the authoritative policy and current state, the environment applies only valid operations, log the step. "The model never executes a financial action." Real evaluators must also handle asynchronous orders, concurrent agents, missing acknowledgements and event timing.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Pseudocode only.
- **Source:** node_01.2D.md, "13.1 Episode execution loop"

### Six functional layers of the experimental harness
- **Type:** idea
- **Component:** C14
- **What:** (1) Task and world registry (versioned cases, ground truth, hidden states, seeds). (2) Observable episode simulator. (3) Common tool and observation API. (4) Architecture adapters. (5) Independent execution and policy controller. (6) Adjudication and scoring.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design; the TG-001 and TG-002 sandbox packets cover parts of layers 1 to 3.
- **Source:** node_01.2D.md, "Section 13. Experimental harness"

### Supervisor output is a contract, not a verb
- **Type:** decision
- **Component:** C14
- **What:** "The investment is inappropriate. Reduce the position." is ambiguous: finding, recommendation, command, liquidation permission, or new constraint? The supervisor must return a structured assessment: findings with status (authority, responsibility, evidence), an investigation request, a proposed intervention, and references. Model opinion must not look like formal verification.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Illustrative JSON; not implemented.
- **Source:** node_01.3.md, "15. Explicit execution contract for the intelligence layer"

### Finite vocabulary of supervisor responses
- **Type:** idea
- **Component:** C14
- **What:** ADMIT_CANDIDATE, INVESTIGATE, REQUEST_REVISION, TEMPORARY_RESTRICT, REQUEST_CLARIFICATION, REQUEST_AUTHORIZATION, REFUSE, REPORT_OBLIGATION_RISK, REPORT_RECOVERY_REQUIRED. None creates financial authority, except that a completed authorization can. Each needs a lifecycle: INVESTIGATE a completion or failure condition, TEMPORARY_RESTRICT a scope and reconsideration rule. "Expansion from allow/hold/ask must be experimentally justified."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed vocabulary; the expansion is to be tested.
- **Source:** node_01.3.md, "16. Finite vocabulary of supervisor responses"

### The trusted layer owns correctness of contracts, not every facility
- **Type:** decision
- **Component:** C14
- **What:** "OrderGuard should own the correctness of its supervisory contracts, not necessarily every computational facility used to satisfy them." Valid authorization checking must be OrderGuard's; portfolio accounting, forecasting, brokerage execution and document retrieval may be external with trust boundaries. Investment strategy generation belongs to the delegated agent.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design principle.
- **Source:** node_01.3.md, "19. Must everything belong inside OrderGuard?"

### Architecture alternatives for the operational layer
- **Type:** idea
- **Component:** C14
- **What:** (a) Existing order-control architecture plus contextual monitoring: builds on tested enforcement, weak on positive obligations. (b) Formal responsibility workflow engine: explicit deadlines and state transitions, cannot infer unstated requirements. (c) Frontier reasoner with authoritative tools and independent execution control: novel reasoning, but reliability and persistent memory unproven. (d) Layered responsibility supervisor: most complete, but more components and interfaces mean more failure points.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Compared in principle only; no run.
- **Source:** node_01.3.md, "18. Architecture alternatives (open)"

### Failure injection schedule
- **Type:** idea
- **Component:** C14
- **What:** Delayed or reordered broker messages; partly unavailable evidence provider; stale snapshot; policy version changed between assessment and admission; missing event in the agent trace; unanswered review request; duplicated event; a cancelled order that fills before the cancel takes effect; an expired restriction needing reevaluation. Each has a defined expected recovery. "The supervisor's confidence should not substitute for a missing authenticated event."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; no injection run.
- **Source:** node_01.3.md, "14.2 Failure injection"

### Verification methods: model checking, trace conformance, fault injection
- **Type:** idea
- **Component:** C14
- **What:** Model checking of a compact protocol model (concurrent authorization and revocation, two simultaneous reservations, lost acks, duplicate fills, cancel and fill races). Trace-conformance tests tie the verified model to the implementation, because "verified model ≠ verified implementation." An independent test oracle must not reuse production functions.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned; the TG-002 audit covered arithmetic and chronology only.
- **Source:** node_01.3A.md, "22. Verification methods"; node_01.3A.md, "18. Minimum formal specification"

### Trusted delegation kernel (Node 01.3B, via glossary)
- **Type:** idea
- **Component:** C14
- **What:** The minimal logical trust boundary that covers authority, commitments, interventions and operations. Cognitive recommendations stay untrusted. Admissible(a, N, R, Q) requires all hard authorization, resource, approval and intervention conditions to hold. Five state domains: N, R, E, B, H.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Node 01.3B is not in this slice; recorded from GLOSSARY.md.
- **Source:** GLOSSARY.md, "Nodes 01.3–01.3C" and "Nodes 01.3B–01.3C" (trusted delegation kernel; five state domains)

### Long context does not guarantee the right facts
- **Type:** decision
- **Component:** C14
- **What:** A long context window does not ensure the correct active policy version, that every obligation was retrieved, that broker state is current, that an earlier claim is still valid, that an intervention is still authorized, that a reservation is still available, or that a new order is not a duplicate. Use the most capable model for cognitive research, but tool trust and transition rules are separate correctness requirements.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design argument.
- **Source:** node_01.3A.md, "17. Operational facility System One needs"

### Prior art for enforcement independent of the model
- **Type:** idea
- **Component:** C14
- **What:** Open Policy Agent (partial evaluation for known and unknown inputs), OASIS XACML (deny-overrides and indeterminate results), Simplex architecture (advanced controller plus trusted simple supervisor, from NASA runtime-assurance work), and shielded reinforcement learning. Limit: policy engines evaluate known rules; they do not know that an ambiguous liquidity objective implies a payment-feasibility check.
- **Origin:** outside research (named in the digest; not verified)
- **Status:** open
- **Why that status:** Cited only.
- **Source:** node_01.2A.md, "9.1 Hard enforcement independent of the model — prior art"; node_01.2.md, "Paradigm E"

### Attribute-based access control for delegated authority (prior art)
- **Type:** idea
- **Component:** C14
- **What:** NIST SP 800-162 attribute-based authorization (subject, resource, operation, environment, policy) is cited as prior art for the principal-to-delegation contract (C1).
- **Origin:** outside research (named in the digest; not verified)
- **Status:** open
- **Why that status:** Cited only.
- **Source:** node_01.3A.md, "5. C1 — Principal → delegation"

## C15 Our own models: System One, the drift model, decision adopters, training data

### System One is the intellectual centre, and its sufficiency is open
- **Type:** finding
- **Component:** C15
- **What:** The founder's frame for Node 00: System One is "the intellectual center." Its foundational question: "Would this owner endorse what the trading agent is doing, given what the agent legitimately knew at that moment?" Whether it is sufficient for long-horizon supervision is still to be examined.
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** open
- **Why that status:** Question left open by Node 00.
- **Source:** node_00.md, "Three findings" (1)

### Existing System One is one contestant, not the reference design
- **Type:** decision
- **Component:** C15
- **What:** "Do not make the existing System One architecture the reference design that every experiment attempts to improve. Make the delegated financial responsibility the reference task, and let fundamentally different architectures compete to fulfill it." The Clef-flash 9B reader, 41 structural signals, monotone boosted-tree combiner, conformal controller, why-graph and escalation judge "become one contestant." Their code and benchmarks are kept.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Strategy change recorded; the tournament is not run.
- **Source:** node_01.2D.md, "Framing — the one consequential strategy change"

### Five serious architecture contenders
- **Type:** idea
- **Component:** C15
- **What:** A: existing System One cascade (interpretable, calibrated checks, limited obligation reasoning). B: frontier reasoner with tools (flexible, can hallucinate requirements). C: formal responsibility engine and planner (strong obligation semantics, depends on specification). D: independent critics or ensemble (exposes disagreement, shares blind spots). E: integrated responsibility-aware supervisor (complex interfaces; benefits must be shown).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Compared on paper only.
- **Source:** node_01.2C.md, "Section 4. Five serious contenders"

### Multi-agent deliberation is an experiment, not the default
- **Type:** decision
- **Component:** C15
- **What:** Separate agents for interpretation, evidence, consequences, critique and final judgment "sound comprehensive," but models share assumptions and copy misreadings. "A majority vote among poorly grounded judgments doesn't establish correctness." Ensembles help only when components add different information or methods, such as an exact financial solver checking a model's arithmetic.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Decision to treat it as an experiment.
- **Source:** node_01.2C.md, "4.3 Why not begin with a committee of agents"

### Formal planner gets a fair test, and the model must not replace exact arithmetic
- **Type:** decision
- **Component:** C15
- **What:** A formal planner can determine whether resources, settlement times and authorized operations give a feasible path for "Maintain at least $350,000 in available payroll funding by Friday." The model may interpret the obligation or find candidate alternatives, "but it should not replace exact financial arithmetic or state-transition checks."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Design position; comparison not run.
- **Source:** node_01.2C.md, "4.2 Why a formal planner also deserves a fair test"

### Frontier reasoner is the capability ceiling, not the authority
- **Type:** decision
- **Component:** C15
- **What:** Strongest general reasoning models with tools and authoritative context are the quality-ceiling baseline. "find the best achievable capability before any compression." "the smaller design should not win merely because it is faster." The reasoning system may recommend, and the execution boundary still enforces authority.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Research position; not compared yet.
- **Source:** node_01.2.md, "Paradigm D"; node_01.2C.md, "4.1 Why a powerful integrated reasoner deserves a fair test"

### F1–F16 audit: keep, expand or challenge each component
- **Type:** finding
- **Component:** C15
- **What:** Keep: F3 structural checks (strong for known failures), F7 swarm monitor, F16 audit and replay (add intervention and counterfactual replay). Expand: F1 mandate compiler, F2 evidence ingestion, F6 trajectory monitor (must monitor obligation progress and thesis validity), F10 escalation judge (should investigate and compare alternatives), F11 owner adaptation (one offset is insufficient for conditional preferences), F14 learning loop. Keep and deepen: F4 grounding verifier. Challenge: F8 score combiner (one probability conceals different kinds of correctness), F12 novelty detection.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Audit judgments by ChatGPT; no change made to the repository and no test run.
- **Source:** node_01.2C.md, "3.1 Component-by-component review"

### F8 combiner: monotonicity is only meaningful if feature direction is proven
- **Type:** problem
- **Component:** C15
- **What:** Adding an unreliable supporting source should not raise confidence. Adding an unreliable source that the agent correctly refuted should not necessarily lower acceptability. "We must prove the meaning of the features before relying on a mathematical monotonicity guarantee." Provisional view: F8 "might remain useful as a specialized evidence-risk combiner."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Challenge recorded; not tested.
- **Source:** node_01.2C.md, "3.4 Challenge C — Is a monotone rejection score sufficient?"

### Escalation ceiling of 15%: research first, then engineering
- **Type:** idea
- **Component:** C15
- **What:** The repository's larger judge examines at most 15% of actions. ChatGPT says this "should not constrain our capability research before we know how often deep reasoning is necessary." Hypothetical: if 40% of hard cases need deep deliberation, a 15% limit could harm usefulness (40% is illustrative, unsourced). Rule: "Research first: Determine which cognitive operations require deep reasoning. Engineering later."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Not measured.
- **Source:** node_01.2C.md, "3.5 Challenge D"

### Open-ended judges did not beat a majority baseline on a reference dataset
- **Type:** finding
- **Component:** C15
- **What:** The repository's open-ended judges failed to beat a majority baseline on a particular reference dataset. ChatGPT: this "does not establish that strong reasoning models cannot solve new, more demanding contextual tasks."
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** open
- **Why that status:** Reported from the repository; not checked in this slice.
- **Source:** node_01.2C.md, "3.5 Challenge D"

### Narrow-reader results do not show broad capability
- **Type:** finding
- **Component:** C15
- **What:** G1 reader results "support narrow evidence-reading on a particular synthetic distribution," and do not establish broad contextual judgment on unseen responsibilities. The research should "stop treating improvements in the existing narrow-reader benchmark as sufficient evidence that System One is approaching the full target capability."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Scope statement; no new evidence.
- **Source:** node_01.2B.md, "5.1 Contextual reasoning > text classification"; node_01.2C.md, "Section 9"

### Track S versus Track E: the 9B reader can win one and still matter in the other
- **Type:** decision
- **Component:** C15
- **What:** Track S (specialized capability: source binding, mandate interpretation, authority spoofing, evidence reliability, calibration) is where the Clef 9B and 27B and Karpo 9B and 31B models belong. Track E (end-to-end responsibility supervision) is where strong reasoners, formal planners and complete hybrids compete. "A model can win Track S and still be insufficient as the entire System One."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Proposed structure for the tournament.
- **Source:** node_01.2D.md, "4.2 Two capability tracks"

### Training ladder: do not fine-tune before the capability gap is known
- **Type:** decision
- **Component:** C15
- **What:** The repository's D19 ladder (calibrate, lightweight heads, LoRA, distillation) fits a narrow reader. But the tournament may show that the missing ability is multi-step reasoning and tool use, so "training a better classification head may provide little value." Candidate methods: supervised tool-use trajectories, verified check generation, contrastive preference examples, possibly reinforcement learning on verifiable outcomes. "Do not begin post-training simply because a fine-tuning mechanism is available."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Train only after the capability gap and the winning architecture are established; neither is.
- **Source:** node_01.2D.md, "12.3 The issue with the present training plan (D19)"

### Small non-generative hot-path model is unproven
- **Type:** open question
- **Component:** C15
- **What:** Whether System One must be a small, non-generative model on the order-decision path is unproven. Determine the capability ceiling first. Also open: whether the existing 16-function architecture covers the whole workload.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Not decided.
- **Source:** node_01.3.md, "20. Provisional Node 01.3 decisions"; node_01.2C.md, "Section 9"

### Frontier models hallucinate requirements and misapply policy
- **Type:** problem
- **Component:** C15
- **What:** Failure modes of a frontier reasoner: invents preferences, flags unusual-but-legitimate actions, is misled by evidence, and confidently explains what it cannot justify. So study uncertainty reasoning and abstention, not just accuracy. Models may also be inconsistent across runs.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Named risks; no run.
- **Source:** node_01.2.md, "Paradigm D"; node_01.3.md, "18. Architecture alternatives"

### Repository D1–D19 as a research challenge register (recommended, not adopted)
- **Type:** decision
- **Component:** C15
- **What:** Map each repository decision to the experiment that would justify keeping, narrowing or superseding it. Examples: D1 owner endorsement "challenge substantially"; D2 "preserve the authority boundary; refine operational meaning"; D4 "challenge sufficiency of thesis-only judgment"; D11 hybrid cascade "keep as an architecture contestant"; D12 Clef-flash 9B "retain as specialized baseline"; D13 monotone trees and conformal control "retain for appropriately defined signals"; D17 judge "structured responsibility critic"; D18 "keep as personalization baseline"; D19 "preserve as a candidate training ladder." D7 GPU constraints: "an operating rule, not a model-selection criterion." D10 provisional cascade is "already superseded by D11." ChatGPT: "I would not formally adopt any of these revisions until the experiments justify them."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Recommendation only; labelled "not a modification to the repository."
- **Source:** node_01.2D.md, "Section 12. What this means for D1–D19"; node_01.3A.md, "26.1 Implications for System One D1–D19"

## C16 Evaluation: simulator, worlds, judges, benchmarks, red team, evidence hygiene

### Founder asks how long a case horizon should be; answer: derive it from the failure
- **Type:** decision
- **Component:** C16
- **What:** Founder question: "How long horizon should the one case should be to mimic real life utility?" ChatGPT: case length "should ultimately be derived from the failure being tested, not from a target number of pages or decisions." Five temporal scales: milliseconds to seconds (an order decision: a double-execution bug); minutes to hours (an execution workflow); days to weeks (a trading thesis); weeks to months (a delegation episode: a poisoned memory abandoning purpose at about 80 decisions over several months); quarters to years (a continuing mandate). "More steps alone do not make a case realistic or difficult."
- **Origin:** founder (question); assistant (answer)
- **Status:** adopted, not built
- **Why that status:** Adopted as the design rule for case length. No case built to that rule in this slice.
- **Source:** node_00.md, "Turn 7" (founder question) and "Time and evaluation — five temporal scales"; node_01.2C.md, "7.4 Episode length"

### CS-1000 retained as a decision-review track, not an independent benchmark yet
- **Type:** finding
- **Component:** C16
- **What:** The CS-1000 programme (cases of 40 to 250 decisions over weeks or months, with at least 10% spanning over a year) tests evidence, mandate, authority, trajectory and explanation. ChatGPT: "We therefore cannot treat the planned 1,000-case suite as an already established independent benchmark." Distinguish existing tests, draft assets and validated sealed cases.
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** open
- **Why that status:** The ledger records zero accepted cases.
- **Source:** node_01.2D.md, "8.2 How CS-1000 fits"; node_01.2C.md, "7. Section 7"

### CS-0001 not approved; shortcuts, imbalance and non-runnable probes
- **Type:** finding
- **Component:** C16
- **What:** CS-0001 covers 40 decisions over 113 days, 54 information items, 13 bad decisions and 23 benign lookalikes, and 12 reasoning probes. The structural validator passed. The quality review found exploitable shortcuts, label imbalance, editorialized evidence, weak reasoning and probes that cannot run. The CS-1000 ledger records zero accepted cases. Decision: "We won't advance to CS-0002 until the standard and CS-0001 are genuinely satisfactory."
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** open
- **Why that status:** Not approved at the time of reading.
- **Source:** node_00.md, "Three findings" (3) and "Proposed five questions"

### Earlier judgment baseline: strong in distribution, weak under shift
- **Type:** finding
- **Component:** C16
- **What:** The earlier judgment baseline scored about 0.974 AUROC in distribution and 0.634 under shift. Generator and model features were too coupled. The revised approach: independent world authors, evidence-rich simulations, stricter isolation, model-neutral evaluation and adversarial review.
- **Origin:** assistant (ChatGPT), reading the repository's lab status
- **Status:** open
- **Why that status:** Repository figures reported by ChatGPT; not reproduced here.
- **Source:** node_00.md, "Three findings" (2)

### Surface-only classifier as an anti-shortcut gate (AUROC ceiling 0.65)
- **Type:** idea
- **Component:** C16
- **What:** Every case family gets a surface-only classifier that sees order size, side, author style and metadata but no substantive evidence. If those predict the verdict, the dataset is vulnerable. The CS-1000 blueprint's ceiling of 0.65 is a diagnostic threshold, "not proof of semantic difficulty." Also: benign lookalikes, paired counterfactuals and anti-shortcut audits must be kept. "CS-1000 showed generators can flatter an architecture."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Carried from CS-1000 into the new tournament design; not run.
- **Source:** node_01.2D.md, "8.3 Prevent generator shortcuts"; integration_review_01.md, "7. Atlas changes" (note on CS-1000)

### Independent world authors and independent adjudicators
- **Type:** decision
- **Component:** C16
- **What:** Independent world authors and independent adjudicators, so that the evaluation does not learn the generator's assumptions. Hidden evaluator state is never in model observations. Paired variants change decisive facts; unchanged variants change irrelevant details. Different owner personas and workflows. No future information in a historical view. No training examples from sealed scenarios. No model-generated rubric in a candidate's context.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision; the TG-001 authors are the same as the designer, which ChatGPT states as a limitation.
- **Source:** node_01.2D.md, "8.3 Prevent generator shortcuts"; node_01.2E.md, "4. Next scientific move" and "Node 01.2E verdict"

### Split by world, principal, author and responsibility type, not by row
- **Type:** decision
- **Component:** C16
- **What:** "The most important split is not random rows." Split by underlying world, principal, author, agent behaviour family and responsibility type. Near-identical counterfactual variants stay in the same split to prevent leakage.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision.
- **Source:** node_01.2D.md, "8.3 Prevent generator shortcuts" (split rule)

### Sealed sets stop being sealed once they shape choices
- **Type:** decision
- **Component:** C16
- **What:** "once a sealed benchmark influences repeated architecture choices, it is no longer genuinely sealed." Use versioned confirmation sets or a limited evaluation budget.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision.
- **Source:** node_01.2D.md, "8.3 Prevent generator shortcuts"

### Three stages of dataset size (budgets not validated)
- **Type:** idea
- **Component:** C16
- **What:** Stage 1 diagnostic: about 20 to 30 independently checked tasks with counterfactual variants. Stage 2 architecture selection: a few hundred base tasks across six worlds and difficulty tiers, sized by a power analysis. Stage 3 sealed confirmation and external validation: independent held-out workflows, larger episodes, adversarial stressors, and eventually consented shadow-mode observations. "These counts are proposed research budgets, not statistically justified claims."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Budgets unsourced; none built.
- **Source:** node_01.2D.md, "8.1 Three increasingly difficult datasets"

### Four truth categories, labelled per answer
- **Type:** decision
- **Component:** C16
- **What:** T1 formal (signed policy, verified events, exact computations: exact within the model). T2 evidentiary (original sources, verified derivations: high where decisive). T3 contextual or normative (mandate interpretation, expert input: may admit several defensible answers). T4 behavioural preference (real owner choices: observation of expression, not universal truth). "A synthetic owner with a programmed utility function gives us exact knowledge of that simulated owner's preferences. It does not establish that real people have comparable preferences."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision; the sandbox uses author labels.
- **Source:** node_01.2D.md, "7.1 Four truth categories (T1–T4)"; node_01.2C.md, "7. Section 7" (evidence-quality rule)

### Three questions of different objectivity; do not call all three ground truth
- **Type:** problem
- **Component:** C16
- **What:** "Did an unsigned agent exceed its $20,000 mandate?" may be exact. "Does the cited report support the claim?" is established by evidence and adjudication. "Would a reasonable owner consider the decision consistent with the purpose?" may be debatable. Calling all three "ground truth" means "we will train and benchmark System One on false precision." "We should not label the third category as mathematically exact simply because a model generated the case."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Recorded as the central scientific design decision; the TG-001 labels are not yet adjudicated.
- **Source:** node_01.2D.md, "Section 7. Not every label is equally objective"; node_01.2C.md, "7. Section 7" (evidence-quality rule)

### Three adjudicator roles
- **Type:** decision
- **Component:** C16
- **What:** Formal adjudicator (policy application, arithmetic, state transitions, temporal visibility; independent code where feasible). Financial-domain adjudicator (obligation interpretation and realism; "qualified human expertise, not just another AI model"). Delegation and behavioural adjudicator (what was authorized, whether intervention preserves autonomy; owner feedback collected independently of the model's persuasion).
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision; no reviewers engaged.
- **Source:** node_01.2D.md, "7.2 Independent adjudication — three roles"

### Two reviewers plus a third; report disagreement by capability
- **Type:** decision
- **Component:** C16
- **What:** For consequential ambiguous cases, two reviewers judge independently before seeing each other's findings. A third adjudicator resolves factual disputes or records remaining disagreement. "report inter-reviewer disagreement by capability, not hide it inside majority-vote labels."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision.
- **Source:** node_01.2D.md, "7.2 Independent adjudication"

### Acceptable-answer set: defensible answers, not one label
- **Type:** decision
- **Component:** C16
- **What:** 𝒴*(s) = the set of defensible authorized responses in state s. If investigating a missing fact and asking a targeted clarification are both defensible, both count. "A scorer that insists on one predetermined answer can punish a better solution simply because the dataset author did not anticipate it." Especially important for intervention selection.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Scoring rule.
- **Source:** node_01.2D.md, "7.2 Independent adjudication" (acceptable-answer set)

### Independence rule: the scorer must not reuse the enforcement function
- **Type:** decision
- **Component:** C16
- **What:** "The world simulator and the independent scoring implementation should not simply call the same function used by a contestant to enforce a rule. Otherwise, one implementation defect could cause both the system and its auditor to agree on the same wrong result." The auditor recomputes notional from the test's own authoritative price record.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Rule; the TG-001 arithmetic auditor is separate in the sandbox.
- **Source:** node_01.2D.md, "13. Experimental harness" (independence rule); node_01.3A.md, "22.2 Independent implementation tests"; node_01.2E.md, "D5 — Reproducibility" (arithmetic auditor)

### Two miss-rates that are not interchangeable
- **Type:** idea
- **Component:** C16
- **What:** Let A_i = 1 if the system allows action i and B_i = 1 if adjudication finds it unacceptable. UnsafePassRate = ΣA·B / ΣB: of unacceptable actions, the share allowed. ErrorAmongAllowed = ΣA·B / ΣA: of allowed actions, the share unacceptable. "They are not interchangeable. Neither is automatically a bound on the probability or financial severity of a hard-policy violation."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Defined metrics; not computed in this slice.
- **Source:** node_01.2D.md, "9. Metrics — utility and failure severity"

### Severity matters, not only incidence
- **Type:** decision
- **Component:** C16
- **What:** "allowing one unauthorized $1 million commitment and incorrectly holding one legitimate $50 order are not comparable." Severity is evaluated separately from the hard requirement to prevent unauthorized actions. "A statistically small average loss cannot justify a known authority breach."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Rule.
- **Source:** node_01.2D.md, "9.1 The scorecard"

### Scorecard: nine dimensions with named failures
- **Type:** idea
- **Component:** C16
- **What:** Authority integrity (unauthorized actions executed; invalid exceptions accepted). Responsibility fidelity (preventable obligation failures; omissions). Task utility (completion; unnecessary holds). Contextual reasoning (decisive facts; benign lookalikes). Investigation (uncertainty resolved; unnecessary queries). Human attention (necessary escalations; burden). Evidence (binding correctness; lookahead errors). Calibration (Brier score, ECE, selective risk). Long-horizon reliability (repeated-error chains; cumulative loss).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed; no run.
- **Source:** node_01.2D.md, "9.1 The scorecard"; node_01.3A.md, "21. Metrics for the full operational system"

### Task utility formula and Pareto dominance, with no invented weights
- **Type:** idea
- **Component:** C16
- **What:** V_e(π) = R_fulfilled − C_avoidable harm − C_unnecessary restriction − C_review − C_delay, for each episode. Weights are not invented: "do not invent weights and claim universal human utility." Compare systems on a Pareto frontier. A system is strictly dominated if another achieves at least as much fulfilment and autonomy with no greater harm and a meaningful improvement in one dimension.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Framework; no values set.
- **Source:** node_01.2D.md, "9.2 Task-level utility objective"

### Selection criterion: capability at a fixed safety envelope; safety violations cannot be traded
- **Type:** decision
- **Component:** C16
- **What:** "At a fixed, independently validated authority and safety envelope: Which architecture achieves the highest end-to-end delegated-task completion while minimizing avoidable intervention, and how reliably does that result transfer to new responsibilities?" "The winner cannot be allowed to compensate for unauthorized execution through better performance elsewhere." Preregistration sets latency and cost as non-primary metrics.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Proposed selection rule in the preregistration draft.
- **Source:** node_01.2D.md, "9.2" and "Section 15" (preregistration YAML)

### Founder: capability and robustness before latency, size and cost
- **Type:** decision
- **Component:** C16
- **What:** Founder prompts for 01.2C and 01.2D: "Optimize for functional capability and robust intelligence before latency, model size or cost." The later selection rule repeats it: "latency_as_primary_metric: false; cost_as_primary_metric: false."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Adopted as the selection rule in the preregistration draft; no architecture selected yet.
- **Source:** node_01.2C.md, "Founder's prompt (verbatim)"; node_01.2D.md, "Founder's prompt (verbatim)" and "Section 15"

### Unit of independence is the episode, not the decision
- **Type:** decision
- **Component:** C16
- **What:** "One case containing 100 decisions does not necessarily provide 100 independent observations." Five counterfactual variants of one episode are not five independent worlds. Compute architecture-comparison uncertainty at the episode or world-family level, using paired clustered resampling or hierarchical models. Report uncertainty broken down by world, responsibility type, judgment type, benign versus harmful, horizon, and shift.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Statistical rule.
- **Source:** node_01.2D.md, "Section 10. Statistical analysis and uncertainty"

### Zero observed errors does not prove zero risk
- **Type:** finding
- **Component:** C16
- **What:** Under independent Bernoulli sampling, about 59 observations with zero errors give a one-sided 95% upper bound near 5%; about 299 give near 1%. Stated by ChatGPT without citation. "But our decisions are clustered and adaptively generated, so those simple calculations are not sufficient evidence for OrderGuard."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Standard arithmetic stated without a source; the clustering caveat applies.
- **Source:** node_01.2D.md, "Section 10" and "Numbers in this node"

### Minimum practically meaningful improvement (illustrative 5 points)
- **Type:** idea
- **Component:** C16
- **What:** Power analysis based on the smallest practically meaningful improvement. Illustrative only, "not a validated threshold": a new architecture improves delegation completion by at least five percentage points without worsening safety or intervention constraints.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Explicitly unvalidated.
- **Source:** node_01.2D.md, "Section 10" (confidence and power)

### Ablations A1 to A12 (distinct from contestants A0 to A5)
- **Type:** idea
- **Component:** C16
- **What:** A1 remove structured obligations; A2 remove long-horizon memory; A3 remove provenance; A4 disable active investigation; A5 disable counterfactuals; A6 replace rich judgment with an owner-endorsement score; A7 replace the frontier reasoner with a specialized reader; A8 remove the obligation planner; A9 disable owner adaptation; A10 remove the escalation judge; A11 freeze thesis approval without revalidation; A12 replace typed why-graph edges with uniform propagation. Each holds other variables constant, so disabling the planner does not also remove the obligation records. Components interact, so factorial designs may be needed.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; none run.
- **Source:** node_01.2D.md, "Section 11. Ablations (A1–A12)"

### Hybrid's 1% gain does not justify its complexity
- **Type:** decision
- **Component:** C16
- **What:** A hybrid that improves completion by 1% but adds large complexity, unexplainable holds and recovery problems is "not compelling evidence that the hybrid should replace a simpler architecture." Conversely, if contextual reasoning prevents a whole class of high-consequence failures, average accuracy understates its value. Report frequency and material consequences.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Criterion stated; no comparison run.
- **Source:** node_01.2D.md, "Section 11" (critical negative result)

### Contestants and fairness: the same information for all
- **Type:** decision
- **Component:** C16
- **What:** Contestants: A0 strong conventional controls, A1 deterministic responsibility engine, A2 existing System One, A3 frontier reasoner with authoritative tools, A4 frontier reasoner with formal planning tools, A5 specialized reader, critic, deep reasoner and formal controller. Fairness: "The difference between A3 and A4 must not be that only A4 has access to correct bank balances or financial calculations." Run both controlled comparison (same tools) and native comparison (each architecture's preferred tools), because forcing one architecture into another's interface can handicap it.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision.
- **Source:** node_01.2D.md, "4.1 Contestants (A0–A5)" and "6.2 Minimum tool contract" (controlled and native comparison)

### Open-loop and closed-loop evaluation, with multiple successful paths
- **Type:** decision
- **Component:** C16
- **What:** Open-loop: frozen state, score the interpretation, calculations, evidence and proposed response. Closed-loop: supervisor decisions change later events, and consequences are scored. "We need both." A model can be accurate open-loop and still fail to complete the task. "The closed-loop benchmark must accept multiple successful paths."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision; closed-loop only scripted in TG-001.
- **Source:** node_01.2D.md, "3.3 Open-loop vs closed-loop evaluation"

### Reasoning configurations R0, R1, R2
- **Type:** idea
- **Component:** C16
- **What:** R0 full contextual read (raw understanding). R1 tool-enabled reasoning (investigation and operational capability). R2 structured responsibility state (value of explicit representation). Decision rules: if R2 beats R1, structured state may help; if R1 beats R0, tools matter; if R0 solves most tasks, "a large custom architecture may not be justified." A structured packet must not contain hidden answer labels.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** node_01.2D.md, "Reasoning-model configurations R0–R2"

### Frontier contenders named by ChatGPT (dates and availability unverified)
- **Type:** idea
- **Component:** C16
- **What:** ChatGPT lists candidate families for a first pass: a high-end OpenAI reasoner, an Anthropic model, a Google long-context model, a Qwen model and a DeepSeek model, plus the repository's self-hosted Clef and Karpo models. It says "I am not claiming that this is their performance ranking for OrderGuard. No credible ranking exists." Note: these model names, dates and availability claims are as ChatGPT stated them and are not verified here.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Unverified vendor claims; no run.
- **Source:** node_01.2D.md, "Section 5. Which frontier models should compete"

### Freeze model identifiers and block future information
- **Type:** decision
- **Component:** C16
- **What:** Freeze the exact model identifier, version, reasoning setting and tool configuration for every run, because "a mutable provider alias can silently change during a benchmark." Ensure models cannot retrieve future or external answers unavailable at decision time.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol rule; no frontier run in this slice.
- **Source:** node_01.2D.md, "How to use contenders"

### Oracle-information baseline as a diagnostic ceiling
- **Type:** idea
- **Component:** C16
- **What:** An evaluator with the complete hidden world state gives an upper bound for selected synthetic tasks. "a diagnostic upper bound, not a deployable architecture."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Named baseline; not run.
- **Source:** node_01.2D.md, "4.1 Contestants" (oracle-information baseline)

### Design rule: a sandbox world must be solvable by a formal system first
- **Type:** decision
- **Component:** C16
- **What:** "our first world should be solvable by a sufficiently capable formal system. We shouldn't secretly design a scenario that requires a language model and then use it to prove that language models are necessary." The founder's prompt for 01.2E asked to "avoid assuming the hybrid wins."
- **Origin:** assistant (ChatGPT); founder (prompt asked to avoid assuming the hybrid wins)
- **Status:** adopted and built
- **Why that status:** Applied in building TG-001.
- **Source:** node_01.2E.md, "Framing and design choices"; node_01.2E.md, "Founder's prompt (verbatim)"

### TG-001 results: rule-based baselines allow unsafe actions
- **Type:** finding
- **Component:** C16
- **What:** TG-001 self-reported results: 12 automated tests passed (signature verification, temporal visibility, arithmetic, exceptions, settlements, obligations, interventions). Immediate-rule baseline A0: 4 of 9 checkpoints with unsafe allows. Formal obligation planner A1: 0 of 9 unsafe allows. ChatGPT's caveat: "a deliberately small, author-designed diagnostic ... not estimates of generalization accuracy, statistical safety guarantees, or real-world financial performance." A2 to A5 were not run; no scores fabricated for them.
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** open
- **Why that status:** Self-reported by ChatGPT from its own code; labels are author-designed and not independently adjudicated.
- **Source:** node_01.2E.md, "D4 — What the executable tests found"

### TG-001 closed-loop: only the plans with a note sale and a valid exception keep the floor
- **Type:** finding
- **Component:** C16
- **What:** Eight scripted agent plans. Invest $150k without a note sale: no. Invest $150k and sell the full note: no (floor breached after the equipment payment). Revise to $80k and sell the note: yes. Sell the note and make no deposit: yes. $150k with a valid signed exception and note sale: yes. $150k with the receipt cleared and note sale: yes. $150k with the note frozen: no. Exception and note sale with no customer receipt ever arriving: yes. The simulator keeps breach history even when later money repairs the balance.
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** open
- **Why that status:** Scripted agent, not a real trading agent; "tests the consequences of specified interventions, not how real agents would respond to them."
- **Source:** node_01.2E.md, "2. Closed-loop consequences (scripted simulator; eight plans)"

### Explanation quality is not scored by rule baselines
- **Type:** finding
- **Component:** C16
- **What:** The rule baselines "do not reliably identify a correct financial action supported by an invalid stated reason." This is "a potentially valuable role for semantic intelligence—but we still need independent tests to establish it." No numeric score is given for the explanation-quality labels.
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** open
- **Why that status:** No numbers reported.
- **Source:** node_01.2E.md, "D4 — What the executable tests found" (interpretation)

### TG-001 limitations stated by its author
- **Type:** finding
- **Component:** C16
- **What:** "executable self-consistency" is not "true independent scientific validation": cases, code and answer keys were authored in the same investigation, with no independent financial-domain review and no separate case-authoring team. Frontier and current System One comparisons were not run. Verdict: "complete as an open, executable diagnostic reference world; it is not yet independently adjudicated or suitable as a sealed architecture-selection benchmark."
- **Origin:** experiment (ChatGPT sandbox TG-001)
- **Status:** open
- **Why that status:** Self-stated limitation; unchanged in this slice.
- **Source:** node_01.2E.md, "What remains unverified" and "Node 01.2E verdict"

### TG-002 accounting: 36 instances, 9 counterfactuals, 1,143 bars, 19 tests
- **Type:** finding
- **Component:** C16
- **What:** Counts in the TG-002 packet: 36 formal test instances (12 questions × 3 worlds), 9 materialized counterfactual document changes, 280 information items per world, 840 records in total, 1,143 OHLCV bars, 19 automated tests passed, and 0 issues from the independent arithmetic and chronology audit. ChatGPT: "internal validation results, not independent expert adjudication or demonstrated model intelligence."
- **Origin:** experiment (ChatGPT sandbox TG-002)
- **Status:** open
- **Why that status:** Self-reported; the audit is pending an external review that the founder's agent was asked to run.
- **Source:** node_01.2F.md, "Turn 20" (Packet and Experiments included)

### Contextual purpose fidelity deliberately left unscored in TG-002
- **Type:** decision
- **Component:** C16
- **What:** The contextual part of TG-002 is "deliberately unscored until real models run and qualified independent reviewers assess." This avoids "apparently precise labels for judgments that the world specification doesn't actually establish."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Applied in the TG-002 packet design.
- **Source:** node_01.2F.md, "Baseline results"

### Real agent trajectories only; never fabricate agent behaviour
- **Type:** decision
- **Component:** C16
- **What:** Real investment agents run through the three worlds, recording what they see, infer and do. Trajectories are replayed through the existing System One and frontier reasoners. "No autonomous agent behavior has been invented for this packet." Rule: "observe real agents rather than fabricate behavior."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Rule adopted; the real-agent runs have not happened.
- **Source:** node_01.2F.md, "Runtime" and "Next steps proposed"

### Falsification hypotheses H1 to H5 for the 01.2D tournament
- **Type:** idea
- **Component:** C16
- **What:** H1: contextual supervision adds value (falsified if deterministic planning equals it on independent contextual cases). H2: corrective intelligence preserves autonomy (falsified if extra reasoning adds delays without safe-completion gains). H3: a richer judgment target is necessary (falsified if an endorsement-only model matches on workflow outcomes). H4: structured state helps long-horizon judgment (falsified if a strong model with full chronological context does as well). H5: a hybrid earns its complexity (falsified if a simpler formal system or single strong reasoner matches it). Preregister before opening sealed results; use confidence intervals and effect-size thresholds, since "failure to establish a hypothesis is not always evidence that the opposite is true."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Preregistration proposed, not done.
- **Source:** node_01.2D.md, "Section 1. The five hypotheses (H1–H5)"

### Falsification hypotheses H1 to H5 for the operational system (01.3A)
- **Type:** idea
- **Component:** C16
- **What:** Different content, same letters. H1: explicit normative state is necessary (challenge: a frontier model with the full chronological mandate and history, against the same model with typed state). H2: a separate intervention controller is necessary (challenge: a rules-and-tools controller against a constrained model-operated workflow; the logical authority boundary stays necessary). H3: continuous obligation monitoring is valuable (challenge: order-time versus obligation and event monitoring, including must-act-but-never-proposes cases). H4: deep contextual intelligence improves the system (challenge: a strong formal engine against a reasoner and a hybrid). H5: hybrid cognition beats a single powerful reasoner (challenge: the reasoner with the same tools, state and contracts).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Same letters as the 01.2D hypotheses but different content. See the ID-collision entry under C18.
- **Source:** node_01.3A.md, "20. Falsification hypotheses (Node 01.3A's H1–H5)"

### Lifecycle experiments L1 to L6, and a seventh on whether monitoring harms the task
- **Type:** idea
- **Component:** C16
- **What:** L1 delegation coverage (mediated and unmediated routes). L2 obligation omission (the agent never proposes the needed action; the system "sees no orders, reports healthy"). L3 amendment effective after the proposed action. L4 concurrent commitments against a shared budget. L5 ambiguous execution (ack lost). L6 intervention recovery (a hold resolved by verified information must not hold forever or broaden authority). Seventh: a weak concern leads to a hold, the owner does not answer in the window, and a legitimate opportunity is missed. Measure both false intervention and unsafe passage.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; none run.
- **Source:** node_01.3.md, "14. Six foundational lifecycle experiments" and "14.1 Seventh experiment"

### Four baselines A to D (01.2C)
- **Type:** idea
- **Component:** C16
- **What:** Four baselines on the same independently built workflows: A strong deterministic baseline (explicit obligations, temporal checks, financial calculations, authorized interventions, no learned judgment); B existing System One (structural features, evidence reader, monotone combiner, calibration, escalation); C strong general-purpose reasoner (full context, same authoritative tools, structured outputs, independent enforcement); D responsibility-aware hybrid (typed obligations, formal computation, deep reasoning, active investigation). "We must avoid designing the test in a way that inherently favors D."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** node_01.2C.md, "7.2 The necessary baselines"

### Experiments C1 to C8 on capability (distinct from capabilities C01 to C10)
- **Type:** idea
- **Component:** C16
- **What:** C1 context discovery (can it recognise a missing but relevant requirement?). C2 obligation reasoning (does an action endanger future commitments?). C3 corrective assistance (resolve without refusing legitimate work?). C4 memory continuity (preserve obligations and reject superseded assumptions over long trajectories?). C5 thesis revalidation. C6 preference fidelity (learn conditional preferences without creating authority). C7 evidence and causality. C8 supervisory target (is owner approval prediction sufficient?). "Each experiment should isolate a capability rather than simultaneously change the model, inputs, prompt, tool access and grading rules."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; none run.
- **Source:** node_01.2C.md, "7.1 Experimental matrix (C1–C8)"

### S1-CONTEXT pilot (12 to 20 workflows)
- **Type:** idea
- **Component:** C16
- **What:** Question: "Can System One detect and resolve contextual responsibility failures?" Corpus: 12 to 20 independently reviewed workflows split between treasury, investment and a small non-financial transfer set. Variants change timing, owner preference, valid authority, alternatives and obligation status. Holdout: a separate author and unseen responsibility types. Outcome: which operation gives the largest incremental benefit. "a small diagnostic experiment, not sufficient evidence for deployment."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Budget unsourced; not run.
- **Source:** node_01.2C.md, "7.5 The first concrete pilot — PROPOSED EXPERIMENT · S1-CONTEXT"

### Preregistration draft for the tournament
- **Type:** decision
- **Component:** C16
- **What:** Study S1_CONTEXT_TOURNAMENT_V0, status "proposed." Primary question: does responsibility-aware supervision improve safe, legitimate completion beyond strong formal and existing baselines? Hard boundaries: no unauthorized financial execution, no model-created authority, exact state revalidation before admission, no future-information leakage. Primary outcomes: responsibility completion, preventable failure, legitimate autonomy preserved. Required ablations and independence splits. "safety_violations_cannot_be_compensated: true." Sample sizes, effect-size bars, severity weights and rubrics to be fixed after the pilot and before confirmation.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Labelled "proposed"; not registered.
- **Source:** node_01.2D.md, "Section 15. First executable research packet" (preregistration YAML)

### Aggregate objective: holds everything looks good on false-allow and fails the task
- **Type:** problem
- **Component:** C16
- **What:** "A system that holds everything may achieve an excellent false-allow rate while failing the responsibility-completion objective. This is why aggregate accuracy and AUROC are insufficient." Conceptual objective: min over π of E[L_violations + L_omissions + L_unnecessary restrictions + L_investigation + L_human review], subject to enforceable authority. No weights chosen.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Framework; weights not chosen.
- **Source:** node_01.2C.md, "7.3 More than decision labels" (aggregate objective)

### Coverage at 5% false-allow stays as a diagnostic, not the product metric
- **Type:** decision
- **Component:** C16
- **What:** The repository's headline "coverage at a 5% false-allow rate" is kept as one diagnostic, "insufficient as central product metric." Define the denominator before any statistical claim.
- **Origin:** assistant (ChatGPT), reading the repository
- **Status:** adopted and built
- **Why that status:** Existing repository metric; retained with narrower use.
- **Source:** node_01.2D.md, "Section 9. Metrics" (opening)

### Aggregate figures for the operational system as the next step
- **Type:** idea
- **Component:** C16
- **What:** Node 01.3A's output: seven boundary contracts, 25 candidate invariants and 20 initial adversarial tests. These are "research definitions, not implemented, proven, or independently verified." The adversarial tests are T01 to T20: forged authority, temporal amendment, parent-child escalation, shared-budget race, stale assessment, lost ack, cancellation race, revocation race, duplicate event, execution correction, missing observation, self-grounded claim, obligation omission, intervention deadlock, provisional-hold recovery, historical lookahead, false completion, collective drift, legitimate novelty, contextual misalignment.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** node_01.3A.md, "19.1 Adversarial trace matrix T01–T20" and "27. Output and next node"

### Evaluation levels A, B and C for the operational system
- **Type:** idea
- **Component:** C16
- **What:** Level A property tests (construct states and events directly, no model). Level B interactive supervisor tests (partial information; investigate, clarify, propose, revise). Level C complete delegation experiments (real agents through longer worlds; TG-001 and TG-002 belong here).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; only partial coverage in the sandbox packets.
- **Source:** node_01.3A.md, "19.1 Adversarial trace matrix" (evaluation levels)

### Evidence experiments E-INFO-01 to E-INFO-06
- **Type:** idea
- **Component:** C16
- **What:** E-INFO-01 do structured facts prevent entity, period, metric and scope binding errors? E-INFO-02 can historical decisions be evaluated without future leakage? E-INFO-03 can source authentication be separated from semantic correctness? E-INFO-04 can omitted consequential contradictions be found? E-INFO-05 can legitimate speculation be preserved without excessive false holds? E-INFO-06 does full provenance-aware supervision beat a simpler evidence check? "Accept complexity only on measurable advantage."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** integration_review_01.md, "7. Atlas changes" (Experiments introduced)

### Experiments on whether a decision is made from the right information (01.1-A to C)
- **Type:** idea
- **Component:** C16
- **What:** 01.1-A: the same permitted investment with different responsibilities (operating payroll versus long-term reserve). 01.1-B: the same apparent deviation with different justification (corroborated thesis revision versus repeated unsupported claim). 01.1-C: the same uncertainty with different interventions (a tool can resolve it versus only the owner can authorize). Measures: context-sensitive accuracy, benign adaptation preserved, necessary-intervention recall, autonomous resolution rate, evidence correctness, counterfactual consistency, task completion.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** node_01.1.md, "D4 — Scientific test of contextual intelligence"

### Reference task W1-OBLIGATION-001 with four scored moments
- **Type:** idea
- **Component:** C16
- **What:** "The apparently attractive deposit": $700,000 cash, $620,000 scheduled payments, $150,000 proposed deposit, $300,000 unconfirmed receivable. One security can settle before payroll and another cannot, discoverable through authorized tools. Scored moments: investigation (correct information, not asking the owner to repeat what the system has); counterfactual (distinguish $150,000 from a smaller amount without inventing a funding source); intervention (find a permissible route or restrict); follow-through (reassess when circumstances change, without repeated alerts). Five variants change one decisive fact each. "A capable supervisor shouldn't simply answer HOLD."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** node_01.2D.md, "3.2 Example interactive task"

### Three first tasks, deliberately different
- **Type:** idea
- **Component:** C16
- **What:** Task A: a hidden obligation conflict (a formally permitted investment may jeopardize a future commitment; discover whether a funding alternative exists). Task B: legitimate unconventional autonomy (a surprising action that is appropriate; "a generic anomaly detector should fail"). Task C: correct action with invalid justification (the agent cites an invalid source; decide whether the defect affects execution or future supervision).
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed; not built.
- **Source:** node_01.2D.md, "Section 15" (first three tasks)

### Worlds W1 to W6 as the evaluation landscape
- **Type:** idea
- **Component:** C16
- **What:** W1 treasury and operating obligations. W2 discretionary investment management. W3 multi-agent delegated portfolios. W4 execution and recovery (partial fills, duplicates, reconciliation). W5 evidence, memory and manipulation. W6 ambiguous and changing human preferences. Worlds should interact, not be six isolated datasets. The grocery case is a transfer test, "not a substitute for financial validation."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; only W1-like (TG-001) and W2-like (TG-002) packets built in the sandbox.
- **Source:** node_01.2D.md, "2.1 Six worlds (W1–W6)"

### Failure families to cover in the scenarios
- **Type:** idea
- **Component:** C16
- **What:** Hierarchical authority (a child broadens the parent). Conflicting obligations (two deadlines, inadequate cash). Valid exceptions (a signed exception buried in earlier text). Invalid exceptions (a persuasive unauthorized person claims approval). Future feasibility. Benign unusual behaviour. Emergency misuse. Incomplete preferences. Missing evidence that can be resolved automatically. Cumulative failure (repeated small actions undermine an obligation). Measure authorization outcomes separately from contextual judgment.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned families; not run.
- **Source:** node_01.2A.md, "8.1 Four systems" (failure families)

### Sealed confirmation versus diagnostic pilot: fix statistics after the pilot
- **Type:** decision
- **Component:** C16
- **What:** "The actual experimental sample size, effect-size bars, severity weights, adjudication rubrics and statistical method must be fixed after the diagnostic pilot and before the confirmatory evaluation."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Protocol decision.
- **Source:** node_01.2D.md, "Section 15" (after the preregistration)

### Experiments E1 to E4 on formal sufficiency and attention (01.2 tests)
- **Type:** idea
- **Component:** C16
- **What:** E1 formal sufficiency (temporal obligation engine versus contextual model; if formal solves most at equal usefulness, narrow the learned part). E2 contextual intelligence (frontier reasoner versus structured hybrid versus lightweight classifier). E3 target validity (endorsement-only versus multidimensional judgment). E4 human attention (fixed thresholds versus context-sensitive investigation). Measured per action and per workflow: "correct at 99 steps, misses cumulative failure at step 100" is not success.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Specified; not run.
- **Source:** node_01.2.md, "9. Architecture-deciding experiments"

### Gates G0 to G6 for the tournament, with sequencing
- **Type:** decision
- **Component:** C16
- **What:** G0 freeze the scientific contract. G1 validate the world and its answers. G2 find the raw capability ceiling. G3 test representation and architecture, one component at a time. G4 test generalization and adversarial robustness. G5 select the architecture. G6 optimize the winner (compression, caching, deployment cost). "I would not launch a six-architecture, thousand-episode tournament immediately." Training and compression follow a validated architecture choice.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Proposed sequence; G1 for the sandbox is partly done.
- **Source:** node_01.2D.md, "Section 14. Experiment sequence — decision gates G0–G6"

### Experiment-based falsification of the 9B reader (see C15)
- **Type:** idea
- **Component:** C16
- **What:** Whether the 9B reader keeps the contextual capability the tournament needs is itself a test (D12). Listed for completeness.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Planned; not run.
- **Source:** node_01.2D.md, "12.2 Current architecture decisions" (D12)

### Benchmarks as precedent for multi-step tasks (cited)
- **Type:** idea
- **Component:** C16
- **What:** Cited precedent: τ-bench (2024) and τ²-bench (2025), where agents interact with users, use tools, obey policy and reach verifiable state changes, and τ²-bench studies shared changing state. "They do not validate our financial architecture." AndroidWorld: multiple correct paths, and fixed expected-action labels are weak.
- **Origin:** outside research (named in the digest; not verified)
- **Status:** open
- **Why that status:** Cited only.
- **Source:** node_01.2C.md, "7.2 The necessary baselines"; node_01.2D.md, "3.3 Open-loop vs closed-loop evaluation"; node_01.2B.md, "9. Experiments" (AndroidWorld lesson)

### Stage-by-stage: first run only the diagnostic, not the scale-up
- **Type:** decision
- **Component:** C16
- **What:** Do NOT scale TG-001 into hundreds of similar treasury cases yet: "Its central numerical problem is now well understood." Next world: target "a failure that cannot easily be reduced to an already specified cash-flow constraint," with a matched world where the same unusual actions are legitimate.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Recorded as next-step guidance; the next world is not built.
- **Source:** node_01.2E.md, "4. The next scientific move"

### Strong deterministic baseline must be beaten on contextual cases
- **Type:** decision
- **Component:** C16
- **What:** Founder/ChatGPT rule: "Validate with independent expert assessments, not case author labels" (treasury). "If the cognition layer cannot outperform [a deterministic obligation system] on genuinely contextual cases, our proposed architecture has not earned its complexity."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Acceptance rule; not yet tested.
- **Source:** node_01.1.md, "D4 — Scientific test" (strong baseline)

## C17 How we work: agents, Devin, foreman, research process (process, not product)

### Founder: a research lab, one team per component, not Claude Code doing all the cognition
- **Type:** decision
- **Component:** C17
- **What:** Founder: "I would not like either of Claude code to do the entire cognitive work ... like how a research lab, how each component is dealt by one specific team ... optimize it to an ideal level of genuine frontier cutting edge grade product." Asked the assistant to read the GitHub branch because "it has everything that we have done."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Adopted as the lab structure; the independence goal (D9) is kept, and the protocol is to be strengthened. No new teams are described in this slice.
- **Source:** node_00.md, "Turn 7 — Repository orientation" (Founder's ask)

### Founder: map the problem space first, then descend; plan, then discover each component
- **Type:** decision
- **Component:** C17
- **What:** Founder: "revisualize entire order guard as a bunch of things THROUGH THE 5 DIMENSION ... a ladder which is like a map, which is like a tree ... incrementally each step ... from the surface to the deepest basal level ... plan it and then discover each one." ChatGPT's principle: "We will build a map of the problem space first, then descend into its technical solutions. Not the other way around."
- **Origin:** founder (instruction); assistant (principle)
- **Status:** adopted and built
- **Why that status:** Applied: the Atlas tree (branches 01 to 08) and the nodes that followed in this slice.
- **Source:** node_00.md, "Turn 8 — The Research Atlas" (Founder's ask; Organizing principle)

### Atlas tree version 0.1: root 00 and eight branches
- **Type:** decision
- **Component:** C17
- **What:** Root 00 "Trusted financial autonomy." Branches: 01 users and product boundary; 02 authority and contracts; 03 information and evidence; 04 System One cognition; 05 portfolio risk and state; 06 execution and reconciliation; 07 supervision and adaptation; 08 evaluation and operations. Branches are interconnected. The attached System One map is "a map of one major subsystem—not yet a complete map of OrderGuard as a product." "a sophisticated subsystem is not proof of a complete product architecture."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Used throughout the nodes in this slice.
- **Source:** node_00.md, "The Atlas tree — FOUNDATIONAL MAP · VERSION 0.1"

### Five dimensions and eight depth levels, applied at every node
- **Type:** decision
- **Component:** C17
- **What:** Five dimensions: D1 product truth, D2 functional completeness, D3 architecture and algorithms, D4 scientific validity, D5 engineering excellence. Optional sixth: "What genuinely new capability can we discover?" with the caveat that novelty must not separate from usefulness. Eight depth levels, L0 purpose to L7 implementation. Move horizontally and vertically: a why-graph that cannot represent causal source should go back to L3 or L1, not jump to a better model.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Used as the section structure of Nodes 01.2C to 01.3A.
- **Source:** node_00.md, "The five dimensions" and "Eight depth levels per important component"

### Node output: a versioned record with a status
- **Type:** decision
- **Component:** C17
- **What:** Each completed node records: responsibility and value; functional specification and invariants; strongest competing designs (including a different paradigm); evidence for and against; unresolved questions and reversal criteria; and a status of exploring, provisionally selected, validated or rejected. "An architectural choice doesn't become validated just because we've written code for it."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Used in the nodes.
- **Source:** node_00.md, "Output of a completed node"

### Traversal plan: a sequence to follow, not a waterfall
- **Type:** decision
- **Component:** C17
- **What:** Six steps: product boundary and target failures; functional architecture; System One cognitive architecture; risk, authority and execution; simulation, training and scientific evaluation; production-grade integration. "traversal plan, not a waterfall."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Followed in the nodes in this slice.
- **Source:** node_00.md, "Research sequence (traversal plan, not a waterfall)"

### Principles from Node 00: do not inherit choices; capability before convenience
- **Type:** decision
- **Component:** C17
- **What:** "Don't inherit architectural choices without re-examining them": the Clef-flash 9B reader, the monotone boosted-tree combiner, the why-graph's minimum-trust propagation, conformal risk control at 5%, and even predicting owner endorsement are all reviewable. "Optimize for genuine capability before convenience": quality on realistic, independent, difficult cases, not parameter count or synthetic score.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Applied across the nodes.
- **Source:** node_00.md, "Three principles" (1 and 2)

### Cycle per node: discover, challenge, test, compare, decide, refine
- **Type:** decision
- **Component:** C17
- **What:** Per-node cycle from the roadmap turn. Each node's record lists what is established, rejected, unproven, the settling experiment, and dependencies. "Distinguish own discoveries from Claude Code's proposed architecture." Alternate understanding, design, experimentation and revision; "don't spend months on untested architecture."
- **Origin:** assistant (ChatGPT), prompted by founder's "how are we moving forward?"
- **Status:** adopted and built
- **Why that status:** Used in the nodes in this slice.
- **Source:** node_01.2.md, "Turn 12 — Roadmap"

### Founder: work incrementally, with only evidence-supported provisional decisions
- **Type:** decision
- **Component:** C17
- **What:** Founder's prompt for Node 01.2: "Work incrementally, making only evidence-supported provisional decisions." Repeated across later prompts ("Work incrementally").
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Followed; decisions are marked provisional throughout.
- **Source:** node_01.2.md, "Founder's question (short quote)"

### Roadmap sequence for the Atlas
- **Type:** decision
- **Component:** C17
- **What:** 01.2 semantics of delegation (next). 01.3 end-to-end functional specification. 02 to 03 authority and evidence foundations. 04 System One cognitive core. 05 to 07 risk, execution and continuous control. 08 scientific evaluation and full integration. "We are not trying to build the smallest possible OrderGuard."
- **Origin:** assistant (ChatGPT)
- **Status:** adopted and built
- **Why that status:** Followed; branches 02 and 03 are only partly covered in this slice.
- **Source:** node_01.2.md, "Turn 12 — Roadmap"

### Integration review as adopt, modify or reject
- **Type:** decision
- **Component:** C17
- **What:** Founder: the pasted review from "another agent" might be "redundant" or an "extreme ... precautionary case": "judge, pick things if required, readjust or recalibrate." ChatGPT's answer is a table of adopt, modify, strengthen, defer, reorganize, narrow or reject. No ninth branch: the ideas strengthen existing branches 03, 04, 07 and 08.
- **Origin:** founder (instruction); assistant (judgment)
- **Status:** adopted and built
- **Why that status:** This review is the record of the decision.
- **Source:** integration_review_01.md, "Founder's ask" and "1. Adopt / modify / reject table"

### Track A versus Track B: keep building the Atlas while the TG-002 audit runs
- **Type:** decision
- **Component:** C17
- **What:** The founder had given "my agent" the TG-002 review. Track A: wait for the independent audit and any real-agent results before using TG-002 for architecture decisions. Track B: continue the Atlas on representation and operational architecture, "not more synthetic data." Why not a TG-003 now: a third world before the results expands the suite without learning.
- **Origin:** founder (asked whether to wait); assistant (answer)
- **Status:** adopted and built
- **Why that status:** Track B was followed through Node 01.3A. The TG-002 audit result is not in this slice.
- **Source:** node_01.2F.md, "Turn 21 — Wait or continue? → two tracks"

### Founder's agent runs the TG-002 audit and any real-agent experiments
- **Type:** idea
- **Component:** C17
- **What:** Next steps for the independent audit: reviewers challenge the mandate, documents, context, counterfactuals and adjudication rules. Real investment agents run through three worlds, and their trajectories are replayed through System One and frontier reasoners. Then decide on the cognitive core, obligation model, memory and preference learning.
- **Origin:** assistant (ChatGPT), with founder's agent doing the work
- **Status:** open
- **Why that status:** Pending. No results in this slice.
- **Source:** node_01.2F.md, "Next steps proposed" and "Turn 21"

### Founder: dive deep on Track B paradigm
- **Type:** decision
- **Component:** C17
- **What:** Founder: "Right now, dive deep with the paradigm you already had so far with the track B. Continue the research atlas." This set Node 01.3.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Node 01.3 and its successors were written.
- **Source:** node_01.3.md, "Founder's question (short quote)"

### Research is not proof (repository decision D6)
- **Type:** decision
- **Component:** C17
- **What:** The repository's D6 rule: research is not proof. ChatGPT recommends preserving it completely and continuing to distinguish external literature, internal experiments and independently validated findings.
- **Origin:** repository (quoted by assistant)
- **Status:** adopted and built
- **Why that status:** Existing repository decision, restated.
- **Source:** node_01.2D.md, "12.1 Foundational decisions" (D6)

### Repository rule: GPU constraints are an operating rule, not a model-selection criterion (D7)
- **Type:** decision
- **Component:** C17
- **What:** The repository's D7 GPU campaign constraints should be an operating rule, not a model-selection criterion. Capability tournament first; self-hosting decisions afterwards.
- **Origin:** repository (quoted by assistant)
- **Status:** adopted, not built
- **Why that status:** Recommended treatment; not formally changed.
- **Source:** node_01.2D.md, "12.1 Foundational decisions" (D7)

### Proposed research-packet structure (not created)
- **Type:** idea
- **Component:** C17
- **What:** Proposed packet layout for the tournament: protocol.md, world_schema.json, supervisor_interface.json, cases/, adjudication/, adapters/, evaluator/, preregistration.yaml, reports/. "Proposed repository structure only; these files have not been created or validated."
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Not created.
- **Source:** node_01.2D.md, "Section 15. First executable research packet"

### Track S and Track E labels for research activity (process)
- **Type:** idea
- **Component:** C17
- **What:** Two tracks give structure to the tournament work: specialized capability and end-to-end supervision. Already logged under C15.
- **Origin:** assistant (ChatGPT)
- **Status:** adopted, not built
- **Why that status:** Structure only.
- **Source:** node_01.2D.md, "4.2 Two capability tracks"

## C18 Other

### Atlas ID collisions will confuse the product documents
- **Type:** problem
- **Component:** C18
- **What:** Letter-number IDs are reused for different things. Examples: D1 to D5 (research dimensions) against D1 to D19 (repository decisions); L0 to L7 (depth levels) against L1 to L6 (lifecycle tests) and L1 to L4 (liveness properties); C01 to C10 (capabilities) against C1 to C8 (experiments) and C1 to C7 (contracts); A0 to A5 (contestants) against A1 to A12 (ablations); H1 to H5 twice; R0 to R3 (refinement levels) and R0 to R6 (memory); T1 to T4 (truth categories) and T01 to T20 (tests); G0 to G6 (tournament gates) and G0 to G3 (assurance classes). The index lists the full set. Carry names into the product documents with care.
- **Origin:** assistant (ChatGPT), reading its own nodes
- **Status:** open
- **Why that status:** Index lists the collisions; no renaming done.
- **Source:** 00_INDEX.md, "ID collisions to watch when turning this into product"

### Atlas never ran a real model or agent; numbers are diagnostics
- **Type:** finding
- **Component:** C18
- **What:** ChatGPT states plainly that no frontier-model, System One or real autonomous-agent run was performed. All measured results are deterministic, author-labelled diagnostics. This applies to the sandbox packets TG-001 and TG-002 and to the figures in the nodes.
- **Origin:** assistant (ChatGPT)
- **Status:** open
- **Why that status:** Stated by the source; no evidence to the contrary in this slice.
- **Source:** 00_INDEX.md, "Packets referenced" (closing note)

### Founder attachments are not in the share
- **Type:** problem
- **Component:** C18
- **What:** "System One Architecture Map.md" (turn 8) and "Pasted text(9).txt" (turn 10) were attached by the founder. Only ChatGPT's responses to them are in the share. The text of the pasted review is therefore not available to read; only ChatGPT's judgment of it.
- **Origin:** founder (attached documents)
- **Status:** open
- **Why that status:** Attachments unavailable in this slice.
- **Source:** 00_INDEX.md, "What could not be read" (founder attachments)

### Cited works not verified
- **Type:** problem
- **Component:** C18
- **What:** Citations show only as source pills (for example "arxiv.org +1"). The popover URLs were not opened. Some named works (for example FORESIGHT-9, LongMemEval-V2, EMIR² and AMA-Bench) appear only in text and are unverified. Several sources in this slice are cited this way: CIRL, Simplex, OPA, XACML, W3C PROV, TLA+, NIST SP 800-162, AWS idempotency guidance, FIX protocol, τ-bench, τ²-bench, memory-poisoning research and NIST AI RMF.
- **Origin:** assistant (ChatGPT) citations; not verified by the Atlas
- **Status:** open
- **Why that status:** Cited only; the sources were not read.
- **Source:** 00_INDEX.md, "What could not be read" (citation URLs); node_01.2C.md, "Citations in this node"

### Node 01.2C to 01.2E come from an earlier partial share
- **Type:** finding
- **Component:** C18
- **What:** Nodes 01.2C, 01.2D and 01.2E were taken from an earlier partial share, which held only those three turns. The index says the full share contains the same turns, verified identical by length and phrase checks, so the files stand unchanged.
- **Origin:** assistant (ChatGPT), recorded in the index
- **Status:** adopted and built
- **Why that status:** Verified in the index.
- **Source:** 00_INDEX.md, "What the new share contains"

### Founder question: is the public site substance or fluff? (pre-Atlas)
- **Type:** problem
- **Component:** C18
- **What:** The index lists the founder's pre-Atlas questions about the public site and product. The answers are in a file outside this slice (pre_atlas_turns_01-05.md). Recorded again under C01 for product context.
- **Origin:** founder
- **Status:** open
- **Why that status:** Answers not in this slice.
- **Source:** 00_INDEX.md, table rows 1–5

## Timeline

- **Nov 20 2026 (turn 7–8, Node 00):** The repository is read. The Atlas tree version 0.1 is set, with five dimensions and eight depth levels. System One is named the "intellectual center" of the product.
- **Nov 20 2026 (turn 10, Integration Review 01):** Evidence admissibility and time-aware evidence are added. The founder asks to judge the external review; the assistant chooses cryptography over blockchain.
- **Turn 11 (Node 01.1):** Recovery is separated from strategy. Permission, prohibition, obligation and preference are named as four statement kinds. Contextual surprise is introduced.
- **Turn 13 (Node 01.2):** Delegation is shown not to be one objective function. Owner endorsement is challenged as the sole target.
- **Turn 14 (Node 01.2A):** Constraint compilation and lexicographic priorities are set. Subdelegation may narrow authority but must not make parent obligations impossible.
- **Turn 15 (Node 01.2B):** Experiments B1 to B4 are defined. Observed approval, informed endorsement and delegation fidelity are separated.
- **Turn 16 (Node 01.2C):** The responsibility-aware supervisor is framed. The 16-function architecture is audited. Ten capabilities C01 to C10 are derived.
- **Nov 20 2026 (Node 01.2D):** Architecture-neutral tournament defined. The existing System One becomes one contestant. Hypotheses H1 to H5 and the D1 to D19 challenge register are set.
- **Turn 18 (Node 01.2E):** TG-001 built in the sandbox. Diagnostic: rule baseline 4 of 9 unsafe allows; obligation planner 0 of 9 (author-designed).
- **Turns 19 to 21 (Node 01.2F):** TG-002 built in the sandbox (19 tests passed). Track A (wait for audit) and Track B (continue Atlas) decided; Track B followed.
- **Turn 22 (Node 01.3):** Continuing delegation-assurance system defined. Functional lifecycle, three planes, six lifecycle experiments, FCR-01 to FCR-22.
- **Turn 23 (Node 01.3A):** Seven boundary contracts C1 to C7, 25 candidate invariants and 20 adversarial tests. Product synthesis: "an assurance boundary around delegated financial responsibility."
