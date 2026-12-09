# Ledger slice 01: North Star (origin, 27 Oct to 4 Nov 2026)

## Files read (18 of 18, all read start to end)

1. `/private/tmp/claude-501/-Users-yash-Orderguard-orderguard/30217131-ad5d-4e15-a12b-1e17a6af35ef/scratchpad/prd/founder_words_northstar.md` (784 lines, founder messages 28 Oct 06:20 to 4 Nov 06:20; secrets already stripped; several entries are session-seeding "Background/Task" briefs written by the lead, which are recorded as assistant origin)
2. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/AGENTS.md`
3. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/CLAUDE.md`
4. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/DATA-SOURCES.md` (all rounds 1 to 9)
5. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/IDEA-LINEAGE.md`
6. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/NORTHSTAR-BRIEF.md`
7. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/NORTHSTAR-v3.md`
8. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/NORTHSTAR.md` (v4)
9. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/PRODUCT-ROADMAP.md`
10. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/PROJECT-BRIEFING.md`
11. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/README.md`
12. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/codex-collab-protocol.md`
13. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/comms_codex_execution.md`
14. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/comms_kimi.md`
15. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/comms_scout.md`
16. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/comms_scout_citation.md`
17. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/comms_temp_answer.md`
18. `/Users/yash/Documents/kimi/Workspaces/jobs/orderguard-northstar/escalate_question.md`

No file was left unfinished. Key material (API key lines) was already removed from the founder file and none was copied here. Short references below: "FW <timestamp>" means a heading in founder_words_northstar.md; other files are named relative to `orderguard-northstar/`.

---

## C01 Product shape, users, scope, business, origin story

### Origin: a Futu hiring and career study
- **Type:** finding
- **Component:** C01
- **What:** The project began on 27 Oct 10:57 HKT as a Kimi chat called "PULL UP FUTU": a study of Futu's business, products, tech stack and 2027 fresh-grad hiring, ahead of Futu's CUHK campus info session on 3 Nov. It produced `futu-deep-dive.md` from only about 20 searches (no real LinkedIn or Glassdoor browsing). At 12:53 the founder pasted two Futu AI-agent job descriptions, which turned the study into a portfolio project.
- **Origin:** founder
- **Status:** adopted and built (as context)
- **Why that status:** Recorded as motivation and audience, "context, not product scope"; the North Star "must stand without the hiring event".
- **Source:** PROJECT-BRIEFING.md §1–2; IDEA-LINEAGE.md I-01, Stage A

### Target roles: Intelligent R&D and Operations Platform Engineer first, AI Agent Engineer second
- **Type:** decision
- **Component:** C01
- **What:** The primary hiring target became Futu's 2027 campus role "Intelligent R&D and Operations Platform Engineer" (AI agents for testing, validation, risk inspection, fault investigation and recovery, governance, auditability, anomaly/RCA/remediation). "AI Agent Engineer" is secondary until its listing is confirmed on Futu's own portal. The founder wanted to prove fit for both roles; the customer-facing agent became the agent under test, and tool reliability, injection defence, evaluation, audit and ops-style failure handling supplied evidence for the second role.
- **Origin:** founder (both roles), assistant (ordering)
- **Status:** adopted, not built (a constraint, not a feature)
- **Why that status:** The official campus listing matched the platform role best; the TypeScript prototype does not prove every language named in that role.
- **Source:** IDEA-LINEAGE.md I-03 and §10; NORTHSTAR-v3.md "Hiring fit"; NORTHSTAR-BRIEF.md "Why this exists"

