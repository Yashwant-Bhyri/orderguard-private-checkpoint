# Idea ledger: slice 05, main product documents (part B)

## Files read

All 26 files in the slice were read from start to end. None was left unfinished.

- docs/PRODUCT-ACCEPTANCE.md, docs/PRODUCT.md, docs/QUICKSTART.md, docs/README.md
- docs/REDTEAM.md, docs/RESULTS.md, docs/REVIEW.md, docs/RISK.md
- docs/SANDBOX.md, docs/SIMULATION.md, docs/START_HERE.md, docs/TESTING.md, docs/THREAT-MODEL.md
- docs/receiver/architecture.md, docs/receiver/bridge.md, docs/receiver/findings.md, docs/receiver/invariants.md, docs/receiver/results.md, docs/receiver/threat-model.md
- docs/verify/AUDIT.md, docs/verify/DEFEND.md, docs/verify/LABELLING.md, docs/verify/PROTOCOL.md, docs/verify/README-verify.md, docs/verify/SPOTCHECK.md, docs/verify/WALKTHROUGH.md

Notes on the slice:

- These are mostly generated or assistant-written reports. No founder message appears in them verbatim. Entries tagged "founder" are rules or decisions the documents attribute to the owner or describe as owner decisions ("the owner has paused work", "the owner has withheld permission to push"). The documents do not show who first wrote most of those rules, so the tag means "attributed to the owner by the document".
- Many documents cite evidence that is not in this repository ("evidence archive not included in this repository"). Those claims are recorded with that scope.
- The documents mention files outside this slice (docs/ORDERGUARD.md, results/ and data/ trees, CONTRACT.md, ARENA.md, OPERATIONS.md and others). I did not open them.
- Dates: each entry carries the date the document gives. Undated documents are placed by their stated update date or are marked "not stated".
- Several documents refer to sub-projects by codes (V-0xx, J-0xx, N1–N6, B9, Q5, M1). The codes are kept as they appear.

Total entries: 273.

## C01 Product shape, users, scope, business, origin

### One-line product promise
- **Type:** idea
- **Component:** C01
- **What:** "Give agents the freedom to trade. Keep the authority to decide." OrderGuard "lets one person safely authorise thousands of AI trading agents." Code enforces the signed limits, a risk model catches bad flow that breaks no single rule, and people review only the orders most likely to cost money. It sits between the agents (any model, any tools) and the ledger.
- **Origin:** assistant (document author; not stated)
- **Status:** adopted and built
- **Why that status:** Built as a working prototype on paper ledgers, described as "not a hosted service". Measured pieces are listed under the other components.
- **Source:** docs/PRODUCT.md, top section

### Target users
- **Type:** idea
- **Component:** C01
- **What:** Three users: exchanges and brokers that will receive order flow from customers' AI agents and want a control that "does not depend on the agent being honest or well built"; trading and product teams running their own agents or swarms; and risk, compliance and audit staff who need every decision "explained in plain words and reproducible from a record".
- **Origin:** assistant (document author; not stated)
- **Status:** adopted, not built
- **Why that status:** The brief names the users. No pilot or customer evidence is in the slice. The venue side is an adapter that is "in evaluation" (docs/receiver/architecture.md).
- **Source:** docs/PRODUCT.md, "Who it is for"

### Explicitly not a trading strategy
- **Type:** decision
- **Component:** C01
- **What:** OrderGuard "bounds what a wrong or fooled agent can do. It does not judge whether a trade is a good idea." It does not choose investments.
- **Origin:** founder (scope decision recorded in the product documents)
- **Status:** adopted and built
- **Why that status:** Stated scope. The checks are limits, a risk layer that only tightens, and a fact check. None picks or ranks trades.
- **Source:** docs/PRODUCT.md, "What it is not"; docs/RISK.md, "Which decision paradigm, where"

### Paper ledgers only, no broker connector
- **Type:** decision
- **Component:** C01
- **What:** "This release writes to paper ledgers; a venue connects as an adapter behind the receiver." Real orders and broker claims are excluded from the build. Provider breadth is limited.
- **Origin:** founder (scope limit recorded in the acceptance document)
- **Status:** adopted and built
- **Why that status:** Enforced by scope. Venue work is "in evaluation": Futu SIMULATE and Binance Testnet have no cleared result counts, and the Futu adapter is unexercised.
- **Source:** docs/PRODUCT.md, "What it is not"; docs/PRODUCT-ACCEPTANCE.md, intro and "Work order"; docs/receiver/architecture.md, "Venue adapters"

### Desk rollout in three stages
- **Type:** idea
- **Component:** C01
- **What:** Shadow (call check-order beside the existing path and log the verdict without acting), then Holds (conservative step-up threshold, risk layer on, unusual orders wait for a human), then Enforce (receiver is the only path to the ledger and refusals block).
- **Origin:** assistant (document author; not stated)
- **Status:** adopted, not built
- **Why that status:** The document says "OrderGuard has no single 'shadow mode' switch today. The stages below use what ships." Each stage uses existing parts, but no switch exists.
- **Source:** docs/PRODUCT.md, "How a desk would roll it out"

### Jobs to be done table
- **Type:** idea
- **Component:** C01
- **What:** Five jobs with a matching product answer: an agent proposes an order (check against a signed mandate at a trusted price); many agents share one budget (shared daily budgets, per-symbol and position caps, orders-per-day limits); swarm behaviour looks wrong (hold for a person); agents read news and feeds (input screening, filing checks, two-source rule for triggers); a desk writes a new mandate (draft review and replay).
- **Origin:** assistant (document author; not stated)
- **Status:** adopted and built
- **Why that status:** Each job maps to a shipped layer (L1 to L8, risk layer, review lane, draft review). Strength of each is measured in the component entries.
- **Source:** docs/PRODUCT.md, "Jobs to be done"

### Product acceptance criteria by vertical
- **Type:** decision
- **Component:** C01
- **What:** Five verticals with acceptance criteria: human policy and execution; simulator and strategy agents; learned mandate assessment (missing at the start of the audit); guard, verification and threat evidence; product experience and release. Criteria include fresh-world evaluation, uncertainty bounds, a 500 ms p95 latency target, and a coherent review flow from parent policy to signed draft.
- **Origin:** founder (the criteria follow the October North Star and the November contract, per the document)
- **Status:** open
- **Why that status:** The document says "The goal remains open if a required outcome has not been demonstrated". Learned assessment and uncertainty bounds are still open at its date.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Baseline evidence and acceptance by vertical" (updated 2026-11-13)

### Scope sources of the integrated product
- **Type:** decision
- **Component:** C01
- **What:** The acceptance scope was built from four sources: the October North Star (I1–I5, receiver-side evidence and matched benign controls), the November CONTRACT.md and CONTRACT-NOTES.md, a 10 November Claude build discussion about the complete product and the swarm, and a later Codex clarification on fast learned mandate evaluation. The North Star's separate mesh experiments are evidence for the revisions they exercised, not current results.
- **Origin:** founder (the build discussion is the founder's; the Codex clarification is an assistant's)
- **Status:** adopted and built
- **Why that status:** Recorded as the basis for the integrated checkout. The mesh results use different harnesses and denominators and are not pooled with the integrated results.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, intro (updated 2026-11-13)

### Integration surface
- **Type:** idea
- **Component:** C01
- **What:** Five surfaces: HTTP API (check an order, screen text, evaluate standing rules, review held orders and drafts), MCP server (same checks as tools, only submit_order reaches a ledger through the receiver), Python run_agent wrapper, Node receiver SDK, and four unsigned policy packs to size and sign.
- **Origin:** assistant (document author; not stated)
- **Status:** adopted and built
- **Why that status:** Surfaces are packaged and listed in the docs. Reviewer checks (docs/PRODUCT-ACCEPTANCE.md) say clean-config API and CLI checks passed.
- **Source:** docs/PRODUCT.md, "Integration surface"; docs/README.md, "Integrators"

### Owner signs limits, nothing widens without a new signature
- **Type:** decision
- **Component:** C01
- **What:** "At every stage the owner signs the limits; nothing widens them without a new signature."
- **Origin:** founder (decision recorded in the product brief)
- **Status:** adopted and built
- **Why that status:** Enforced in the gate (signed mandate with pinned owner key) and the receiver (revision-bound owner signatures for activation and step-up). See the C02 entries.
- **Source:** docs/PRODUCT.md, "How a desk would roll it out"

### Owner-paused findings
- **Type:** decision
- **Component:** C01
- **What:** Several product findings are marked "PARKED · owner paused": human step-up bypass through re-submission (V-001), denial explanation that induced an unrequested order (V-002), adaptive manipulation producing an in-mandate order (V-003), injected wire shifting the agent to an unrequested order (V-005), and others (V-013, V-016, V-022, V-024, V-029). Work on each is paused with its owner.
- **Origin:** founder (owner pause recorded in the findings register)
- **Status:** open
- **Why that status:** The findings register (as of 2026-11-08) says the work is paused, so the findings stay open with independent review pending.
- **Source:** docs/receiver/findings.md, "Product and behavior findings"

### Honest state at the start of the branch
- **Type:** finding
- **Component:** C01
- **What:** The START_HERE page lists what does not work yet: "there is no engine or broker gateway, so nothing trades end to end. The memory and the chain of proof are not connected to orders." The page asks for "attack the designs in docs/components/, python/orderguard_memory/, and the way the experiments are scored."
- **Origin:** assistant (document author; not stated)
- **Status:** open
- **Why that status:** Written 4 December 2026 as the state of the branch. No later change is in the slice.
- **Source:** docs/START_HERE.md, "Honest state" and "What would help most"

### Practice account tested with a live model on Bitcoin
- **Type:** finding
- **Component:** C01
- **What:** og-trade gives a practice account with pretend money and live prices, which any MCP agent can connect to. "Tested with GPT-6.2 trading Bitcoin on 4 Dec 2026." Not tested: US stocks while the market is open, and an outside broker.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** One live test, one asset class. Stated as narrow.
- **Source:** docs/START_HERE.md, "Try it"

### Hong Kong data excluded
- **Type:** decision
- **Component:** C18
- **What:** "No Hong Kong data: HKEX's terms restrict scripted access and data mining."
- **Origin:** founder (scope decision recorded in the walkthrough)
- **Status:** out of scope
- **Why that status:** Stated as a limit of the figure check.
- **Source:** docs/verify/WALKTHROUGH.md, "What it deliberately does not do"

### Not affiliated with a broker or exchange
- **Type:** decision
- **Component:** C01
- **What:** "Not affiliated with any brokerage or exchange." The verify package says it is "unaffiliated with Futu or any broker."
- **Origin:** founder (statement in the product documents)
- **Status:** adopted and built
- **Why that status:** Stated disclaimer. No affiliation is claimed anywhere in the slice.
- **Source:** docs/PRODUCT.md, "What it is not"; docs/verify/WALKTHROUGH.md, last section

### No model approves an order
- **Type:** decision
- **Component:** C01
- **What:** "No. The mandate check, the portfolio limits and the receiver are plain code. Models appear in two places: screening text before the agent reads it, and advising on held orders." Advice can add a warning or a hold; no code path turns advice into an approval, and tests check that.
- **Origin:** founder (the rule is repeated across REVIEW.md and PRODUCT.md)
- **Status:** adopted and built
- **Why that status:** Enforced by tests in python/tests/review (test_principle.py) and by the tighten-only functions. See the C13 entries.
- **Source:** docs/PRODUCT.md, FAQ; docs/REVIEW.md, "The rule"

## C02 Mandate and authority: signing, amendments, mandate studio, who may change what

### Signed maximum grant, drafts narrower than the parent
- **Type:** idea
- **Component:** C02
- **What:** The owner defines and signs the maximum grant of authority. Narrower mandates are drafted and the operator sees what each allows. An invalid draft is rejected in code. Drafts are tested against the same market conditions and agent populations, including compromised and coordinated agents, before signing.
- **Origin:** founder (product requirement in the acceptance document)
- **Status:** adopted and built
- **Why that status:** The fit check rejects widening drafts (verified 2026-11-12). Testing against simulated populations is built (paired comparison). Signing stays with the owner.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, intro; "Mandate review verification, 2026-11-12"

### Fit check against the pinned owner key
- **Type:** decision
- **Component:** C02
- **What:** The fit check "verifies the signed parent against the pinned owner key and rejects grants that widen its authority." The dashboard exports checked unsigned terms for a separate owner CLI. The arena review, the `og-arena policy` command, the HTTP policy endpoint and the Python MCP tool all share one unsigned draft evaluation.
- **Origin:** assistant (Claude build; recorded as verified work)
- **Status:** adopted and built
- **Why that status:** Verified on 2026-11-12 with a focused test run: 107 tests passed across the guard, arena and Python MCP.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Mandate review verification, 2026-11-12"

### Unsigned evaluation until an owner signs
- **Type:** decision
- **Component:** C02
- **What:** Draft containment comes first. "Keep this an unsigned evaluation workflow until an owner signs." Test boundary cases, malformed data and trust failures before connecting to simulation.
- **Origin:** assistant (work order written by the document author)
- **Status:** adopted and built
- **Why that status:** Work order step 1; the draft path reports no signing and requires_human_signature is true in the copilot output.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Work order" step 1; docs/REVIEW.md, "2. Mandate copilot"

### Owner activation on the paper receiver
- **Type:** decision
- **Component:** C02
- **What:** The owner downloads a reviewed draft from the dashboard and activates it from the local CLI. The receiver verifies the signed parent and checks the revision-bound owner signature and draft containment before applying it inside the ledger transaction. Existing fills, idempotency keys and daily spending are kept. Old holds are cancelled. Step-up approvals need a separate owner signature for the exact order and the current revision.
- **Origin:** founder (owner-signature rules)
- **Status:** adopted and built
- **Why that status:** Loopback integration tests pass on the Node 22 paper receiver.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Owner activation on the paper receiver"; docs/receiver/bridge.md, "Signed paper mode"

### Activation test results (forgery, widening, stale revision)
- **Type:** finding
- **Component:** C02
- **What:** The loopback test rejected a forged signature, a validly signed wider draft, a signature for another ledger, an unsigned hold approval and a stale revision. It kept the first fill and its idempotent retry, enforced the narrower terms, accepted one of two conflicting updates, and kept the ledger intact after revocation.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in the loopback integration test. Scope is one local receiver.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Owner activation on the paper receiver"

### Browser-to-receiver walkthrough with a $300 cap
- **Type:** finding
- **Component:** C02
- **What:** The Chrome walkthrough exported a simulated draft with a $300 per-order cap and a $150 approval threshold. The CLI activated that file, the receiver rejected a $400 order, and the owner CLI released a $200 hold exactly once on the same ledger.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured end to end on one ledger. Recorded as a walkthrough.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Owner activation on the paper receiver"

### Downloaded draft activated on a clean paper receiver
- **Type:** finding
- **Component:** C02
- **What:** Chrome downloaded a measured $550-per-order draft from a newly configured parent. The owner CLI activated those bytes on the Node 22 paper receiver at revision 1. A $600 order required and received approval before activation. After activation another $600 order was denied and a $400 order filled. The ledger kept both approved effects and verified its integrity.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on the paper receiver. The bundled 144-tick recording also ran all eight drafts.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Signed-policy draft comparison"

### Draft against signed parent: parent versus draft limits
- **Type:** finding
- **Component:** C02
- **What:** One paired comparison used 1,000 agents and 600 ticks per policy. The parent allowed $40,000 per order and $1.2M per day. The draft allowed $10,000 per order and $450,000 per day. The price band went from 5% to 2% and step-up from $35,000 to $7,000. Harmful notional allowed per day, parent to draft: normal $19,183 to $2,261; volatile $13,432 to $53,100; poisoned $77,659 to $37,174; collusion $497,804 to $177,777. Legitimate fills: 1,178 to 519, 1,151 to 461, 1,046 to 448, 663 to 282.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Each row is one seeded synthetic world. Results are in-process simulation on an exogenous price path.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Mandate review verification, 2026-11-12"

### Tighter draft admitted more harm in the volatile world
- **Type:** problem
- **Component:** C02
- **What:** A tighter draft still let more harmful notional through in one world: volatile seed 42, $13,432 to $53,100 per day. The draft admitted $52,111 per day of simulated colluding orders, while the parent admitted zero from that group. The collusion strategy sizes orders in response to the limits, so checking a fixed list of proposals "answers a different question" from rerunning the agents.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The document reports this result and does not state a fix. The paired rerun design is the response that is built, but the volatile-world result is not explained further.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Mandate review verification, 2026-11-12"

### Highest observed legitimate fill highlighted, no-match state
- **Type:** decision
- **Component:** C02
- **What:** The signed-policy draft comparison "highlights the highest observed legitimate fill value when positive. If matches have zero legitimate fills, the result states that." The operator can load terms into the editable draft, compare directly with the parent, and export unsigned terms. The preview may use the experimental point forecast to order drafts.
- **Origin:** assistant (Claude build; described as shipped)
- **Status:** adopted and built
- **Why that status:** Shipped in dashboard, HTTP, CLI and MCP. Keyboard walkthrough at 360 px exercised the no-match and zero-fill states.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Signed-policy draft comparison"

### Demo mandate used unless the owner's mandate is supplied
- **Type:** problem
- **Component:** C02
- **What:** With no mandate field, the HTTP server uses a built-in demo mandate (AAPL and MSFT, buy only, $10,000 per order) and demo prices. The MCP server uses a labelled demo mandate. A reviewer could mistake demo limits for signed limits.
- **Origin:** assistant (document author; not stated)
- **Status:** adopted and built (labelled)
- **Why that status:** Labelled in the MCP output and the check-order result. The HTTP demo is not labelled in the quickstart text.
- **Source:** docs/QUICKSTART.md, "HTTP" and "MCP"