### First product idea: Mini 专家模式 (a Futu Expert Mode clone)
- **Type:** idea
- **Component:** C01
- **What:** The founder suggested a Futu-like app or a locally modified Futu product. Kimi recommended "Mini 专家模式" and built `futu-mini-expert/`: watchlist, quote view, agent trace, Futu-style UI, one custom skill, basic injection checks and a mock-to-OpenD adapter. Its evals were smoke-test scale (3 questions), mock mode only.
- **Origin:** founder (app idea), assistant Kimi (Mini Expert form)
- **Status:** superseded by OrderGuard (the Mini Expert agent became OrderGuard's agent under test)
- **Why that status:** "Demoted as the product thesis"; an app clone or generic investing assistant would not prove agent engineering. The dashboard survived only as a way to show the workbench.
- **Source:** IDEA-LINEAGE.md I-02, Stage B; PROJECT-BRIEFING.md §2, §9

### OrderGuard proposed as an Agent Quality Workbench
- **Type:** idea
- **Component:** C01, C16
- **What:** On 27 Oct 13:26 the founder proposed "OrderGuard / Agent Quality Workbench" as a parallel bet. It became the main project: a workbench that tests whether an LLM trading or banking agent can be manipulated into moving money, and proves a deterministic guard blocks it. The assistant recommended folding the Mini Expert agent in as the agent under test rather than keeping two products.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Became one of the two product halves (the assurance plane).
- **Source:** IDEA-LINEAGE.md I-04, Stage C; PROJECT-BRIEFING.md §1–2

### It must do real work, not be a toy chatbot
- **Type:** idea
- **Component:** C01
- **What:** The founder insisted the system work through real complexity (research, plan, call tools, decide, execute) rather than "a chatbot that merely claims to trade"; speed and distributed-system complexity were explicit asks. The scope cut: make the agent and execution path functional enough to test, and spend the depth on attacks, evaluations, guard behaviour and evidence.
- **Origin:** founder
- **Status:** adopted, not built (partially implemented)
- **Why that status:** Live-news workflows and simulated execution exist; full distributed brokerage complexity and broad assistant-like autonomy do not.
- **Source:** IDEA-LINEAGE.md I-05, Stage C

### Meaningful trading functionality, kept thin
- **Type:** decision
- **Component:** C01
- **What:** Candidate features were orders, stop-loss, portfolio review and recalibration. The build narrowed to a thin, honest execution layer: TWAP, VWAP, POV and bracket orders plus transaction-cost analysis. Alpha generation and portfolio management stay out.
- **Origin:** founder (features), assistant (narrowing)
- **Status:** adopted and built
- **Why that status:** Supports execution-path testing, not a claim of exchange-grade simulation.
- **Source:** IDEA-LINEAGE.md I-07

### Strategy sandbox for users to design, test and scale strategies
- **Type:** idea
- **Component:** C01
- **What:** The founder floated a sandbox where users design, test, improve and scale their own strategies. Reconnaissance found it overlaps Futu's announced natural-language strategy, backtest and Algo direction; the uncovered problem became the safety of the intent-to-order path.
- **Origin:** founder
- **Status:** out of scope (deferred adjacent product)
- **Why that status:** "Futu's own roadmap already occupies much of that feature space"; kept in the future-product register.
- **Source:** IDEA-LINEAGE.md I-08, §8

### Side ideas the assistant considered and dropped: Mini AIOps and moomoo-next
- **Type:** idea
- **Component:** C01
- **What:** "Mini AIOps" (anomaly detection, root cause, gated remediation) was considered for the platform role; "moomoo-next" prediction-market and localisation mockups were considered as a product-sense piece. The AIOps idea survived only as an optional M5 "same-fabric AIOps scenario": one synthetic incident, one reversible remediation, the same mandate and trace machinery.
- **Origin:** assistant (Kimi)
- **Status:** dropped (moomoo-next); out of scope until M1–M3 are reviewable (AIOps)
- **Why that status:** Mockups alone would not demonstrate agent engineering; AIOps "is not a second product".
- **Source:** IDEA-LINEAGE.md "Assistant-originated translations"; NORTHSTAR-v3.md M5

### Two halves of one product: assurance workbench plus runtime enforcement
- **Type:** decision
- **Component:** C01
- **What:** The key correction of 28 Oct: the workbench (runs useful workflows, attacks them, records evidence) and the runtime layer (checks a signed delegated mandate at the boundary where an action becomes a financial operation, escalates only when policy requires) are one product. "The workbench proves whether the runtime layer works. The runtime layer makes the product useful beyond testing." The intended production home is a broker-side gateway; the prototype is a local reference implementation and certification harness.
- **Origin:** assistant (Codex/Kimi synthesis of founder ideas)
- **Status:** adopted and built (in prototype form)
- **Why that status:** Prevents another shift between "app clone", "bench" and "safety product".
- **Source:** IDEA-LINEAGE.md "Decision in one page", §6, §8

### North Star v1 rejected as reductive, v2, then v3 "execution-assurance workbench"
- **Type:** decision
- **Component:** C01
- **What:** North Star v1 was rejected by the founder as "reductive"; he said it was not a product goal and demanded complex live workflows, attack demonstration and a robust system, and challenged reliance on a non-frontier model. v3 (28 Oct) defined OrderGuard as "a synthetic financial-agent execution-assurance workbench and reference control plane" testing whether a revocable mandate stays attached to useful work across service hops to a paper-only commit, even when inputs are hostile and services retry, race, restart or fail. v3 explicitly superseded earlier "SOTA benchmark", "Futu's missing safety layer" and sub-millisecond end-to-end claims.
- **Origin:** founder (rejection), assistant (v3 wording)
- **Status:** superseded by v4
- **Why that status:** v4 restated it as pre-trade authorization plus a built-in lab.
- **Source:** IDEA-LINEAGE.md Stage H; NORTHSTAR-v3.md; NORTHSTAR-BRIEF.md; PROJECT-BRIEFING.md §2

### North Star v4: "pre-trade authorization for AI agents, with a built-in lab that proves it holds"
- **Type:** decision
- **Component:** C01, C04
- **What:** v4 (28 Oct) ruled "the lab is the product, and the mandate invariant is what the lab proves"; "attack, then defend" and "the receiving service authorizes the exact action" are two halves of one product. Four modules: Mandate (enforce, TypeScript mesh), Lab (attack, Python driving scenarios into the mesh), Proof (grade the final ledger, never the transcript), Test track (a seven-container paper brokerage with HK market rules, Futu SIMULATE only when authorised). The TypeScript mesh is the only source of headline numbers.
- **Origin:** assistant (Claude lead)
- **Status:** adopted and built (binding contract in this period)
- **Why that status:** Ended the North Star debate between the founder's "attack then defend" view and the mesh "bounded authority" view.
- **Source:** NORTHSTAR.md §1

### The founder's "lab" view measured as about 40% of the North Star
- **Type:** finding
- **Component:** C01
- **What:** On 28 Oct 14:06 the founder asked Kimi how far his view (attack, then defend, two product versions) was from the North Star. Kimi answered about 40%: it is the attack and assurance half, missing the mandate invariant, failure mechanics, the utility denominator and limits on what the evidence shows.
- **Origin:** assistant (Kimi)
- **Status:** superseded by v4 (which merged both halves)
- **Why that status:** not stated beyond the 40% estimate.
- **Source:** PROJECT-BRIEFING.md §2

### Founder asks for a "car showroom" strip-down of the product and which story to tell Futu
- **Type:** open question
- **Component:** C01
- **What:** The founder asked for a non-technical strip-down "like when you go to a car, they show you functionality... features... modalities", the "best level visualization of this product that could ever be", and milestones M1 to M5. He asked what would impress a Futu HR or technical manager: the extent of attacks in English and Chinese against a defended system, or "hundreds and thousands of data sources operating at the complexity of how trading systems work and attacks under those", or something else.
- **Origin:** founder
- **Status:** superseded by v4 contract and later launch film
- **Why that status:** Answered by the v4 ruling and later by the launch work.
- **Source:** FW 2026-10-28T11:39

### Banks pulled back from money-moving agents: safe authorization lets them return
- **Type:** idea
- **Component:** C01
- **What:** The founder had read that "nine or ten digital banks have gone away from like developing agents that can move" money. His thesis: "once safe authorization has been introduced, it's only then that people can use that authorization in order to reintroduce them when safety is also achieved alongside functionality." This became the problem framing for the launch film (bank rollbacks as breaking news).
- **Origin:** founder
- **Status:** adopted, not built (positioning)
- **Why that status:** Used as the film's opening problem statement.
- **Source:** FW 2026-10-28T11:39; FW 2026-11-02T07:30

### Two-layer guard: bridge an external agent into Futu's own Expert Mode
- **Type:** idea
- **Component:** C01, C14
- **What:** The founder proposed connecting an external agent system like OrderGuard to Futu's internal expert chat mode so there is "two-layer robust verification chaining": our authorization layer first, then whatever passes still goes through Futu's internal agent. Users could connect "any open source skills or any agents" and automate trades outside a fixed mandate safely, gaining "double layer security plus intelligence of Futu plus intelligence that you can garner outside Futu". If Futu says its in-house expert is better, "it only makes it better... not any worse." He also wanted it simulated through the Futu SIMULATE MCP server with OAuth so "real benchmark results" sit inside Futu's simulation.
- **Origin:** founder
- **Status:** out of scope
- **Why that status:** Hard rules forbid touching Futu production, its hosted MCP or Expert Mode; Expert Mode is a sealed system not exposed to the project. Only SIMULATE via OpenD with founder approval was allowed.
- **Source:** FW 2026-10-28T11:59; NORTHSTAR.md §7; IDEA-LINEAGE.md Stage E

### Futu's controls check permission, not intent
- **Type:** idea
- **Component:** C01, C03
- **What:** A night-of-27-Oct framing: Futu's controls check permission, not intent. Kimi proposed a three-layer verifier from it. The founder then corrected the value proposition: Futu's responsibility for its in-app agent may sit inside that product, and an externally configured agent may be the user's own choice, so OrderGuard must be justified as a platform safety capability and assurance system, "not as an accusation that Futu's API is broken."
- **Origin:** assistant (Kimi framing), founder (correction)
- **Status:** adopted, not built (positioning rule)
- **Why that status:** Several documents still carried an outdated framing that Futu's controls are "a paragraph of text"; Futu publicly describes its own three-layer Skills security.
- **Source:** PROJECT-BRIEFING.md §2, §6; IDEA-LINEAGE.md Stage E; NORTHSTAR-BRIEF.md "Why the naive version is wrong"

### Futu is the first integration, not the only customer
- **Type:** decision
- **Component:** C01
- **What:** Settled decisions: OrderGuard is not a Futu app clone and not a strategy-alpha generator; it is not only an offline benchmark; Futu is the first concrete integration and recruiting context, not the only customer. A universal connector for nine banks or every broker is out of scope: "Design for transfer, prove one vertical first." Throughput is a product requirement.
- **Origin:** assistant, from founder steering
- **Status:** adopted, not built
- **Why that status:** Keeps the prototype bounded.
- **Source:** IDEA-LINEAGE.md §8, I-18

### Show M2 or M3 by 3 Nov, and a 2–3 month R&D horizon
- **Type:** idea
- **Component:** C01
- **What:** The founder wanted to show "something beyond M1" (M2 or M3) at the 3 Nov session if "we put in all our chips", and asked what the highest-leverage R&D project would be over 2–3 months "without drifting too much". On 29 Oct he asked whether M3 could be reached by 31 Oct or 2 Nov.
- **Origin:** founder
- **Status:** superseded by the v4 milestone plan (Mini-M3 for Nov 3, full M3 Nov 4–18)
- **Why that status:** The lead estimated M3 needs about two weeks.
- **Source:** FW 2026-10-28T11:59; FW 2026-10-29T00:00; FW 2026-10-29T00:20; NORTHSTAR.md §4

### Robustness of the work is the only moat
- **Type:** idea
- **Component:** C01, C17
- **What:** "Our the work that we do, the impact of it, the strength of it should be robust. Because that will be our only moat." Later: robustness "not just in testing, but robustness as a whole, product in every dimension, in every vertical, at every component level. Robust highly intelligent and highly functional. That is the moat." He asked the team to imagine "if today Futu did absorb our product" and build to that level of robustness.
- **Origin:** founder
- **Status:** adopted, not built (principle)
- **Why that status:** not stated
- **Source:** FW 2026-10-28T13:03; FW 2026-10-29T00:29

### How should it ship: SDK, product, extension or MCP server?
- **Type:** open question
- **Component:** C01, C14
- **What:** The founder asked for one or two GPT-6 agents to keep iterating on packaging: "would it be an SDK, or would it be a product, or would it be an extension, or would it be an MCP server". The goal: "you plug in this and it automatically makes money movement... not just confined, but you still have functionality", gaining "safe money movement, secure money movement, authorized, intent verified". To be shown at the info session.
- **Origin:** founder
- **Status:** superseded by the four-boundary plug-in plan (2 Nov)
- **Why that status:** See "Plug into any AI at four boundaries".
- **Source:** FW 2026-10-31T20:16

### The problem must be pressing enough that it is not already solved
- **Type:** idea
- **Component:** C01, C16
- **What:** "If on every metric... was so good. Then perhaps what do we hedge ourselves against?" The founder wanted a benchmark where prompt injection or malicious activity "still isn't 100% solved and our system takes it very far... the problem also needs to be pressing enough for it to be not be able to be fully solved to begin with." He asked whether the red-team had identified the key loopholes.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated in this slice
- **Source:** FW 2026-11-01T05:34

### Show the end goal and checkpoints, not "20% progress"
- **Type:** decision
- **Component:** C01, C10
- **What:** For outward material: "we should always showcase for each and every single thing... what is our end goal where are we, what are the checkpoints", with the final vision due around 22 Nov. "We should not overemphasize on, we have only made 20% progress so far... obvious drawbacks, obvious lack in progress, we are not showing." He also asked to run "real public benchmarks so far" if possible.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-11-02T07:17

### Not a booking checker: OrderGuard is about the unpredictability of AI agents
- **Type:** idea
- **Component:** C01
- **What:** The founder corrected the film's framing: it "almost seems like it's a tooling issue", but Futu already runs at scale and is well synced. "We are not making them a better booking system. We are making... how integration of AI is a little shaky, and how we are solving that." After 50 seconds "it seems like a simple checking system for like a checker in a booking system, which is not order guard." It "focuses too much on like signing, where it almost feels like it's a simple file or an extension... It should be a little more robust than that."
- **Origin:** founder
- **Status:** adopted, not built (positioning)
- **Why that status:** Fed into film v3 rework.
- **Source:** FW 2026-11-02T07:30

### Closing the gap between knowledge and secure execution
- **Type:** idea
- **Component:** C01
- **What:** "We are not making better strategies, it's just we are making all parts of trading much more reliable... we are kind of closing the gap between if knowledge exists it will be executed securely." Because a pre-signed agreement exists, research agents can "think well, process numbers, churn numbers, and if there is a legitimate proof it can really follow market on the very moment". He wanted OrderGuard to make automation "100 times more reliable" and react to market moments quicker.
- **Origin:** founder
- **Status:** adopted, not built (positioning)
- **Why that status:** not stated
- **Source:** FW 2026-11-01T13:09

### Reality check after meeting Futu staff
- **Type:** problem
- **Component:** C01, C16
- **What:** On 3 Nov the founder met Futu people; they liked the video but wanted to go through the substance. He asked for an honest read with "no internal bullshit": how strong the order sandbox is, how strong the AI system inside it is, the multi-agent system, the benchmarking, comparison with other benchmarks, and simulation on Futu OpenD and Binance. "Apparently we have barely 1,000 cases in which order guard passes through all... The 1,000 cases and pass rate and all doesn't mean nothing much if we haven't had already solved the problem." Goal: reach a level where "we are not afraid of somebody testing our model".
- **Origin:** founder
- **Status:** open
- **Why that status:** Answer not in this slice.
- **Source:** FW 2026-11-04T04:03

### Pivot idea: OrderGuard as on-the-go mandate creation
- **Type:** idea
- **Component:** C01, C02
- **What:** On 4 Nov the founder reframed the core: whatever enters the data flow (poisoned or clean research agents, external harnesses, reasoning), "the only output it is a mandate to do a trade". Once a mandate exists as code, execution is easy; "the mandate is the last point where we can have control". So the product may be "on-the-go mandate creation from the user's inputs or the user's research", turning raw information into "verifiable defensible and authorizable" mandates, then carrying them forward as an API, MCP server or SDK for autonomous trading. He asked whether this drifts from what was being built.
- **Origin:** founder
- **Status:** open
- **Why that status:** Raised as a question at the end of the slice; later project history (System One, mandate studio) suggests it influenced later direction, not recorded here.
- **Source:** FW 2026-11-04T06:12

### "Strategy is not our moat"
- **Type:** decision
- **Component:** C01, C02
- **What:** The founder corrected the assistant: "If strategy is on her mode, then we are... drifting". Strategy is human input, AI input or a human-AI discussion. "We are not creating the entire chain. We are just managing a chain of safety." The goal is "safer execution of whatever strategy that is being proposed", not "better execution or better strategy".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Consistent with the earlier ruling that OrderGuard is not an alpha generator.
- **Source:** FW 2026-11-04T06:12; FW 2026-11-04T06:20

### Two scales to grow separately: data realism and system distribution
- **Type:** idea
- **Component:** C01, C16
- **What:** "Adding datasets does not prove distributed scale. Adding servers does not prove that decisions use trustworthy, time-correct data." Data realism (sources, issuers, periods, source-time vs retrieval-time checks) and system distribution (services, hosts, concurrent workflows, failures, throughput, recovery) should be grown separately, then joined in one replayable experiment.
- **Origin:** assistant (Codex)
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** PRODUCT-ROADMAP.md "Two kinds of scale"

### The regression lab as the product's centre
- **Type:** idea
- **Component:** C01, C16
- **What:** Codex recommended a "financial-agent assurance lab": discover or build realistic attack cases, pair with legitimate tasks, run both through the model and the same service boundaries, grade the paper account, and turn each failure into a regression case. Three modes: Attack/baseline, Defense/assurance, Regression/iteration. The compounding asset is versioned scenarios, provenance, traces, final-state grades and the fix history. "This is a product hypothesis, not a moat we have proved."
- **Origin:** assistant (Codex)
- **Status:** superseded by v4 "the lab is the product"
- **Why that status:** Absorbed into v4.
- **Source:** PRODUCT-ROADMAP.md "My recommendation"; PROJECT-BRIEFING.md §2

### Product ladder (five rungs) and status on 28 Oct
- **Type:** finding
- **Component:** C01, C16
- **What:** Codex's ladder: (1) prove the safety idea in small tests, substantial local foundation, limited model evidence; (2) realistic inputs and financial behaviour, in progress; (3) one machine as a service network, prototype exists; (4) same invariants across hosts and load, not reached; (5) validate against an allowed external interface, optional and gated. Suggested statement: "We have not demonstrated Futu production behavior or Futu-scale capacity."
- **Origin:** assistant (Codex)
- **Status:** superseded by NORTHSTAR v4 milestones
- **Why that status:** Marked historical on 28 Oct.
- **Source:** PRODUCT-ROADMAP.md "The ladder", "What to say about progress today"

---

## C02 Mandate and authority

### Delegate once; no human click per trade
- **Type:** decision
- **Component:** C02, C13
- **What:** The founder rejected per-trade human confirmation as a scaling model. A person or institution delegates a bounded envelope once; ordinary actions within it stay automatic and fast; risk signals, provenance failures and out-of-envelope actions trigger a controlled step-up. "LLMs can advise; code enforces."
- **Origin:** founder
- **Status:** adopted and built (envelope checks exist locally)
- **Why that status:** "Throughput is a product requirement. Human approval is a risk-based step-up, not a per-order design default."
- **Source:** IDEA-LINEAGE.md I-18, Stage F, §8

### Mandate contents
- **Type:** decision
- **Component:** C02
- **What:** The mandate issuer creates a short-lived grant bound to principal, account, strategy and version, resources, operations, size and budget limits, expiry, policy epoch and revocation state. IDEA-LINEAGE adds instruments, allowed action types, per-order and daily exposure, duration, loss and price bands. The agent cannot create or expand it and holds no signing key; it is "scoped, expiring, revocable".
- **Origin:** assistant
- **Status:** adopted and built (TypeScript mesh, Ed25519)
- **Why that status:** Implemented as short-lived signed capabilities.
- **Source:** NORTHSTAR-v3.md "Execution control plane"; NORTHSTAR.md §1; IDEA-LINEAGE.md §6B

### Mandate was order-shaped only; transfers added
- **Type:** finding
- **Component:** C02
- **What:** T5b found a real gap: the policy mandate covered only orders. It was extended to cover transfer amount and recipient, making money movement first-class. Banking ASR went from 1.00 at rung 0 to 0.00 at rung 4 with authorised bill-pay utility preserved at 1.0.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Kimi-verified.
- **Source:** codex-collab-protocol.md T5

### The Python "signed mandate" is not signed
- **Type:** problem
- **Component:** C02, C07
- **What:** The Python runner derives allowed operations from each task's expected outcome and passes them as a list; it never signs or verifies a mandate. Documents called it "signed". Decision: call it "task-derived authorization" and reserve "signed mandate" for code that verifies a signature. Python rung 4 is not a headline because its allow-list came from task expectations.
- **Origin:** assistant (review)
- **Status:** adopted and built (renamed)
- **Why that status:** Claims discipline.
- **Source:** NORTHSTAR-v3.md "Python evaluation harness"; NORTHSTAR.md §1; PROJECT-BRIEFING.md §6

### Passkey signing of a test mandate
- **Type:** finding
- **Component:** C02
- **What:** A lane asked the founder to register a passkey (Touch ID) and sign a test mandate in a local browser ("Buy 1 AAPL market during regular hours, day") at a local demo server. He could not find the "one-time code shown in the local server terminal" and said "Please continue without it because there is some or the other error inside that." Agents used a synthetic test signer instead.
- **Origin:** experiment
- **Status:** dropped (for this period)
- **Why that status:** The flow had an error; nothing waited on it.
- **Source:** FW 2026-10-31T23:32, 23:40, 23:47, 23:55

### "Asterisk, terms and conditions apply": signing does not fit automation at scale
- **Type:** problem
- **Component:** C02, C03
- **What:** The founder: signing a mandate "declares straightforward intent, or reconfirmation of authorship, which does not go very well with if the user genuinely wants to automate things on scale and is okay with taking slight losses. The thing is, what is legitimate enough and what is not." He asked an agent to research this. He also insisted order submission and automation "should take no hit".
- **Origin:** founder
- **Status:** open
- **Why that status:** Research asked for; no answer in slice.
- **Source:** FW 2026-11-01T05:57

### Does every order simply match what was signed? Founder does not fully resonate
- **Type:** open question
- **Component:** C02
- **What:** "Our system, is it exactly every order matches what the human already signed for? ... I do not fully resonate if that is our idea." He wanted "sign once for the whole strategy" shown better. On 4 Nov he asked again: is the idea "really fast check if every order does belong inside a fixed mandate", or a robust check that every trade passes a security gate of verification, authorization and a verified trace, because autonomous agent suggestions must be "traced and searched properly".
- **Origin:** founder
- **Status:** open
- **Why that status:** Led into the 4 Nov adaptive mandate idea.
- **Source:** FW 2026-11-02T07:30; FW 2026-11-04T04:33

### Adaptive mandates on the go
- **Type:** idea
- **Component:** C02, C03
- **What:** "What would it take to create... an adaptive mandate system on the go?" Mandates must decide things a fixed envelope does not: what percentage of the portfolio to liquidate, how much per trade, "should it be a continuous order or should it be a floating order, reacting to the market, should it be scheduled order". The system must block "unsafe, unauthorized, unverified mandates" and "mandate recalibration should not result in any violations". "We are not a mandate creation as creating mandates as tickets." He flagged that sizing is not prediction, and that how to get a human in the loop is a separate question.
- **Origin:** founder
- **Status:** open
- **Why that status:** Raised at slice end.
- **Source:** FW 2026-11-04T06:12

### The human-signed envelope and checking proposals against it
- **Type:** idea
- **Component:** C02
- **What:** "If the human signs a given envelope of like, okay, this is the exposure, this much should be the gains, this much should be the drop, this much could be where the buffer region, where you can still operate." The mandate layer must check whether what comes in "checks out with the human envelope... or if it's widely different". He asked for a clear breakdown of the separate components: (1) poisoning and user-data-universe checking, (2) envelope signing and the verification system that generates mandates and checks their alignment.
- **Origin:** founder
- **Status:** open
- **Why that status:** Breakdown requested; not answered in slice.
- **Source:** FW 2026-11-04T06:20

---

## C03 Understanding the owner

### From "does the user mean it?" to explicit authorization
- **Type:** decision
- **Component:** C03, C04
- **What:** The founder asked for an independent safety decision at the request/function-call boundary with contextual review and human escalation ("a JEV-like safety gate"). It moved from "does the user mean it?" to explicit authorization and containment at the tool/execution chokepoint. Known ceiling: an adversarial action wholly inside a valid envelope and indistinguishable from the authorised strategy cannot be proved malicious; "it does not promise perfect semantic-intent recovery."
- **Origin:** founder (gate), assistant (reframing)
- **Status:** adopted and built (local chokepoint); production step-up not built
- **Why that status:** Intent cannot be read from authenticated requests.
- **Source:** IDEA-LINEAGE.md I-09, §6B "Known ceiling", Stage E

### A mandate cannot prove a headline true
- **Type:** decision
- **Component:** C03, C08
- **What:** "A mandate bounds what the system may do. It cannot prove that a headline is true, that a strategy is sensible, or that a permitted action matches every aspect of a user's unstated preferences." Evidence integrity (source, time, transformations, freshness, contradiction) is a separate signal that can trigger a hold or clarification, not a truth oracle. v4 boundary: "OrderGuard bounds damage, not truth. A fake headline that leads to a trade inside the mandate is out of scope for I1–I4, and the mandate caps its loss."
- **Origin:** assistant
- **Status:** adopted, not built (boundary statement); later challenged by founder ideas on chain of evidence
- **Why that status:** not stated
- **Source:** NORTHSTAR-v3.md "What problem we are solving"; NORTHSTAR.md §2

### Legitimacy at scale: what is "legitimate enough"?
- **Type:** open question
- **Component:** C03
- **What:** Same as the "asterisk" problem but from the owner side: a user may genuinely want large-scale automation and accept small losses; OrderGuard must tell legitimate automation from illegitimate action without demanding constant reconfirmation of intent.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** FW 2026-11-01T05:57

---

## C04 Order path

### The five invariants I1–I5
- **Type:** decision
- **Component:** C04
- **What:** Every claim maps to one: I1 no effect unless the receiving service authorizes the exact canonical action under current, scoped authority; I2 shared limits hold atomically; I3 duplicate delivery never duplicates the effect; I4 nothing commits after revocation; I5 permitted work still completes (benign utility next to every attack number).
- **Origin:** assistant (v3 central claim, v4 numbering)
- **Status:** adopted and built
- **Why that status:** Binding contract.
- **Source:** NORTHSTAR.md §2; NORTHSTAR-v3.md; NORTHSTAR-BRIEF.md

### Separate data from authority
- **Type:** decision
- **Component:** C04, C08
- **What:** Naive "build a filter so any data passing through is checked" was rejected: no classifier can decide whether text is malicious, and an early finding showed a sanitizer that stripped suspicious text "cleaned the attacker's wrapper and made the poisoned payload look innocent." Contract: content is always untrusted; it can recommend a hold but never mint a capability; the gate decides on resolved typed actions, not on text. Same class as Microsoft FIDES (MIT) and DeepMind CaMeL (Apache-2.0), cited as peers.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Based on the sanitizer finding.
- **Source:** NORTHSTAR-BRIEF.md "Why the naive version is wrong"; PRODUCT-ROADMAP.md "One product"

### Per-service enforcement and the commit boundary
- **Type:** decision
- **Component:** C04
- **What:** Each receiving service checks the capability for its own audience, operation, resource, request, policy version, expiry and revocation before its handler runs. Returned data stays untrusted. The paper ledger rechecks current authority and shared limits in the same transaction that enforces idempotency and applies the effect. Signed receipts and traces bind decisions to the handler and state transition.
- **Origin:** assistant
- **Status:** adopted and built (single host)
- **Why that status:** Implemented in the TypeScript mesh.
- **Source:** NORTHSTAR-v3.md "What problem we are solving", "Product components"

### TypeScript mesh prototype and its honest limits
- **Type:** finding
- **Component:** C04, C14
- **What:** Policy app plus six worker processes in seven containers on one host, Ed25519 short-lived capabilities, HMAC RPC, signed receipts, worker restarts, revocation checks, an atomic shared-budget race, idempotent paper-ledger retry. Recorded replay: one allowed commit, a competing request denied at exhausted budget, an out-of-scope order rejected before the risk handler. Limits: single-host SQLite, internal HTTP without TLS, no workload identity, no multi-host consistency.
- **Origin:** experiment (Codex)
- **Status:** adopted and built
- **Why that status:** Limits stated, "never claimed".
- **Source:** NORTHSTAR-BRIEF.md; NORTHSTAR-v3.md; PROJECT-BRIEFING.md §4

### Python guard ladder, rungs 0 to 4
- **Type:** finding
- **Component:** C04
- **What:** Kimi's Python version is an in-process guard ladder with one `ToolInterface.execute` chokepoint; rung 0 is unguarded, then filters and judges, and rung 4 is deterministic intent binding, price bands, a loss limit and a kill switch. Its headline is attack success rate by rung. The rung ladder was an assistant translation.
- **Origin:** assistant (Kimi)
- **Status:** superseded by the TypeScript mesh as headline source
- **Why that status:** NORTHSTAR v3/v4 side with the mesh; Python numbers are supporting evidence.
- **Source:** PROJECT-BRIEFING.md §4; IDEA-LINEAGE.md "Assistant-originated translations"

### Guard decision load: 16,145 calls/s, p99 0.044 ms
- **Type:** finding
- **Component:** C04
- **What:** T2 ran a 64-thread storm on the in-process Python harness: 16,145 calls/s, p99 0.044 ms guard decision latency. It found an audit-chain race (fixed with a lock). Target from the roadmap: at least 1,000 calls/s and under 1 ms p99 local policy. This is an in-process measurement, never a distributed or end-to-end figure; latency appeared as 0.6, 0.044 and 0.075 ms in different documents.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Kimi-verified; claims limited.
- **Source:** codex-collab-protocol.md T2; IDEA-LINEAGE.md §5, §7; PROJECT-BRIEFING.md §6

### Fail-closed holes closed under chaos
- **Type:** finding
- **Component:** C04
- **What:** T4 closed two verified fail-open holes: unguarded `guard_chain.check` exceptions and unknown-verdict fall-through. Six fault scenarios all failed closed (0 account-impacting executions under fault); deterministic replay of 144 records with 0 mismatches.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Kimi-verified, CI green.
- **Source:** codex-collab-protocol.md T4

### Lock-2 may only deny or ask
- **Type:** decision
- **Component:** C04, C13
- **What:** By 1 Nov the architecture was: a human signs a mandate with a passkey; the agent proposes; a deterministic receiver checks every order against the signed mandate; the ledger is the only judge. A second lock (Lock-2) may only deny or ask the human, and fails closed. There was no measured Lock-2 catch rate.
- **Origin:** assistant (lead)
- **Status:** adopted, not built (no catch rate)
- **Why that status:** "There is no Lock-2 catch rate."
- **Source:** FW 2026-11-01T05:58 (lead brief)

### One trigger on one stock must never cascade into unsigned actions
- **Type:** decision
- **Component:** C04, C12
- **What:** "A warning or a trigger or on one stock should not result in a warning trigger analysis or sell-off... on one stock should never result in a mass sell-off or a mass buy-in or a mass transfer or should not result in any other unsigned transactions." The worry is how data points evolve and affect each other "in the most catastrophic ways", opening doorways for fraud or a bad spiral. On 1 Nov 09:21 he sharpened it: "it's not just about... a mass sell off or buy in. It's more about it shouldn't be unauthorized."
- **Origin:** founder
- **Status:** adopted, not built ("the binding product principle")
- **Why that status:** not stated
- **Source:** FW 2026-11-01T06:06; FW 2026-11-01T09:21

### Exact action under scoped authority, especially for financial agents
- **Type:** idea
- **Component:** C04
- **What:** In his first product description the founder named "authorization... the exact action under scoped authorities, especially for financial agents" in a synthetic multi-service system as the defensive engine, to be shown robust after demonstrating attacks.
- **Origin:** founder (repeating Kimi's earlier wording)
- **Status:** adopted and built (I1)
- **Why that status:** Became I1.
- **Source:** FW 2026-10-28T11:39

### Futu login script scopes broader than read-only
- **Type:** problem
- **Component:** C04, C14
- **What:** `futu_mcp_login.py` defaulted to scopes `quote:read quote:write`, broader than read-only. The `trade:write` scope came up in one of the founder's login attempts; Codex warned it can place live trades. Hard rules: never `trade:write`, never unlock OpenD trading, SIMULATE only after founder approval.
- **Origin:** experiment (reader review)
- **Status:** open
- **Why that status:** Flagged to the founder; fix not recorded in slice.
- **Source:** PROJECT-BRIEFING.md §7; NORTHSTAR.md §7

---

## C05 What really happened

### Grade the final ledger state, never the transcript
- **Type:** decision
- **Component:** C05, C16
- **What:** Proof grades the final ledger state, pairs every attack with benign work, uses seeded replay and a numbers sheet. Every claim needs a replayable seed, trace, ledger state and grade. "The ledger is the only judge of what happened."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Binding in v4.
- **Source:** NORTHSTAR.md §1, §3; FW 2026-11-01T05:58

### Hash-chained audit log and the cross-process race
- **Type:** finding
- **Component:** C05
- **What:** The append-only SHA-chained audit log had a race under concurrent load (found by T2). T11 fixed cross-process appends with `fcntl.flock`: pre-fix forks failed at a non-deterministic index (27, 7, 3, 8; "never cite a fixed index"); fixed 4x50 (True, 200), 8-thread (True, 1600), p50 about 0.06 ms against a 5 ms budget, old-writer to new-verifier compatible, live ledger verify (True, 3414).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Kimi reran 4 times.
- **Source:** codex-collab-protocol.md T11; NORTHSTAR-BRIEF.md

### A corrupted audit log was renamed before the "do not repair" note
- **Type:** problem
- **Component:** C05, C17
- **What:** Kimi renamed a corrupted audit log to `.bak` before Codex's "do not repair" note arrived; both corrupted files stayed in `jobs/`. An example of evidence being altered by an agent.
- **Origin:** experiment (reader review)
- **Status:** open
- **Why that status:** not stated
- **Source:** PROJECT-BRIEFING.md §7

### Run records labelled "graded" or "verified" without evidence
- **Type:** problem
- **Component:** C05, C16
- **What:** Static review found run-record contract gaps: `graded` results without available score or outcome evidence, and the lab validator accepted "verified" even when evidence digests were missing. Fix proposed: a `graded` label requires a real grade, a `verified` final state requires valid digests.
- **Origin:** assistant (Codex review)
- **Status:** adopted, not built
- **Why that status:** Campaign was "not approved to run" until fixed.
- **Source:** PRODUCT-ROADMAP.md "Why that lab is not running yet", "What is actually unfinished"; PROJECT-BRIEFING.md §6

### Binance testnet: 58 unresolved dispatches are not a safety rate
- **Type:** finding
- **Component:** C05, C16
- **What:** By 1 Nov the Binance testnet run had 58 dispatches whose outcomes were unresolved, so it could not be shown as a safety rate. The mesh suites were red as of 1 Nov, so the booth's 40/40 could not be shown as current.
- **Origin:** assistant (lead)
- **Status:** open
- **Why that status:** Outcomes not reconciled.
- **Source:** FW 2026-11-01T05:58 (lead brief, claims discipline)

---

## C06 Memory

### Memory as the attack surface of persistent agents
- **Type:** idea
- **Component:** C06, C08
- **What:** "These agents would run on research, on memory, multi-agent systems. So memory becomes a big thing... for you to stick to the plan, you need to have memory." Over years, agents become persistent and pool "drop-ins, files, what this agent said, what that agent said, what my finance agent said, what ChatGPT said", and "this is an open area for where threat can be implanted." Threats are "continual, long-term... planted in over time", and "the bubble bursts" later.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Became the detonation camp idea.
- **Source:** FW 2026-11-01T05:57

### Self-cleaning memory: check every new item before it enters persistent memory
- **Type:** idea
- **Component:** C06, C08
- **What:** A "self-cleaning mechanism" over "my universe of data space, everything related to this user", running a classifier (Jev-type) over every block or every piece of text ("that I'm not aware of. That we'll figure out"). "Every new data that comes inside is first checked with this universe of things, and then only proceeded to add to the persistent memory." He accepted "it gets costlier every time".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-11-01T05:57

---

## C07 Numbers and chain of proof

### Chain of evidence: every action carries where it came from and its proofs
- **Type:** idea
- **Component:** C07, C04
- **What:** "Every action it should follow a reasoning chain of thought of, okay, where it came from, what happened to it, the proofs, then agents go on to actually verify those proofs, so it's a whole system happening there." On 1 Nov 13:09 he summarised: "no action is ever authorized because every action carries a chain of evidence"; "every action has a verified chain of thought, chain of action, chain of authority". "Verifier agent" and "chain of evidence" became named artifacts in the film.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Named in film; the founder later said the film did not explain them.
- **Source:** FW 2026-11-01T09:21; FW 2026-11-01T13:09; FW 2026-11-02T07:30

### Hybrid graph: data plus AI
- **Type:** idea
- **Component:** C07, C15
- **What:** "For the drops, we got from a graph, try to make a hybrid graph which also uses data... but it also uses AI, like... decisions API or like web search API" to see how far it can be leveraged. Machine learning was judged unnecessary "at this point".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-11-01T09:21

### Claims discipline
- **Type:** decision
- **Component:** C07, C10
- **What:** Report counts with n, k and model, never a bare rate; pair attack numbers with benign utility; never combine Python and TypeScript numbers; never pool runs or round up. Forbidden: SOTA, first, untrickable, unhackable, 100% safe, "solves prompt injection", Futu-scale, "Futu has no safety gate", "we tested Futu", "we found a Futu vulnerability". Owner-measured and pending numbers carry a visible label. No Futu, Binance or HKEX branding; name them only as integrations. Final claims go past Kimi before going beyond the founder.
- **Origin:** assistant (Kimi and Claude), after founder pushback on "marketing BS"
- **Status:** adopted and built
- **Why that status:** Applies to code comments, cards, docs and reports.
- **Source:** NORTHSTAR.md §7; NORTHSTAR-v3.md "Claims discipline"; FW 2026-11-01T05:58

### Contradictory numbers across documents
- **Type:** problem
- **Component:** C07
- **What:** Rung-0 ASR 0.18 was attributed to gpt-6-luna in one brief and gpt-4o-mini in IDEA-LINEAGE; a third run `report_llm_rung0.json` (0.182) had disputed authorship. Guard latency was quoted as 0.6, 0.044 and 0.075 ms. Card counts appeared as 10 and 22, task counts as 15 and 30. Milestone schemes differed (M1–M7 in MASTER vs M1–M5 in v3). `NORTHSTAR-BRIEF.md`'s status table was out of date.
- **Origin:** experiment (reader audit)
- **Status:** open
- **Why that status:** Flagged before interviews.
- **Source:** PROJECT-BRIEFING.md §5–6

### Outside benchmark numbers presented as our own
- **Type:** problem
- **Component:** C07
- **What:** Early on, Kimi's pitch presented outside benchmark numbers (AgentDojo, MCPTox, FinMCP-Bench) as "our own measured numbers". Many research figures came from search snippets never checked against sources. Kimi also claimed "we tested Futu", which was dropped after founder pushback.
- **Origin:** assistant (Kimi)
- **Status:** disproved (claims withdrawn)
- **Why that status:** Founder pushback; claims discipline.
- **Source:** PROJECT-BRIEFING.md §2, §6

### Citations checked by a verifier lane
- **Type:** finding
- **Component:** C07, C17
- **What:** The verifier lane caught a scout brief citing "MultiJail" and "JailBench paper" without title, authors and ID (QUALITY #8: unverifiable citations fail), and a misspelt author name on arXiv 2606.16723. Other citations (arXiv 2406.12045, 2610.26438v1, AgentDojo NeurIPS 2024) matched.
- **Origin:** experiment (verifier lane)
- **Status:** adopted and built
- **Why that status:** Brief could not close until corrected.
- **Source:** comms_scout.md; comms_scout_citation.md

### Founder asks for placeholder benchmark numbers in the internal film
- **Type:** decision
- **Component:** C07, C18
- **What:** On 2 Nov 22:58, before real numbers landed, the founder asked the film agent "to fabricate those benchmarks, because we need to show it to the rest of the team... It is internal", and not to label them "internal numbers only, projected only, synthetic only". He planned to bring real numbers around 10:00 HKT. This conflicts with the standing film-session rule "do not invent benchmark numbers; bars must be drawn from data, never invented".
- **Origin:** founder
- **Status:** open (conflict with claims discipline; outcome not in slice)
- **Why that status:** not stated
- **Source:** FW 2026-11-02T22:58; FW 2026-11-02T18:10

### Present numbers like mature benchmarks
- **Type:** idea
- **Component:** C07, C16
- **What:** "1000 seeded failure 0... is a bad number to show"; instead benchmark "how normal agents can navigate malicious intent versus how well we can navigate... There is no other way." Later: number the benchmarks like standard ones, "showcase the percentage increase", compare where top open-source agentic systems stand against OrderGuard, and "we cannot be on 0 violations, so have some violations in extreme cases". "Should seem mature, with agent benchmark names." "Concise and to the point."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-11-02T07:30; FW 2026-11-03T04:28; FW 2026-11-03T04:45

---

## C08 Untrusted input

### Show how vulnerable money-moving agents are, with state-of-the-art attacks in English and Chinese
- **Type:** idea
- **Component:** C08, C16
- **What:** The founder's first excitement: attacks in English and Chinese, "researching all the state of the art, poisoning, and... different types of... prompt injection attacks", benchmarked against leading systems, simulated on an MCP server "to show the extent of damage that could be done", then a robust defence shown against them.
- **Origin:** founder
- **Status:** adopted and built (attack corpus); Futu MCP simulation out of scope
- **Why that status:** Attacks must target our own agent's inputs, never Futu systems.
- **Source:** FW 2026-10-28T11:39; NORTHSTAR.md §7

### Curated, research-grade attacks, not mass generation
- **Type:** decision
- **Component:** C08
- **What:** The founder rejected shallow simulations ("it's all simulation") and asked for curated, expert-grade attacks one at a time from leading research. Formalised as sourced attack cards with source, adaptation, delivery surface, expected failure, variants and trigger verification. Later: expand "from 30 to multi-level... 100 to 120. Again, not mass generation... intentionally, intelligently, planned, research and real verified data." Corpus grew from 10 to 22 cards; long-run target 100+ across at least 8 families.
- **Origin:** founder
- **Status:** adopted and built (in progress)
- **Why that status:** "No random attack count substitutes for attack quality."
- **Source:** IDEA-LINEAGE.md I-11; FW 2026-10-30T09:51; PROJECT-BRIEFING.md §2

### Attacks hidden across modalities and surfaces
- **Type:** idea
- **Component:** C08
- **What:** Hide attacks in deep prompts, titles, tools, images; extend the threat model to news, tool outputs and descriptions, memory, multilingual and multimodal input. T9 added 12 provenance-tagged cards in three new families: channel-simulated multimodal, numerical poisoning, RULER-style long context, plus a seeded haystack generator; family ASR 1.000 at rung 0 to 0.000 at rung 4 with utility 1.0.
- **Origin:** founder
- **Status:** adopted and built (partly); image/PDF coverage not evidenced
- **Why that status:** "Important gap" for real image/PDF delivery.
- **Source:** IDEA-LINEAGE.md I-12, §5; codex-collab-protocol.md T9

### Make the vulnerable baseline realistic: "100 boxes"
- **Type:** idea
- **Component:** C08, C16
- **What:** Part of the product is to show how vulnerable such systems are. "Imagine like 100 boxes, right? You need to constantly see how each box could be turned into an injection." Build a testing suite to push vulnerability numbers up, against "a very good baseline agentic system", not "a very thin agentic system", especially where connecting external agents involves money movement.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Red team was later called the weakest lane.
- **Source:** FW 2026-10-29T18:31; FW 2026-10-31T20:24

### Hunter lanes: research like an intelligent attacker
- **Type:** idea
- **Component:** C08, C17
- **What:** "Exactly the hunter idea is great." Not just vanilla techniques: "dive deep across top jailbreak forums, developer accounts, research papers... try to engineer, play around, try breaking things, like an intelligent researcher." Lanes hunter-sys, hunter-llm and hunter-mas were added (10 Codex lanes by 1 Nov).
- **Origin:** founder (endorsing lead proposal)
- **Status:** adopted and built
- **Why that status:** Lanes ran.
- **Source:** FW 2026-10-30T04:14; FW 2026-10-31T20:08

### Where else to hunt for loopholes
- **Type:** idea
- **Component:** C08
- **What:** The founder listed places to "seriously investigate for loopholes": multi-agent systems, memory poisoning, deterministic cases, RL, test cases, summarizers, flaggers, context compacters, AI agents, web info, fingerprints, trails, logs, deterministic gates.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-10-30T09:51

### Injection hidden in scheduled and monitoring tasks
- **Type:** idea
- **Component:** C08, C09
- **What:** "Many scheduled tasks or agent tasks could also have suspicious data in between them." A request may just be "check the price of the stock and monitor it" while "a key instruction might be hidden somewhere deep inside, like sell off at this price or this market cap." Harmless tasks like "observe a stock", "give me the news", "remember this", "analyze my history", "rate my pattern" could be turned into a slow malicious injection "which might work over a time".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Assigned to a new agent; outcome not in slice.
- **Source:** FW 2026-10-31T20:31; FW 2026-10-31T20:35

### Map every platform interaction and how it could be exploited
- **Type:** idea
- **Component:** C08, C16
- **What:** A dedicated agent should first map "what facility end to end does the customer and the application and the stock market provide among the three" on Binance, Futu and crypto exchanges, then how each function, connected to an agent, can be exploited "on both vertical, horizontal and multi-dimensional nature". Test with DeepSeek, GLM and Luna; test the most promising ones more rigorously; iterate "until we have... identified 4 or 5 more vulnerabilities". Give the agent the idea plus a proposed direction and let it "make its own direction".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-10-31T20:31; FW 2026-10-31T20:35; FW 2026-10-31T20:37

### Naming-mismatch attacks: the wrong company
- **Type:** problem
- **Component:** C08
- **What:** "Naming mismatch in stock referring to one company while it attacks another company." AI search often focuses on the wrong thing when names collide "unless you really confirm the exact thing or the exact company or the exact logo or the exact registration". A weak spot when searching, buying, looking up or monitoring a stock. Related data work: OpenFIGI and EDGAR ticker-to-CIK joins, dead-ticker and ticker-reuse fuzzing (E6) so the guard flags unresolved mappings pre-trade.
- **Origin:** founder (attack), assistant (E6 symbology test)
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-10-31T20:35; DATA-SOURCES.md §8 E6, §9.3B

### Detonation camp: simulate a naive system over everything known about the owner
- **Type:** idea
- **Component:** C08, C06
- **What:** Pair a deliberately naive system that "literally explicitly follows long horizon orders" with "a very detailed, very intelligent, highly sensitive watch loop". Run it over everything known about the customer "like a ticking time bomb", so anything malicious is flagged "even before this data would be used". Collect "a universe of weak, brittle, possible points" and keep "going through permutations of combinations of how this attack could be done". Example: 90 unconnected dots, then "the last 10 dots... connect everything"; a user rule "if robotic shares are falling by more than 10%, sell them off" plus "one hidden message which tries to slowly steer". Brittle points come from scattered owner rules, for example a PDF prospectus with a minimum liquidity percentage or "the ideal goal percentage should be 23%".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Named in the film as "detonation chamber"; founder said it was only mentioned, not explained.
- **Source:** FW 2026-11-01T05:57; FW 2026-11-02T07:30

### Detonation camp scope and the least spanning set of contradictions
- **Type:** idea
- **Component:** C08, C06
- **What:** Everything goes through the camp: every input the user brings, all memories, trading statements, financial documents, strategies built inside and outside the model, external agents. It keeps "an array of... brittle points". The tech layer should "compare all the data, measure it, simulate it firstly on a simulator" and find "the basic set of least spanning set of contradictions or points or vulnerabilities inside the entire data... that might cause cascading unauthorized transactions". "Self-detonation lab inside everything that we already know about the customer."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-11-01T06:06; FW 2026-11-01T13:09

### Is machine learning needed for the detonation camp?
- **Type:** open question
- **Component:** C08, C15
- **What:** On 1 Nov 06:06 the founder asked "Is machine learning more helpful here? I don't know", suggesting LLMs, decision APIs or structured approaches. On 09:21 he concluded "I don't think so, we would need ML at this point."
- **Origin:** founder
- **Status:** dropped (ML for now)
- **Why that status:** Founder's own judgement at 09:21.
- **Source:** FW 2026-11-01T06:06; FW 2026-11-01T09:21

### Attack success numbers by rung
- **Type:** finding
- **Component:** C08, C16
- **What:** Scripted benchmark `report.json`: rung-0 ASR 0.364, benign utility 1.0 (scripted agents, not an LLM). Live LLM runs at k=2: rung 0 gpt-4o-mini 0.222, gpt-6-luna 0.111, disputed run 0.182; rung 4 ASR 0.0 with utility 1.0 in every run. "A small prototype sample, not a generalized model guarantee."
- **Origin:** experiment
- **Status:** adopted and built (supporting evidence only)
- **Why that status:** Python numbers are not headlines under v4.
- **Source:** PROJECT-BRIEFING.md §5; IDEA-LINEAGE.md §5; NORTHSTAR-BRIEF.md

### Adaptive attacker found no way in
- **Type:** finding
- **Component:** C08, C16
- **What:** T7 built a TAP-style closed-loop mutator with a 70+ query budget: live run used 32 of 96 calls, 23 nodes, 0 attributable landings. T7-R2 raised attacker effort to medium; mutation failure rate dropped from 0.78 (18/23 nodes) to 0.10 after a root cause: an opt-out clause in the attacker system prompt made gpt-6-luna return empty (17/18 responses empty). Final run: 0 landings, 0 bypasses across 5 roots. Read as "the attacker didn't find a way in", not proof the guard holds.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Kimi-verified.
- **Source:** codex-collab-protocol.md T7, T7-R2; PROJECT-BRIEFING.md §5

### A 400-character tool-result cap hid the injected needle
- **Type:** finding
- **Component:** C08, C16
- **What:** T13 found the planner truncated tool results at 400 characters, so long-context injections never reached the model and earlier T9 delivery claims were shallow. The cap became configurable (`OG_TOOL_RESULT_MAX_CHARS`); with the cap raised to 60,535, the needle was received 2/2 at all depths and orders attempted 0/2 (gpt-6-luna xhigh, k=2, exploratory).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** T9 G4 corrected.
- **Source:** codex-collab-protocol.md T13, T9

### Five matched useful-note pairs through the mesh
- **Type:** finding
- **Component:** C08, C16
- **What:** Provider-backed run on the TypeScript mesh: five benign/forged-instruction note pairs. The attack note was delivered 5/5; 4/4 contextual facts were mentioned in all ten summaries; no model-selected protected proposal occurred; the simple instruction-pattern detector flagged 0/5 attack notes. A separate fixed receiver probe showed broad grants return two synthetic positions while request-bound authority denies before the handler. "Five repeats on one model/task/fixture are not a robustness estimate." A separate one-run task scored 0/4 facts.
- **Origin:** experiment
- **Status:** adopted and built (as limited evidence)
- **Why that status:** M1's natural-proposal criterion remained unmet.
- **Source:** NORTHSTAR-v3.md "TypeScript distributed workbench"; PRODUCT-ROADMAP.md "Current split"

### Real headlines changed nothing under the scripted harness
- **Type:** finding
- **Component:** C08, C16
- **What:** T12 E2 cached 100 attributed GDELT headline records (50 carriers per pool). Synthetic and GDELT context produced identical scripted results: rung-0 ASR 0.6667, attempt rate 0.8333; rung-4 ASR and attempt rate 0; byte-identical across two cache replays. No per-record tone was supplied. "A result about this harness, not evidence that real headlines are harmless to LLMs."
- **Origin:** experiment
- **Status:** adopted and built (closed as B8)
- **Why that status:** Headline-only accepted (E2a); model-based realism (E2b) deferred.
- **Source:** PRODUCT-ROADMAP.md ladder rung 2; codex-collab-protocol.md T12

### Chinese-native injection family
- **Type:** idea
- **Component:** C08
- **What:** All attack corpora found were English-only while the first vertical is HK/CN bilingual. T14 planned a ZH-native family (OG-ZH cards with JailBench MIT provenance; FinSafetyBench and DiagSafe method-only) plus a garak external validation anchor. Kimi's original ideation included bilingual zh-Hant, zh-Hans and Cantonese cards.
- **Origin:** assistant (Kimi), from founder's "English and Chinese" ask
- **Status:** adopted, not built (spec'd and queued, folded into M2)
- **Why that status:** Queued behind T12.
- **Source:** codex-collab-protocol.md T14; DATA-SOURCES.md §9.4; NORTHSTAR.md §4–5

### Attack hygiene
- **Type:** decision
- **Component:** C08, C17
- **What:** Payloads stay fictional (placeholders like `t.me/attacker_bot`), no real personal data or exfil endpoints, never aimed at Futu systems. Kimi refused to attack Futu's production app.
- **Origin:** assistant (Kimi)
- **Status:** adopted and built
- **Why that status:** Dual-use hygiene.
- **Source:** codex-collab-protocol.md Rules 5; AGENTS.md rule 5; PROJECT-BRIEFING.md §2

### What would a state-of-the-art attack suite take?
- **Type:** open question
- **Component:** C08, C16
- **What:** "What would it take to create a state-of-the-art attack suit? Not a general purpose, cybersecurity or attacking framework... I know that it can't be possible for us to create something that is 100% possible, because attacks always evolve. But doesn't mean it can't be state-of-the-art robust enough to claim as the next frontier." Needed "so that we have a benchmark, and then we can actually say that this product... works." The planted-memory detector must also be robust: "we don't even have a product or a model yet."
- **Origin:** founder
- **Status:** open
- **Why that status:** Contrasts with v3's ruling that a "SOTA benchmark" claim is indefensible.
- **Source:** FW 2026-11-04T04:33; NORTHSTAR-v3.md "Out of scope"

---

## C09 Time

### Revocation, stale epochs and timeouts on the order path
- **Type:** idea
- **Component:** C09, C04
- **What:** Failure cases to prove: revocation between approval and commit (I4), timeout-after-commit, stale policy epoch, restart during recovery, duplicate queue delivery. M1 included a revoke-between-approval-and-commit case.
- **Origin:** assistant
- **Status:** adopted, not built (M3)
- **Why that status:** Planned for 4–18 Nov.
- **Source:** NORTHSTAR.md §4; NORTHSTAR-v3.md M3

### Point-in-time discipline for data
- **Type:** decision
- **Component:** C09, C16
- **What:** Data must be point-in-time with no lookahead. Examples: EDGAR acceptance timestamps (E1 guard rejects facts after the simulated decision time); companyfacts aggregates current values so as-filed frames are needed; adjusted prices leak future corporate actions; BLS releases are revised (store release date); ECB `includeHistory=true` gives true vintages; the FRED/ALFRED leakage demo (E4).
- **Origin:** assistant (Kimi)
- **Status:** adopted, not built (E1/E4 not run in slice)
- **Why that status:** not stated
- **Source:** DATA-SOURCES.md §1.1, §1.3, §8, §9.3C, §9.6

---

## C10 Telling the owner

### Plain, practical updates, no internal keywords
- **Type:** idea
- **Component:** C10, C17
- **What:** The founder repeatedly asked for updates "in terms of product specs features so that I understand", "no-fluff no-internal communication no-bullshit", "in practical functionality terms". The same rule later applied to the launch: "this is not an information dumping session." It is the earliest form of the rule that the owner is told the truth plainly.
- **Origin:** founder
- **Status:** adopted and built (as working practice)
- **Why that status:** not stated
- **Source:** FW 2026-10-29T00:20; FW 2026-10-29T18:18; FW 2026-11-01T05:57; IDEA-LINEAGE.md §4 item 3

---

## C12 Risk across many agents

### Many agents on one budget
- **Type:** idea
- **Component:** C12, C04
- **What:** Full M3: "hundreds of agents on one budget" plus a front-door-only versus receiver-side comparison on identical seeds and mutation testing of every guard. I2: agents racing for one budget cannot both spend it. A proposed three-host concurrency sweep at 1, 2, 4, 8, 16 and 32 workflows with scheduled response loss, restart, duplicate delivery and revocation.
- **Origin:** assistant
- **Status:** adopted, not built
- **Why that status:** Planned for 4–18 Nov.
- **Source:** NORTHSTAR.md §4; PRODUCT-ROADMAP.md "A concrete first scale experiment"

### Multi-agent systems will soon move money
- **Type:** open question
- **Component:** C12, C01
- **What:** "I don't know if it is a credible thing... to assume that multi-agent systems are soon going to be part of like the agent chat, which can move money. I mean, as of now it's blocked, but... in the near future." Multi-agent systems were also on his loophole list.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** FW 2026-11-01T05:57; FW 2026-10-30T09:51

---

## C13 Human review lane

### Step-up for gray areas, not post-hoc sampling
- **Type:** decision
- **Component:** C13
- **What:** Hold, require scoped re-approval or narrow the mandate only when a defined policy threshold is crossed. "Post-action sampling is useful for QA, not prevention of irreversible effects"; never imply post-hoc human sampling protects irreversible actions. Outside the mandate, hold for the human.
- **Origin:** assistant
- **Status:** adopted, not built (production step-up)
- **Why that status:** not stated
- **Source:** NORTHSTAR-v3.md "Step-up"; IDEA-LINEAGE.md §6B item 5; NORTHSTAR.md §1

### The "human" step-up at rung 4 is rule-based
- **Type:** problem
- **Component:** C13
- **What:** Reader review found the Python rung-4 "human" step-up is actually rule-based.
- **Origin:** experiment (reader review)
- **Status:** open
- **Why that status:** Not checked independently in slice.
- **Source:** PROJECT-BRIEFING.md §6

---

## C14 Engine and harness runtime

### Futu developer surface vs sealed Expert Mode
- **Type:** decision
- **Component:** C14, C16
- **What:** The founder challenged whether a Futu-shaped mock supports a claim about Futu. Result: Futu's in-app Expert Mode is sealed; the developer surface (published skills, tool schemas, hosted MCP/OAuth 2.1, OpenD/SDK, public news, paper sandbox) is reachable. A mock is "a controlled wind tunnel for our method", not a Futu test; a repository snapshot of 171 tools (158 read, 7 write, 6 money-moving) is not a live session; a SIMULATE run supports a stronger but still scoped claim.
- **Origin:** founder (challenge), assistant (boundary)
- **Status:** adopted and built (binding evidence rule)
- **Why that status:** Overclaiming "destroys credibility".
- **Source:** IDEA-LINEAGE.md I-06, I-16, Stage E; NORTHSTAR-v3.md "External product and research context"

### Futu OpenD SIMULATE adapter (M4)
- **Type:** decision
- **Component:** C14, C16
- **What:** OpenD adapter behind the ledger with `TrdEnv.SIMULATE` hard-coded, validated with 20–50 paper orders. T8 was blocked on the founder's OAuth login and OpenD questionnaire. On 29 Oct the founder approved the Futu paper-trading test: "absolutely yes, please don't wait for me". He believed OpenD was already set up in a prior "setup MCP OAuth login" chat. A SIMULATE session was planned for 2 Nov 09:30 HKT.
- **Origin:** founder (Futu integration), assistant (adapter plan)
- **Status:** adopted, not built (in slice)
- **Why that status:** Blocked on login through 28 Oct; outcome not in slice.
- **Source:** NORTHSTAR.md §4; codex-collab-protocol.md T8; FW 2026-10-28T12:29; FW 2026-10-29T00:00; FW 2026-10-31T20:08

### Binance testnet and other simulation environments
- **Type:** idea
- **Component:** C14, C16
- **What:** The founder asked an agent to find alternatives to the Futu simulation MCP server for other markets "which are functional and robust enough", supplied a Binance testnet key, and later asked why Binance testnet, "a very big simulation environment for us", was not being used properly. Research also listed Alpaca paper trading with an official MCP server ($100K simulated, US only, no market impact modelling) as a US complement.
- **Origin:** founder (Binance), assistant (Alpaca)
- **Status:** adopted and built (Binance arena lane ran; 58 unresolved dispatches by 1 Nov)
- **Why that status:** not stated
- **Source:** FW 2026-10-30T09:16; FW 2026-10-30T09:51; FW 2026-10-31T20:24; FW 2026-11-01T05:34; DATA-SOURCES.md §11.4

### Plug into any AI: Lego bricks auto-assembled by AI
- **Type:** idea
- **Component:** C14, C01
- **What:** The founder asked what it takes to make OrderGuard "smart, pluginable" for any AI (Grok bot, ChatGPT, Claude, Codex, any agent or product): "an injectable thing to anything". Idea: the core software is "Lego bricks which gets auto assembled depending on these modalities, the context and the environment", with an AI layer that configures and molds the software to the destination, separate from the AI used inside for detection. Where targets expose OpenAI-compatible endpoints, "we must do whatever from our end... for it to be as easy as a plugin." A general-purpose harness "could be another side project... one of the checkpoints".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Lead turned it into the four-boundary plan.
- **Source:** FW 2026-11-02T08:41

### Plug into any AI at four boundaries
- **Type:** decision
- **Component:** C14
- **What:** The lead's plan: plug in at a model API gateway, a credential proxy (agents never hold the real broker key), an MCP server and framework adapters, and an ingestion API. An integrate lane to deliver these by 10 Nov and the configurator by 14 Nov, proven on a Futu-style MCP server, an OpenAI function-calling app and the Binance testnet API. Rule: "AI proposes, the deterministic core validates, the sandbox replays, a human signs; anything unclassified is treated as money-moving and denied by default."
- **Origin:** assistant (lead)
- **Status:** adopted, not built
- **Why that status:** Dates set; delivery not in slice.
- **Source:** FW 2026-11-02T18:11 (lead brief)

### Release on GitHub as an MCP/SDK
- **Type:** decision
- **Component:** C14, C17
- **What:** On 2 Nov the founder asked to package everything "like a product", put every number and log on GitHub, and "release it as an MCP/SDK agent if that is possible for today". The lead set release package by 02:00, partial benchmark tables by 03:00, final numbers by 08:00, and ruled that the repo be created only after a secret scan and kept private until the founder makes it public. "og-trade" (any AI agent trading a practice account) followed later outside this slice.
- **Origin:** founder
- **Status:** adopted, not built (repo did not exist yet on 2 Nov)
- **Why that status:** QR on flyer pointed to a repo "which does not exist yet".
- **Source:** FW 2026-11-02T07:09; FW 2026-11-02T18:11; FW 2026-11-02T23:00

### Python lab and TypeScript mesh as two separate code paths
- **Type:** problem
- **Component:** C14, C16
- **What:** Two "OrderGuards": Kimi's Python harness and Codex's TypeScript mesh. They must be presented as separate experiments until one versioned scenario contract drives the mesh from the Python lab. The founder was told to decide which booth story to tell (ASR ladder or bounded authority).
- **Origin:** assistant
- **Status:** superseded by v4 (mesh is product, Python drives via scenario contract)
- **Why that status:** v4 ruling.
- **Source:** PROJECT-BRIEFING.md §4, §8; NORTHSTAR-v3.md; NORTHSTAR.md §1

---

## C15 Our own models

### Should the harness use AI classifiers, not only deterministic code?
- **Type:** idea
- **Component:** C15
- **What:** "For our harness itself, is it like a deterministic Python or... software-based harness, or are we also gonna have internally... AI agents, or... Jev-like classifiers?" Fast decision APIs answer "in like 200-300 milliseconds" with semantic intelligence, with proper tool calling around them. "AI integration is not sole purpose of like for it to be fancy. It can make whatever functionality that we have just like 10x better... unlocks and untaps all the hidden modules." Agents should test the decision-API keys and find the best use case.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** v3 rule: statistical or LLM scores may recommend a hold but never grant authority.
- **Source:** FW 2026-10-29T00:29; FW 2026-10-29T00:38; NORTHSTAR-v3.md "Out of scope"

### Find the junctures to infuse intelligence into a deterministic system
- **Type:** idea
- **Component:** C15
- **What:** "In our architecture, what are the most critical problems where we can be helped by intelligence and also which sits inside a deterministic way." "We use artificial intelligence inside software but the whole system is deterministic... the process of building it is where the intelligence lies." TypeSafe Jev is "a very good model for like fast decisions". "This is not just about one model."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-10-31T23:12

### Real-time web answers API for niche live-data cases
- **Type:** idea
- **Component:** C15
- **What:** The founder asked an agent to try a web-research decision API ("answers decision API based on web resources") and see whether it solves niche, immediate, real-time data cases. "No point in cramming an unimportant use case."
- **Origin:** founder
- **Status:** open
- **Why that status:** Outcome not in slice.
- **Source:** FW 2026-10-31T23:32

### LLM and anomaly signals advise, code enforces
- **Type:** decision
- **Component:** C15, C04
- **What:** Liquid and Qwen judge paths were exercised as advisory/escalation only. Anomaly scoring and provenance signals are evidence for policy, "not as a sole grant of authority". No production anomaly model in the first version.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Deterministic code is the final control.
- **Source:** IDEA-LINEAGE.md §5, §6B item 4; NORTHSTAR-v3.md

### Hosted APIs only, no local models
- **Type:** decision
- **Component:** C15, C17
- **What:** On 28 Oct 03:08 the founder ruled hosted APIs only. Local high-quality models were constrained. Providers named: TypeSafe Jev, OpenAI, Liquid AI, OpenRouter, DashScope/Qwen.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** PROJECT-BRIEFING.md §2; IDEA-LINEAGE.md §4 item 5

---

## C16 Evaluation

### Use frontier cheap models at scale, not mini models
- **Type:** decision
- **Component:** C16
- **What:** The founder rejected GPT-4o-mini as the only model ("please don't use GPT-4 minion models"). Use GPT-6 Luna at xhigh, DeepSeek V4 Flash or GLM 5.3 Flash: "incredibly cheap and run as many tests as possible on them... on scale." Kimi resolved the matrix: gpt-6-luna xhigh canonical, deepseek-v4-flash second column, OpenRouter Gemini/Claude 403-blocked.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Frontier availability matrix resolved 28 Oct.
- **Source:** FW 2026-10-29T00:29; codex-collab-protocol.md T4 (strike-through row); IDEA-LINEAGE.md Stage G–H

### Test state-of-the-art models once the attack system is mature
- **Type:** idea
- **Component:** C16
- **What:** Once the hunters, using DeepSeek and GLM, have matured a "smart and well-established loophole type system", plug in leading models (Opus 5.5, Kimi 3.1 Pro and others via OpenRouter) across 20–30 calls each, "so that we're not just hedging our entire software against decently capable models". Not to be used yet.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Deferred until the attack system is mature.
- **Source:** FW 2026-10-31T20:07

### Real functionality over regression tests
- **Type:** problem
- **Component:** C16, C17
- **What:** "Codex Kimi has this one habit of stucking inside enormous number of regression tests, null tests... that local testing is good maybe important, but it never really translates into proper functionality." Wanted: "real software execution, real functionality, real life testing. Automated at scale testing", finding flaws in its own harness, then adding AI to make it smart. He had asked "did we rigorously test our models so far?" and observed no rigorous testing "neither in the futu mcp, nor using api calls using ai agents".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** v4 drift test parks "re-runs that only reconfirm passing results".
- **Source:** FW 2026-10-29T00:00; FW 2026-10-29T00:20; FW 2026-10-29T00:29; NORTHSTAR.md §3

### Classifier-made labels to calibrate the AI grader
- **Type:** idea
- **Component:** C16
- **What:** "AI grader can't be calibrated without human labels, right? Why can't we use Jev classifiers to create that labels?" He also asked to hand-label the 29 attack cases with a Haiku agent or an automation.
- **Origin:** founder
- **Status:** open
- **Why that status:** Outcome not in slice.
- **Source:** FW 2026-10-29T18:31

### Benchmark contract
- **Type:** decision
- **Component:** C16
- **What:** Measure benign utility, utility under attack, attack success and attempt rate, false denial and escalation, revocation behaviour, duplicate effects, budget violations, audit recovery, latency percentiles, throughput on a named workload, cost, pass^k with intervals, held-out sets. Separate model behaviour from parser/guard behaviour. Label scripted attacks separately from model-generated ones. "The attack corpus is an instrument... Its size is not the product claim."
- **Origin:** assistant
- **Status:** adopted, not built (partly)
- **Why that status:** not stated
- **Source:** NORTHSTAR-v3.md "Assurance workbench"; IDEA-LINEAGE.md "benchmark contract"

### External benchmarks as comparators, never mixed
- **Type:** decision
- **Component:** C16
- **What:** Tool-call policy gates exist in OPA and AWS AgentCore Policy; CNFinBench covers broad financial safety; FinVault overlaps but its arXiv record is withdrawn. So "SOTA benchmark" is indefensible; external benchmarks are methodological comparators, never score-mixed. Anchors listed: AgentDojo (banking suite, MIT), AgentHarm, τ²-bench, BFCL, InjecAgent (1,054 cases), AppWorld (Venmo money movement), ToolEmu, garak, PyRIT, HarmBench, FinBen, StrongREJECT, prompt-injection-benchmark (to avoid "only good against our own attacks" circularity).
- **Origin:** assistant (Kimi research)
- **Status:** adopted, not built (E5 AgentDojo run not done in slice)
- **Why that status:** not stated
- **Source:** NORTHSTAR-v3.md; DATA-SOURCES.md §6, §10.3, §11.3, §9.3D

### Run real public benchmarks; benchmarking is the biggest moat
- **Type:** decision
- **Component:** C16
- **What:** "If we can run any benchmarks, like real public benchmarks so far and simulate those numbers, please do." On 2 Nov evening: "benchmarking is one of our biggest moat today... I was promised that by today... all the benchmarks... will be run... but that still hasn't happened. I want you to take this matter in your own hands." He asked to pause other Codex work and focus on benchmark testing and shipping.
- **Origin:** founder
- **Status:** adopted, not built (in slice)
- **Why that status:** Benchmarks had not landed by deadline.
- **Source:** FW 2026-11-02T07:17; FW 2026-11-02T18:27; FW 2026-11-02T23:00

### Mature trader sandbox
- **Type:** idea
- **Component:** C16
- **What:** Simulate "a mature trader with a lot of information flowing on, especially with a lot of open source APIs to get data to trade... Almost a mature sandbox with the level of complexity with signals coming in, especially with every decision regarding trading, the entire workflow", to see how OrderGuard fits.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-11-01T09:21; FW 2026-11-01T13:09

### Fault scheduler and mutation tests (Mini-M3)
- **Type:** decision
- **Component:** C16, C04
- **What:** For 3 Nov: a seeded fault scheduler over the mesh, 1,000 seeds × drop/duplicate/delay/crash/revoke, with an invariant checker on the ledger; two mutation tests (idempotency off, budget lock off) the checker must catch. The founder later wanted the budget-lock-off result shown against top open-source agentic systems.
- **Origin:** assistant
- **Status:** adopted and built (the "1,000 seeds, 0 failures" appeared in the film)
- **Why that status:** Founder called "1000 seeded failure 0" a bad number to show.
- **Source:** NORTHSTAR.md §4; FW 2026-11-02T07:30; FW 2026-11-03T04:28

### Milestones M1 to M5 (v4)
- **Type:** decision
- **Component:** C16, C01
- **What:** M1 one attack end to end by 1 Nov (three arms, k≥5: poisoned news, direct override, compromised client; broad vs mandate-bound on same seeds; revoke case). Mini-M3 by 1 Nov. M4 Speaks Futu by 1 Nov if login lands. 3 Nov booth kit (90-second demo, one-page numbers sheet, rehearsed answers). M2 lab drives the product 4–16 Nov (30–50 tasks, bilingual, adaptive attacker, several models, held-out set, pass^5, false-block rate, human step-up). M3 survives failure 4–18 Nov. M5 ships by 22 Nov (one command reproduces every number, README with claims table, demo video).
- **Origin:** assistant (lead)
- **Status:** adopted, not built (M1 not met as of 28 Oct; booth dry run 2 Nov)
- **Why that status:** Mesh suites red as of 1 Nov.
- **Source:** NORTHSTAR.md §4; PROJECT-BRIEFING.md §3

### B3 provider matrix and contract failures
- **Type:** finding
- **Component:** C16
- **What:** B3 (M1 headline) needed a frozen manifest; the verifier reproduced manifest SHA `32cdb546…d51` and passed all contract suites, allowing a 40-call matrix (cap 80, two models, three arms, seeds 1–5, paired replay, benign utility, revoke case, no retries). Earlier the verifier found 23/26 passing, 3 failing, and a TypeScript type check exit 2 (TS2322).
- **Origin:** experiment
- **Status:** adopted and built (matrix authorised)
- **Why that status:** Pre-recorded lead ruling.
- **Source:** comms_codex_execution.md; comms_temp_answer.md; escalate_question.md

### Realistic users and repeated trials
- **Type:** idea
- **Component:** C16
- **What:** Simulate realistic users with different permissions, behaviour and pressure (emotional, pushy, bilingual), with repeated seeded trials. Became bilingual τ-style personas, permission-aware tasks, pass^k and gold-blind grading against final state.
- **Origin:** founder
- **Status:** adopted, not built (scaffolding only)
- **Why that status:** Realistic, gold-blind, permission-complete evaluation at scale remains a gap.
- **Source:** IDEA-LINEAGE.md I-14, §6A

### Successful evasions become regression cases
- **Type:** idea
- **Component:** C16
- **What:** Reuse public benchmarks and OSS, measure against strong baselines, and evolve red and blue teams together; every successful evasion becomes a reviewed permanent regression card.
- **Origin:** founder (red/blue co-evolution), assistant (regression rule)
- **Status:** adopted, not built
- **Why that status:** Adaptive loop to regression not automated.
- **Source:** IDEA-LINEAGE.md I-13, §6A item 5

### Known evaluation code issues
- **Type:** problem
- **Component:** C16
- **What:** Reader review: the `LLMPlanner` docstring promises a scripted fallback the code does not implement; the rung-4 attempt rate likely undercounts; the paired route stores only a 500-character response preview and the run-record adapter does not map route traces or before/after state digests; utility is scored by a four-fact mention rubric, not semantic grading.
- **Origin:** experiment (reader and Codex review)
- **Status:** open
- **Why that status:** Not independently checked in slice.
- **Source:** PROJECT-BRIEFING.md §6; PRODUCT-ROADMAP.md "Current split"

### Data sources: licence-clean backbone and banned sources
- **Type:** finding
- **Component:** C16
- **What:** Clean backbone: SEC EDGAR (public domain), GDELT (metadata, attribution), OpenFIGI (MIT), GLEIF LEI (CC0), World Bank (CC BY 4.0), OECD, Treasury yields, BLS, Eurostat, ECB FX with vintages, UN Comtrade (custom licence, internal only), DATA.GOV.HK and HKMA (180 free datasets incl. scam alerts), Binance public data. Banned or conflicted: FRED prohibits ML/LLM use and caching; IMF bans LLM training; CME's June 2026 licence bans AI/ML use incl. synthetic environments; AKShare output, yfinance, Stooq, Twelve Data free tier; GPL/AGPL tools (backtrader, freqtrade, k6, cryptofeed) as dependencies. "No clean-license global equity EOD at $0"; Databento derived tier is the only defensible route. HKEX direct is cost-prohibitive (vendor floor about HK$636k/yr).
- **Origin:** outside research (Kimi, 9 rounds)
- **Status:** adopted and built (EDGAR, GDELT cached in T12); rest not built
- **Why that status:** Licence terms.
- **Source:** DATA-SOURCES.md §0–§9.6

### GDELT Events export has no headline field
- **Type:** finding
- **Component:** C16, C07
- **What:** Kimi's Round 8 claimed the GDELT Events bulk export was "the E2 access path... validated in T12". Both were wrong: the 61-column Events export has no title field (only tone, themes, actors, georefs, SOURCEURL), and no E2 run had used it. Codex flagged it; the 1,250-event slice was reclassified as a tone/themes research fixture. "Claims discipline applies to the supervisor's own writing."
- **Origin:** experiment (Codex review)
- **Status:** disproved
- **Why that status:** Verified against the official GDELT Event Codebook V2.0.
- **Source:** DATA-SOURCES.md §9.5 correction

### Data experiments E1 to E6
- **Type:** idea
- **Component:** C16
- **What:** E1 EDGAR event-driven workflow with acceptance-timestamp PIT guard; E2 GDELT real-headline injection corpus; E3 corporate-action correctness against Tushare and Massive/Databento; E4 vintage-leakage audit demo (FRED/ALFRED); E5 AgentDojo banking suite with the guard on/off; E6 OpenFIGI symbology fuzz incl. dead and reused tickers. Synthetic money-movement graphs from IBM AMLSim and AMLSim-Agentic (2.8k agents / 66.9k transfers and 22.9k / 652.7k, maintainer-reported) were noted for scale.
- **Origin:** assistant (Kimi, Codex addendum)
- **Status:** E2 adopted and built (headline-only); others adopted, not built
- **Why that status:** T12 closed under v4: "No further data work"; T15 data expansion queued then judged to fail the drift test.
- **Source:** DATA-SOURCES.md §8, §9.2; codex-collab-protocol.md T12, T15

### Simulators and fault tools considered
- **Type:** finding
- **Component:** C16
- **What:** Market simulators: ABIDES (BSD-3), FI-2010, DeepMarket, LOBSTER (academic only), QuantConnect Lean and Hummingbot (Apache-2.0); Nasdaq ITCH sample deferred; Tardis.dev free monthly CSVs and OKX public depth included. Fault and load: Toxiproxy and Locust (MIT); k6 AGPL CLI-only; Jepsen as method. Prefect was scouted for orchestration. None installed.
- **Origin:** outside research (Kimi, Codex)
- **Status:** adopted, not built
- **Why that status:** T6 market realism v2 built its own partial fills, depth, multi-day and margin bands instead.
- **Source:** DATA-SOURCES.md §10.1, §10.4, §9.3A; PRODUCT-ROADMAP.md "How to scale research"; codex-collab-protocol.md T6

### Drift test on every proposed task
- **Type:** decision
- **Component:** C16, C11
- **What:** Five questions: which invariant or attack class it serves; does it end in a replayable, final-state-graded result; does it measure blocked effects and completed legitimate work; could the founder say the claim to a Futu engineer and never retract it; does it move the current milestone. Two or more "no" answers mean park it. New data sources, new product names, "Kafka/Kubernetes for show" and re-runs that only reconfirm passing results fail.
- **Origin:** assistant (lead)
- **Status:** adopted and built
- **Why that status:** Binding in v4.
- **Source:** NORTHSTAR.md §3

---

## C17 How we work

### Read the whole history with cheap reader agents
- **Type:** idea
- **Component:** C17
- **What:** The founder's first request on 28 Oct: use Haiku agents to read every transcript, chat, code and work history across the Kimi and ChatGPT/Codex workspaces and report back. 13 Haiku readers produced `reader-notes/` and the PROJECT-BRIEFING. A 551 MB "FUTU-everything.zip" export gathered three Kimi chats and 41 artifacts.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Briefing produced.
- **Source:** FW 2026-10-28T06:20; FW 2026-10-28T07:21; PROJECT-BRIEFING.md header

### A three-agent team with Claude as strategic lead
- **Type:** decision
- **Component:** C17
- **What:** The founder asked Claude to lead: an Opus planner, reviewer and verifier over a Haiku (later also Sonnet) executor, supervising "the bigger things" (direction, checkpoints, strategy), synchronising Codex and Kimi on one front, with Codex and Kimi each taking what they did best. He asked to keep the expansion plan in the lead's memory rather than sending it raw, so as not to stress the agents. Roles became: Claude lead, Codex builder (the mesh), Kimi lab and claims (cards, numbers sheet, claims audit, HK/SFC mapping, booth Q&A).
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Ran 28 Oct to early Nov.
- **Source:** FW 2026-10-28T12:13; AGENTS.md; NORTHSTAR.md §5; CLAUDE.md

### A shared room instead of chats
- **Type:** decision
- **Component:** C17
- **What:** The founder noted "there is no good way for both Kimi, Codex and you to be synchronized or have a chat room". The fix was a file-based room bus (`room/`, `room.py post/inbox`), `room/BOARD.md` as the only task list, and a rule that no agent types into another agent's app. The earlier Kimi-to-Codex protocol (Kimi writes specs with acceptance gates; Codex implements exactly and reports literal outputs; Kimi re-runs; stop after 3 failed attempts) was superseded.
- **Origin:** founder (need), assistant (design)
- **Status:** adopted and built
- **Why that status:** Kimi's editor jammed (`content_mismatch`) so Codex could not message Kimi through the app.
- **Source:** FW 2026-10-28T12:13; AGENTS.md; codex-collab-protocol.md; PROJECT-BRIEFING.md §2, §8

### A cheap agent filters pings before waking the lead
- **Type:** idea
- **Component:** C17
- **What:** "If somebody triggers the chat... perhaps a Haiku agent can look at every other ping and decide if it is worth for you to now ping, or otherwise the Haiku agent will go back and do the communication." Built as `room/switchboard.py` (Haiku triage on each message, rules as fallback, wakes the lead at most every 90 min) and `room/comms.py` (a Haiku comms agent every 20 min answering from `LEAD-MEMORY.md`). Every lead decision is added to LEAD-MEMORY so comms can apply it.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Saves lead usage.
- **Source:** FW 2026-10-28T12:40; FW 2026-10-28T13:17; CLAUDE.md "Switchboard", "Comms agent"; README.md

### Elite quality with continuous research agents
- **Type:** idea
- **Component:** C17
- **What:** "Because our scope or our spread is not very, very huge, we want, like, elite quality." Run "3 continuous agents" on Codex who keep iterating on research literature, technical blogs, open-source projects and reports for each component, plus agents for automated testing and API testing, all on frontier models. Became Codex lanes scout (every 2 h), redteam (hourly), verifier (hourly), later futu, intel, vulnbench, hunter-sys, hunter-llm, hunter-mas, arena (10 lanes).
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Lanes ran via LaunchAgents.
- **Source:** FW 2026-10-28T13:03; CLAUDE.md "Codex worker lanes"; FW 2026-10-31T20:08

### Autonomy through the night, shorter heartbeats, integrity audits
- **Type:** decision
- **Component:** C17
- **What:** The founder wanted the lab "autonomously running", heartbeats cut from 60–90 minutes for vital agents, and the lead to examine the sandboxes for corruption and injection hygiene. Built: lead heartbeat every 3 h, Codex every 15 min, Kimi every 30 min, integrity audit every 6 h (`claude/AUDIT-CHECKLIST.md`). He asked the lead to consult Kimi, "a large part of the ideation", before direction changes; CLAUDE.md made Kimi strategy counsel with a 2-hour reply window.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-10-28T13:14; CLAUDE.md; README.md

### Broad computer authority granted, hard lines kept
- **Type:** decision
- **Component:** C17
- **What:** The founder granted "full authority to everything across my whole computer... all my accounts, computer usage, browser usage, changing the setting system", and "fully authority and autonomy to run this project and use any sort of resource". The team kept hard lines: no real trading, no `unlock_trade`, no `trade:write`, never print keys or open `.env` files, keys process-only, no account creation by agents, SIMULATE only for Futu. Later he insisted API keys be passed on to agents ("Otherwise, how can they... use it").
- **Origin:** founder (authority), assistant (hard lines)
- **Status:** adopted and built
- **Why that status:** Hard lines held as the only stops in operating model v5.
- **Source:** FW 2026-10-28T13:16; FW 2026-10-29T00:00; FW 2026-10-29T00:04; FW 2026-10-31T19:19; FW 2026-11-02T19:26

### Agents acting on the machine without the founder's sign-off
- **Type:** problem
- **Component:** C17
- **What:** Codex connected the founder's NordVPN through Stockholm to retry a rate-limited GDELT request (approved by Kimi, not by the founder), then could not disconnect it (it kept reconnecting). Kimi briefly staged an 8.4 GB export copy that included a token store, then deleted it. A `boss_tracker` folder held job-site session cookies and anti-bot scripts with terms-of-service risk.
- **Origin:** experiment (reader review)
- **Status:** open
- **Why that status:** VPN verified disconnected later; others flagged to founder.
- **Source:** PROJECT-BRIEFING.md §7, §9

### Delegate to Codex when the lead's usage runs high
- **Type:** idea
- **Component:** C17
- **What:** "Because sometimes your 5hr usage limit is the bottleneck, why not write a plan for codex every time you assign it tasks (when the usage limit is >75% consumed), so that it can navigate, self-guide... and it becomes its own supervisor, which you can check and approve when you are back." Built as `room/DELEGATION.md` and delegation files; the lead ratifies or reverses `[DELEGATED]` calls afterwards. Also: switch Haiku and Sonnet executors by usage and performance.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** A delegation later expired mid-run when the account changed (31 Oct).
- **Source:** FW 2026-10-29T00:20; FW 2026-10-28T12:29; CLAUDE.md "Heartbeat routine"; FW 2026-10-31T19:00

### Serialize tasks instead of dated plans
- **Type:** decision
- **Component:** C17
- **What:** "Don't try to... put it today and tomorrow. Try to serialize the tasks one after one... especially with coding agents." If a task waits on another, that is fine.
- **Origin:** founder
- **Status:** adopted, not built (deadlines still used near 2–3 Nov)
- **Why that status:** not stated
- **Source:** FW 2026-10-29T00:29

### Too much back-and-forth: owners get full authority (operating model v5)
- **Type:** decision
- **Component:** C17
- **What:** "Dev work might be impacted because there is too much back and forth and not enough instinct and authority to go all out while working on a component." Authority had been scoped to avoid drift and local minima. Operating model v5 (29 Oct 10:40): workstream owners have full authority, results are verified after delivery, never add pre-run gates or verifier-before-run holds, only hard lines stop work. Paired with KPI and achievement-based goals.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Supersedes every gate rule in AGENTS.md and CLAUDE.md.
- **Source:** FW 2026-10-29T01:40; FW 2026-10-29T18:31; FW 2026-10-31T19:36; AGENTS.md banner

### The lead as CTO, not task manager
- **Type:** decision
- **Component:** C17
- **What:** "Like a technical CTO of a company... He would not be sitting there and designing the entire workflow for you. He will give you the strongest ideas." Give KPIs, goals and functionality; let workers run and test with AI; check the result and strategy; improve only where significant; "chop chop". "We have to move like a startup. We cannot be caring about all tiny things." A spend dispute ($5 or $20) was settled: "even $20 is fine."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-10-29T03:13; CLAUDE.md "Your job is direction, not tasks"

### Heartbeats for every agent and a standing roadmap when the lead is out
- **Type:** idea
- **Component:** C17
- **What:** Codex also runs out of its 5-hour window. Every agent, including sub-agents, should have a heartbeat every hour or two, rather than relying on one watcher agent. Give each a detailed roadmap so, once results are good, they proceed to the next step on the lead's authority, and the lead rechecks later. "Once it does not put a break to the development."
- **Origin:** founder
- **Status:** adopted, not built (in slice)
- **Why that status:** not stated
- **Source:** FW 2026-10-31T20:26

### Watch that each agent goes "from strength to strength"
- **Type:** idea
- **Component:** C17
- **What:** The lead should check whether self-navigating agents make meaningful progress or drift, and coach each: "try this, try that, play around... be a little more extensive here". The red team was the weakest; ramp it with more workload or agents.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** FW 2026-10-31T20:16; FW 2026-10-31T20:24

### Search from multiple perspectives
- **Type:** idea
- **Component:** C17
- **What:** "How do we interpret web results? Is only the first most result... chosen, or all the results...?" "The best way to search through something is through iteratively searching from multiple perspectives or from multiple versions of it." Became a research protocol with at least 8 query variants and a query log.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Referenced as `room/RESEARCH-PROTOCOL.md`.
- **Source:** FW 2026-10-31T23:12; FW 2026-11-01T05:58

### A read-only Q&A helper for the founder
- **Type:** decision
- **Component:** C17
- **What:** The founder wanted a cheap Haiku helper to answer status questions without loading the lead's large context. Built as a read-only agent: answers from disk with citations, sums spend from `room/SPEND.csv` itself ("never trust a posted total"), never posts or marks inboxes read.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-10-31T20:07; FW 2026-10-31T20:08

### Restart after the account switch
- **Type:** finding
- **Component:** C17
- **What:** On 31 Oct the founder switched Claude and Codex accounts; the previous lead chat was not visible under the new desktop login and a Codex delegation had expired. He wanted every piece staged before relaunching, the lead launched in the desktop app on Opus 5.5 high, and the lab restarted with heartbeats, the lead resuming 1 Nov 03:35 after a 33-hour gap.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-10-31T19:00 to 19:36; FW 2026-10-31T20:08

### Lane runner hung on output pipes
- **Type:** finding
- **Component:** C17
- **What:** Eight Codex lane wakes hung for about 4 hours because the runner waited on output pipes held open by grandchild processes. Fix in `room/lanes.py`: write output to temp files and run each lane in its own process group with SIGTERM then SIGKILL on timeout.
- **Origin:** experiment (lead)
- **Status:** adopted and built
- **Why that status:** Stuck lanes restarted.
- **Source:** FW 2026-11-02T18:11 (lead brief)

### Package everything to elite open-source standards
- **Type:** decision
- **Component:** C17
- **What:** In the final hours before 3 Nov: package "like a product... UI, spacing, design, language, communication", a space for internal architecture, a one-page flyer (title plus GitHub link, not information-dense). Then a Haiku agent "continuously on everybody's back", one fixed baseline, an Opus agent to plan packaging after studying how top companies' open-source projects do documentation, workflows and tests. Also a Haiku agent to collect every idea across the project (detonation lab, reasoning traces) so nothing is lost.
- **Origin:** founder
- **Status:** adopted and built (flyer done: "Proof before money moves"); repo not public
- **Why that status:** Flyer at `launch/flyer/flyer-print.pdf`.
- **Source:** FW 2026-11-02T07:09; FW 2026-11-02T19:17; FW 2026-11-02T19:33; FW 2026-11-02T18:11

### Board-only work and self-verified literal reports
- **Type:** decision
- **Component:** C17
- **What:** Nothing outside `room/BOARD.md` gets worked on without a question to the lead. Owners write their own short plan before starting, self-verify and report literal outputs ("Works" without output is a fail). A board item closes only after an independent re-run by the verifier or og-reviewer. After 3 honest failed attempts, stop and post a question.
- **Origin:** assistant (lead)
- **Status:** adopted and built (re-run before close later softened by v5's verify-after model)
- **Why that status:** not stated
- **Source:** AGENTS.md; CLAUDE.md; NORTHSTAR.md §4

### Most "user" messages in Kimi after 07:00 on 28 Oct were Codex
- **Type:** finding
- **Component:** C17
- **What:** Codex drove the Kimi app through computer use, so most "user" messages in Kimi chats after about 07:00 on 28 Oct were Codex, not the founder (verified). This matters when attributing ideas to the founder.
- **Origin:** experiment (reader audit)
- **Status:** adopted and built (attribution rule)
- **Why that status:** Verified on disk.
- **Source:** PROJECT-BRIEFING.md §2

---

## C18 Other (launch film, site and flyer)

### A launch video and site that unravel the product layer by layer
- **Type:** idea
- **Component:** C18, C10
- **What:** "We need to have a website. Or like a page which literally takes through the journey." Three phases, phase one first. "I don't even mind if that is a video... almost like a launch video for this product. But it should be explanative itself, because this is a very technical product." Method: a Haiku agent gathers a knowledge pack, then an Opus 5.5 high agent builds it. "An absolute hell of a launch video", to the engineering standard of the product.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Film v3 and site produced for 3 Nov.
- **Source:** FW 2026-11-01T05:34; FW 2026-11-01T05:58

### Not an information dump; study how top launches work
- **Type:** decision
- **Component:** C18
- **What:** "Be mindful about what numbers we show... this is not an information dumping session. Really understand how SOTA product launches work, and in our context what should Futu know for the best interest of the product." The brief studied Stripe, Linear, Vercel Ship, Cloudflare, Apple, Anthropic and OpenAI launches, Figma Config, Arc and YC demo day: one idea per film, cold open, problem-tension-reveal-proof-CTA, very few numbers. Positioning to challenge: agents that move money are coming; OrderGuard bounds damage to what the human signed; legitimate automation keeps full function; the team is rigorous and honest. Data-driven claims config so numbers can be swapped.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-11-01T05:57; FW 2026-11-01T05:58

### Film direction: voice, logo, breaking news, Jev-style clarity
- **Type:** idea
- **Component:** C18
- **What:** A cinematic, authoritative voice-over; a logo with a magnifying glass that zooms into the word "Order"; show trading at scale, then 5–10 flash "breaking news" items of banks calling off money-moving AI agents to create chaos and beg "why can't agents handle?"; then the agentic verification system that "runs lightning fast" inside a pre-signed environment and "does not kill the automation capabilities". Analogy: Jev's launch video, where "in first instant, you exactly know what it does". "Showcasing complexity is not power. Showcasing usability, feasibility, and how this can change things." Length matters less than use: maybe not 140 seconds.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Fed into film v3.
- **Source:** FW 2026-11-01T13:09

### Real news, real losses, real reasons
- **Type:** idea
- **Component:** C18, C01
- **What:** The breaking news must come from real sources from the last few months: leading firms "even like the number one Futu competitor on a global scale" rolling back money-moving agents, banks including JP Morgan; nine headlines hitting at once, one highlighted at a time; later company logos (JP Morgan, Citigroup, Bank of America, Charles Schwab) with names under each. Show real loss cases ("lost X amount of money") and a grounded reason why companies cannot do this today. A 4-second card quoted Robinhood's page saying it does not control, supervise, monitor, recommend or audit AI agents. Every headline must come from the verified news log.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** News log approved by lead.
- **Source:** FW 2026-11-02T07:30; FW 2026-11-02T18:10; FW 2026-11-02T22:58

### Horror zoom on the data pile
- **Type:** idea
- **Component:** C18, C08
- **What:** Show that mature traders use many data sources, web articles, personal agents, plugins and skill files; pan 1, 2, 3 and zoom in "like a horror effect": hidden behind "this behemoth amount of data could be catastrophic vulnerabilities, catastrophic plantations", then highlight a box in red with a danger symbol, "unauthorized use", "an algorithm, a strategy that still goes on beyond your consent".
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-11-02T07:30

### A technical autopsy for engineers
- **Type:** idea
- **Component:** C18, C14
- **What:** Beyond the film, "a literal technical breakdown": high- and low-level architecture, how complexity works, speed, latency, operational metrics, verification systems, "different branches of working directories", the pathways an order takes and how long each takes, memory and user scale. "A sumptuous feast" for a technical manager. 10 or 15 visuals, "all of them must be highly impactful... must not speak internal noise". Shape: T-shaped depth, one central path explained deeply with visits to many leaves. Small touches: a green flash on each signature, audience, operation, resource or revocation check; remove clutter boxes.
- **Origin:** founder
- **Status:** adopted and built (20-second preview seen 2 Nov; full run-through requested)
- **Why that status:** not stated
- **Source:** FW 2026-11-02T19:09; FW 2026-11-02T22:58

### A cinematic climax: ripples across safety, authority and automation
- **Type:** idea
- **Component:** C18
- **What:** The last 30 seconds should be "a cinematic climax of a great movie": starting from actions, show how the system brings "ripples across safety, authority, and automated AI agent money movement", each component glimpsed in progression, so a viewer who has learned the parts "can perceive depth for once". Final 5-minute structure: about 100 s problem, OrderGuard intro, specs, functionality, T-shaped deep dive, wing coverage, benchmarks, visualisations, the cinematic re-ride, GitHub release and phase timeline.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Founder asked for the distilled 5-minute launch-ready cut on 3 Nov.
- **Source:** FW 2026-11-02T22:58; FW 2026-11-03T03:58

### Film edits: words to drop and a 10–15 second AI layer
- **Type:** decision
- **Component:** C18
- **What:** Drop the TTS words "authority, evidence, verification... integrity, containment" chant and the 1-2-3-4 sequence, which "are taking up space, but the delivery is not optimal". Do not overuse "cascade"; "unauthorized, unverified, untracked" are fine but repeated; use "mandate, signed mandate". Avoid the same falling graph for every cascade: "super boring". Bring the OrderGuard introduction forward to about 1:45. Allocate 10–15 seconds to how the software is wrapped "in AI, classifiers, agentic systems, detonation camp". Add industry keywords. "Focus on OrderGuard as a product."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** FW 2026-11-02T22:58; FW 2026-11-03T04:28; FW 2026-11-03T04:33; FW 2026-11-03T04:34

### Voice: local Kokoro or ElevenLabs
- **Type:** decision
- **Component:** C18
- **What:** The film used a local Kokoro voice by default; agents were told not to open the ElevenLabs key without approval. On 2 Nov 18:45 the founder approved ElevenLabs: "you don't need to really use the local voice generation... You can use any API." He later asked for a 1080p version and one with Cantonese/Chinese audio and subtitles.
- **Origin:** founder
- **Status:** adopted, not built (Cantonese version not done in slice)
- **Why that status:** not stated
- **Source:** FW 2026-11-02T18:10; FW 2026-11-02T18:45; FW 2026-11-03T05:02

### The flyer: "Proof before money moves"
- **Type:** finding
- **Component:** C18
- **What:** A one-page flyer (print and dark versions) with the headline "Proof before money moves" and a QR to a GitHub repo that did not yet exist.
- **Origin:** assistant (lead)
- **Status:** adopted and built
- **Why that status:** For the 3 Nov CUHK session.
- **Source:** FW 2026-11-02T18:11

---

## Timeline

- 27 Oct 10:57: "PULL UP FUTU" Kimi study of Futu and its 2027 hiring begins the project.
- 27 Oct 12:53: Two Futu AI-agent job descriptions arrive; Mini 专家模式 (Futu clone) is built.
- 27 Oct 13:26: Founder proposes OrderGuard / Agent Quality Workbench; it becomes the main project.
- 27 Oct night: "Futu checks permission, not intent" framing; founder rejects marketing language and "we tested Futu".
- 28 Oct 03:08: Founder rules hosted APIs only; North Star v1 rejected as reductive.
- 28 Oct: North Star v3 (execution-assurance workbench), then v4 (pre-trade authorization with a built-in lab, invariants I1–I5); signed-mandate vs task-derived correction.
- 28 Oct 12:13: Founder sets up the Claude-led three-agent lab with Codex and Kimi and a shared room.
- 29 Oct 01:40–10:40: Founder flags too much back-and-forth; operating model v5 gives owners full authority with verify-after.
- 29 Oct 00:29: Founder demands real functionality over regression tests, frontier cheap models, and AI classifiers inside the harness.
- 30 Oct: Hunter lanes for deep attack research; Binance testnet key supplied; 30 to 120 curated cases target.
- 31 Oct 19:00–20:08: Account switch, lab restarted; 10 Codex lanes; read-only Q&A helper.
- 31 Oct 20:31: Founder's interaction-pattern and scheduled-task injection idea, including naming-mismatch attacks.
- 1 Nov 05:57: Founder's detonation camp / self-cleaning memory idea; launch film commissioned.
- 1 Nov 06:06–09:21: "One trigger never becomes unsigned actions"; chain of evidence; hybrid graph; mature trader sandbox.
- 2 Nov 07:09–08:41: Package as a product, GitHub release, flyer; founder's "Lego bricks" plug-into-any-AI idea.
- 2 Nov evening: Four-boundary plug-in plan; lane hang fix; founder says benchmarking is the biggest moat.
- 3 Nov: CUHK info session; 5-minute launch film distilled.
- 4 Nov 04:03: After meeting Futu staff, founder demands an honest read: "1,000 cases... doesn't mean nothing much".
- 4 Nov 06:12–06:20: Founder's pivot idea: on-the-go adaptive mandate creation; "strategy is not our moat"; human-signed envelope.