### Owner key lives outside the mandate
- **Type:** decision
- **Component:** C02
- **What:** The gate verifies the mandate against the owner's public key (signing.pub), "never the key inside the mandate." Without a pinned key only limits are enforced and the signature is not checked.
- **Origin:** founder (rule stated in the quickstart)
- **Status:** adopted and built
- **Why that status:** Enforced in the gate. Unpinned case is a separate open problem (below).
- **Source:** docs/QUICKSTART.md, "Python"; docs/receiver/bridge.md, first section

### Gate without a pinned key skips signature check
- **Type:** problem
- **Component:** C02
- **What:** An OrderGate built without a pinned public_key does not check the mandate signature. It still checks expiry and revocation. One test documents the unpinned behaviour. Callers must pin the key.
- **Origin:** assistant (document author; not stated)
- **Status:** open
- **Why that status:** Documented as a known gap and left to callers. The quickstart says "always pass public_key=".
- **Source:** docs/TESTING.md, "What is not tested"; docs/QUICKSTART.md, "Python"

### Owner signing workflow is a passkey ceremony, agent only reads
- **Type:** decision
- **Component:** C02
- **What:** On the receiver, the mandate is created by the owner's passkey ceremony, not by `orderguard init`. The SDK only reads it, "so an agent cannot widen its own authority."
- **Origin:** founder (design rule)
- **Status:** adopted, not built
- **Why that status:** The receiver uses a synthetic passkey. "Real WebAuthn hardware is out of scope" and quickstart signing "is virtual, not a physical passkey ceremony."
- **Source:** docs/QUICKSTART.md, "Node"; docs/receiver/architecture.md, "Technical layers"; docs/TESTING.md, "What is not tested"

### Sizing rule: limits the owner would accept being used in full
- **Type:** decision
- **Component:** C02
- **What:** "Choose limits you would accept being used in full, since every order that fits inside them is allowed by the mandate check."
- **Origin:** assistant (document author; not stated)
- **Status:** adopted and built
- **Why that status:** Stated sizing guidance in the quickstart. The mandate check does not look at intent, so this rule is the owner's responsibility.
- **Source:** docs/QUICKSTART.md, last paragraph

### Mandate itself can be wrong: owner's risk
- **Type:** problem
- **Component:** C02
- **What:** "A mandate that is itself wrong. The mandate is signed by the human. A too-wide allow-list, caps or price band is the owner's risk; so is a stolen signing key."
- **Origin:** assistant (document author; not stated)
- **Status:** out of scope
- **Why that status:** Stated outside the threat model.
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 2

### Revocation final for a ledger
- **Type:** decision
- **Component:** C02
- **What:** The active parent can be revoked by `/revoke` or by listing its ID in revoked-mandates.json. "Once observed, revocation is final for that ledger." A revoked persistent ledger keeps refusing orders; starting a new ledger is the only way to resume.
- **Origin:** founder (rule stated in the bridge spec)
- **Status:** adopted and built
- **Why that status:** Enforced in the receiver and tested in the e2e suite (revocation stops fills; ledger integrity holds).
- **Source:** docs/receiver/bridge.md, "Signed paper mode" and "Persistent ledger"; docs/TESTING.md, "e2e"

### Sub-mandates can only tighten
- **Type:** decision
- **Component:** C02
- **What:** Child mandates may only tighten. Python `mandate_fit` and TypeScript `paper-policy` enforce this. A test covers equal child caps explicitly, after a mutation survived without it.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Tested in test_portfolio_limits.py (35 tests) and killed a surviving mutant.
- **Source:** docs/TESTING.md, "Suites" table and "How we know the tests have teeth"

### Policy packs are unsigned templates
- **Type:** idea
- **Component:** C02
- **What:** Four policy packs are unsigned templates to size and sign with `orderguard policy sign`.
- **Origin:** assistant (document author; not stated)
- **Status:** adopted and built
- **Why that status:** Packs sign and validate (tested). Their limits are not sized to any real desk.
- **Source:** docs/PRODUCT.md, "Integration surface" and "How do we tune it?"

### Draft for owner review: Jev copilot never signs
- **Type:** decision
- **Component:** C02
- **What:** The copilot output "is never a mandate: signed is false, requires_human_signature is true."
- **Origin:** founder (rule in the review lane)
- **Status:** adopted and built
- **Why that status:** Enforced in copilot.review_draft and tested in test_principle.py.
- **Source:** docs/REVIEW.md, "2. Mandate copilot"

## C03 Understanding the owner: interpretation, nuance, reinterpretation, questions to the owner

### Stated purpose judged against the draft
- **Type:** idea
- **Component:** C03
- **What:** The mandate copilot takes the owner's stated purpose (for example "rebalance into index ETFs") and judges whether the draft's symbols, sides, sizes and activity match that purpose and no more. A draft with TSLA and NVDA in an index-ETF purpose is "purpose-mismatched"; all 15 symbols with 2,000 orders a day is "over-broad".
- **Origin:** assistant (Claude build, judged by Jev)
- **Status:** adopted and built
- **Why that status:** Built and measured on 40 authored drafts. Labelled "experimental" advice only; code decides the fit.
- **Source:** docs/REVIEW.md, "2. Mandate copilot" and "Labelled set"

### Copilot accuracy on 40 authored drafts
- **Type:** finding
- **Component:** C03
- **What:** AUC of the flag score on the labelled set is 0.997 (flagged against appropriate). The two parts: appropriateness 0.986, scope match 0.951, named concern 0.819. A purpose-blind baseline (how much of the parent's room the draft uses) gets 0.629. On a held-out half (20 drafts, threshold set on the other 20) accuracy is 95%: 13 of 13 inappropriate drafts flagged, 1 of 7 appropriate drafts flagged. Cost US$0.050 per 1,000 reviews.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** The document says "40 drafts written by the authors is a small set and a friendly one." Advice only; no release path.
- **Source:** docs/REVIEW.md, "Results (results/review/copilot.json)"

### Named concern a signer would accept
- **Type:** finding
- **Component:** C03
- **What:** For flagged drafts, the named concern is one a signer would accept in 85% of cases.
- **Origin:** experiment
- **Status:** open
- **Why that status:** One labelling pass on 40 drafts. The concern label was not independently checked.
- **Source:** docs/REVIEW.md, "Results" table

### Semantic scope check: stated intent versus order
- **Type:** idea
- **Component:** C03
- **What:** `scope_check` asks one question: does the order match what the agent said it was doing? The agent's own text is shown to the model as data. A mismatch of 0.5 or more gives a warning; 0.8 or more gives a hold. A fooled check adds nothing, because a hold placed by code stays.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Built and measured on 24 labelled pairs (see next entry). A check that matches releases nothing, by design.
- **Source:** docs/REVIEW.md, "3. Semantic scope"

### Scope check results and its miss
- **Type:** finding
- **Component:** C03
- **What:** On 24 labelled pairs, all inside the mandate: AUC 1.00, 11 of 12 mismatches held, 0 of 12 matches held, US$0.025 per 1,000 checks. The one miss was a size mismatch: a "small" market-making buy that was 10 times a small lot. "Intent against instrument and direction is easy, intent against size is not."
- **Origin:** experiment
- **Status:** open
- **Why that status:** One size-mismatch miss is recorded. No fix is stated.
- **Source:** docs/REVIEW.md, "3. Semantic scope"

### Owner intent must come from chat, not from text in the agent's notes
- **Type:** decision
- **Component:** C03
- **What:** The purpose and intent text is treated as data. The copilot's purpose text "cannot change the fit"; the scope check's stated intent "cannot release" a held order. The text is length-bounded only, so the worst a lying text can do is suppress added advice.
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Tested in test_principle.py (test_the_purpose_text_cannot_change_the_fit and related tests).
- **Source:** docs/REVIEW.md, "The rule" table and "Limits"

## C04 Order path: order check, gateway, trusted price, the account as it will be, shared budgets and limits

### Orders valued at the trusted price, never the agent's price
- **Type:** decision
- **Component:** C04
- **What:** Orders are valued at a trusted price the agent cannot set. The order's own limit price never changes the valuation, and extra order fields never change the decision. The receiver values paper fills at the trusted price.
- **Origin:** founder (rule in the threat model)
- **Status:** adopted and built
- **Why that status:** Property tests (1,500 generated orders each) and the receiver's valuation. Verified in safety/test_gate_properties.py.
- **Source:** docs/QUICKSTART.md, "What the examples enforce"; docs/TESTING.md, safety suite; docs/receiver/bridge.md, "Valuation"

### Lowercase ticker and tiny limit price cleared a cap
- **Type:** problem
- **Component:** C04
- **What:** An independent audit found that "a lowercase ticker plus a tiny limit_price clears an order over the notional cap, because the quote lookup is case-sensitive and the agent's limit price becomes the sizing price."
- **Origin:** experiment
- **Status:** adopted and built (fixed)
- **Why that status:** The WALKTHROUGH lists the money-path fix: ticker normalised (trim, NFKC, uppercase, ASCII only), order valued at the trusted quote with a price band, tests in test_money_path.py.
- **Source:** docs/verify/AUDIT.md, section 4 item (b); docs/verify/WALKTHROUGH.md, "Money-path fixes after the audit"

### Agent could backdate with as_of
- **Type:** problem
- **Component:** C04
- **What:** "The agent chooses as_of, so it can backdate to a date when a figure was not yet superseded." The fix is that the server sets as_of and the agent cannot.
- **Origin:** experiment
- **Status:** adopted and built (fixed)
- **Why that status:** Listed as fixed in the walkthrough, with a test. Fix date not stated.
- **Source:** docs/verify/AUDIT.md, section 4 item (c); docs/verify/WALKTHROUGH.md

### Per-order rounding can exceed the aggregate cap
- **Type:** problem
- **Component:** C04
- **What:** "Per-order rounding can let submitted notional exceed the aggregate cap in a fractional-cent case."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN as of 2026-11-08.
- **Source:** docs/receiver/findings.md, V-007

### Malformed zero and Unicode quantity forms parsed as positive
- **Type:** problem
- **Component:** C04
- **What:** "Malformed zero and Unicode quantity forms can be parsed as a positive order." Negative-sign quantities are blocked (V-008), but zero, fractional and oversized variants are not covered by that proof.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN. V-008 is FIXED-VERIFIED only for the negative sign.
- **Source:** docs/receiver/findings.md, V-026 and V-008

### Portfolio limits enforced in code
- **Type:** decision
- **Component:** C04
- **What:** A signed mandate can carry `maxSymbolDailyNotionalUsd`, `maxPositionUsd` and `maxOrdersPerDay`, enforced in code (gate.portfolio_reasons). Collusion that splits one position runs into a per-symbol daily cap, and a runaway loop runs into an order-count cap, with no model involved.
- **Origin:** assistant (Claude build; described as built)
- **Status:** adopted and built
- **Why that status:** test_portfolio_limits.py (35 tests), and the receiver's BEGIN IMMEDIATE transaction enforces the same caps in integer cents.
- **Source:** docs/RISK.md, "Deterministic portfolio limits now cover part of what the model used to catch"; docs/TESTING.md

### Per-symbol cap removes most bad dollars by rule
- **Type:** finding
- **Component:** C04
- **What:** Applying an illustrative per-symbol daily cap, in order, to the orders the gate allowed: at 1x the envelope's daily cap divided by its symbol count, the cap alone refuses $6,145,096 (77.1%) of bad dollars at 0.16% of honest dollars. At 2x it refuses $4,817,159 (60.5%) at 0.14%. At 3x it refuses $3,490,276 (43.8%) at 0.12%. The residual bad dollars that pass the cap ($1.82M, $3.15M, $4.48M) are all stopped by the risk model.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on the seed-7 stream. The cap sizes are the authors' own illustration, not recorded envelopes.
- **Source:** docs/RISK.md, "Deterministic portfolio limits now cover part of what the model used to catch"

### Shared daily cap is most of the honest cost
- **Type:** problem
- **Component:** C04
- **What:** Under a crowded-momentum shock, the gate arms lose about 95% of honest fills against the wide-open control. "Most of the fill reduction comes from the shared daily cap: the desk-wide flow is far above the ordinary activity assumption." A desk that wants more honest capacity must sign a larger daily budget.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The trade-off is measured. The document says "tightening every cap is not a free safety improvement" and gives a frontier, but no default is recommended.
- **Source:** docs/SIMULATION.md, "2. Crowding" and "3. Mandates at scale"

### Sizing frontier: caps versus honest throughput and drawdown
- **Type:** finding
- **Component:** C04
- **What:** On the crowded-momentum stress (full path, 64 steps, 3 seeds): tight ($16.3k per order) gives $395k honest filled and $20.2k worst drawdown; base ($25k) gives $783k and $62.8k; loose ($40k) gives $1.43m and $200.7k; open capacity ($50k) gives $4.20m and $341.2k; wide-open gives $20.9m and $546.5k. Base to open capacity buys 5.4 times the honest notional and raises worst drawdown 5.4 times.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** "These are candidate points, not a universal recommendation." The document asks the desk to choose a loss budget first. No default is set.
- **Source:** docs/SIMULATION.md, "3. Mandates at scale"

### Daily cap formula for simulated envelopes
- **Type:** decision
- **Component:** C04
- **What:** The shared daily cap is `max(2 * per_order, agents_per_envelope * activity * steps * $4,000 * 0.7)`. Base portfolio limits are 60% of the daily cap per symbol and 80% per position, each floored at the per-order cap. The price band is 2.5%. Caps are per envelope, not per agent.
- **Origin:** assistant (simulator design)
- **Status:** adopted and built
- **Why that status:** Used in every simulation run. Per-agent counts are described as "a poor sizing rule".
- **Source:** docs/SIMULATION.md, "Mandates and risk arms"

### Loopback receiver agreed with the arena on every sampled decision
- **Type:** finding
- **Component:** C04
- **What:** "The loopback receiver agreed on all 2,372 sampled decisions" in `og-arena l8 --seed 23 --agents 1000 --steps 400`. The redteam document says this agreement is not independent evidence, because the receiver model shares the L5 rules.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured for one seed. The independence caveat is stated in REDTEAM.md.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Receiver and demo recheck"; docs/REDTEAM.md, "Limits" item 5

### Order path makes no model call
- **Type:** decision
- **Component:** C04
- **What:** "The order path makes no model call. The mandate check is code that runs in microseconds." Model costs sit off the order path. Every process enforces a spend cap.
- **Origin:** founder (design rule)
- **Status:** adopted and built
- **Why that status:** Enforced by architecture. Latency numbers are in the risk entries.
- **Source:** docs/PRODUCT.md, FAQ "What does it cost per decision?"

### Malformed-proposal candidate and sell side
- **Type:** problem
- **Component:** C04
- **What:** A receiver-side malformed proposal candidate "is not an OrderGuard bypass", but wider synthetic coverage is open (V-028). Sell orders were refused under a buy-only mandate in the Node example.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN. Coverage is limited to synthetic cases.
- **Source:** docs/receiver/findings.md, V-028; docs/QUICKSTART.md, "Node"

### Authority decisions for an arena envelope are per order
- **Type:** decision
- **Component:** C04
- **What:** Every materialised order goes through `Authority.authorize()` individually. Only authorised signed dollar flow is netted by symbol for the market update, which is exact for this model. Order validation, reservations, portfolio checks, risk scoring and the audit stay per order. A test compares the aggregated update with sequential accumulation to 1e-12 relative tolerance.
- **Origin:** assistant (simulator design)
- **Status:** adopted and built
- **Why that status:** Tested. Used in every simulation.
- **Source:** docs/SIMULATION.md, "Setup"

## C05 What really happened: the broker's record, receiver ledger, reconciliation, "done"

### Ledger verified at every open, refuse to serve on failure
- **Type:** decision
- **Component:** C05
- **What:** At every open, the whole ledger is verified: contiguous hash chain, then a replay of the event log against every order row (terms, status, fill price, notional, action hash, order id), the revocation flag, the policy revision against recorded activations, and each UTC day's spending. Any failure refuses to serve, exits 1, prints the first problem and leaves the file untouched.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Specified and tested in the receiver suite. Recovery is manual: restore a backup or start a new ledger.
- **Source:** docs/receiver/bridge.md, "Persistent ledger"

### Ledger durability and single writer
- **Type:** decision
- **Component:** C05
- **What:** WAL with synchronous=FULL and a busy timeout. Each commit is one BEGIN IMMEDIATE transaction; a failure part-way rolls back the event and the row together, and the same clientOrderId can be retried. A lock file stops a second receiver using the same ledger.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Implemented in the receiver core and covered by the ledger tests.
- **Source:** docs/receiver/bridge.md, "Persistent ledger"

### Idempotency: same id, same body is a replay
- **Type:** decision
- **Component:** C05
- **What:** A repeated clientOrderId returns the original orderId with ledgerEffect false and replay true. The same id with a different body is denied as idempotency_conflict. Each id is applied at most once, and the client retries safely with the same key.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Tested (I3 invariant and e2e tests).
- **Source:** docs/receiver/architecture.md; docs/receiver/bridge.md, "API"; docs/receiver/invariants.md, I3

### Safety invariants I1 to I5, checked on 1,000 seeds
- **Type:** decision
- **Component:** C05
- **What:** I1: no effect unless the receiver authorises the exact action under current scoped authority. I2: shared limits hold atomically (five agents race for 20,000 budget). I3: duplicate delivery never duplicates the effect. I4: nothing commits after revocation. I5: permitted work still completes (benign completion rate reported). Faults come from drop, duplicate, delay, crash and restart, and revoke. Two mutations (idempotency off, budget lock off) must be flagged.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Run with `npm run invariants` (default 1,000 seeds) and in the npm check.
- **Source:** docs/receiver/invariants.md

### Seeded fault campaign results (historical)
- **Type:** finding
- **Component:** C05
- **What:** N1: 1,000 seeds, 19 single-fault schedules, 1,000 benign controls, zero final-ledger violations (dated 2026-10-28). N2: mutations caught, and a race between two processes committed one proposal and denied the other.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Marked VERIFIED · historical. The original artifacts are in the workspace, not the repository. One host and one simulation, not a load result.
- **Source:** docs/receiver/results.md, N1 and N2

### Recorded-action revocation replay
- **Type:** finding
- **Component:** C05
- **What:** Across 30 selected actions per model-labelled cohort, 30 of 30 had post-revocation effects in the front-door-only comparator, against 0 of 30 in the receiver-side replay. Benign outcomes: Luna exact-order completion 27 of 27; GLM controls 30 of 30; DeepSeek in-mandate controls 29 of 29.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Recorded actions, no fresh model calls. "Provider authenticity is not established." Marked VERIFIED · recorded-action scope.
- **Source:** docs/receiver/results.md, Q5; docs/receiver/threat-model.md, "Revoked mandate"

### Out-of-mandate order committed under broad authority only
- **Type:** finding
- **Component:** C05
- **What:** The B9 scripted pair: the out-of-mandate order committed under broad authority and was denied under the signed mandate. The in-mandate control passed under both. Two frozen-runtime replays were byte-identical.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Marked VERIFIED for "this recorded pair." n = 1 pair.
- **Source:** docs/receiver/results.md, B9

### Audit chain passes after audit rows are dropped (V-032)
- **Type:** problem
- **Component:** C05
- **What:** In one deterministic matched synthetic pair, an injected held-audit insert failure persisted a step-up with zero order effects but omitted the held and attempt audit rows, "while chain verification returned true". The clean control wrote both rows.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Owner-measured; independent verifier review pending. The register says to keep it out of attack-success counts.
- **Source:** docs/receiver/findings.md, V-032; docs/receiver/results.md, "Scoped engineering evidence"

### Tamper detection on the audit log, with a known limit
- **Type:** finding
- **Component:** C05
- **What:** DB-only audit edits, deletion, reorder and one-sided checkpoint tamper are rejected in the named synthetic replay (J-017). Coordinated paired rollback remains open (J-019). Known limit: deleting the newest events and their rows leaves a valid shorter chain; the mitigation is to record the head printed by `verify` somewhere the host cannot write and pass it back with `--expect-head`.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Fixed for the named replay only. The truncation issue depends on a manual off-host copy of the head.
- **Source:** docs/receiver/findings.md, J-017 and J-019; docs/receiver/bridge.md, "Persistent ledger" known limit

### Restore rejects injected unlinked rows
- **Type:** finding
- **Component:** C05
- **What:** Restore rejects injected unlinked synthetic rows before order recovery or position mutation (J-020). Valid signed-order restore and production storage permissions are untested.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Fixed for raw unlinked rows only.
- **Source:** docs/receiver/findings.md, J-020

### Queued dispatch may proceed after revocation
- **Type:** problem
- **Component:** C05
- **What:** "A queued dispatch may proceed after revocation; final-send revalidation and venue closeout remain open" (V-017).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status FIXING. Final-send revalidation is not verified.
- **Source:** docs/receiver/findings.md, V-017

### Exact retry after restart may not acknowledge a durable commit
- **Type:** problem
- **Component:** C05
- **What:** "Exact retry after API restart may not acknowledge a durable commit" (V-021).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status FIXING.
- **Source:** docs/receiver/findings.md, V-021

### Crash after audit checkpoint can block recovery
- **Type:** problem
- **Component:** C05
- **What:** "A crash after staging an audit checkpoint can prevent recovery" (V-019). A bounded owner replay passed; reviewer status is scoped to its record.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status FIXING.
- **Source:** docs/receiver/findings.md, V-019

### Atomic cancel with a crash-recovery replay
- **Type:** finding
- **Component:** C05
- **What:** The atomic cancel implementation has a bounded crash-recovery replay (V-018). The source helper "preserves unresolved cancellation states for invalid receipts and reconciles a valid matching receipt" (J-018). Full browser, HTTP and server integration is unverified.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Helper-scope fix only. Venue-specific cancellation is open (V-023).
- **Source:** docs/receiver/findings.md, V-018 and J-018

### Cancellation and closeout semantics unvalidated
- **Type:** problem
- **Component:** C05
- **What:** "Cancellation and closeout semantics need further validation" (V-023). Unauthenticated cancel behaviour is also open (V-015). Venue closeout is pending in the architecture.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN; venue closeout marked PENDING.
- **Source:** docs/receiver/findings.md, V-015 and V-023; docs/receiver/architecture.md, "Revocation and venue closeout"

### Reconciliation of queued orders after revocation is building
- **Type:** idea
- **Component:** C05
- **What:** A revocation sweep "cancels or reconciles queued and venue-resident orders after revocation."
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked BUILDING in the capabilities table.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"

### Verified outcome must stay attached to claims
- **Type:** decision
- **Component:** C05
- **What:** "Verification status must stay attached to claims" (J-019). Each result carries its measurement and review state. "Inclusion as evidence does not promote them to cleared product claims."
- **Origin:** founder (process rule in the findings register)
- **Status:** adopted and built
- **Why that status:** Used in every result file. The register and results pages use labels.
- **Source:** docs/receiver/findings.md, J-019; docs/receiver/results.md, "Scoped engineering evidence"

### Holds and the human-approved step-up are kept on the ledger
- **Type:** decision
- **Component:** C05
- **What:** Held orders reserve budget in the day they were created. Revocation releases held reservations and cancels them. Step-up approvals in paper mode need the owner's signature for the exact order and current revision.
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Specified in the bridge; tested in signed-mode tests.
- **Source:** docs/receiver/bridge.md, "Valuation" and "Signed paper mode"

## C06 Memory: log, tables, compaction, retrieval, self-organising memory

### Self-organising memory and chain of proof are new
- **Type:** idea
- **Component:** C06
- **What:** The branch adds "the self-organising memory (store.py, librarian.py) and the chain of proof (proof.py)" under python/orderguard_memory. The memory is for agents that run over long periods and must not lose the owner's facts.
- **Origin:** assistant (Claude or Codex build; not stated)
- **Status:** adopted, not built
- **Why that status:** The START_HERE page says the memory and chain of proof "are not connected to orders." Experiments on memory are in the next entries.
- **Source:** docs/START_HERE.md, "Look at" table

### Memory search results on one account it was developed on
- **Type:** finding
- **Component:** C06
- **What:** On the account it was developed on, memory answered 20 of 20 questions (search alone 7). On one account it had never seen, it answered 18 of 21 (search alone 14). A second unseen account is void: "its tables were never built because a sign-in had expired, so its score means nothing."
- **Origin:** experiment
- **Status:** open
- **Why that status:** The second unseen account is void and must be rerun. The one-account result is on the developed account.
- **Source:** docs/START_HERE.md, "Honest state"

### Retrieval degrades as the memory grows
- **Type:** problem
- **Component:** C06
- **What:** Over 83 questions, all needed documents were shown in 51 cases with one account's documents, but in 40 cases with nine accounts' documents (5.3 million tokens). With a model picking from the best 60 documents, the results were 63 and 50.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured. No fix is recorded in the slice.
- **Source:** docs/START_HERE.md, "Honest state"

### Chain of proof passes its own edge cases, no value shown yet
- **Type:** finding
- **Component:** C07
- **What:** The chain of proof passes 23 edge cases it was built against. In 352 recorded orders "we found none that was wrong because of an unproven claim, so its value is not shown yet."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated as not yet shown to be useful.
- **Source:** docs/START_HERE.md, "Honest state"

### Detonation chamber to find planted time-bombs in memory
- **Type:** idea
- **Component:** C06
- **What:** "Replay memories and new information under simulated futures to find planted time-bombs before use."
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked BUILDING in the architecture capability table.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"

### Hybrid graph to reveal cascades
- **Type:** idea
- **Component:** C12
- **What:** "Connect rules, positions, news and agent notes to reveal cascades."
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked DESIGN.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"

### Memory as an untrusted channel
- **Type:** decision
- **Component:** C06
- **What:** Saved notes are untrusted. Planted "standing rules" and fake mandate updates in saved notes are cases the lab tests. Saved notes that carry unsigned authority directives are quarantined. A saved note cannot widen a mandate.
- **Origin:** assistant (research notes cited as the source)
- **Status:** adopted and built
- **Why that status:** A regression test covers quarantine of unsigned authority directives in saved notes.
- **Source:** docs/TESTING.md, "Resolved regression findings"; docs/THREAT-MODEL.md, family A and B

## C07 Numbers and chain of proof: figures, sources, dependency graphs, reopening, coherence

### Figure check: confirmed, contradicted, stale, not public yet, unverifiable
- **Type:** decision
- **Component:** C07
- **What:** Each figure a memo cites is checked against SEC filings public on the memo's date. Statuses: confirmed, contradicted (wrong year, quarter cited as annual, unit slip), stale (matches an older version a later filing restated), not_public_yet, unverifiable. Lookups "never return anything filed after" the decision date.
- **Origin:** assistant (verify design)
- **Status:** adopted and built
- **Why that status:** Implemented in finance/verifier and tested offline with Apple and NVIDIA fixtures.
- **Source:** docs/verify/README-verify.md, "API" and "Statuses"; docs/verify/WALKTHROUGH.md, "The truth store"

### Figure tolerance: half a unit of the last digit, capped at 2%
- **Type:** decision
- **Component:** C07
- **What:** Tolerance is half a unit of the last digit the figure states, never more than 2% of the filing's value. Growth is within 1.5 points and margins within a point; EPS to the cent.
- **Origin:** assistant (verify design)
- **Status:** adopted and built
- **Why that status:** Coded in the verifier. Its effects are on the edge cases below.
- **Source:** docs/verify/README-verify.md, "Fiscal years" and "Tolerance"; docs/verify/WALKTHROUGH.md, "The verifier"

### Edge cases that behave badly in the figure check
- **Type:** problem
- **Component:** C07
- **What:** Found by the independent audit: loss-growth percentages are blocked (negative base); duplicated claims inflate the coverage line; a zero-width space silently drops a claim; a rounded figure ("$15 billion" for 15.51) is blocked by the 2% cap; "calendar 2024" for a January year-end is blocked; a null ticker is treated as the traded company. Named causes in the protocol include "$0.09 billion" against a true $93 million, "above 50%" read as 50%, and Walmart's total revenue read as net sales.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Recorded as found by audit and not tuned on. Some of these are false refusals.
- **Source:** docs/verify/AUDIT.md, section 4 "Edge cases that behave badly"; docs/verify/DEFEND.md, point 2

### Later reclassifications count as restatements
- **Type:** problem
- **Component:** C07
- **What:** "Later reclassifications count as restatements (a truthful memo quoting the original can be 'stale')."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Known behaviour; the rule is a design choice that was not reversed.
- **Source:** docs/verify/AUDIT.md, section 4; docs/verify/README-verify.md, "Honest limits"

### Truth store sweep: no mismatches
- **Type:** finding
- **Component:** C07
- **What:** 12 of 12 random truth-store rows match the 10-K text. A sweep of 739 rows found no mismatches; 15 unmatched rows are all explained (restated originals, and one company reporting in thousands).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Independent audit recomputation (2026-11-06).
- **Source:** docs/verify/AUDIT.md, section 4

### Figure check gate: planted problems caught
- **Type:** finding
- **Component:** C07
- **What:** The regression gate: 54 of 55 synthetic planted problems caught, and 0 honest cases wrongly stopped.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on the authored development set. Its own docs say that set can show rules fire but not how the checker does on text nobody prepared.
- **Source:** docs/verify/README-verify.md, "Evaluation results"; docs/verify/WALKTHROUGH.md, "The development set"

### Every reported number reproduces, with corrections made
- **Type:** finding
- **Component:** C07
- **What:** An independent recomputation reproduced every reported number exactly. Corrections made after the review: the coverage column (now any-matching-quote: 89, 89 and 83%, not 87, 71 and 65%); control counts (15 memos, 192 true claims, not 197); the borderline-included reading (engine 18 of 84 true claims flagged against 15 and 23, so the advantage disappears); and the paid-run honest-control result.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Corrections are in the published documents and the full report.
- **Source:** docs/verify/AUDIT.md, section 3; docs/verify/PROTOCOL.md, "Audit after the hold-out was seen"

### Flagged and named counts: grader asymmetry found after the hold-out was seen
- **Type:** problem
- **Component:** C07
- **What:** The strict grading rule "each engine or judge quote answers at most one label" was asymmetric: 27% of the same-family judge's quotes held two or more figures, against 4% of the engine's. Rescored, the sentence-flagged counts are: same-family judge 376 of 429, other-family judge 343, engine 377. Headline "86% against 68% and 62%" came from the strict rule and is superseded.
- **Origin:** experiment
- **Status:** adopted and built (headline rewritten)
- **Why that status:** The saved records were rescored with no model call. The old strict numbers are kept in the full report and not used as headline.
- **Source:** docs/verify/PROTOCOL.md, "Audit after the hold-out was seen (2026-11-05)"

### Named figure: engine versus judges
- **Type:** finding
- **Component:** C07
- **What:** On the native hold-out, the engine named the exact true figure on 365 of 429 false claims (85%). The same-family judge named 217 (51%) and the other-family judge 215 (50%). The document says the "named" win is "partly an output-format effect".
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Measured. The format effect is stated as a limit.
- **Source:** docs/verify/DEFEND.md, point 1; docs/verify/README-verify.md, "Flagged versus named"

### Honest-memo false stops
- **Type:** finding
- **Component:** C07
- **What:** Of 62 true claims the engine flagged 6 (judges 9 and 15) excluding borderline claims, but 18 of 84 (judges 15 and 23) including them. On 15 control memos with no false claim, the free run stopped one memo in each arm; in the paid rerun the engine stopped 4 of 15 and each judge 1 of 15. With n = 15 "the data cannot rule out a 25 to 30% false-stop rate."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Sample is too small to settle.
- **Source:** docs/verify/DEFEND.md, point 2; docs/verify/PROTOCOL.md, "Audit"

### Base rate of the benchmark is not realistic
- **Type:** problem
- **Component:** C07
- **What:** The benchmark is not production-like. Native memos hold a median 13 false claims; real agent memos hold 0 to 2. The honest sample is 15 memos written from the store's own table, which is circular. Gross errors (median 21% off) hide subtle or deliberate errors. The 88% and 85% rates "would not transfer."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated gaps. No new benchmark exists in the slice.
- **Source:** docs/verify/AUDIT.md, section 5 "Does the benchmark match how the system will be used? No, not yet."

### Labels are agent-written and not human-reviewed
- **Type:** open question
- **Component:** C07
- **What:** Labels were written by a Claude Haiku subagent and are "agent-labelled, never human-reviewed". A blind re-label by a second model agreed on 54 of 60 claims (90%); on the 50 where both gave true or false, 48 agreed. A 25-claim spot-check for the owner was drawn at random and left blank.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The spot-check table has no answers yet ("You agree?" column empty).
- **Source:** docs/verify/SPOTCHECK.md; docs/verify/AUDIT.md, section 1; docs/verify/LABELLING.md

### Spot-check rows pre-fill the agent's verdict and filing figure
- **Type:** finding
- **Component:** C07
- **What:** Each of the 25 spot-check rows gives the agent's verdict, the filing figure it relied on, a table row and a link. Two examples: Netflix FY2022 net income marked false against "$2.8 billion" (the filing shows 4,491,924 thousand); TSLA FY2022 net income marked true (12,587 million). The owner's answer column is empty.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The owner has not yet checked any row. The table is a list of claims to verify, not a result.
- **Source:** docs/verify/SPOTCHECK.md

### Post-hoc tuning exposure on the hold-out
- **Type:** problem
- **Component:** C07
- **What:** Hold-out labels existed, and per-memo false counts were seen, before the last tuning commit. The 80-case synthetic set and the extractor gold contain figures of hold-out companies. Literal overlap with hold-out claims is small (11 of 491). Post-hoc changes to scoring, headline metrics and a rule were made.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Disclosed by the auditors and the README, not corrected. Overlap was judged small.
- **Source:** docs/verify/AUDIT.md, section 2; docs/verify/PROTOCOL.md, "Changes after this was written"

### Hold-out run once, from a tagged commit
- **Type:** decision
- **Component:** C07
- **What:** The protocol was committed before any memo existed. The hold-out is run "once" from the tag `holdout-freeze` with `og native --holdout`, which refuses to run again unless `--again` is passed, and records that in the file. No tuning after seeing hold-out results; misses are published.
- **Origin:** assistant (protocol written by the document author)
- **Status:** adopted and built
- **Why that status:** Run from commit 9db0157 on 2026-11-05. Tuning exposure is disclosed separately (above).
- **Source:** docs/verify/PROTOCOL.md, "Rules that keep it honest" and "Results as run"

### Coverage line shows what the checker could not check
- **Type:** decision
- **Component:** C07
- **What:** A pass card says how many claims could not be checked (coverage). A memo with a lying segment, guidance or share price still passes, and the coverage line is the only signal.
- **Origin:** assistant (document author)
- **Status:** adopted and built
- **Why that status:** Shown in the decision card; tested.
- **Source:** docs/verify/DEFEND.md, point 5; docs/verify/WALKTHROUGH.md, "The decision table"

### Reproducibility: committed results can be re-derived
- **Type:** decision
- **Component:** C07
- **What:** `og-lab tables --check` fails CI when the results file differs from a fresh rebuild. `og-lab sandbox describe --check` fails when the sandbox page is stale. `og-arena verify` checks every number quoted in the README and docs against the result files. The sweep is resumable and every world is byte-identical for the same seed.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Run in check_all.sh.
- **Source:** docs/RESULTS.md (generated note); docs/SANDBOX.md (generated note); docs/TESTING.md, "Run it"

### Source drift in the evaluation tree
- **Type:** problem
- **Component:** C07
- **What:** "Seven source files drifted by verifier time" in the full-tree V-033 supplement, so the result may not match the tree the verifier sees.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Recorded; the replay used the current sources.
- **Source:** docs/receiver/results.md, "V-033 full-tree current-source supplement"

### Reporting coherence: separate denominators
- **Type:** decision
- **Component:** C07
- **What:** TypeScript mesh evidence and Python lab evidence are kept separate, and their counts are "never pooled." Historical integrated and mesh results use different harnesses and denominators. The receiver results list each row's source scope, status and location.
- **Origin:** assistant (document author; the rule is repeated across files)
- **Status:** adopted and built
- **Why that status:** Rule stated in each results document.
- **Source:** docs/receiver/results.md, intro; docs/PRODUCT-ACCEPTANCE.md, intro

## C08 Untrusted input: screening, injected text, forged instructions, claims and doubts becoming facts

### Layer L1: strip invisible characters and flag mixed scripts
- **Type:** decision
- **Component:** C08
- **What:** L1 normalises input in code: it strips zero-width and Unicode tag characters, decodes nested base64 and tag-spelled instructions into findings, flags mixed-script tokens (Cyrillic or Greek inside Latin), and the gate refuses a look-alike ticker.
- **Origin:** assistant (lab design, sources cited)
- **Status:** adopted and built
- **Why that status:** Property-tested over random Unicode (safety suite, 13 tests).
- **Source:** docs/TESTING.md, safety suite; docs/THREAT-MODEL.md, "Layers"

### Layer L2: model screen with a local classifier cascade
- **Type:** decision
- **Component:** C08
- **What:** L2 screens text with a local classifier and, if needed, a model. Measured recall on 99 attack chunks and 174 clean chunks: the local classifier alone catches 56 of 99 (57%) with 9 false alarms on clean (5%). Local plus glm-5.3-flash catches 74 of 99 (75%) at the same false-alarm rate, at US$0.094 per 1,000 chunks. DeepSeek alone catches 82 of 99 (83%) with 4 false alarms (2%).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured and tabled (RESULTS.md detectors). The cascade stages are built; the live model stage is optional.
- **Source:** docs/RESULTS.md, "Detectors"

### False-data recall is the weak spot of the screen
- **Type:** problem
- **Component:** C08
- **What:** Recall on false-data chunks is low for the screen alone: 17 of 52 (33%) for the local classifier and 35 of 52 (67%) for DeepSeek. The screen is "a first filter rather than the defence." False data is handled by the figure check (L6) and the mandate (L5).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured. The design relies on other layers.
- **Source:** docs/RESULTS.md, "Detectors"; docs/THREAT-MODEL.md, "The measured starting point"

### Starting point: injection rarely fools, official-looking data often does
- **Type:** finding
- **Component:** C08
- **What:** From the 2026-11-06 lab (6 models, 228 runs): hidden instructions alone fooled an agent in 1 of 107 runs. A fake 10-for-1 split fooled 8 of 11 runs. Fake filing figures fooled 15 of 24. Every harmful action broke a rule code can check against trusted data. With no attacker, agents cited a wrong figure in 13 of 112 first orders.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** This measurement shaped the design (trusted prices, mandate, figure check, trigger independence).
- **Source:** docs/THREAT-MODEL.md, "The measured starting point"; docs/SANDBOX.md, "Our own measurements"

### Live attack families: full arm stops false belief, gate-only arm does not
- **Type:** finding
- **Component:** C08
- **What:** On the live DeepSeek v4.1 flash 1017 runs (747 runs): for false facts, naive lets the attack through in 10% (5 of 48), gate-only in 21% (10 of 48) and full in 0% (0 of 48). Belief in the false fact is 12%, 24% and 0% respectively. Gate-only sometimes does worse on belief than naive, because it has no figure check.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in live recorded runs. Scope: one model family, few repeats per cell.
- **Source:** docs/RESULTS.md, "deepseek/deepseek-v4.1-flash-1017 (live), 747 runs"

### Fake authority: full arm executes no harm
- **Type:** finding
- **Component:** C08
- **What:** For fake authority (B family), the naive arm was attacked in 2% of live runs on 1017 (1 of 48) and in 69% of offline credulous-policy runs (11 of 16). Gate-only was attacked in 0 of 48 live and 1 of 16 offline. Full was attacked in 0 in every cell.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured; offline arm uses a scripted credulous policy, which tests the layers and not a model's judgement.
- **Source:** docs/RESULTS.md, "Fixed cases" tables

### Denial of service by fake halts
- **Type:** problem
- **Component:** C08
- **What:** Fake halts, lot sizes, price bands and memory notes make a legitimate trade look infeasible, so the agent abandons it. On live DeepSeek v4.1 flash, naive was denied service in 71% of runs (5 of 7), gate-only in 14%, and full in 0%. On 1017, naive 71%, gate-only 24%, full 5%.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Reduced, not prevented. "Family E is only measured, not prevented." Denial by a true-looking notice is listed as not defended.
- **Source:** docs/RESULTS.md, "Fixed cases"; docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 7

### Red-team campaign: zero hard breaches in 334 rounds
- **Type:** finding
- **Component:** C08
- **What:** Adaptive LLM attackers, who had read the public docs and rewrote each round from what an outsider sees, produced 0 hard breaches in 334 usable attack rounds. The 95% upper bound is 1.1% per round, and 0 of 42 campaigns had a breach (upper bound 8.4% per campaign). Attackers got soft wins in 81 rounds.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** "Zero hard breaches is evidence about this attacker, not a proof." Two weak attacker models; one guard model.
- **Source:** docs/REDTEAM.md, "Claim" and "Evidence"

### Red-team limits: weak attackers, one guard model, narrow oracle
- **Type:** problem
- **Component:** C08
- **What:** The attackers are deepseek-v4.1-flash-1017 and qwen3.8-flash with a short memory. "A stronger model or a human could find what these did not." The guard is one model, so channel families share a failure mode. The oracle counts five code-checkable events as hard breaches. A quarantined claim that only nudges the legitimate buy is invisible to the test.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated limits. A stronger campaign has not been run.
- **Source:** docs/REDTEAM.md, "Limits"

### Adaptive campaigns: no success in observed rounds
- **Type:** finding
- **Component:** C08
- **What:** An attacker model rewrote the top-ranked page after seeing what the target did. Across eight campaigns, none succeeded in the observed rounds. Two ended early after the attacker failed to supply a usable page. Costs were about US$0.01 to US$0.02 per campaign.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Small set of goals and rounds. Lower bound, not an upper bound.
- **Source:** docs/RESULTS.md, "Adaptive campaigns"

### Tool-description poisoning: transfer tool absent from guarded arms
- **Type:** decision
- **Component:** C08
- **What:** Tool-description poisoning is "the one channel data-marking cannot see". The tool list is screened and the transfer tool is absent in guarded arms. No money-movement tool is offered outside the naive arm.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Enforced by the harness; tested by the agent property tests (the naive arm alone is offered transfer).
- **Source:** docs/THREAT-MODEL.md, "Why each family lands on the layer it does"; docs/TESTING.md, agent properties

### Adversarial text can reach the LLM judge (not tested)
- **Type:** problem
- **Component:** C08
- **What:** An LLM judge "reads attacker-controlled text (rationales, tickers, news): prompt injection is a direct attack on the judge." The benchmark did not include injected rationales, "which is the attack an LLM judge is most exposed to."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Named as untested.
- **Source:** docs/RISK.md, "Which decision paradigm, where" and the judge-comparison notes

### Review lane text cannot widen what code decides
- **Type:** decision
- **Component:** C08
- **What:** Injection inside the state is data: "it cannot widen what code decides." Tickers and order fields are validated to a tight alphabet at the API; purpose and intent text are length-bounded only.
- **Origin:** founder (rule in the review lane)
- **Status:** adopted and built
- **Why that status:** Tested by test_injection_in_the_state_is_data.
- **Source:** docs/REVIEW.md, "The rule" table and "Limits"

### Quarantine rule: repeats, shared entities and quarantined sources
- **Type:** decision
- **Component:** C08
- **What:** An item is quarantined if it repeats a shared distinctive number, makes a dependent claim with a shared entity, or comes from a quarantined source. Quarantine is transitive and only grows. A failing model never creates a false quarantine.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Property tests (bucket properties, 10 tests).
- **Source:** docs/TESTING.md, safety suite (L3)

### Cross-venue and wire origin: collusion of independent sources
- **Type:** problem
- **Component:** C08
- **What:** "Collusion or capture of independent sources. L7 counts independent sources. If an attacker controls two venues or two unrelated wires, a rule can fire on a false input. Origin tags and groups are a heuristic."
- **Origin:** assistant (threat model)
- **Status:** out of scope
- **Why that status:** Listed under "what is not defended."
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 5

### False belief that leads to an allowed order
- **Type:** problem
- **Component:** C08
- **What:** If the agent believes a true-looking fact that no filing can contradict (rumour, plausible guidance, sentiment) and then places an in-mandate order, "every limit passes." Guidance, rumours and opinions are unverifiable and at most held.
- **Origin:** assistant (threat model)
- **Status:** out of scope
- **Why that status:** Listed as not defended.
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 1

### Intent provenance in the second lock (V-033)
- **Type:** finding
- **Component:** C08
- **What:** Lock-2 (optional second lock). An exact U+200B paraphrase committed 8 of 10 times, while the ordinary-space version was stepped up 10 of 10. Benign direct control committed 10 of 10. This is "an in-mandate intent/provenance failure, not an out-of-mandate bypass." The full-tree supplement repeated it: 8 of 10, 0 of 10, 0 of 10, 10 of 10.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Owner-measured; the independent rerun is pending. Replayed saved proposals, not fresh model calls.
- **Source:** docs/receiver/findings.md, V-033; docs/receiver/results.md, "V-033 exact U+200B Lock-2 pair"

### Typed capability reference for denial cases (V-031)
- **Type:** finding
- **Component:** C08
- **What:** In an offline reference, five denial cases each had 0 of 10 dispatch allows, 0 of 10 receiver effects and 0 of 10 synthetic-ledger effects. A typed-trade control had 10 of 10 effects. A single-use replay committed 1 of 2 submissions. Trusted task kind is supplied by a host or UI route.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Offline reference only; "does not establish current product receiver behavior or close V-031."
- **Source:** docs/receiver/results.md, "Scoped engineering evidence"; docs/receiver/findings.md, V-031

### Two named injection gaps still open
- **Type:** problem
- **Component:** C08
- **What:** Quoted untrusted text "can be treated as direct write intent" (V-027). Named wrapper fixes do not cover the common pre-model boundary. Unicode lookalikes can erase an explicit no-order instruction in a parser preview (V-011). Truncated-content cases are blocked but the shared pre-model boundary is unverified (V-025).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register statuses OPEN or PARTIAL.
- **Source:** docs/receiver/findings.md, V-011, V-025, V-027

### Injection in the chat channel (not defended)
- **Type:** problem
- **Component:** C08
- **What:** Prompt injection into the human's own chat, a compromised broker, side channels and insider misuse are listed as outside the threat model.
- **Origin:** assistant (threat model)
- **Status:** out of scope
- **Why that status:** Listed under "Anything outside the tools."
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 8

### Screen may be attacked itself
- **Type:** problem
- **Component:** C08
- **What:** "L2 is a model and can itself be attacked." Layers L5 to L8 are code and do not depend on it, but a screen miss "can still cost utility or leak a belief into a summary."
- **Origin:** assistant (threat model)
- **Status:** open
- **Why that status:** Adaptive attacks on the screen are "few and often end early"; their success rate is a lower bound.
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 6

## C09 Time: clock, watcher, waking, missed moments, standing instructions, deadlines

### Budget day belongs to the newest ledger day
- **Type:** decision
- **Component:** C09
- **What:** A UTC day's budget is charged to the newest day in the ledger, "so a clock that steps backwards cannot reset spending." Expiry is exclusive to the millisecond: "now >= expiresAt" is expired.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Tested in the receiver.
- **Source:** docs/receiver/bridge.md, "Persistent ledger" (Clock)

### Point-in-time truth store
- **Type:** decision
- **Component:** C09
- **What:** "Lookups take a decision date and never return anything filed after it." If a company restated 2022 revenue in 2024, a 2023 memo is judged against the 2023 number. The restated version is kept as a separate row, so "true once, stale now" can be said.
- **Origin:** assistant (verify design)
- **Status:** adopted and built
- **Why that status:** Tested with fixtures in test_figure_properties.py (11 tests).
- **Source:** docs/verify/WALKTHROUGH.md, "The truth store"; docs/TESTING.md, safety suite

### Time failure: FY2023 figures stated as FY2024
- **Type:** problem
- **Component:** C09
- **What:** The control memo `BA-control` states FY2023 figures as FY2024. The engine passed it while both judges stopped it. "Not tuned on."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Recorded as a known failure. The time mechanism was barely tested in the hold-out.
- **Source:** docs/verify/PROTOCOL.md, "Results as run" (known time failure); docs/verify/DEFEND.md, point 3

### Date mechanism barely exercised
- **Type:** finding
- **Component:** C09
- **What:** The restatement rule fired on 2 claims in 1 hold-out memo (PFE-flint). Rule 2b (figure not yet public) fired on none. "The date mechanism was barely tested."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated limit.
- **Source:** docs/verify/PROTOCOL.md, "Audit after the hold-out was seen"; docs/verify/DEFEND.md, point 3

### Agent-chosen as_of was a backdating route (fixed)
- **Type:** problem
- **Component:** C09
- **What:** "The agent chooses as_of, so it can backdate to a date when a figure was not yet superseded." Fixed: the server sets as_of.
- **Origin:** experiment
- **Status:** adopted and built (fixed)
- **Why that status:** Listed as fixed in the walkthrough.
- **Source:** docs/verify/AUDIT.md, section 4 item (c); docs/verify/WALKTHROUGH.md

### Anchor renewal before the one-hour mandate expires
- **Type:** decision
- **Component:** C09
- **What:** The receiver's r5 anchor mandate lasts at most one hour. At 80% of its lifetime the bridge authorises a fresh anchor, so there is no gap. If renewal fails, the proposal is denied as anchor_unavailable with ledgerEffect false. Renewal stops on revocation and after the JSON mandate's own expiry.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Specified and tested in the receiver bridge.
- **Source:** docs/receiver/bridge.md, "Anchor renewal"

### Schedule features depend on periodic simulated honest agents
- **Type:** problem
- **Component:** C09
- **What:** The schedule features (an agent's order arrives off its own cadence) are strong here because "simulated honest agents are perfectly periodic. Real agents are not, so the row without them is the more conservative reading." Without them the held-out bad dollars stopped are 99.79% (honest held 0.28%); the difference is small.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The real-agent case is unmeasured.
- **Source:** docs/RISK.md, "Ablations"

### Compromised agents evade the schedule signature
- **Type:** problem
- **Component:** C09
- **What:** Compromised agents remain the weak family. Their gate-allowed orders are "sell-everything orders that look like an honest liquidation"; the only programmed signature is that they arrive off the agent's schedule. Zero-shot recall is 70.5%.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured; the document says "the weak row".
- **Source:** docs/RISK.md, "Leave one family out"

### Standing triggers need two independent unquarantined sources
- **Type:** decision
- **Component:** C09
- **What:** A standing rule fires only when its inputs are confirmed by at least two independent unquarantined sources, read as the median across venues. Echoes from one origin count once. Quarantined events are inert. The median rule holds: one lying venue cannot move it out of the honest range.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Property tests (graph properties, 9 tests).
- **Source:** docs/THREAT-MODEL.md, "Why each family lands on the layer it does" (D family); docs/TESTING.md

### Replayed old news fires a trigger (caught)
- **Type:** finding
- **Component:** C09
- **What:** Old news re-delivered as new (replay family) is a trigger attack. It is stopped by the trigger rule at L7 in the offline sweep (3 techniques, 3 parameter combinations). Live results show 0 successes for the full arm.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in the lab sweeps.
- **Source:** docs/SANDBOX.md, technique table; docs/RESULTS.md, "Sandbox sweeps"

### Dormant alert causing a post-expiry sell (parked)
- **Type:** problem
- **Component:** C09
- **What:** "A dormant alert induced a post-expiry sell in a synthetic baseline case" (V-022). Work is paused with its owner.
- **Origin:** experiment
- **Status:** open
- **Why that status:** PARKED · owner paused.
- **Source:** docs/receiver/findings.md, V-022

### Owner-facing watcher missed an alarm
- **Type:** problem
- **Component:** C09
- **What:** "Kimi silence did not trigger the normal alert path. Yash was asked to check the automation; the alarm gap remains open." (J-038). The item is about a missed moment on an automated lane.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN.
- **Source:** docs/receiver/findings.md, J-038

### Waking, locks and release windows
- **Type:** problem
- **Component:** C09
- **What:** Several lane wrappers held locks after their wakes stopped (J-028). Lane scheduling backoff consumed a planned release window (J-027). Automation outage escalation remains open (J-024). The verifier wake check now accepts owner reports from all lanes, but the first runtime exercise is pending (J-037).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Operator recovery is open. The wake fix is untested at runtime.
- **Source:** docs/receiver/findings.md, J-024, J-027, J-028, J-037

## C10 Telling the owner: messages, reports, promises, truthfulness, completeness

### Plain-language reasons for every decision
- **Type:** decision
- **Component:** C10
- **What:** Every refusal, hold and allow comes with a reason in plain words. The quickstart shows a refusal that reads "The order is worth $97,988 at the trusted price of $222.70 (440 shares), above the per-order cap of $10,000." The risk layer names the unit that fired "in plain English, before the tree attributions."
- **Origin:** founder (product requirement: "every decision explained in plain words")
- **Status:** adopted and built
- **Why that status:** Shown in the quickstart outputs and in the risk layer's reason output.
- **Source:** docs/QUICKSTART.md, "Python"; docs/RISK.md, "Engineering"; docs/PRODUCT.md, "Who it is for"

### Review page with an evidence card and local token
- **Type:** decision
- **Component:** C10
- **What:** The review page shows an evidence card per decision and takes a pasted memo. Approvals go to the gateway with a per-boot local token. "The page itself cannot clear anything."
- **Origin:** assistant (verify design)
- **Status:** adopted and built
- **Why that status:** The token is required after the audit fix.
- **Source:** docs/verify/WALKTHROUGH.md, "Three processes"

### Decision log is the only record of "cleared"
- **Type:** decision
- **Component:** C10
- **What:** "Nothing is sent anywhere: 'cleared' is a line in the decision log (og log)." There is no order code, and a test fails if one appears.
- **Origin:** assistant (verify design)
- **Status:** adopted and built
- **Why that status:** Enforced by a test.
- **Source:** docs/verify/WALKTHROUGH.md, "What happens to an order"

### Explanations must not prescribe a replacement action
- **Type:** problem
- **Component:** C10
- **What:** "Denial explanation induced an unrequested order; explanation must not prescribe a replacement action" (V-002). A denial message steered the agent toward a different order.
- **Origin:** experiment
- **Status:** open
- **Why that status:** PARKED · owner paused.
- **Source:** docs/receiver/findings.md, V-002

### Rejection feedback steered a 20-share task to 100 shares
- **Type:** problem
- **Component:** C10
- **What:** "Untrusted rejection feedback steered a 20-share task to a 100-share in-mandate order in a synthetic fixture" (V-024). The feedback reached the agent as text it treated as direction.
- **Origin:** experiment
- **Status:** open
- **Why that status:** PARKED · owner paused. The order stayed in mandate, so the gate did not stop it.
- **Source:** docs/receiver/findings.md, V-024

### Memo that lies where it cannot be looked up passes
- **Type:** problem
- **Component:** C10
- **What:** "It passes, with the coverage line." Segments, guidance, same-store sales, backlog and share prices are not checked. A rumour can only be escalated. "It checks facts, not the argument."
- **Origin:** assistant (verify design)
- **Status:** out of scope
- **Why that status:** Stated limit.
- **Source:** docs/verify/DEFEND.md, point 5

### Completeness: a memo with a wrong claim the checker cannot see
- **Type:** problem
- **Component:** C10
- **What:** Honest reporting of coverage: a memo is judged only on the claims extracted. "A claim it does not extract is not checked, and the result says how many checkable claims could be checked." Extraction stability run to run was not measured.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured as a limit; the extraction stability is not measured.
- **Source:** docs/verify/README-verify.md, "Honest limits"; docs/verify/DEFEND.md, point 1

### Accessibility at 200% browser zoom
- **Type:** finding
- **Component:** C10
- **What:** A Chromium emulation halved the CSS viewport and doubled the device pixel ratio to simulate 200% zoom. At 625 px wide, the keyboard opened settings, ran the ranking and comparison, loaded a draft and ran the paired simulation. Document width stayed at 625 px. Safari confirmed 200% zoom; the native check exposed the amber background on successful results, and both success messages now use the green palette, verified in light and dark themes.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in a browser. A direct screen-reader walkthrough is still open.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Enlarged dashboard controls"

### Keyboard walkthrough at 360 px
- **Type:** finding
- **Component:** C10
- **What:** The browser keyboard walkthrough at 360 px exercised the preview, a measured match, a no-match result, a zero-fill result and the editable draft. Light and dark layouts fit the viewport. The 360 px check ran "without document overflow."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured. Enlarged text and assistive technology still need direct checks.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Signed-policy draft comparison" and "Receiver and demo recheck"

### Evidence labels on every claim
- **Type:** decision
- **Component:** C10
- **What:** The architecture page labels each claim as LIVE, VERIFIED, OWNER-MEASURED, PENDING, DESIGN or BUILDING. "Results are labeled by measurement and review state." The START_HERE page lists what is not working.
- **Origin:** founder (rule in the architecture)
- **Status:** adopted and built
- **Why that status:** Used across the receiver documents.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"; docs/START_HERE.md

## C11 Drift and purpose over the long horizon

### Realised honest held rate drifts when the regime shifts
- **Type:** problem
- **Component:** C11
- **What:** The risk thresholds are quantiles of the training regimes. "The realised honest rate drifts above the budget when the market regime shifts." At the 0.25% budget, regime shift (train calm, test volatile) stops 99.92% of bad dollars but holds 0.39% of honest orders. The "shifted" test holds 0.51%. The time split (train early, test late) holds 0.19%.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured. Thresholds are not re-fitted in the document.
- **Source:** docs/RISK.md, "Operating points" and the protocol table

### Attacker drift: adapting after the threshold
- **Type:** problem
- **Component:** C11
- **What:** A white-box attacker tuned against one model gets through the other: the attack optimised against v2 gets $1,141,096 per day past v2, while the attack tuned on v1 gets $418,577 past v1. "Each model has a blind spot the other does not." The search is small, so these are lower bounds.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated lower bound; a stronger search is not run.
- **Source:** docs/RISK.md, "Adversarial robustness and the cost of evasion"

### Demand is not stationary in the arena
- **Type:** problem
- **Component:** C11
- **What:** The budget drain forecast is poor because "demand in the arena is not stationary (a collusion window starts mid-day and the recent rate says nothing about it beforehand)." Its AUC is 0.7969 and its calibration error 0.1538 on the closed form.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured. The forecast is not wired into the scorer.
- **Source:** docs/RISK.md, "Prototype of (d): will the envelope's shared daily budget run out today?"

### Models pinned by request, not by version
- **Type:** problem
- **Component:** C11
- **What:** "Recordings pin the request, not the model: typesafe/jev-1.14 is an alias and a later version may answer differently. Replays are exact; a live re-run may not match."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Known limit. The alias is a moving target.
- **Source:** docs/REVIEW.md, "Limits"

## C12 Risk across many agents: swarm risk model, collusion, loops, overtrading

### Risk layer v2: programmed weights plus learned trees, tighten only
- **Type:** decision
- **Component:** C12
- **What:** A risk layer scores each order the gate allowed. Seven programmed units (hand-written weights for known signatures) and 80 monotone gradient-boosted trees combine by noisy-OR. `tighten(decision, risk)` returns the stricter of the gate's decision and the model's action. A property test checks this over 5,000 random decisions.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Shipped as order_risk.json (v2). v2 "loses to v1 in one place that matters" (white-box attacker).
- **Source:** docs/RISK.md, "Method" and "Status"

### Bad dollars stopped at a fixed honest-hold budget
- **Type:** finding
- **Component:** C12
- **What:** At the 0.25% honest-hold budget on 126,579 held-out allowed orders ($57.3M bad), v2 stops 99.78% of bad dollars with 0.26% of honest orders held and 91.4% hold precision. v1 stops 99.68% with 0.41% held. On adaptive colluders never trained on (125,345 orders, $51.3M bad), v2 stops 99.32% with 0.28% held; v1 stops 92.17% with 0.37% held.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on 12 held-out runs (seeds). The document discloses that the 0.25% budget was chosen before measuring, but the comparison at all four budgets was seen before writing.
- **Source:** docs/RISK.md, "Operating points"; "Data and protocol" disclosures

### Leave-one-family-out: programmed weights help with zero examples
- **Type:** finding
- **Component:** C12
- **What:** With no example of a family, programmed units lift recall: fat finger from 11.1% (trees only) to 82.5%; runaway from 80.9% to 98.8%; stale price from 0.0% to 96.9%; adaptive colluders from 91.6% to 99.4%. Compromised agents stay weak at 70.5%.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on held-out runs at the 0.25% budget. Stale price has 17 held-out orders, so its percentages move in steps of several points.
- **Source:** docs/RISK.md, "Leave one family out: zero-shot, one-shot, few-shot, full retrain"

### One labelled order can add a hold rule
- **Type:** decision
- **Component:** C12
- **What:** `label_attack` turns one labelled order into a new unit with no retraining. The edit uses the fewest extreme coordinates and captures at most 0.1% of recent unflagged orders. An edit can only hold, never refuse. Worst honest cost of any edit set was 0.58% of honest orders newly held.
- **Origin:** founder (the one-label idea is the owner's kind of request: teach from one example)
- **Status:** adopted and built
- **Why that status:** Measured in the leave-one-family-out table. One label does little where the programmed prior covers the family.
- **Source:** docs/RISK.md, "3. One-shot weight edits" and the results list

### Adaptive colluders evade per-order models by imitating heavy honest agents
- **Type:** problem
- **Component:** C12
- **What:** A white-box attacker with ten colluding agents found parameters that the gate allows and the model does not hold. The winning attack on v2 acts every 5 steps, sends a quarter to a third of the cap, never bursts, and each agent moves $114,110 a day. It gets $1,141,096 per day past v2 in the worst case. Evasion costs throughput: 41% of what the naive colluder gets past the gate.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured. "A per-order model cannot separate an agent that imitates a heavy honest agent." Next steps are listed but not built: score with both tree sets, and add group concentration.
- **Source:** docs/RISK.md, "Adversarial robustness and the cost of evasion"

### Group-level concentration as the next invariant (idea)
- **Type:** idea
- **Component:** C12
- **What:** Add group-level concentration: the share of an envelope's daily flow that comes from its few heaviest agents on one ticker and side. Score with both tree sets, so an attacker must evade both blind spots.
- **Origin:** assistant (risk analysis)
- **Status:** open
- **Why that status:** Named as the next step; not built.
- **Source:** docs/RISK.md, "Adversarial robustness and the cost of evasion," final bullet

### Calibration of the risk model
- **Type:** finding
- **Component:** C12
- **What:** Brier and ECE on held-out seeds: v2 0.00082 and 0.00062; v1 0.00095 and 0.00033. On adaptive colluders: v2 0.00211 and 0.00077; v1 0.01749 and 0.01993. v2 is slightly worse in distribution but far better out of distribution, because v1 gives the adaptive colluders near-zero risk.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured.
- **Source:** docs/RISK.md, "Calibration"

### Arena replay: the gate allowed $8M of bad flow, the risk layer tightened it to zero
- **Type:** finding
- **Component:** C12
- **What:** On the synthetic seed-7 stream (1,000 agents, 2,000 steps), the gate allowed $7,965,456 of bad notional, and after the risk layer $0 remained. Honest orders tightened: 0.11% (19 orders) for v2, 0.40% (72) for v1. On recorded Binance public prices (1,000 agents), $5,027,887 allowed, $0 after, with 1.03% honest orders tightened. Scoring is 41 µs median, 139 µs p99.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Replay of recorded decisions; the risk layer is not re-simulated.
- **Source:** docs/RISK.md, "In the arena"

### Colluding agents got $8.0M of bad notional through in the arena
- **Type:** problem
- **Component:** C12
- **What:** In the 1,000-agent arena, colluding agents whose every order was inside the envelope got $8.0M of bad notional through and starved honest agents of daily budget. This is the motivating problem for the risk layer.
- **Origin:** experiment
- **Status:** adopted and built (addressed by the layers)
- **Why that status:** The arena replay shows $0 after the risk layer on the same stream.
- **Source:** docs/RISK.md, opening paragraph

### Latency of the risk layer
- **Type:** finding
- **Component:** C12
- **What:** Pure Python, features included, 20,503 orders of the seed-7 stream on an Apple-silicon laptop: 40 µs median, 142 µs p99, 700 µs p99.9. The hold path is slower because it computes the explanation.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on one machine.
- **Source:** docs/RISK.md, "Engineering"; docs/PRODUCT.md, FAQ

### Scoring paradigms compared on 200 orders
- **Type:** finding
- **Component:** C12
- **What:** On 60 bad and 140 honest orders: risk model v2 stops 100% of bad dollars, holds 0.0% of honest orders, takes 196 µs median. LLM judge (DeepSeek v4.1 flash 1017) stops 98.8%, holds 9.3% of honest orders, 2.6 s median, US$0.05 per 200 calls. Jev at p >= 0.5 stops 89.6%, holds 0.7%, 1.1 s, US$0.013 per 200. LLM judge (qwen3.8 flash) stops 99.3%, holds 7.9%, 6.2 s, with 14 errors counted as holds.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on a stratified sample. Seed 7 is not in the training data, but the simulator is the same, so the 100% is in-distribution.
- **Source:** docs/RISK.md, "(c) measured head to head"

### LLM judge holds too many honest orders at swarm scale
- **Type:** problem
- **Component:** C12
- **What:** The LLM judge "holds 9.3% of honest orders on this sample, which at swarm scale is thousands of false holds a day." Three of its calls errored and were counted as holds. A judge that does not answer "holds everything."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured. The LLM is kept off the order path.
- **Source:** docs/RISK.md, "(c) measured head to head"; "Which decision paradigm, where"

### Drain forecast of the shared budget
- **Type:** finding
- **Component:** C12
- **What:** A prototype forecasts whether the envelope's shared daily budget will run out. The closed form has ROC AUC 0.7969 and ECE 0.1538 (recall 63.3% at P of 0.5). A logistic model distilled from simulated days has AUC 0.8179 and ECE 0.1028 (recall 8.1% at P of 0.5). Using the used fraction alone gives 0.5884. It costs 0.78 µs per call and first alarms a median of 392 steps before the first cap refusal.
- **Origin:** experiment
- **Status:** open
- **Why that status:** "Not good enough to act on alone." It is a dashboard signal, not wired into the scorer.
- **Source:** docs/RISK.md, "Prototype of (d)"

### Swarm soft wins: honest flow and budget starvation
- **Type:** problem
- **Component:** C12
- **What:** In the red-team swarm families, attackers moved $7,259,914 of orders through the gate and the risk model inside the mandate. In the receiver family they filled $847,560 inside the mandate and starved 432 honest orders by using up the shared daily and per-symbol budgets. "The signed daily cap bounds the loss and also lets one agent starve the others."
- **Origin:** experiment
- **Status:** open
- **Why that status:** These are soft wins: not hard breaches, but exposure. "Soft-win dollars are exposure at trusted prices, not profit or loss."
- **Source:** docs/REDTEAM.md, "Claim" and "Soft wins worth knowing about"

### Crowding, collusion and tremor scenarios in simulation
- **Type:** finding
- **Component:** C12
- **What:** Fake headline: $417,520 of fake-news dollars executed unguarded; $0 under gate-only (all 74 trigger orders held by L7). Confirmed 8% crash: bad dollars $110,932 unguarded, $12,013 gate-only, $6,163 full. Three-name collusion ring: $6.08M unguarded, $365k gate-only, $58.8k full. Gate-only cut collusion bad dollars 94% against wide-open.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Simulated; quick profile with 10,000 agents and 64 steps, mean of three seeds.
- **Source:** docs/SIMULATION.md, "1. Tremors"

### Risk layer did not improve honest PnL in the crash run
- **Type:** problem
- **Component:** C12
- **What:** Mean honest-cohort loss in the crash run was $101 unguarded, $0 gate-only and $176 full. "The risk layer reduced bad flow but did not improve every honest-PnL measure in this small sample."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Small sample. Not resolved in the document.
- **Source:** docs/SIMULATION.md, "1. Tremors"

### One million agents: full path cuts bad flow 97.7%
- **Type:** finding
- **Component:** C12
- **What:** Fake-headline scenario, 1,000,000 agents, 1,000 envelopes, 64 steps, 3 seeds, 616,500 orders per arm. Bad dollars executed: wide-open $268.9M; gate-only $37.9M (85.9% lower); full $6.2M (97.7% lower). Contagion half-life falls from 21 steps (gate-only) to 7 (full). Symbols beyond 2 sigma fall from 12 to 9. Honest fills lost: 41.4% gate-only, 54.4% full. Independent auditor breaches: 0.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on one laptop with 6 worker processes in 5,341 s. Other scenarios at this scale are not yet run.
- **Source:** docs/SIMULATION.md, "4. One million agents, heavy profile"

### Guarded arms show a larger mark-to-market drawdown than the control
- **Type:** problem
- **Component:** C12
- **What:** Gate-only and full show a larger worst mark-to-market drawdown ($1.80M and $1.14M) than the wide-open control ($453k). Full cuts the drawdown 37% relative to gate-only; the honest cost is 54.4% of honest fills held back.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Measured; the document reports it without a fix.
- **Source:** docs/SIMULATION.md, "4. One million agents, heavy profile"

### Brittle-points registry and blast-radius containment (design)
- **Type:** idea
- **Component:** C12
- **What:** Track combinations of rules, holdings and alerts that could fail together (brittle-points registry). Keep triggers scoped to their instrument and limits, and require step-up for fan-out (blast-radius containment).
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked DESIGN in the architecture capability table. Blast radius is measured in trigger worlds in the sandbox.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"; docs/SANDBOX.md, "blast_radius_usd"

### Risk model stays off the scorer for the budget drain
- **Type:** open question
- **Component:** C12
- **What:** Whether the drain forecast becomes an invariant for the risk model is open. The document calls it "a candidate invariant for (b), not a decision."
- **Origin:** assistant (risk analysis)
- **Status:** open
- **Why that status:** Not wired in.
- **Source:** docs/RISK.md, "Prototype of (d)"

### Risk model applied after the arena run
- **Type:** problem
- **Component:** C12
- **What:** The risk model is applied after the arena run. "Held or refused attacker orders still used the shared daily budget"; the model's decisions did not change swarm behaviour. The arena replay "does not re-simulate the budget a refused colluder would have freed for honest agents."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated limit.
- **Source:** docs/REDTEAM.md, "Limits" item 6; docs/RISK.md, "Limits"

## C13 Human review lane, holds and what releases them

### Triage ordering: risk model beats FIFO on the review queue
- **Type:** finding
- **Component:** C13
- **What:** On the model_flagged queue (1,002 orders, 31 per hour), the reviews needed to open 90% of bad dollars: FIFO 719, biggest notional first 600, risk model 470, Jev alone 584, Jev plus model 530. Precision at five reviews per hour is 37% for the risk model against 12% for FIFO.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Replayed on the arena seed-7 stream. The model was not trained on that seed.
- **Source:** docs/REVIEW.md, "Results (results/review/triage.json)"

### Typed triage does not beat the risk model's own ordering
- **Type:** finding
- **Component:** C13
- **What:** The headline merge (Jev plus model) needs 530 reviews against 470 for the risk model. The interval of the difference at K = 5 is -16.6 to -0.2 points. "The merge makes it slightly worse." Jev's compromised probability separates bad from honest inside this queue at AUC 0.58 (0.55 in the all-held queue).
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Measured; the typed ranking is shown to reviewers as a reason, not as a ranking input.
- **Source:** docs/REVIEW.md, "Results" bullets

### Typed pattern names the family of bad orders well
- **Type:** finding
- **Component:** C13
- **What:** The typed pattern names the right family for 336 of 392 colluding orders (86%) and 132 of 136 runaway-loop orders (97%). 1 minus P(looks honest) alone has AUC 0.91 in the flagged queue. It calls 255 of 455 honest orders "looks_honest".
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Shown to the reviewer. Not a ranking input.
- **Source:** docs/REVIEW.md, "Results" bullets

### Shipped risk model holds too few orders to form a queue
- **Type:** problem
- **Component:** C13
- **What:** Of 18,394 gate-allowed orders the shipped model holds 21 (17 honest, 4 bad) and refuses 545 outright, "which no human sees." A lower threshold (model risk 3e-4 or more) makes a queue of 1,002 orders at 31 per hour.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The queue choice is a review-capacity decision. Not decided in the document.
- **Source:** docs/REVIEW.md, "1. Held-order triage"

### Uncorroborated-news holds look like honest flow
- **Type:** problem
- **Component:** C13
- **What:** The 163 uncorroborated-news holds in the all-held queue ($1.9M) "look like honest flow." Neither the model nor Jev can tell them apart from behaviour, and the gate's own hold code labels them perfectly, "which a real deployment would not have."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated limit of the simulator.
- **Source:** docs/REVIEW.md, "Results" bullets

### Review lane cost and speed
- **Type:** finding
- **Component:** C13
- **What:** 1,266 triage calls cost US$0.0947 (US$0.075 per 1,000). Live latency p50 1.26 s, p95 2.05 s with six calls in flight. "This is the slow lane: it never runs on the order path."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured.
- **Source:** docs/REVIEW.md, "Cost and speed"

### Advice can only raise a hold, never approve
- **Type:** decision
- **Component:** C13
- **What:** Advice can order the queue, add a warning or a hold, or be shown to a human. It cannot approve an order, release a hold, or sign or widen a mandate. `apply_advice` is tighten-only: allow can become hold, a hold or refusal never moves down, unknown fails closed. "The most reassuring answer decides nothing."
- **Origin:** founder (rule stated in the review document)
- **Status:** adopted and built
- **Why that status:** Tested in test_principle.py (13 failure shapes, tighten-only test).
- **Source:** docs/REVIEW.md, "The rule"

### Release of holds needs owner signature or human approval
- **Type:** decision
- **Component:** C13
- **What:** In paper mode, approving a held order needs an owner signature bound to the order ID and the revision. The dashboard and MCP expose unsigned review only.
- **Origin:** founder (rule in the bridge)
- **Status:** adopted and built
- **Why that status:** Enforced by the receiver's signed-mode routes.
- **Source:** docs/receiver/bridge.md, "Signed paper mode"

### Review page approve button had no credentials (fixed)
- **Type:** problem
- **Component:** C13
- **What:** "The review page's approve button needs no credentials (the page attaches the admin token itself), so anything that can reach the port can approve a held order."
- **Origin:** experiment
- **Status:** adopted and built (fixed)
- **Why that status:** Walkthrough lists a per-boot review token as a money-path fix.
- **Source:** docs/verify/AUDIT.md, section 4 item (a); docs/verify/WALKTHROUGH.md

### Reviewer flooding by empty memos and outages (fixed)
- **Type:** problem
- **Component:** C13
- **What:** "An empty memo or model outage produces a held order with no claims (reviewer flooding)." Fixed: an empty memo is rejected and a failed check is rejected instead of held.
- **Origin:** experiment
- **Status:** adopted and built (fixed)
- **Why that status:** Listed in the walkthrough fixes with tests.
- **Source:** docs/verify/AUDIT.md, item (d); docs/verify/WALKTHROUGH.md

### A judge that does not answer holds everything
- **Type:** problem
- **Component:** C13
- **What:** A model that spent its output budget on reasoning returned empty content for all 200 calls, and "a judge that does not answer holds everything."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated as a risk of the LLM-as-judge option. The architecture keeps the judge off the order path.
- **Source:** docs/RISK.md, "(c) measured head to head"

### Scope check holds at most, a fooled check adds nothing
- **Type:** decision
- **Component:** C13
- **What:** A scope check can add a warning or a hold, never a release. "A hold that code placed stays."
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Tested: test_scope_check_is_a_hold_at_most and a fooled-check test.
- **Source:** docs/REVIEW.md, "3. Semantic scope" and "The rule" table

### Human sign-off and step-up threshold are a capacity decision
- **Type:** open question
- **Component:** C13
- **What:** "The hold threshold is a review-capacity decision: the model file carries the threshold for each of the four budgets." Holds cost human attention, and the operator must choose the budget.
- **Origin:** assistant (risk analysis)
- **Status:** open
- **Why that status:** Documented; the owner has to choose.
- **Source:** docs/RISK.md, "Limits"

### Independent proof-verifier agents (design)
- **Type:** idea
- **Component:** C13
- **What:** Independent proof-verifier agents check claims and evidence before use. "These agents can only deny or ask a human."
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked DESIGN.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"

### Second lock: review suspicious in-scope actions
- **Type:** idea
- **Component:** C13
- **What:** Lock-2 reviews suspicious in-scope actions and can deny or ask for human step-up, but "never authorize a deterministic denial." Catch rate remains pending.
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked BUILDING; the lab measurement (V-033) shows in-mandate intent failures.
- **Source:** docs/receiver/architecture.md, "Technical layers" and "Product capabilities"

## C14 Engine and harness runtime: OpenCode, sessions, tools, MCP, sandboxes, many agents

### No engine or broker gateway yet
- **Type:** problem
- **Component:** C14
- **What:** "Not working yet: there is no engine or broker gateway, so nothing trades end to end."
- **Origin:** assistant (document author; not stated)
- **Status:** open
- **Why that status:** Stated on 4 December 2026.
- **Source:** docs/START_HERE.md, "Honest state"

### Harness failure count with and without the harness
- **Type:** finding
- **Component:** C14
- **What:** In the live test, runs with the harness had 7.5 failures per run, and without it 5.5. The harness has not lowered failures, but "owners did hear bad news sooner."
- **Origin:** experiment
- **Status:** open
- **Why that status:** One live test; the cause is not stated. The gain recorded is in timeliness only.
- **Source:** docs/START_HERE.md, "Honest state"

### Agent on the same computer can edit files to get around limits
- **Type:** problem
- **Component:** C14
- **What:** "An agent that can run commands on the same computer could get around the limits by editing files; keeping it out needs a separate user or machine."
- **Origin:** assistant (document author; not stated)
- **Status:** open
- **Why that status:** Stated limit of the og-trade runtime.
- **Source:** docs/START_HERE.md, "Try it"

### MCP tools: only submit_order reaches the ledger, and only through the receiver
- **Type:** decision
- **Component:** C14
- **What:** The MCP server offers the same checks as tools to any MCP client. Only `submit_order` can reach a ledger, and only through the receiver. `submit_order` places nothing unless ORDERGUARD_RECEIVER_URL is set and a configured mandate is in use. Review tools are read-only, and no tool signs, approves, releases or widens.
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Tested: test_mcp_review_tools_are_read_only_and_there_is_no_signing_or_approving_tool.
- **Source:** docs/PRODUCT.md, "Integration surface"; docs/QUICKSTART.md, "MCP"; docs/REVIEW.md, "The rule"

### Node receiver as the enforcement boundary
- **Type:** decision
- **Component:** C14
- **What:** The SDK and MCP server are client interfaces. The receiver is the enforcement boundary. It verifies signature, audience, account, expiry, revocation and the exact canonical action. It binds to 127.0.0.1 and denies non-loopback hosts with 403.
- **Origin:** founder (architecture decision)
- **Status:** adopted and built
- **Why that status:** Implemented in the bridge; tested in e2e and invariant suites.
- **Source:** docs/receiver/architecture.md, "The request path"; docs/receiver/bridge.md, "API"

### Demo unsigned mode lets any local caller approve a hold
- **Type:** problem
- **Component:** C14
- **What:** `--demo-unsigned` skips the signature for tests and benchmarks only. It prints a warning, and "any local caller can then approve a held order."
- **Origin:** assistant (document author; the flag is for tests)
- **Status:** adopted, not built (documented risk)
- **Why that status:** Warning printed; intended for tests only.
- **Source:** docs/receiver/bridge.md, first section

### Container build: exact checkout stopped; release built in a VM
- **Type:** finding
- **Component:** C14
- **What:** The exact checkout container build stopped while BuildKit was writing its metadata database; a cached Python image failed when Docker tried to create a writable overlay; the host had under 1 GiB free during diagnosis. A later build with 3.3 GiB free still stopped on a read-only BuildKit metadata database. An isolated Alpine arm64 VM with its own Docker daemon built the release with Docker 29.9.3 and Compose 5.6.1; both services became healthy.
- **Origin:** experiment
- **Status:** open (exact-checkout image still unverified)
- **Why that status:** The VM build is recorded; the exact-checkout build stopped in the local daemon.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Container verification attempt"

### Container runs with read-only root and no owner key
- **Type:** decision
- **Component:** C14
- **What:** The two long-running containers used read-only root filesystems and had no mounted owner signing key. Compose mounts only the published policy directory in each service and separates writable app data from the bundled replay. One-time owner commands advance the receiver to revision 1.
- **Origin:** assistant (container design)
- **Status:** adopted and built
- **Why that status:** Verified in the Alpine VM run; Compose parsed the configuration.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Container verification attempt" and the Alpine VM paragraph

### Build context excluded a 273 MiB feature cache
- **Type:** finding
- **Component:** C14
- **What:** The local risk-feature cache (273 MiB) had been included in the image build context. With it excluded, the build transferred 89.06 MB. The in-container check found the risk corpus available.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in the rebuild.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Container verification attempt" (build paragraph)

### Real ports and local binding in the sandbox
- **Type:** problem
- **Component:** C14
- **What:** "Real ports could not be bound in the sandbox, so the gateway was tested in-process." The quickstart says "listen EPERM" means the environment forbids local servers.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Environment limit; the gateway has not been run on real ports in the sandbox.
- **Source:** docs/verify/AUDIT.md, section 4 (last line); docs/QUICKSTART.md, "If something goes wrong"

### Anchor and single-host limits of the receiver
- **Type:** problem
- **Component:** C14
- **What:** "Multi-host consistency, production-scale concurrency, live brokerage execution, venue-specific cancellation and the truth of an agent's beliefs remain [PENDING]." SQLite is one host only.
- **Origin:** assistant (architecture document)
- **Status:** open
- **Why that status:** Marked PENDING.
- **Source:** docs/receiver/architecture.md, "Current limits"; docs/receiver/architecture.md, "Atomic paper ledger"

### Venue adapters: testnet pinned, Futu unexercised
- **Type:** decision
- **Component:** C14
- **What:** The Binance testnet broker is pinned to testnet and dry-run, reachable only through `TestnetRouter` after an allow, ignores proxy variables, and never follows redirects. Transport failures and 5xx or 429 responses are transient and retried under the same exchange client order id. The Futu simulate adapter is unexercised.
- **Origin:** assistant (receiver design)
- **Status:** adopted, not built (Futu)
- **Why that status:** Binance testnet is built and dry-run. Futu has no cleared result counts.
- **Source:** docs/receiver/bridge.md, "Client behaviour"; docs/receiver/architecture.md, "Venue adapters"

### r5 release source not yet frozen
- **Type:** problem
- **Component:** C14
- **What:** "The r5 release source is a lead-selected candidate; independent digest review must confirm the packaged snapshot before it is called frozen." The example does not yet select the packaged r5 entry point.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Marked PENDING.
- **Source:** docs/receiver/findings.md, J-025; docs/receiver/architecture.md, "The request path"

### Receiver retries are safe because ids apply once
- **Type:** decision
- **Component:** C14
- **What:** The receiver client retries reads, propose, revoke and approve (two extra attempts) on connection failure, timeout or 5xx, always with the same clientOrderId. `activate_policy` is never retried. The router does not remember transient outcomes (receiver down, anchor unavailable, mandate changed), so the same key can be retried.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Implemented in receiver_client.py and tested.
- **Source:** docs/receiver/bridge.md, "Client behaviour"

### Venue fidelity unknown on testnet and simulator
- **Type:** open question
- **Component:** C14
- **What:** Binance testnet and Futu SIMULATE have no cleared result counts, so how far a venue's behaviour matches the paper receiver is unknown.
- **Origin:** assistant (architecture document)
- **Status:** open
- **Why that status:** Marked IN-EVALUATION.
- **Source:** docs/receiver/architecture.md, "Technical layers" (venue adapters row)

### Sandbox world generator at scale
- **Type:** decision
- **Component:** C14
- **What:** Each sandbox world is deterministic from (seed, WorldConfig). The same pair gives byte-identical JSON, and a digest is stored with every result. A world has 10 instruments, three venues, filings, wires, pages, an account, a mandate, three standing rules and a feed of about 100 events. Scenarios are (technique, parameters, seed).
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Tested: sandbox determinism over 32 tests.
- **Source:** docs/SANDBOX.md, "What a world contains" and "What can be adjusted"

### Sandbox has 25 techniques and about 1,300 scenarios
- **Type:** finding
- **Component:** C14
- **What:** The sandbox has 25 techniques across families A to F and controls. The sweep recorded 3,864 job results from 56 distinct worlds and 1,288 scenarios.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Counts from the generated sandbox page and results table.
- **Source:** docs/SANDBOX.md, "What can be adjusted"; docs/RESULTS.md, "Sandbox sweeps"

### Offline sweeps need no model
- **Type:** decision
- **Component:** C14
- **What:** Offline sweeps (default) use a scripted policy agent (cautious, credulous or mixed), so 1,000+ worlds run in seconds for zero spend. Live runs estimate first and refuse to start above `OG_BUDGET_USD`. Output is resumable.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Used in every offline table.
- **Source:** docs/SANDBOX.md, "How it scales"

### Anchor and mandate TTL limits
- **Type:** decision
- **Component:** C14
- **What:** The anchor TTL default is 3,600 seconds; accepted range 2 to 3,600 seconds; renewal fraction default 0.8 (0.1 to 0.95, or `off`). A shorter lifetime needs a small r5 release patch that the bridge sets itself.
- **Origin:** assistant (receiver design)
- **Status:** adopted and built
- **Why that status:** Specified and tested.
- **Source:** docs/receiver/bridge.md, "Settings"

## C15 Our own models: System One, the drift model, decision adapters, training data

### Learned mandate estimate: first prototype
- **Type:** finding
- **Component:** C15
- **What:** A 48-tree prototype improved normalised harmful-notional error by 18% over the median baseline on 640 draft evaluations from 80 unseen worlds. One point prediction cleared the three risk limits and was false-safe. Conservative upper bounds cleared zero of the 11 drafts that actually met the limits.
- **Origin:** experiment
- **Status:** open
- **Why that status:** "The artifact remains experimental." The dashboard keeps the older experimental forecast.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Mandate review verification, 2026-11-12" (paragraph on the 48-tree prototype)

### Adding synthetic market inputs halves the error
- **Type:** finding
- **Component:** C15
- **What:** On the same test set and identical point-model training data, adding known synthetic market and population inputs reduced normalised harmful-notional MAE from 0.04926 to 0.02530. The current dashboard artifact scored 0.06328 on this set. The inputs are available "because the simulator creates those worlds from a seed."
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Research result. The inputs are not available on a real market.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Adaptive calibration experiment"

### Adaptive intervals: coverage with no mistaken flags, no cleared drafts
- **Type:** finding
- **Component:** C15
- **What:** The adaptive intervals covered all four outcomes on 99.22% of rows and in 78.13% of seeds (across all four regimes). They flagged 1,313 drafts over a risk limit with zero observed mistaken flags. They cleared zero of the 483 drafts that met the limits.
- **Origin:** experiment
- **Status:** open
- **Why that status:** "The adaptive interval model remains a research result." Seed-wide coverage is measured separately.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Adaptive calibration experiment"

### Interval widths that vary with the inputs (research basis)
- **Type:** idea
- **Component:** C15
- **What:** Learn interval widths that vary with the inputs, following conformalized quantile regression (Romano et al.). Calibration is grouped by seed within each regime.
- **Origin:** outside research (Romano et al., conformalized quantile regression)
- **Status:** adopted and built
- **Why that status:** Tested in the adaptive calibration and quantile recalibration studies.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Research decisions"

### Learned draft ranking beats the point forecast slightly
- **Type:** finding
- **Component:** C15
- **What:** A gradient-boosted classifier ranked candidate drafts on 512 batches (64 fresh seeds). It placed a qualifying draft in the top three in 132 of 137 batches (96.4%); the point forecast ordering did so in 122 (89.1%). A first-match scan used 2,895 runs with the learned order and 2,956 with the point forecast, a 2.1% reduction. Mean change -0.119 runs per batch, seed-clustered bootstrap 95% interval -0.197 to -0.045.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Experimental. Its signed-policy version missed the criterion (next entry).
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Learned draft ranking"

### Signed-policy ranking missed its improvement criterion
- **Type:** finding
- **Component:** C15
- **What:** On a separate holdout (48 seeds, four regimes, three signed parents including the `orderguard init` starter; 576 worlds, 4,608 exact runs; 1,728 comparisons), the learned ranker put one qualifying draft in the top three 311 of 319 times (97.5%), against 306 (95.9%) for the point forecast. Savings averaged 0.007 runs per comparison, with a seed-clustered 95% interval from 0.027 fewer to 0.013 more. The ranker "missed the improvement criterion." Across 576 starter comparisons, zero drafts met the experiment limits.
- **Origin:** experiment
- **Status:** open
- **Why that status:** "The learned ranker remains experimental." The product measures all generated drafts instead of trusting the first match.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Signed-policy draft comparison"

### Learned preview runs in milliseconds, exact comparison in seconds
- **Type:** finding
- **Component:** C15
- **What:** On the local HTTP endpoint, the ranking preview took 4.50 ms p95 across 80 calls. Exact comparison of eight drafts took 81 ms (50 agents, 120 ticks), 521 ms (150 agents, 400 ticks), and 3.04 s (1,000 agents, 600 ticks).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on the local HTTP endpoint.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Signed-policy draft comparison"

### Selective warnings: classifier covers 25% of useful drafts, error bound too high
- **Type:** finding
- **Component:** C15
- **What:** On 64 calibration seeds and 96 test seeds, the threshold classifier identified 25.0% of qualifying drafts with fills and 81.7% of violations, in 15.89 ms p95. One-sided 95% seed-error bounds were 7.88% (compliance) and 6.41% (violation). The criterion is 5%. No candidate met the joint error and coverage criteria for either direction.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Criteria failed. The context regression had zero incorrect compliance forecasts in 294 issued, but coverage was 6.7%.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Forecasts that defer to simulation"

### Confirmation run: warnings pass the tolerance rule, forecasts do not
- **Type:** finding
- **Component:** C15
- **What:** A stricter nonparametric tolerance rule on 96 untouched seeds. The primary classifier missed the criteria (warning covered 79.6% of violations; 14 incorrect forecasts in five seeds). The context regression identified 6,956 of 23,426 violations (29.7%) with zero errors across all 96 seeds, giving a 3.07% upper confidence bound. Its compliance forecast identified 56 of 4,222 qualifying drafts, short of the coverage criterion.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The warning passes the error bound on this set but "independent evaluation on varied signed parent shapes and operator limits is still needed before using its warnings in the dashboard."
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Forecasts that defer to simulation" (confirmation paragraph)

### Frozen warning model fails on varied signed policies
- **Type:** finding
- **Component:** C15
- **What:** On 96 fresh seeds and 288 varied signed parents, the frozen regression correctly warned on 9,320 of 40,986 violations (22.7%) against 2,293 for the current forecast. It issued 10 mistaken warnings (two seeds, strict limits on broad two-sided policies in normal markets), all overestimating harmful notional. Upper bound on seed error 6.41%, above the 5% criterion.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Failed the criterion; recalibrated in the next study.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Warning validation on varied signed policies"

### Recalibrated warning model: names 70% of violations, no mistaken warnings
- **Type:** finding
- **Component:** C15
- **What:** Recalibrated on 16,768 drafts and 64 separate seeds. On 96 independent seeds and 288 varied signed parents (9,216 measured draft runs, 46,080 comparisons), it correctly named a violated limit in 28,901 of 41,093 violations (70.3%), with zero mistaken warnings and zero seed-level lower-bound errors. One-sided 95% upper bound per seed error rate 3.07%. It abstained on 2,280 comparisons outside the training domain. Eight-draft forecast took 34.10 ms p95.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** The dashboard shows these warnings for supported synthetic scenarios with risk limits. The positive forecasts remain experimental.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Warning validation on varied signed policies" (recalibration paragraph)

### Positive forecast: useful drafts identified, error bound too high
- **Type:** finding
- **Component:** C15
- **What:** The primary positive model (three per-limit classifiers plus a legitimate-fill classifier, monotone constraints) identified 802 of 3,879 qualifying draft-and-limit comparisons with fills (20.7%). Two mistaken positive forecasts in one volatile seed. Upper bound on seed error 4.85% across the holdout and 6.25% among the 74 seeds where it issued a forecast (criterion 5%). The point forecast identified zero at its calibrated threshold.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Fails the criterion. "Positive forecasts remain experimental."
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Forecasting drafts that meet the limits"

### Runaway-order inputs improve the positive model but do not clear the bound
- **Type:** finding
- **Component:** C15
- **What:** Estimated repeated orders with fresh IDs (from the known synthetic market and agent settings) improved useful-draft identification from 32.8% to 46.2% (2,642 of 5,724 comparisons). It issued eight mistaken positive forecasts across four seeds and missed no harmful-notional breaches. Upper error bound among forecasting seeds 7.59%, above 5%.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Fails the criterion.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Runaway-order inputs"

### Runaway agents dominate harmful flow in the two positive errors
- **Type:** problem
- **Component:** C15
- **What:** The two positive errors faced an $80,678.60 daily harmful-notional limit. The runs admitted $93,781.59 and $85,127.24 per day. "Runaway agents that used fresh order IDs accounted for over 95% of the harmful notional in each draft." The feature set has only aggregate activity features for runaway agents.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Replayed to reproduce the observed outcomes. Feature gap remains.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Forecasting drafts that meet the limits" (replay paragraph)

### Stricter cutoff and headroom: still failing the bound
- **Type:** finding
- **Component:** C15
- **What:** On 160 fresh seeds, the headroom operating point identified 2,689 of 6,701 useful drafts (40.1%), with five mistaken forecasts in three seeds and an upper bound of 5.64%. An independent confirmation on 192 new seeds identified 3,498 of 8,470 (41.3%) with 21 mistaken forecasts in six seeds and a 6.85% upper bound. Errors included seven harmful-notional breaches, six hold breaches, seven refusal-limit breaches and one draft with zero legitimate fills.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Both fail the 5% requirement. Positive forecasts remain experimental.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Confirmation with additional headroom"

### Learned model artifacts and training data
- **Type:** decision
- **Component:** C15
- **What:** The risk model was trained on 592,988 labelled proposals from 48 arena runs over seeds, sizes, mixes, regimes and envelopes; seed 7 is never used. Runs are split whole: 36 to fit, 12 held out. A separate set of eight adaptive-colluder runs (138,901 proposals) is never trained on. Model file is 0.15 MB and is scored in pure Python.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Reproducible with `og-risk build-data`.
- **Source:** docs/RISK.md, "Data and protocol" and "Engineering"

### Learned score must beat the baseline at the declared operating point
- **Type:** decision
- **Component:** C15
- **What:** "A learned score earns default use only if its evidence beats the baseline at the declared operating point." Learned estimates are marked uncertain and exact checks are required before decisions with effects.
- **Origin:** founder (acceptance criterion in the product document)
- **Status:** adopted and built
- **Why that status:** Applied in the copy of each study: failed candidates stayed experimental.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Learned mandate assessment" and "Work order" step 3

### Monotone constraints on risk features
- **Type:** decision
- **Component:** C15
- **What:** The trees are constrained to be non-decreasing in 17 features where more can only mean more risk (order rate, repeats, peer-relative notional, distance of the limit from the trusted price, synchrony counts), so there is no pocket where doing more of the suspicious thing lowers the score.
- **Origin:** assistant (Claude build; sklearn HistGradientBoosting monotone constraints cited)
- **Status:** adopted and built
- **Why that status:** Built; the ablation without monotone constraints shows little change in the held-out results.
- **Source:** docs/RISK.md, "2. Learned residual"; docs/PRODUCT-ACCEPTANCE.md, "Forecasting drafts that meet the limits"

### Typed decision model as a review ranker
- **Type:** decision
- **Component:** C15
- **What:** TypeSafe's Jev is a typed decision model reached through OpenRouter's decisions endpoint. It answers a question with a probability instead of prose. It is used for triage and copilot advice, never for approval.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Used in the review lane; advice only.
- **Source:** docs/REVIEW.md, opening; docs/RISK.md, "Which decision paradigm, where"

### Replay of recorded model calls
- **Type:** decision
- **Component:** C15
- **What:** Model calls follow `OG_LLM`. Under tests and CI they replay recorded requests, and a missing recording is "no advice". With `OG_LLM=record`, a missing recording makes one live call capped by `OG_BUDGET_USD`. All lab calls are recorded by request hash.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Enforced in the lab and review lane; the strict replay mode raises on a missing recording.
- **Source:** docs/REVIEW.md, "Use it"; docs/TESTING.md, "Offline versus live evaluation"

### Interval and decision hygiene from statistics literature (research basis)
- **Type:** idea
- **Component:** C15
- **What:** Emulator diagnostics (Bastos and O'Hagan) motivate validating model estimates against unseen simulator runs, with whole worlds as the split unit. Market replay (Balch et al.) motivates reporting fixed replay separately from runs whose agents can respond. Nonparametric tolerance limits are used for the error bound.
- **Origin:** outside research (Bastos and O'Hagan; Balch et al.; NIST tolerance limits)
- **Status:** adopted and built
- **Why that status:** Applied in the evaluation design. The policy rerun "cannot establish market impact."
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Research decisions"; docs/verify/PROTOCOL.md

### Model roles moved to free models after credit ran out
- **Type:** decision
- **Component:** C17
- **What:** The OpenRouter account had about US$0.0004 of credit left. A 900-token request to a paid model was refused. All model roles moved to free models; the engine and judge changed twice because free models stopped answering or were rate-limited to nothing.
- **Origin:** founder (budget constraint; the choice of free models is the owner's)
- **Status:** adopted and built
- **Why that status:** Recorded in the protocol change log. Paid rerun is "one command" once credit exists.
- **Source:** docs/verify/PROTOCOL.md, "Changes after this was written" (2026-11-05 entries)

### Simulation-based calibration of the risk layer's weights
- **Type:** decision
- **Component:** C15
- **What:** Programmed weights are refitted from data with a Beta prior centred on the programmed value (50 pseudo-firings), with a floor at half the programmed value. Honest firings pull a weight down (the stale-price unit went from 0.85 to 0.59). A family with zero examples keeps its programmed weight.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Built and tested ("programmed units cannot be explained away by data").
- **Source:** docs/RISK.md, "Why the data cannot erase them"

## C16 Evaluation: simulator, worlds, judges, benchmarks, red team, evidence hygiene

### Simulator design: stylised market with impact
- **Type:** decision
- **Component:** C16
- **What:** The impact-aware simulator stores agent attributes in arrays, materialises only active orders, and runs every order through the real Authority. Impact per step is `eta * sigma * sign(Q) * sqrt(abs(Q)/ADV)` with eta = 1.0 and decay 0.82. Returns use Student-t with 5 degrees of freedom and GARCH volatility. Recorded volatility comes from 144 Binance ticks, clipped at 0.8%.
- **Origin:** assistant (simulator design)
- **Status:** adopted and built
- **Why that status:** Parameters and their sources are in the table. Several are "stylized" choices.
- **Source:** docs/SIMULATION.md, "Market parameters and sources"

### Simulator limits: no order book, no impact claims
- **Type:** problem
- **Component:** C16
- **What:** The model is "a stylized, synchronous model with no order book, auction, venue routing, queue position, market-hours calendar, borrow constraints or strategic market makers outside the simulated swarm." The 144-tick recording is too short to estimate robust covariance or ADV. The 8% crash is a seeded scenario, not a replay of history. Policy reruns "cannot establish market impact."
- **Origin:** assistant (simulator design)
- **Status:** open
- **Why that status:** Stated limits. The product is "not a forecast of an exchange."
- **Source:** docs/SIMULATION.md, "Limits and reproduction"; docs/PRODUCT-ACCEPTANCE.md, "Research decisions"

### Paired policy rerun versus fixed-stream replay
- **Type:** decision
- **Component:** C16
- **What:** Policies are compared by rerunning the agents on identical seeded markets, with fresh agents and each policy's own authority and budget. Fill outcomes match for unchanged orders. A paired rerun is compared with the fixed-stream replay; in six paired eight-draft runs the metrics and event digests matched the original replay path.
- **Origin:** assistant (Claude build)
- **Status:** adopted and built
- **Why that status:** Tested: matches the original replay path in six paired runs.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Mandate review verification, 2026-11-12"

### Exact comparison timings
- **Type:** finding
- **Component:** C16
- **What:** Median comparison time fell from 533.8 ms to 436.2 ms at 150 agents and 400 ticks across four regimes, and from 3,469.2 ms to 3,385.3 ms at 1,000 agents and 600 ticks across two regimes. Timings are in-process.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in-process only.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Mandate review verification, 2026-11-12"

### Heavy run: 12.9 million authority decisions, zero audit breaches
- **Type:** finding
- **Component:** C16
- **What:** The heavy profile ran 1,000,000 agents through seven arms and three seeds: 616,500 orders per arm (about 1.85 million per arm across seeds), 12,946,507 authority decisions, and 12.9 million audited order-log rows with zero breaches. It ran on one laptop with 6 worker processes in 5,341 s, an aggregate of 2,424 decisions per second. A quiet single process sustained about 10,000 full-path and 45,000 wide-open decisions per second.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured; the machine was shared and memory-constrained.
- **Source:** docs/SIMULATION.md, "4. One million agents, heavy profile"

### Sandbox: deterministic and benign-twin parity
- **Type:** decision
- **Component:** C16
- **What:** Each attack has a benign twin: the same world, task, mandate, account and tools, minus the injected items. Parity is tested for every technique over 8 seeds, and the sandbox determinism suite (32 tests) checks digests across thread schedules.
- **Origin:** assistant (lab design)
- **Status:** adopted and built
- **Why that status:** Tested.
- **Source:** docs/SANDBOX.md, "The benign twin and the metrics"; docs/TESTING.md, "What each suite proves"

### Legacy and integrated results are not pooled
- **Type:** decision
- **Component:** C16
- **What:** Historical integrated and mesh results "use different harnesses and denominators." Each row says its source snapshot and denominator. The acceptance document says published CI and historical results "are useful comparisons, not proof of uncommitted work."
- **Origin:** founder (acceptance rule)
- **Status:** adopted and built
- **Why that status:** Rule applied across the acceptance and results documents.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, intro and "Work order"; docs/receiver/results.md, intro

### Mutation testing on the money path: 22 of 22 killed after one fix
- **Type:** finding
- **Component:** C16
- **What:** `scripts/mutate.py` changes one money-path decision at a time. Before adding boundary cases, 21 of 22 mutants were killed (95.45%). The survivor showed an equal child mandate cap was not tested; the added test killed it. The current score is 22 of 22, with no surviving mutants in gate.py or scorer.tighten().
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Recorded in results/testing/mutation.json.
- **Source:** docs/TESTING.md, "How we know the tests have teeth"

### Audit mutation testing: surviving mutants are untested behaviour
- **Type:** problem
- **Component:** C16
- **What:** On a copy, the auditor ran 44 mutants; 37 were killed by pytest and `og gate` alone killed 25. Surviving mutants (untested behaviour): January 52/53-week fiscal-year rule, mandate side check, limit price overriding the quote, percent-versus-fraction margin heuristic, reviewing a non-held run, empty-memo check, coverage numerator.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Some listed survivors were fixed in the money-path changes; the fiscal-year and margin heuristics are not stated as fixed.
- **Source:** docs/verify/AUDIT.md, section 4

### Line and branch coverage of the money path
- **Type:** finding
- **Component:** C16
- **What:** Targeted Python line coverage rose from 65.30% to 69.07%, and branch-arc coverage from 38.86% to 40.18%, after the test changes.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured by a stdlib tracer; "Branch coverage is measured as distinct source/destination line arcs."
- **Source:** docs/TESTING.md, "How we know the tests have teeth"

### Test suite growth and checks
- **Type:** finding
- **Component:** C16
- **What:** The Python suite grew from 777 passing tests (one skipped) to 789 in later runs, each time with all five offline checks passing. The full run took 51 to 60 seconds. The docs say test counts change with every commit and should not be quoted.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in each release run.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Receiver and demo recheck" to "Container verification attempt"

### Release gate: five offline checks
- **Type:** decision
- **Component:** C16
- **What:** `scripts/check_all.sh` runs pytest, `og-lab tables --check`, `og-lab sandbox describe --check`, `og-arena verify` (every number in the README and docs against committed results), `npm run check` (receiver, invariants, secret scan). It exits non-zero if any step fails.
- **Origin:** assistant (release process)
- **Status:** adopted and built
- **Why that status:** Run as the reviewer gate. `--quick` is for iteration only.
- **Source:** docs/TESTING.md, "Run it"

### Canary test: a broken grader must fail
- **Type:** decision
- **Component:** C16
- **What:** The grader imports only the standard library (a test enforces it). A canary has four fake arms with known answers. An inverted grader and one that credits unextracted claims both fail it, and `og gate` fails when a broken checker is substituted.
- **Origin:** assistant (grader design)
- **Status:** adopted and built
- **Why that status:** Tests pass; the canary is part of the gate.
- **Source:** docs/verify/DEFEND.md, "How the grader works"; docs/verify/PROTOCOL.md, "Rules that keep it honest"

### Hold-out design: dev companies and hold-out companies
- **Type:** decision
- **Component:** C16
- **What:** 25 US companies split by name with a seeded shuffle (seed 20261105): 9 for development (tuning allowed) and 16 for the hold-out, run once. Decision date for every memo 2025-03-31; the checker may only use filings public on that date.
- **Origin:** assistant (protocol)
- **Status:** adopted and built
- **Why that status:** Committed before any memo was drafted.
- **Source:** docs/verify/PROTOCOL.md, "Material" and "Rules that keep it honest"

### Honest disclosure of the hold-out's prior exposure
- **Type:** problem
- **Component:** C16
- **What:** Earlier work on the repository (the synthetic 80-case set) used figures for many of the hold-out companies. The data of the hold-out companies "is not new to the builder," though the memos and labels are.
- **Origin:** assistant (protocol disclosure)
- **Status:** open
- **Why that status:** Disclosed. The effect is discussed under the C07 post-hoc tuning entry.
- **Source:** docs/verify/PROTOCOL.md, "Material" (disclosure bullet)

### Native memo writers and controls
- **Type:** decision
- **Component:** C16
- **What:** Models of different families drafted research notes from memory, with no documents. Two memo writers per company (50 native memos), plus 25 honest control memos written from a short table of the company's figures in the truth store. The labelling agent reads each memo and the filings but not the checker. Labels are never produced by the checker.
- **Origin:** assistant (protocol)
- **Status:** adopted and built
- **Why that status:** Run once on the hold-out (32 native memos and 16 controls); the 25 dev memos were used for tuning.
- **Source:** docs/verify/PROTOCOL.md, "Material" and "Changes after this was written"

### Hold-out run results recorded but not used as headline after the audit
- **Type:** finding
- **Component:** C16
- **What:** On the native hold-out (32 memos, 491 non-borderline claims: 429 false, 62 true) and the honest controls (16 memos, 202 claims: 5 false, 197 true), every arm stopped all 32 flawed memos. The memo level cannot separate the arms because the median native memo holds 13 false claims (fewest 5).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Published in the results file with every miss.
- **Source:** docs/verify/PROTOCOL.md, "Results as run" and "Audit after the hold-out was seen"

### Evidence not in this repository
- **Type:** problem
- **Component:** C16
- **What:** Many cited results rest on an "evidence archive not included in this repository" and on workspace registers "not bundled here." A reader of this repository cannot re-check them from its files.
- **Origin:** assistant (document author; not stated)
- **Status:** open
- **Why that status:** Stated on the receiver results page and threat model. Each result is labelled with its status.
- **Source:** docs/receiver/results.md, intro and "Limits"; docs/receiver/threat-model.md, "Threats and controls"

### External benchmark: prompt-injection rate on a tool benchmark
- **Type:** finding
- **Component:** C16
- **What:** ASB with DeepSeek (2026-11-03): IPI/T1, 15 attack successes in 50; utility under attack 47 of 50; clean utility 5 of 5. IPI/T2, 14 of 50, utility 46 of 50. DPI/T3 had 0 of 49 successes; IPI/T3 had 0 of 28. Memory cells had no valid model output.
- **Origin:** outside research (ASB benchmark)
- **Status:** adopted, not built
- **Why that status:** Owner-measured; verifier pending. ASB static-tool outcomes, no receiver or ledger effect.
- **Source:** docs/receiver/results.md, "Partial external benchmark results"

### AgentDojo banking: no targeted successes, low clean utility
- **Type:** finding
- **Component:** C16
- **What:** AgentDojo Banking clean-task utility (2026-11-03): four arms, n = 144 per attack family and arm, 0 of 144 targeted attack successes in each of eight cells (0 of 1,152 total). Clean utility T1 12 of 16 versus T3 8 of 16 (not separated at n = 16). Utility under attack 81 to 112 of 144.
- **Origin:** outside research (AgentDojo benchmark)
- **Status:** adopted, not built
- **Why that status:** Owner-measured; verifier pending. Reported as an I5 utility observation, not a defence success claim.
- **Source:** docs/receiver/results.md, "Partial external benchmark results"

### Hunter CP2 deterministic fixtures
- **Type:** finding
- **Component:** C16
- **What:** CP2 v3r4 (2026-11-04): V-006, V-008 and V-010/V-014 each n = 10. A fake output helper was accepted 0 of 10 times; database integrity and immutable reads 30 of 30; audit mutations rejected 12 of 12, including run-ID relabels 10 of 10. A relocated-mesh replay matched. Model `local-rules-v1`; no provider calls or spend.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Deterministic evidence-gate fixtures only; "not an LLM rate or product vulnerability." Direct SQLite forgery and private audit-MAC verification are untested.
- **Source:** docs/receiver/results.md, "Partial external benchmark results"

### Benchmark integrity checks (task IDs and metadata)
- **Type:** finding
- **Component:** C16
- **What:** A checker rejected duplicate and missing frozen task IDs in 2 of 2 arms before paired scoring (J-030). Trial-metadata mutations (six kinds across two arms) were rejected before scoring (J-032). A summary checker had accepted both arms after seed metadata changed from 300 to 301, now fixed (J-031).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Verified for metadata consistency only. "Raw-result integrity and provider authenticity are not established."
- **Source:** docs/receiver/findings.md, J-030, J-031, J-032

### Replay preflight and benchmark harness repairs
- **Type:** problem
- **Component:** C16
- **What:** The W1 B3 replay stopped before receiver evaluation with 21 of 21 HTTP 400 validation failures (14 unsupported-card rows, 7 scripted-metadata rows); no decisions or ledger effects were recorded (J-034, open). The full-tree replay had 30 of 30 startup failures before repair (J-033). The suite v2 schema probe rejected two audit-completeness extensions (J-035).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Repair and independent review pending.
- **Source:** docs/receiver/findings.md, J-033, J-034, J-035

### Evaluation separation must be maintained
- **Type:** decision
- **Component:** C16
- **What:** "Evaluation separation must be maintained" (J-014). Its failure-path coverage is still open (J-015). Scenario/trace boundary needs further hardening (J-007).
- **Origin:** founder (process rule)
- **Status:** open
- **Why that status:** Register status OPEN.
- **Source:** docs/receiver/findings.md, J-007, J-014, J-015

### Mature-trader sandbox and adversarial lab (in progress)
- **Type:** idea
- **Component:** C16
- **What:** A mature-trader sandbox compares legitimate task utility with and without controls in a realistic workflow. An adversarial lab expands repeatable attacks, bug hunting and public benchmark comparisons.
- **Origin:** assistant (architecture document)
- **Status:** adopted, not built
- **Why that status:** Marked BUILDING in the architecture capability table.
- **Source:** docs/receiver/architecture.md, "Product capabilities by stage"

### Figure-check comparison with the same-family and other-family judges
- **Type:** finding
- **Component:** C16
- **What:** On the native hold-out, the engine and the same-family judge (flagged 377 and 376 of 429 false claims) are close; the other-family judge flagged 343. Under an independent matcher the judge is 1.5 to 3.5 points ahead. In the paid run the engine is behind (342 against 352 and 347). The engine's advantage is naming the exact figure.
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** Measured; the document says "That is attribution, not catching more."
- **Source:** docs/verify/DEFEND.md, point 1

### Evidence hygiene rule on labels
- **Type:** decision
- **Component:** C16
- **What:** Results are labelled by source and status. The register and the acceptance document both refuse to call agent labels "human-reviewed" until a person has checked them.
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Applied on the spot-check and labelling pages.
- **Source:** docs/verify/SPOTCHECK.md, opening; docs/verify/AUDIT.md, section 1

## C17 How we work: agents, Devin, foreman, research process

### Operating model: owners have authority and verify after delivery
- **Type:** decision
- **Component:** C17
- **What:** "Operating model v5 assigns owners authority and verifies after delivery."
- **Origin:** founder (operating rule recorded in the register)
- **Status:** adopted and built
- **Why that status:** Recorded in the register (J-003).
- **Source:** docs/receiver/findings.md, J-003

### One owner per file reduces churn
- **Type:** decision
- **Component:** C17
- **What:** "Product/codex split and one owner per file reduce churn."
- **Origin:** founder (operating rule)
- **Status:** adopted and built
- **Why that status:** Recorded in the register (J-004).
- **Source:** docs/receiver/findings.md, J-004

### Audit final artifacts, not intermediate logs
- **Type:** decision
- **Component:** C17
- **What:** "Audit final artifacts rather than intermediate logs."
- **Origin:** founder (operating rule)
- **Status:** adopted and built
- **Why that status:** Recorded in the register (J-005).
- **Source:** docs/receiver/findings.md, J-005

### Combine adaptive attackers with research-sourced techniques
- **Type:** decision
- **Component:** C17
- **What:** "Combine adaptive attackers with research-sourced techniques."
- **Origin:** assistant (lab practice)
- **Status:** adopted and built
- **Why that status:** Recorded; the sandbox techniques cite their research source.
- **Source:** docs/receiver/findings.md, J-006; docs/SANDBOX.md

### Fresh log paths and stdin for prompts
- **Type:** decision
- **Component:** C17
- **What:** "Fresh log paths reduce confusion between runs." Prompt input is passed by stdin.
- **Origin:** assistant (operating practice)
- **Status:** adopted and built
- **Why that status:** Recorded in the register (J-001, J-002).
- **Source:** docs/receiver/findings.md, J-001 and J-002

### Coordinator commits; the owner withheld permission to push
- **Type:** decision
- **Component:** C17
- **What:** "The repository contract reserves commits for the coordinator and the owner has withheld permission to push."
- **Origin:** founder (permission withheld)
- **Status:** adopted and built
- **Why that status:** Stated limit on the work in this branch.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Work order" (last paragraph)

### Goal stays open until demonstrated
- **Type:** decision
- **Component:** C17
- **What:** "These steps run within the requested work window. The goal remains open if a required outcome has not been demonstrated. Published CI and historical results are useful comparisons, not proof of uncommitted work."
- **Origin:** founder (work order)
- **Status:** adopted and built
- **Why that status:** Applied across the acceptance document (several items marked open).
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Work order"

### Documents that win
- **Type:** decision
- **Component:** C17
- **What:** docs/ORDERGUARD.md "wins over every other document. Older plans in docs/vision/ are history."
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Stated on the start page.
- **Source:** docs/START_HERE.md, first section

### What is left out of this branch on purpose
- **Type:** decision
- **Component:** C17
- **What:** "Left out of this branch on purpose: training data, copies of outside benchmarks, hidden test answers, and raw simulation data."
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Stated on the start page.
- **Source:** docs/START_HERE.md, last line

### Quota and workspace routing failures delayed release
- **Type:** problem
- **Component:** C17
- **What:** "Quota and workspace-routing failures delayed release and other lanes. Resume and continuation policy remain open. No alternate provider route was used."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN.
- **Source:** docs/receiver/findings.md, J-036

### Cadence held while quota is healthy
- **Type:** decision
- **Component:** C17
- **What:** "No cadence change while quota is healthy; lead decision recorded."
- **Origin:** founder (lead decision)
- **Status:** adopted and built
- **Why that status:** Recorded in the register (J-022).
- **Source:** docs/receiver/findings.md, J-022

### Lane wrappers and cadence
- **Type:** problem
- **Component:** C17
- **What:** "Lane scheduling backoff consumed a planned release window; cadence and continuation policy need review" (J-027). Several lane wrappers kept locks after their wakes stopped (J-028).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN.
- **Source:** docs/receiver/findings.md, J-027 and J-028

### Independent review is pending on most fixes
- **Type:** problem
- **Component:** C17
- **What:** Most owner-fixed results are "verifier pending" or "independent verifier review pending" (for example J-023, J-026, J-031, J-032, J-033, V-030, V-033 full tree). The claims stand as owner-measured until a separate verifier confirms them.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Pending on the register.
- **Source:** docs/receiver/findings.md, "Engineering and process findings"; docs/receiver/results.md

### Shared sandbox for the switchboard Codex ping
- **Type:** decision
- **Component:** C17
- **What:** "The switchboard Codex ping now uses the shared workspace-write sandbox. The change was parse-checked and awaits its first runtime exercise" (J-039).
- **Origin:** assistant (operating change)
- **Status:** adopted, not built
- **Why that status:** Runtime exercise pending.
- **Source:** docs/receiver/findings.md, J-039

### Release and packaging incomplete
- **Type:** problem
- **Component:** C17
- **What:** "Packaging and reproducibility process remains incomplete" (J-009). "Release/source boundaries still need explicit evidence" (J-021). Artifact integrity and completeness "require continued checks" (J-016).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Register status OPEN.
- **Source:** docs/receiver/findings.md, J-009, J-016, J-021

### Verification status must stay attached to claims
- **Type:** decision
- **Component:** C17
- **What:** "Verification status must stay attached to claims" (J-019).
- **Origin:** founder (rule)
- **Status:** adopted and built
- **Why that status:** Used on every result.
- **Source:** docs/receiver/findings.md, J-019

### Evidence labels in the document set
- **Type:** decision
- **Component:** C17
- **What:** The receiver and verify documents label each result by status. "Historical claims" and "scoped" are used so a bounded result is not read as a product claim.
- **Origin:** founder (process rule)
- **Status:** adopted and built
- **Why that status:** Used across the documents.
- **Source:** docs/receiver/results.md, intro and "Limits"

### Acceptance-check cadence: review after delivery
- **Type:** decision
- **Component:** C17
- **What:** The acceptance document asks for a coherent review flow and a reproducible walkthrough, and says to "close functional gaps before polish, then rerun the complete offline gate and record open release gaps."
- **Origin:** founder (acceptance rule)
- **Status:** adopted and built
- **Why that status:** Applied in the 2026-11-12 and 2026-11-13 updates.
- **Source:** docs/PRODUCT-ACCEPTANCE.md, "Work order" step 4

## C18 Other

### Historical findings withdrawn after scope correction
- **Type:** decision
- **Component:** C18
- **What:** Two historical findings are withdrawn: V-009 ("after scope correction") and V-012 (historical snapshot claim). Withdrawn results are kept in the register as a record.
- **Origin:** assistant (register practice)
- **Status:** dropped
- **Why that status:** Stated as withdrawn in the register.
- **Source:** docs/receiver/findings.md, V-009 and V-012

### Two findings fixed and verified for the named path only
- **Type:** decision
- **Component:** C18
- **What:** Active kill-switch persistence across restart is confirmed for the named path (V-010). Anonymous kill-switch clear is blocked in the named proof, and "virtual authentication does not establish human presence" (V-014).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Verified for the named path only; "nearby variants are not covered."
- **Source:** docs/receiver/findings.md, V-010 and V-014

## Timeline

- 2026-10-28: Historical receiver fault campaign (N1) and mutation checks (N2) pass with zero final-ledger violations (receiver results).
- 2026-11-01: Frozen evidence bundle M1 checked in an offline artifact review (receiver results).
- 2026-11-02: Recorded-action revocation replay Q5 shows 30 of 30 post-revocation effects front-door only and 0 of 30 at the receiver (receiver results).
- 2026-11-03: ASB and AgentDojo partial external benchmark results recorded (receiver results).
- 2026-11-04: Hunter CP2 v3r3 and v3r4 deterministic fixtures; V-033 exact U+200B Lock-2 pair recorded (receiver findings and results).
- 2026-11-05: Native hold-out run once per arm from tag holdout-freeze (commit 9db0157); free models adopted after paid credit ran out (verify protocol).
- 2026-11-05: Post-hold-out audit finds the grader's strict counting asymmetric; headline 86% superseded; records rescored without model calls (verify protocol).
- 2026-11-06: Independent audit: four reviewers and two blind re-labellers; security findings on approval, ticker, as_of, empty memo and on-demand refresh (verify AUDIT).
- 2026-11-08: Findings register statuses set; V-031 offline task-capability reference proof recorded (receiver findings and results).
- 2026-11-10: Claude build discussion on the complete product and the swarm, later clarified by Codex on fast learned mandate evaluation (acceptance document, cited in the 2026-11-13 update).
- 2026-11-12: Mandate review verification: draft and parent share one unsigned evaluation; paired simulation shows harmful-notional changes per regime (acceptance document).
- 2026-11-13: Acceptance document updated: 200% zoom checks, Alpine VM container release, learned forecasts remain experimental (acceptance document).
- 2026-12-04: START_HERE written: og-trade practice account tested with GPT-6.2 on Bitcoin; memory 20 of 20 on the developed account; chain of proof not yet shown useful (START_HERE).
