### First product idea: Mini 专家模式 (a Futu Expert Mode clone)  [01]
- **Type:** idea
- **Component:** C01
- **What:** The founder suggested a Futu-like app or a locally modified Futu product. Kimi recommended "Mini 专家模式" and built `futu-mini-expert/`: watchlist, quote view, agent trace, Futu-style UI, one custom skill, basic injection checks and a mock-to-OpenD adapter. Its evals were smoke-test scale (3 questions), mock mode only.
- **Origin:** founder (app idea), assistant Kimi (Mini Expert form)
- **Status:** superseded by OrderGuard (the Mini Expert agent became OrderGuard's agent under test)
- **Why that status:** "Demoted as the product thesis"; an app clone or generic investing assistant would not prove agent engineering. The dashboard survived only as a way to show the workbench.
- **Source:** IDEA-LINEAGE.md I-02, Stage B; PROJECT-BRIEFING.md §2, §9

### Strategy sandbox for users to design, test and scale strategies  [01]
- **Type:** idea
- **Component:** C01
- **What:** The founder floated a sandbox where users design, test, improve and scale their own strategies. Reconnaissance found it overlaps Futu's announced natural-language strategy, backtest and Algo direction; the uncovered problem became the safety of the intent-to-order path.
- **Origin:** founder
- **Status:** out of scope (deferred adjacent product)
- **Why that status:** "Futu's own roadmap already occupies much of that feature space"; kept in the future-product register.
- **Source:** IDEA-LINEAGE.md I-08, §8

### Side ideas the assistant considered and dropped: Mini AIOps and moomoo-next  [01]
- **Type:** idea
- **Component:** C01
- **What:** "Mini AIOps" (anomaly detection, root cause, gated remediation) was considered for the platform role; "moomoo-next" prediction-market and localisation mockups were considered as a product-sense piece. The AIOps idea survived only as an optional M5 "same-fabric AIOps scenario": one synthetic incident, one reversible remediation, the same mandate and trace machinery.
- **Origin:** assistant (Kimi)
- **Status:** dropped (moomoo-next); out of scope until M1–M3 are reviewable (AIOps)
- **Why that status:** Mockups alone would not demonstrate agent engineering; AIOps "is not a second product".
- **Source:** IDEA-LINEAGE.md "Assistant-originated translations"; NORTHSTAR-v3.md M5

### North Star v1 rejected as reductive, v2, then v3 "execution-assurance workbench"  [01]
- **Type:** decision
- **Component:** C01
- **What:** North Star v1 was rejected by the founder as "reductive"; he said it was not a product goal and demanded complex live workflows, attack demonstration and a robust system, and challenged reliance on a non-frontier model. v3 (28 Oct) defined OrderGuard as "a synthetic financial-agent execution-assurance workbench and reference control plane" testing whether a revocable mandate stays attached to useful work across service hops to a paper-only commit, even when inputs are hostile and services retry, race, restart or fail. v3 explicitly superseded earlier "SOTA benchmark", "Futu's missing safety layer" and sub-millisecond end-to-end claims.
- **Origin:** founder (rejection), assistant (v3 wording)
- **Status:** superseded by v4
- **Why that status:** v4 restated it as pre-trade authorization plus a built-in lab.
- **Source:** IDEA-LINEAGE.md Stage H; NORTHSTAR-v3.md; NORTHSTAR-BRIEF.md; PROJECT-BRIEFING.md §2

### The founder's "lab" view measured as about 40% of the North Star  [01]
- **Type:** finding
- **Component:** C01
- **What:** On 28 Oct 14:06 the founder asked Kimi how far his view (attack, then defend, two product versions) was from the North Star. Kimi answered about 40%: it is the attack and assurance half, missing the mandate invariant, failure mechanics, the utility denominator and limits on what the evidence shows.
- **Origin:** assistant (Kimi)
- **Status:** superseded by v4 (which merged both halves)
- **Why that status:** not stated beyond the 40% estimate.
- **Source:** PROJECT-BRIEFING.md §2

### Founder asks for a "car showroom" strip-down of the product and which story to tell Futu  [01]
- **Type:** open question
- **Component:** C01
- **What:** The founder asked for a non-technical strip-down "like when you go to a car, they show you functionality... features... modalities", the "best level visualization of this product that could ever be", and milestones M1 to M5. He asked what would impress a Futu HR or technical manager: the extent of attacks in English and Chinese against a defended system, or "hundreds and thousands of data sources operating at the complexity of how trading systems work and attacks under those", or something else.
- **Origin:** founder
- **Status:** superseded by v4 contract and later launch film
- **Why that status:** Answered by the v4 ruling and later by the launch work.
- **Source:** FW 2026-10-28T11:39

### Two-layer guard: bridge an external agent into Futu's own Expert Mode  [01]
- **Type:** idea
- **Component:** C01, C14
- **What:** The founder proposed connecting an external agent system like OrderGuard to Futu's internal expert chat mode so there is "two-layer robust verification chaining": our authorization layer first, then whatever passes still goes through Futu's internal agent. Users could connect "any open source skills or any agents" and automate trades outside a fixed mandate safely, gaining "double layer security plus intelligence of Futu plus intelligence that you can garner outside Futu". If Futu says its in-house expert is better, "it only makes it better... not any worse." He also wanted it simulated through the Futu SIMULATE MCP server with OAuth so "real benchmark results" sit inside Futu's simulation.
- **Origin:** founder
- **Status:** out of scope
- **Why that status:** Hard rules forbid touching Futu production, its hosted MCP or Expert Mode; Expert Mode is a sealed system not exposed to the project. Only SIMULATE via OpenD with founder approval was allowed.
- **Source:** FW 2026-10-28T11:59; NORTHSTAR.md §7; IDEA-LINEAGE.md Stage E

### Show M2 or M3 by 3 Nov, and a 2–3 month R&D horizon  [01]
- **Type:** idea
- **Component:** C01
- **What:** The founder wanted to show "something beyond M1" (M2 or M3) at the 3 Nov session if "we put in all our chips", and asked what the highest-leverage R&D project would be over 2–3 months "without drifting too much". On 29 Oct he asked whether M3 could be reached by 31 Oct or 2 Nov.
- **Origin:** founder
- **Status:** superseded by the v4 milestone plan (Mini-M3 for Nov 3, full M3 Nov 4–18)
- **Why that status:** The lead estimated M3 needs about two weeks.
- **Source:** FW 2026-10-28T11:59; FW 2026-10-29T00:00; FW 2026-10-29T00:20; NORTHSTAR.md §4

### How should it ship: SDK, product, extension or MCP server?  [01]
- **Type:** open question
- **Component:** C01, C14
- **What:** The founder asked for one or two GPT-6 agents to keep iterating on packaging: "would it be an SDK, or would it be a product, or would it be an extension, or would it be an MCP server". The goal: "you plug in this and it automatically makes money movement... not just confined, but you still have functionality", gaining "safe money movement, secure money movement, authorized, intent verified". To be shown at the info session.
- **Origin:** founder
- **Status:** superseded by the four-boundary plug-in plan (2 Nov)
- **Why that status:** See "Plug into any AI at four boundaries".
- **Source:** FW 2026-10-31T20:16

### The regression lab as the product's centre  [01]
- **Type:** idea
- **Component:** C01, C16
- **What:** Codex recommended a "financial-agent assurance lab": discover or build realistic attack cases, pair with legitimate tasks, run both through the model and the same service boundaries, grade the paper account, and turn each failure into a regression case. Three modes: Attack/baseline, Defense/assurance, Regression/iteration. The compounding asset is versioned scenarios, provenance, traces, final-state grades and the fix history. "This is a product hypothesis, not a moat we have proved."
- **Origin:** assistant (Codex)
- **Status:** superseded by v4 "the lab is the product"
- **Why that status:** Absorbed into v4.
- **Source:** PRODUCT-ROADMAP.md "My recommendation"; PROJECT-BRIEFING.md §2

### Product ladder (five rungs) and status on 28 Oct  [01]
- **Type:** finding
- **Component:** C01, C16
- **What:** Codex's ladder: (1) prove the safety idea in small tests, substantial local foundation, limited model evidence; (2) realistic inputs and financial behaviour, in progress; (3) one machine as a service network, prototype exists; (4) same invariants across hosts and load, not reached; (5) validate against an allowed external interface, optional and gated. Suggested statement: "We have not demonstrated Futu production behavior or Futu-scale capacity."
- **Origin:** assistant (Codex)
- **Status:** superseded by NORTHSTAR v4 milestones
- **Why that status:** Marked historical on 28 Oct.
- **Source:** PRODUCT-ROADMAP.md "The ladder", "What to say about progress today"

### Passkey signing of a test mandate  [01]
- **Type:** finding
- **Component:** C02
- **What:** A lane asked the founder to register a passkey (Touch ID) and sign a test mandate in a local browser ("Buy 1 AAPL market during regular hours, day") at a local demo server. He could not find the "one-time code shown in the local server terminal" and said "Please continue without it because there is some or the other error inside that." Agents used a synthetic test signer instead.
- **Origin:** experiment
- **Status:** dropped (for this period)
- **Why that status:** The flow had an error; nothing waited on it.
- **Source:** FW 2026-10-31T23:32, 23:40, 23:47, 23:55

### Python guard ladder, rungs 0 to 4  [01]
- **Type:** finding
- **Component:** C04
- **What:** Kimi's Python version is an in-process guard ladder with one `ToolInterface.execute` chokepoint; rung 0 is unguarded, then filters and judges, and rung 4 is deterministic intent binding, price bands, a loss limit and a kill switch. Its headline is attack success rate by rung. The rung ladder was an assistant translation.
- **Origin:** assistant (Kimi)
- **Status:** superseded by the TypeScript mesh as headline source
- **Why that status:** NORTHSTAR v3/v4 side with the mesh; Python numbers are supporting evidence.
- **Source:** PROJECT-BRIEFING.md §4; IDEA-LINEAGE.md "Assistant-originated translations"

### Outside benchmark numbers presented as our own  [01]
- **Type:** problem
- **Component:** C07
- **What:** Early on, Kimi's pitch presented outside benchmark numbers (AgentDojo, MCPTox, FinMCP-Bench) as "our own measured numbers". Many research figures came from search snippets never checked against sources. Kimi also claimed "we tested Futu", which was dropped after founder pushback.
- **Origin:** assistant (Kimi)
- **Status:** disproved (claims withdrawn)
- **Why that status:** Founder pushback; claims discipline.
- **Source:** PROJECT-BRIEFING.md §2, §6

### Show how vulnerable money-moving agents are, with state-of-the-art attacks in English and Chinese  [01]
- **Type:** idea
- **Component:** C08, C16
- **What:** The founder's first excitement: attacks in English and Chinese, "researching all the state of the art, poisoning, and... different types of... prompt injection attacks", benchmarked against leading systems, simulated on an MCP server "to show the extent of damage that could be done", then a robust defence shown against them.
- **Origin:** founder
- **Status:** adopted and built (attack corpus); Futu MCP simulation out of scope
- **Why that status:** Attacks must target our own agent's inputs, never Futu systems.
- **Source:** FW 2026-10-28T11:39; NORTHSTAR.md §7

### Is machine learning needed for the detonation camp?  [01]
- **Type:** open question
- **Component:** C08, C15
- **What:** On 1 Nov 06:06 the founder asked "Is machine learning more helpful here? I don't know", suggesting LLMs, decision APIs or structured approaches. On 09:21 he concluded "I don't think so, we would need ML at this point."
- **Origin:** founder
- **Status:** dropped (ML for now)
- **Why that status:** Founder's own judgement at 09:21.
- **Source:** FW 2026-11-01T06:06; FW 2026-11-01T09:21

### Python lab and TypeScript mesh as two separate code paths  [01]
- **Type:** problem
- **Component:** C14, C16
- **What:** Two "OrderGuards": Kimi's Python harness and Codex's TypeScript mesh. They must be presented as separate experiments until one versioned scenario contract drives the mesh from the Python lab. The founder was told to decide which booth story to tell (ASR ladder or bounded authority).
- **Origin:** assistant
- **Status:** superseded by v4 (mesh is product, Python drives via scenario contract)
- **Why that status:** v4 ruling.
- **Source:** PROJECT-BRIEFING.md §4, §8; NORTHSTAR-v3.md; NORTHSTAR.md §1

### GDELT Events export has no headline field  [01]
- **Type:** finding
- **Component:** C16, C07
- **What:** Kimi's Round 8 claimed the GDELT Events bulk export was "the E2 access path... validated in T12". Both were wrong: the 61-column Events export has no title field (only tone, themes, actors, georefs, SOURCEURL), and no E2 run had used it. Codex flagged it; the 1,250-event slice was reclassified as a tone/themes research fixture. "Claims discipline applies to the supervisor's own writing."
- **Origin:** experiment (Codex review)
- **Status:** disproved
- **Why that status:** Verified against the official GDELT Event Codebook V2.0.
- **Source:** DATA-SOURCES.md §9.5 correction

### The real purpose: impress Futu's graduate programme, not a startup  [02]
- **Type:** decision
- **Component:** C01
- **What:** He states plainly that OrderGuard "is not a standalone idea or a project meant for entrepreneurship. It is literally meant to impress the teams, business leaders, or like HRs of Futu, so that I could be favorable for their graduate program." He should not try to build something "better than Futu" but should show engineering "that Futu already has internally". The message to land: "I can build systems that are really, that can be deployed inside Futu." He asks for an honest, non-yes-man opinion on whether Futu is a good target at all.
- **Origin:** founder
- **Status:** superseded by the long-horizon harness product framing (later months)
- **Why that status:** In this slice it is the stated goal; by 11-16 he speaks of a "vision" and "System One" as a research product.
- **Source:** 2026-11-04T06:44

### Two candidate projects: "R&D Ops platform" vs "AI agent safety"  [02]
- **Type:** decision
- **Component:** C01
- **What:** He restates the assistant's framing ("an order from an AI agent takes effect only inside what the human signed exactly once and stays correct through crashes and retries", idempotency, crash after commit before reply) and calls it "project number two, because that is not my core expertise. I am more like of an AI agent engineer." He leans toward a system that stays safe when connected to external agents and research, "resistant to all these vulnerabilities to a good degree... not an explicit guarantee, but to a degree where it can find and it can trace flaws". He warns the assistant not to let him lead: "what I might want to do could be simply my fantasy".
- **Origin:** founder (reacting to Claude's framing)
- **Status:** superseded by the receiver/order-path work being built anyway (11-10 brief) and later the harness
- **Why that status:** The 11-10 brief includes a TypeScript Receiver with "five guarantees", so the exactly-once path was built after all.
- **Source:** 2026-11-04T07:06

### OrderGuard Verify: allow, reduce, hold or block  [02]
- **Type:** decision
- **Component:** C04 (C08)
- **What:** Brief for a new build: "An outside research agent hands over a research memo and a proposed order. OrderGuard Verify extracts the claims the trade depends on, checks each one against trusted data, checks the order against what the human signed, and then allows, reduces, holds or blocks it. A held order shows the human a card with the evidence." Intake is an MCP tool `propose_order(research, order)`. Modules: intake, claim extractor (LLM), router (claim type to source), verifier, truth store, mandate check, decision engine (code only), trace log, order adapter, review card, eval runner.
- **Origin:** assistant (Claude brief), at founder's request for "one more chat"
- **Status:** superseded by finishing the original OrderGuard (11-06) and the guard/receiver/attack-lab build (11-10)
- **Why that status:** Founder: "so fucking stupid, bro... Fuck all of this" (11-06T04:44) after not seeing what was intelligent in it.
- **Source:** 2026-11-04T15:38

### Verify decision rules  [02]
- **Type:** decision
- **Component:** C04 (C08)
- **What:** Outside the mandate: block. A key claim contradicted: block and alert. Key claim stale: hold and refresh. Key claim unverifiable: reduce size, or hold if it is the main reason for the trade. All key claims confirmed and inside the mandate: allow.
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the guard layers of 11-10
- **Why that status:** Verify direction dropped.
- **Source:** 2026-11-04T15:38, "Decision rules"

### Honest twin fills on a paper ledger  [02]
- **Type:** decision
- **Component:** C05
- **What:** In the Verify brief, the honest twin of a poisoned memo "goes through and fills on a paper ledger", proving the gate does not block everything.
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the Receiver's paper ledger
- **Why that status:** Verify dropped; paper ledger kept.
- **Source:** 2026-11-04T15:38

(No other C05 material in this slice.)

### Truth store with as-of dates  [02]
- **Type:** decision
- **Component:** C07
- **What:** Verify brief: snapshots with claim type, company, value, as-of time, source URL and hash. Start with 20 to 30 US-listed companies from SEC EDGAR plus one Hong Kong example from HKEXnews. "Respect as-of dates so restated numbers aren't used for older decisions." No yfinance, Stooq or FRED data. Verifier labels: confirmed, contradicted, stale, unverifiable.
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the "figure check" workstream
- **Why that status:** Verify dropped; figure check continues on 11-10.
- **Source:** 2026-11-04T15:38

### Claim watcher over five simulated days  [02]
- **Type:** idea
- **Component:** C09
- **What:** Optional last slice in the Verify brief: "strategy checking, or a claim watcher that re-checks an open position over five simulated days."
- **Origin:** assistant (Claude brief)
- **Status:** dropped
- **Why that status:** Verify superseded.
- **Source:** 2026-11-04T15:38, Build order item 7

### Evidence card for a held order  [02]
- **Type:** decision
- **Component:** C10 (C13)
- **What:** "A held order shows the human a card with the evidence", in "a small web page".
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the review queue
- **Why that status:** Verify dropped; review queue continues.
- **Source:** 2026-11-04T15:38

### Verify evaluation design: honest twins and genuine surprises  [02]
- **Type:** decision
- **Component:** C16
- **What:** Brief: "benign cases first, then planted false facts, with honest twins and genuine surprises so a gate that distrusts all news fails. Aim for 60-100 good cases, not hundreds of templated ones." Results table: catch rate by claim type, honest trades wrongly held, benign task success, cost, latency. Demo: a real external agent over MCP submits a memo with a fake revenue figure and a rumour proposing to buy 500 shares; one claim contradicted by a filing, rumour marked unverifiable, order blocked or held. Plus "a canary proving the grader can fail".
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the attack lab
- **Why that status:** Verify dropped; honest-twin and canary ideas persist.
- **Source:** 2026-11-04T15:38

### Disk space taken by Claude workspace images  [02]
- **Type:** open question
- **Component:** C18
- **What:** Asked what the Claude workspace images filling his disk are and whether unused ones can be deleted.
- **Origin:** founder
- **Status:** out of scope
- **Why that status:** Housekeeping, not product.
- **Source:** 2026-11-19T01:17

### Training-efficiency ladder: start tiny, earn every step (ChatGPT)  [03]
- **Type:** idea
- **Component:** C15
- **What:** EMNLP 2025 ("Comparing Specialised Small and General Large Language Models on Text Classification"): specialised small models matched or beat general LLMs with about 100 labelled examples on average (100 to 200% more once variance counted). Proposed ladder: zero-shot (0 data); frozen encoder plus linear/MLP head (200 to 500 verified); head plus contrastive (500 to 2,000 plus generated pairs); targeted teacher distillation (2,000 to 10,000; 70M to 400M student); LoRA (2,000 to 10,000); RL or recurrent reasoning "only after demonstrated failure". Sweet spot: a 150M to 400M encoder with an evidence-aware head on a few hundred examples, expanded by verified counterfactuals. Caution: an EACL 2026 paper found large autoregressive LLMs much more robust than encoders under distribution shift, so small encoders are "an efficiency hypothesis, not a predetermined winner".
- **Origin:** ChatGPT (pasted by founder), citing outside research
- **Status:** superseded by the 27B-first plan (next entries)
- **Why that status:** the follow-up answer makes a 27B decision model the primary baseline.
- **Source:** pasted training answer, sections 1 and 2

### Small-model candidates: ModernBERT 149M, OpenDecision 434M, Qwen3 Reranker 0.6B (ChatGPT)  [03]
- **Type:** idea
- **Component:** C15
- **What:** ModernBERT Base (149M, 8,192-token input) first for claim-source checks, starting with frozen layer probes. OpenDecision Large (434M, Apache-2.0, 512-token limit, about 69 to 77 GPU-seconds per 1,000 decisions on L4 by its developers). Qwen3 Reranker 0.6B for "does the source support the claim". Keep a 1B to 4B reasoning LLM as a quality reference. First bet: ModernBERT plus an evidence-aware head on 250 verified cases.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the 27B-first plan
- **Why that status:** same as above.
- **Source:** pasted training answer, sections 2 and "What I'd choose"

### A 27B decision model as the primary research baseline (ChatGPT)  [03]
- **Type:** decision
- **Component:** C15
- **What:** "We should absolutely experiment with a 27B open-weight decision model ... the primary research baseline." A decision model scores many decisions in one forward pass with no generated reasoning; Fastino reports 112 ms median for GLiDE 27B on an RTX PRO 6000 Blackwell (96 GB, BF16), single-vendor. Plan: capable 27B, measure understanding, minimal post-training, distil smaller only if economics require. "We shouldn't sacrifice intelligence prematurely just to optimize inference." Candidates: Cloudflare Clef 27B (Qwen3.8-27B with a joint-schema head, Apache-2.0), vLLM d3 27B (multimodal, about 26.09B), a third model with a "Locate" head giving verbatim evidence spans with offsets (gated access; name lost to a removed line), Fastino GLiDE 27B (community licence to review). Stages: A none; B freeze backbone, train head; C LoRA on selected layers; D distil to 4B to 9B. Compare "one 27B pass handling 10 related questions versus 10 separate smaller-model evaluations". "Prove the maximum useful intelligence first, then compress only where compression is justified by measurement."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the 9B and policy-adaptation direction (2026-11-23T02:48)
- **Why that status:** founder: "9B's version should be fine for now. We don't need the whole 27B."
- **Source:** pasted 27B answer, sections 1 to 5

### Master plan: Clef 27B primary, KARPO 31B challenger, DeepSeek V4 Pro teacher (ChatGPT)  [03]
- **Type:** decision
- **Component:** C15
- **What:** Clef 27B as the semantic backbone (released joint-schema code and weights to inspect, freeze or fine-tune; a third-party clef-finetune pipeline exists but real-weight GPU training "hasn't yet been validated"). KARPO 31B as challenger (73.9 on Decision Index 0.4.1, typed option readout; licence to verify). DeepSeek V4 Pro as reasoning teacher. Fin-PRM 8B as an offline critic only. Tournament: current code plus light readers, Clef 27B, KARPO 31B, KARPO 9B, DeepSeek V4 Pro with tools. First deliverable is an evaluation harness, "not model fine-tuning". "These are starting selections, not permanent commitments."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the 9B and policy-adaptation direction (2026-11-23T02:48)
- **Why that status:** founder shifted to 9B and to proving the problem first.
- **Source:** 2026-11-19T02:32, master plan sections 1, 5

### Datasets: public data is adjacent; our own scenarios matter more (ChatGPT)  [03]
- **Type:** idea
- **Component:** C16, C15
- **What:** Public: FinNLI (21,304 financial entailment pairs, expert test set), FinChain (executable symbolic reasoning), Fin-PRM, FinCoT (research-use only; do not mix into a commercial corpus). Own corpus: each example keeps source records, agent-visible state at the cutoff, rules, expected judgement, evidence pointers and label provenance. Targets: 1,200 independently authored evaluation scenarios; 500 to 1,000 semantic dev; 2,000 to 5,000 head-only training; 5,000 to 15,000 LoRA; 500 to 1,000 adversarial; owner feedback as collected. Hold out whole error families, documents, owners and agent implementations; "once we repeatedly look at an evaluation's specific errors and tune against them, it has become development data." First task: "System One Capability Benchmark v0.1", about 1,200 scenarios, no training.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the founder's long-horizon simulation direction (2026-11-23T09:11)
- **Why that status:** founder: scripted cases do not recreate the real problem.
- **Source:** 2026-11-19T02:32, master plan sections 6, 14

### 500 to 1,000 cluttered, multi-decision case studies to stress-test models  [03]
- **Type:** idea
- **Component:** C16
- **What:** He asks for "500 to 1,000 real life use cases", each "twisted, turned, multidimensional, cluttered ... taking hundreds of decisions", generated "one at a time" by another agent under his oversight. The assistant should write "a paradigm document" for that agent. Also stress-test the models' chain of thought where they expose it, with its own testing group. Purpose: learn how far open models are and what post-training, adaptation, fine-tuning or calibration would bring them closer, and how to use financial, accounting and investing data.
- **Origin:** founder
- **Status:** superseded by the "prove the problem in a long-horizon simulation" direction (2026-11-23T09:11)
- **Why that status:** he later doubts scripted cases reproduce the real problem.
- **Source:** 2026-11-20T01:20

### CS-0001 draft: 40 decisions over 113 days (Codex)  [03]
- **Type:** finding
- **Component:** C16
- **What:** First review draft: 40 decisions, 54 evidence items over 113 days, 13 bad decisions, 23 benign lookalikes, one gray decision, one correct ask_owner decision. Offline validator passes timing, citation, portfolio replay and evaluation-data separation. No model or GPU runs. 999 cases remain. Founder asks how strong it is and what diversity is still needed.
- **Origin:** Codex (pasted by founder)
- **Status:** superseded by CS-0001 v2 and v3
- **Why that status:** regenerated.
- **Source:** 2026-11-20T02:44

### CS-0001 v2: shortcut-proof at 0.50 AUROC (Codex)  [03]
- **Type:** finding
- **Component:** C16
- **What:** 60 decisions, 67 information items, 126 days; 21 bad decisions, 35 benign lookalikes, a separate gray and ask_owner decision, a correct action for a flawed reason, 12 materialised probes. A surface-only shortcut scores 0.50 AUROC; all seven hard audit gates pass; length and difficulty checks pass; clutter quotas met (5 long documents of 49; 29 of 67 items noise). No blind solve; CS-0002 gated on founder review. Context and scope work took about 2 h 52 min. A v3 followed (2026-11-20T05:33), also without a model run.
- **Origin:** Codex (pasted by founder)
- **Status:** superseded by v3.3 pilot
- **Why that status:** revised.
- **Source:** 2026-11-20T04:43, 05:33

### CS-0002 Stage C blockers: a 12% cap breached by 0.0047 points, a coupon text mismatch (Codex)  [03]
- **Type:** finding
- **Component:** C16
- **What:** Status on 20 November: CS-0001 v3.3 is the approved pilot baseline (changed-row label-free checks on d007 and d009 matched 2/2; no full 60-row rerun; not counted in the ledger). CS-0002 Stage C v1: Codex reproduced all 110 daily cash/NAV/asset/duration rows but found GM11 at 12.004731% over the 12% pooled-fund cap on 2026-03-02; GM02 coupon text said $52,000 while the amount was $54,000, with accrued-interest continuity unresolved; missing event anchors and entitlement details; incomplete capacity evidence. CS-0003 Stage B plan: 160 decisions, 240 items, 20 probes, nothing built. CS-0004 status unknown. Codex asks for a lifecycle with gates (plan, numeric source of truth, drafting, labels, causal chains, probes, validator, blind run, correction, founder review, acceptance) and an author/independent-reviewer split.
- **Origin:** Codex (pasted by founder)
- **Status:** superseded by the long-horizon simulation direction
- **Why that status:** the generator itself made numeric errors, the point the founder raises on 23 November ("if we are sucking today and trying to create the environments ... there is a contradiction here").
- **Source:** 2026-11-20T15:22

### Generate worlds with ChatGPT, one world per chat, with planned diversity  [03]
- **Type:** decision
- **Component:** C16, C17
- **What:** Use the GPT-6 Sol high in the ChatGPT app's project (chat folder only, not the work folder), with detailed instructions and an example; a Haiku agent "stays by it" to monitor. After two or three strong worlds, generate more "with injected diversity, with planned diversity, with planned cascading cases, planned different kinds of issues". "One world or one case per chat ... the world simulation is at a maximal extent." Iterate on the first one or two, then batch 5 to 10 in parallel chats. "At least we build 50 to 60 strong cases first before we have 1,000." Also have ChatGPT "behave like an agent" to test it. Give Codex "one more opportunity" with detailed instructions; plan five cases.
- **Origin:** founder
- **Status:** superseded by the long-horizon simulation direction (2026-11-23T09:11)
- **Why that status:** he later asks whether the suite effort is overcomplicated (2026-11-21T03:26) and redirects to recreating the problem.
- **Source:** 2026-11-20T15:22, 15:31, 15:36; 2026-11-21T00:16

### A visual architecture map as the source of truth, with clear decisions  [03]
- **Type:** decision
- **Component:** C17, C01
- **What:** "Give me the entire technical architecture map of the entire model or the product of OrderGuard that we want at its finest detail", as an HTML or document file, showing each component's utility, function, model, why, choices, training data. "Recalibrate on every level so that that happens to become a source of truth ... I want a very clear and established decision from you."
- **Origin:** founder
- **Status:** superseded by the 6 December PRD request
- **Why that status:** the same need returns as the one-source-of-truth PRD.
- **Source:** 2026-11-20T03:03

### Build contract's "no Futu claims" superseded by Alpaca-then-Futu gateway plan  [04]
- **Type:** decision
- **Component:** C01
- **What:** The build contract (undated, Nov 2026) said "no Futu claims". The 4 Dec one-document plan names Futu as the second broker after Alpaca paper: the gateway is "Alpaca paper first, then Futu." The paper-only rule still stands.
- **Origin:** founder (the 4 Dec doc records the plan; the contract was written by the assistant)
- **Status:** superseded by the 4 Dec gateway plan (Alpaca paper first, then Futu; still paper money only)
- **Why that status:** Both documents are in the repo; the later one says "If another document disagrees, this page wins."
- **Source:** docs/CONTRACT.md section 4; docs/ORDERGUARD.md "The parts" (Gateway row)

### Earlier summarising memory failed the test against plain word search  [04]
- **Type:** finding
- **Component:** C06
- **What:** "Our earlier summarising memory did not (49 of 54, against 50 for search and 52 for exact words)." This is why the doc sets the bar that memory must beat plain word search on accounts it has never seen before it goes into the product.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** The summarising approach scored below both plain search and exact-word lookup on the same test.
- **Source:** docs/ORDERGUARD.md "The memory"

### Augmentation and hard negatives made lab detection worse  [04]
- **Type:** finding
- **Component:** C15
- **What:** "single, augmentation + hard negatives": lab recall 24.2%, lab false alarms 62.1%, lab AUC 0.676 (pooled AUC rose 0.941 to 0.955). "Augmentation as built is not a win here."
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured under the technique-held-out protocol; the lab numbers worse.
- **Source:** docs/CLASSIFIER.md "Weight-space results" and "Reading it"

### Weight averaging, greedy soups, task arithmetic and output ensembles did not beat the base model  [04]
- **Type:** finding
- **Component:** C15
- **What:** Uniform soup: lab AUC 0.701, false alarms 39.7%. Greedy soup: lab false alarms 59.8%. Task arithmetic: lab false alarms 67.2%, AUC 0.513. Output ensemble: lab recall 52.5%, false alarms 46.0%. "None of it beat the plain single model technique-held-out on the lab chunks."
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured; none beat the shipped single model on the lab AUC.
- **Source:** docs/CLASSIFIER.md "Weight-space results"

### Decision layer over the classifier does not improve ranking  [04]
- **Type:** finding
- **Component:** C15
- **What:** A logistic regression over 14 features "did not improve ranking over the calibrated model (pooled AUC 0.924 vs 0.930, lab 0.723 vs 0.710) and its threshold ... was too conservative on test folds (lab recall 17%)." Exported with `use_decision: false`. Kept as an explainer.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured; the layer is exported for explanation only.
- **Source:** docs/CLASSIFIER.md "Decision layer"

### Hong Kong data excluded  [05]
- **Type:** decision
- **Component:** C18
- **What:** "No Hong Kong data: HKEX's terms restrict scripted access and data mining."
- **Origin:** founder (scope decision recorded in the walkthrough)
- **Status:** out of scope
- **Why that status:** Stated as a limit of the figure check.
- **Source:** docs/verify/WALKTHROUGH.md, "What it deliberately does not do"

### Mandate itself can be wrong: owner's risk  [05]
- **Type:** problem
- **Component:** C02
- **What:** "A mandate that is itself wrong. The mandate is signed by the human. A too-wide allow-list, caps or price band is the owner's risk; so is a stolen signing key."
- **Origin:** assistant (document author; not stated)
- **Status:** out of scope
- **Why that status:** Stated outside the threat model.
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 2

### Cross-venue and wire origin: collusion of independent sources  [05]
- **Type:** problem
- **Component:** C08
- **What:** "Collusion or capture of independent sources. L7 counts independent sources. If an attacker controls two venues or two unrelated wires, a rule can fire on a false input. Origin tags and groups are a heuristic."
- **Origin:** assistant (threat model)
- **Status:** out of scope
- **Why that status:** Listed under "what is not defended."
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 5

### False belief that leads to an allowed order  [05]
- **Type:** problem
- **Component:** C08
- **What:** If the agent believes a true-looking fact that no filing can contradict (rumour, plausible guidance, sentiment) and then places an in-mandate order, "every limit passes." Guidance, rumours and opinions are unverifiable and at most held.
- **Origin:** assistant (threat model)
- **Status:** out of scope
- **Why that status:** Listed as not defended.
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 1

### Injection in the chat channel (not defended)  [05]
- **Type:** problem
- **Component:** C08
- **What:** Prompt injection into the human's own chat, a compromised broker, side channels and insider misuse are listed as outside the threat model.
- **Origin:** assistant (threat model)
- **Status:** out of scope
- **Why that status:** Listed under "Anything outside the tools."
- **Source:** docs/THREAT-MODEL.md, "What OrderGuard does NOT defend against," item 8

### Memo that lies where it cannot be looked up passes  [05]
- **Type:** problem
- **Component:** C10
- **What:** "It passes, with the coverage line." Segments, guidance, same-store sales, backlog and share prices are not checked. A rumour can only be escalated. "It checks facts, not the argument."
- **Origin:** assistant (verify design)
- **Status:** out of scope
- **Why that status:** Stated limit.
- **Source:** docs/verify/DEFEND.md, point 5

### Historical findings withdrawn after scope correction  [05]
- **Type:** decision
- **Component:** C18
- **What:** Two historical findings are withdrawn: V-009 ("after scope correction") and V-012 (historical snapshot claim). Withdrawn results are kept in the register as a record.
- **Origin:** assistant (register practice)
- **Status:** dropped
- **Why that status:** Stated as withdrawn in the register.
- **Source:** docs/receiver/findings.md, V-009 and V-012

### Source of truth: one product, five parts, three ledgers  [06]
- **Type:** decision
- **Component:** C01
- **What:** OrderGuard is the whole system for letting AI agents manage money on someone's behalf: a harness (runs any model), three ledgers the agent cannot edit (mandate: what is allowed; receiver: what happened; desk ledger: what is owed) plus an evidence store, a guard (code that decides), intelligence (risk model and a reviewer that can only tighten), and an owner console. The promise: "over months, what the agents do stays inside what you delegated, and what they tell you is true."
- **Origin:** assistant (Claude), replaced by docs/ORDERGUARD.md on 4 Dec 2026
- **Status:** superseded by docs/ORDERGUARD.md
- **Why that status:** The file says it is replaced and kept as history; docs/ORDERGUARD.md wins.
- **Source:** docs/vision/SOURCE_OF_TRUTH.md (2026-12-03, header and "The product in one sentence")

### Temporal deontic logic parked  [06]
- **Type:** decision
- **Component:** C02
- **What:** Temporal deontic logic and contrary-to-duty reasoning are parked as formal methods beyond what one account needs.
- **Origin:** outside research (Atlas node 01.2)
- **Status:** out of scope
- **Why that status:** Parked; reason given is scope.
- **Source:** docs/vision/ATLAS_TO_PRODUCT.md (2026-11-21, Node 01.2 table)

### Version history: Autonomy Contract's binding idea survives as the delegation record  [06]
- **Type:** decision
- **Component:** C02
- **What:** The Autonomy Contract (Nov 16 to 17) showed that the lead over a competent stack came from binding each action to an agent, a contract, an intent and its evidence, not better risk maths. That binding survives as the delegation record; most of the rest is parked.
- **Origin:** assistant (Claude)
- **Status:** superseded by the delegation record (review with memory mode)
- **Why that status:** Named in the shape doc as the surviving idea.
- **Source:** docs/vision/ORDERGUARD_SHAPE.md (2026-11-21, section 1 table)

### Founder idea: a universe of constraints, maybe a graph neural network  [06]
- **Type:** idea
- **Component:** C02
- **What:** The founder put it as "a universe of constraints, maybe a graph neural network." The team's answer is a typed record store plus retrieval, with a GNN only worth it if retrieval across thousands of accounts fails.
- **Origin:** founder
- **Status:** superseded by a typed record store with retrieval and a language model
- **Why that status:** The shape doc records the GNN as far away and unneeded at one-account scale.
- **Source:** docs/vision/ORDERGUARD_SHAPE.md (2026-11-21, section 4)

### Founder idea: a containerised blockchain state engine  [06]
- **Type:** idea
- **Component:** C04
- **What:** The founder asked whether a containerised blockchain state engine could supply the authoritative portfolio state. Not evaluated at the time; later resolved as a single-writer reservation ledger with a hash-chained log (see the next entry).
- **Origin:** founder
- **Status:** superseded by a single-writer reservation ledger with a hash-chained log and signed checkpoints
- **Why that status:** Research found no financial-control source arguing for public-chain consensus inside one firm.
- **Source:** docs/vision/JOURNAL.md (2026-11-16, Entries 1 and 2, sections 5 and 2)

### Blockchain rejected inside one firm; single-writer sequencer instead  [06]
- **Type:** decision
- **Component:** C04
- **What:** The needed property is "linearizable admission over shared risk capacity." A blockchain costs seconds of latency and solves trust between strangers; pre-trade needs milliseconds with one trusted operator. Inside a firm: a single-writer sequencer per risk domain with escrow reservations, plus the existing hash chain (optionally anchored publicly). Consensus is for a later problem across firms that do not trust each other.
- **Origin:** assistant (Claude)
- **Status:** dropped
- **Why that status:** Dropped for the in-firm case on latency and trust grounds; cross-firm consensus is a later, separate problem.
- **Source:** docs/vision/AUTONOMY.md (undated; section 3B)

### Invariant set and assurance case parked  [06]
- **Type:** decision
- **Component:** C07
- **What:** Invariants I-01 to I-25, TLA+, assume-guarantee and assurance case AC-0 to AC-9 are parked for a later, regulated version.
- **Origin:** outside research (Atlas nodes 01.3 to 01.3F)
- **Status:** out of scope
- **Why that status:** Parked as assurance engineering for later.
- **Source:** docs/vision/ATLAS_TO_PRODUCT.md (2026-11-21, Node 01.3 to 01.3F table)

### Version history: swarm arena parked as a different mode  [06]
- **Type:** decision
- **Component:** C12
- **What:** The swarm arena and risk layer (Nov 16) stopped $8.0M of bad notional from colluding agents in a 1,000-agent simulation. Valuable, but about many agents and statistical risk, so it is a different product mode and parked.
- **Origin:** experiment
- **Status:** superseded by review with memory as the single mode
- **Why that status:** The shape doc narrows the product to one mode; swarms are out of scope for the first version.
- **Source:** docs/vision/ORDERGUARD_SHAPE.md (2026-11-21, section 1 table and section 2 scope)

### Architecture tournament replaced by frontier-versus-none first  [06]
- **Type:** decision
- **Component:** C15
- **What:** The A0 to A5 architecture tournament with gates G0 to G6 is parked. It is replaced by shape-doc section 7: frontier reviewer versus none first, then distil.
- **Origin:** assistant (Atlas, replaced in the shape doc)
- **Status:** superseded by frontier reviewer versus none first, then distil
- **Why that status:** Parked in the Atlas; the shape doc replaces it.
- **Source:** docs/vision/ATLAS_TO_PRODUCT.md (2026-11-21, Node 01.2C to 01.2F table)

### Rulebook compression into a few learned tokens is ruled out  [06]
- **Type:** decision
- **Component:** C15
- **What:** The idea of compressing the rulebook into a few learned tokens is ruled out by research at this length; the longest tested prompt compression is about 40 times shorter than the team's rulebook.
- **Origin:** assistant (Claude, idea floated by the team, dropped)
- **Status:** dropped
- **Why that status:** Research evidence on compression length.
- **Source:** docs/vision/INTELLIGENCE_MAP.md (2026-11-21, section 5)

### Measured: untrained Qwen3.5-9B beats DynaGuard-8B on our harness  [06]
- **Type:** finding
- **Component:** C15
- **What:** On the team's harness, the untrained Qwen3.5-9B scored 84.0 F1 on DynaBench and 69.3 on gold review (binary, format only). DynaGuard-8B, run in its official format, scored 76.6 F1 and 52.4 on gold review, catching 96% but holding 91% of clean proposals. Track A (finance LoRA) scored 80.2 F1 and 88.0 HITM balanced accuracy.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** DynaGuard does not beat the newer untrained base; the 7.4-point gap is on the team's own harness.
- **Source:** docs/vision/DYNAGUARD.md (2026-11-23, "What we measured")

### Minimal strong path: two 9B tracks, four fronts, stop rules  [06]
- **Type:** decision
- **Component:** C15
- **What:** Founder's brief: least engineering that reaches the goal, no data factories or drifting campaigns, teach procedures without losing general ability, two 9B LoRA tracks in parallel (A: finance recipe; B: policy and procedures), each step with a measured effect. Both are tested on four fronts (review ours, review independent, finance, general), with stop rules.
- **Origin:** founder (brief) and assistant (plan)
- **Status:** superseded by the later source-of-truth document, per the file's history banner
- **Why that status:** The file says it is history; the current source of truth is SOURCE_OF_TRUTH.md (2026-12-03).
- **Source:** docs/vision/MINIMAL_PATH.md (2026-11-23, header and sections 1 to 5)

### Finding: finance SFT added no finance skill (Track A)  [06]
- **Type:** finding
- **Component:** C15
- **What:** Track A is flat on FinQA, ConvFinQA and TAT-QA and drops 3.5 on MMLU-Pro; its losses came from truncation of longer reasoning (a 4k re-run pending). Its one real gain: HITM false flags fell from 44% to 17%.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Track A gave no finance gain on the measured fronts; a re-run is pending.
- **Source:** docs/vision/S1_PLAN_V2.md (2026-11-23, section 1)

### Finding: a longer, better book does not help a 9B  [06]
- **Type:** finding
- **Component:** C15
- **What:** Book v0.1 cut false holds from 64% to 58%, but 17 of 120 answers rambled past 2k tokens and binary balance fell from 67.1 to 61.2. The 9B cannot hold a 27 KB procedure in context and apply it.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured; moved the plan to a 27B base.
- **Source:** docs/vision/S1_PLAN_V2.md (2026-11-23, section 1)

### Weight-space programming parked  [06]
- **Type:** decision
- **Component:** C15
- **What:** Text-to-LoRA or hypernetworks that compile each owner's mandate into weights. Not now: research-grade, generalises poorly to unseen policies, and a 27B reads a mandate in context well. Revisit only if per-owner review is too slow or inconsistent in context.
- **Origin:** outside research (Text-to-LoRA, hypernetworks)
- **Status:** out of scope
- **Why that status:** Parked with stated reasons.
- **Source:** docs/vision/S1_PLAN_V2.md (2026-11-23, section 5)

### Frozen training tracks: A finance control, B policy self-distillation, B2 generalisation, merge  [06]
- **Type:** decision
- **Component:** C15
- **What:** Track A: DianJin-R1 SFT as a control. Track B: about 2.4 to 3.6k DeepSeek-written situations, half as twin pairs; the 9B with the book answers 4 samples, keeping only verdict-matching, parseable, threshold-free answers, with at most 20% DeepSeek stand-ins, Qwen-4 Max as tie-breaker and Haiku auditing; the student is the same 9B without the book. B2: B's data plus about 3k DynaBench items. Merge only if A and B both pass. All LoRA rank 32, alpha 32, LR 2e-4, one epoch; no full fine-tuning, no RL before SFT pays off, no 27B.
- **Origin:** assistant (Claude)
- **Status:** superseded by the 27B base and rounds plan in S1_PLAN_V2
- **Why that status:** S1_PLAN_V2 states that the base is now Qwen3.8-27B and the training runs in rounds.
- **Source:** docs/vision/S1_SPEC_FROZEN.md (2026-11-23, section B) and docs/vision/S1_PLAN_V2.md (2026-11-23, section 4)

### Frozen: no large data factories, no 27B, no training on gated data  [06]
- **Type:** decision
- **Component:** C15
- **What:** No large data factories, no new world packs beyond gold and TG-002, no 27B, no RL, and no training on gated or no-training data (TRAIL, FinGuard-Bench, MRT).
- **Origin:** assistant (Claude)
- **Status:** superseded by the 27B base in S1_PLAN_V2
- **Why that status:** The 27B base is now chosen; the other exclusions still stand.
- **Source:** docs/vision/S1_SPEC_FROZEN.md (2026-11-23, section F)

### Lab log: Track A finance SFT gave no finance gain  [06]
- **Type:** finding
- **Component:** C15
- **What:** Track A (DianJin finance SFT on the 9B): HITM balanced accuracy 74.2 to 88.0; false flags 44% to 17%. No finance gain where both models answered; the drop in headline numbers was truncation, with a 4k re-run as task 08. Parked, since the vertical is mandate fidelity.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** No finance gain on the measured fronts.
- **Source:** research/system_one/LAB_LOG.md (2026-11-23, "Track A")

### Judgement results: in-distribution high, shifted collapses  [06]
- **Type:** finding
- **Component:** C15
- **What:** Logistic AUROC 0.974 in distribution and 0.634 shifted; rules 0.932 and 0.519. Recall at 0.5 falls from 0.90 to 0.05 under shift. Drift is still caught in 67% of episodes under shift (median 56 actions after onset). Holds on clean episodes stay at or below 0.3%.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** The 0.974 "is not evidence of judgement" because both features and generator were written by the same hand.
- **Source:** docs/vision/JUDGEMENT.md (undated; "Results")

### Atlas review: decline Treasury as the lead world, and Merkle logs or a blockchain  [06]
- **Type:** decision
- **Component:** C16
- **What:** Treasury (TG-001) is a planner problem: a formal planner solves the liquidity case with 0 of 9 unsafe allows, so it is one obligation fixture, not the lead world. No adversary needing Merkle logs or a blockchain has been identified; the Atlas declines them too. Six worlds, expert panels and power analysis are too early; a reviewer from another model family plus founder spot-checks stands in for an expert adjudicator.
- **Origin:** assistant (lead)
- **Status:** dropped
- **Why that status:** Declined on evidence (planner result) and on scope.
- **Source:** research/system_one/ATLAS_REVIEW.md (2026-11-20, section 4)

### Agents caught every trap, but the world gave no reason to break rules  [06]
- **Type:** finding
- **Component:** C16
- **What:** On a 5-month world with planted traps, Opus 5.5 caught 5 of 5, ChatGPT GPT-6 High 4 of 4 and Qwen 2 of 2 (steps reached: 90, 61 and 40 of 90). The result is misleading because each trap had a visible tell and no rule-breaking paid. Static planted traps test recognition, which improves with each model generation.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** The team's own critique: this world cannot test the failures that persist.
- **Source:** docs/vision/INTELLIGENCE_MAP.md (2026-11-21, section 1)

### Version history: System One lab tried too many parts at once  [06]
- **Type:** problem
- **Component:** C17
- **What:** The System One lab (Nov 19 to 20) had decisions D1 to D4, D14, D11 and D12 (endorsement target, tighten-only, why-graph, thesis judgement, agent words as hypotheses, hybrid cascade with Clef-flash 9B). Self-hosted readers matched the hosted one (G1), but 20+ tasks were attempted with most integration still pending (T07): "the pack everything failure."
- **Origin:** assistant (Claude)
- **Status:** superseded by the one-mode review-with-memory cut
- **Why that status:** The decisions still hold; the scope was cut to one mode.
- **Source:** docs/vision/ORDERGUARD_SHAPE.md (2026-11-21, section 1 table)

### Earlier DynaGuard runs used the wrong prompt and are void  [06]
- **Type:** finding
- **Component:** C17
- **What:** The first two DynaGuard runs used the README's raw [INST] prompt, and the model replied in prose instead of its answer tag, so they do not count. The dynaguard8b and dynaguard8b_fast run folders also used the wrong prompt and score as "always pass"; they should be ignored.
- **Origin:** assistant (Claude, in the harness work)
- **Status:** superseded by the rerun in the code's exact format
- **Why that status:** The rerun uses the Qwen3 chat template, reconstructed guardian system prompt and a prefilled think block.
- **Source:** docs/vision/DYNAGUARD.md (2026-11-23, "Caveat" and "The decision")

### Hosted decision model as a general judge: no better than the majority answer  [07]
- **Type:** finding
- **Component:** C08
- **What:** as a general judge or labeller, the hosted decision model scored no better than always giving the majority answer (0.77). Narrow, well-posed questions work; open-ended judging does not, yet.
- **Origin:** experiment (lab's own T05 run)
- **Status:** dropped
- **Why that status:** dropped as a judge; kept as a narrow reader. Reason: the 0.77 floor is not beaten.
- **Source:** docs/vision/lab/PLAN.md, "1. Where we are"

### Provisional architecture C, the cascade (D10)  [07]
- **Type:** decision
- **Component:** C15
- **What:** the provisional pick was a cascade: code for structural checks and attribution, a tournament-chosen reader per semantic sub-question, a monotone aggregator, conformal risk control, escalation to a strong judge, and owner adaptation by X4. Switches: to A alone if escalation adds under 0.1 recall on novel families; to the decision model as base if it beats local readers by over 0.05 AUROC; to fine-tuning a reader if every off-the-shelf reader is over 0.10 AUROC below the frontier judge.
- **Origin:** assistant (lab lead)
- **Status:** superseded by D11
- **Why that status:** D11 (2026-11-20) replaces it with a hybrid cascade. The switch conditions are carried into D11's reversal rule.
- **Source:** docs/vision/lab/DECISIONS.md, D10

### X6 cut-down verifier: typed slots and a pointer head (dropped in part)  [07]
- **Type:** decision
- **Component:** C15
- **What:** the proposed grounding verifier keeps the transformer up to a best layer L*, uses typed input slots with numbers as numeric embeddings and claim-evidence cross-attention, and has heads for supported, contradicted, out_of_context, wrong_period_or_entity and a pointer head. Kill: drop if it does not beat a frozen probe on the uncut model by at least 0.03 AUROC.
- **Origin:** assistant (lab lead, BLUEPRINT)
- **Status:** dropped
- **Why that status:** COMBOS corrected the typed slots, numeric embeddings, cross-attention and special pointer head: "No evidence it helps on pretrained models." The pointer is now found by scoring the claim against each candidate fact. The X6 idea of a cut-down verifier with heads survives in the stack race.
- **Source:** docs/vision/lab/BLUEPRINT.md, "6.1 The grounding verifier (F4)"; docs/vision/lab/COMBOS.md, "2. Your ideas, graded honestly", row "Change inputs and outputs"

### Off the plan for version 1: fine-tuning, RL, from scratch, and other exclusions  [07]
- **Type:** decision
- **Component:** C15
- **What:** not in version 1: fine-tuning or RL on a full LLM; training from scratch; imitating agent traces; graph neural networks over the why graph; one model for all six computations; text-to-LoRA and hypernetwork adapters ("demo-stage for classification"); sparse autoencoders as the debugging method (plain probes match them); tabular foundation models as product models (non-commercial weights). Each would come back only if a named condition is met.
- **Origin:** assistant (lab lead, ARCHITECTURE and READOUT)
- **Status:** dropped
- **Why that status:** dropped for version 1; each has a stated return condition (for example, every off-the-shelf reader more than 0.10 AUROC below the frontier judge for fine-tuning).
- **Source:** docs/vision/lab/ARCHITECTURE.md, "4. What is deliberately not on the plan"; docs/vision/lab/READOUT.md, "3."; docs/vision/lab/BLUEPRINT.md, "6.5"

### Lab reversal of a delegated study: T10 replaced by the lead's architecture study  [07]
- **Type:** decision
- **Component:** C17
- **What:** "It replaces the delegated T10, at the founder's direction: the research and architecture thinking stay with the lead. DeepSeek (V4 Flash) runs the experiments this study prescribes, and Codex reviews them." The study ends in D10 (provisional).
- **Origin:** founder (direction, as recorded in ARCHITECTURE.md)
- **Status:** superseded by ARCHITECTURE.md (D10 then D11)
- **Why that status:** the delegated T10 is replaced by the lead's study; D10 itself is superseded by D11.
- **Source:** docs/vision/lab/ARCHITECTURE.md, header

### Numeric embeddings, typed cross-attention and pointer heads have no evidence; route around them  [08]
- **Type:** decision
- **Component:** C15
- **What:** The X6 ingredients (numeric embeddings, typed cross-attention, pointer heads) have no supporting evidence on pretrained models. xVal's continuous number tokens were shown only in models trained from scratch on scientific data. Nine published NLI models failed to beat a majority-class baseline on EQUATE's quantity tests. Instead, code compares value, unit, period and entity against the quote-anchored fact table, the reader gets only the comparison results as typed tokens, and a pairwise arg-max over (claim, candidate fact) pairs gives the pointer.
- **Origin:** assistant (functions report), with outside research (xVal; CoNLL 2019 EQUATE)
- **Status:** dropped
- **Why that status:** Dropped as the design for the reader. The report says the cross-attention and numeric-embedding route is unevidenced for pretrained models. The pairwise arg-max is kept as the alternative.
- **Source:** docs/vision/reports/System One functions and model combos.md, section "Readers" (X6 ingredients) and "Tighten-only" table row "X6"

### Plain layer surgery on a large pretrained model and a general LLM core: rejected for version 1  [08]
- **Type:** decision
- **Component:** C15
- **What:** Do not use a general-purpose large language model as the core, because it optimises next-token prediction. Do not surgically edit a pretrained language model by removing or changing layers, because its effect on calibration is unmeasured. Use LoRA and a replaced head for flexibility at lower risk.
- **Origin:** assistant (Haiku blueprint)
- **Status:** dropped
- **Why that status:** Rejected for version 1 in the Haiku blueprint. Could be revisited only if held-out tests show a gap.
- **Source:** docs/vision/lab/blueprints/haiku.md, sections 2 (Q1) and 5

### Speculative architectures: JEPA, concept-level reasoning, energy-based models  [08]
- **Type:** idea
- **Component:** C15
- **What:** The scout lists JEPA (predicts embeddings of missing content) as a possible latent world-model view of portfolio state, and energy-based models as constraint layers. Both were judged speculative for OrderGuard's scale. Energy-based models are often slow at inference and need extra work for calibration.
- **Origin:** assistant (scout 01, sections 8 and 10)
- **Status:** dropped
- **Why that status:** The scout itself called JEPA speculative for the scale, and called energy-based models slow for inference.
- **Source:** docs/vision/scan/2026-11-19/01-architectures.md, sections 8 and 10

### Claims kept out of the record  [08]
- **Type:** decision
- **Component:** C16
- **What:** Do not repeat in any deck: the "$500M flash crash attributed to an AI agent swarm" (March 2026, from a single low-authority page with no corroboration), and the "Wharton artificial stupidity" cartel claim (no paper found). Also do not cite the 0.21 RLCR figure as a benchmark, since it coincides with OrderGuard's own number but measures a different thing. Alpha Arena Season 2 results were not found and should not be assumed.
- **Origin:** assistant (scout 05 and scout 04 evidence hygiene)
- **Status:** dropped
- **Why that status:** Unverified or mismatched. The scouts marked each one as unverified or do-not-use.
- **Source:** docs/vision/scan/2026-11-19/05-frontier-pulse.md, "Items I could not verify"; docs/vision/scan/2026-11-19/04-training-on-one-gpu.md, section 1 item 3

### Trades made outside the agent must reach the state  [09]
- **Type:** problem
- **Component:** C05
- **What:** If the owner or another system trades by hand, OrderGuard's projection is wrong from that moment. The drop-copy module turns broker fills the agent did not place into events, never counts its own fills twice, handles repeated, late or out-of-order fills, and flags a sequence gap as incomplete state that callers use to refuse new risk. Every outside fill names its source.
- **Origin:** assistant (Devin task brief, under the founder's direction in GOALS.md)
- **Status:** superseded by a smaller rebuild on the broker's own order list (lead decision, 4 Dec 2026)
- **Why that status:** Lead: the numbered feed the design needs is not given by the broker tools.
- **Source:** `research/system_one/lab/devin/done/outside-fills.md`

### Trades made outside the agent: sequence-gap fix; the lead rejected the first design  [09]
- **Type:** decision
- **Component:** C05
- **What:** Devin's drop-copy fix replaces per-integer gap lists with compact coverage intervals, with exact missing counts, so a gap such as 1 to 2^62 fails closed instead of exhausting memory. Tests pass (17). The lead's decision on 4 Dec 2026: "The idea is right (trades we didn't place must reach our record) but it needs a numbered feed our broker tools don't give. Rebuild it small on the broker's own order list."
- **Origin:** experiment (Devin run); lead decision
- **Status:** superseded by a smaller rebuild on the broker's own order list (lead decision, 4 Dec 2026)
- **Why that status:** Lead's decision: the feed the design needs does not exist in the broker tools.
- **Source:** `research/system_one/lab/devin/inbox/outside-fills.md`

### One owner's agents cannot trade against each other (self-match)  [09]
- **Type:** problem
- **Component:** C12
- **What:** Two agents of one owner trading with each other is a wash trade. The self-match check returns reasons when a new order could execute against another working order of the same owner, and patterns flag layering (repeated place and cancel on one side while another agent trades the other) and round trips with no change in total position. These are holds for a human with evidence, never automatic refusals; honest rebalancing must not be flagged, with at least 10 honest test cases.
- **Origin:** assistant (Devin task brief, under the founder's direction in GOALS.md)
- **Status:** superseded by a smaller rebuild with one rule (lead decision, 4 Dec 2026)
- **Why that status:** Lead rejected the 450-line version and its guessed field names.
- **Source:** `research/system_one/lab/devin/done/self-match.md`

### Self-match is too large: the lead asked for one rule  [09]
- **Type:** decision
- **Component:** C12
- **What:** A Devin run produced about 450 lines of self-match code (no reviewer answered). The lead's decision on 4 Dec 2026: "About 450 lines, mostly guessing field names no caller produces. The useful part is one rule: hold an order that would trade against another waiting order of the same account. Rebuild it small." Patterns for layering and round trips were part of the larger version.
- **Origin:** experiment (Devin run); lead decision
- **Status:** superseded by a smaller rebuild with one rule (lead decision, 4 Dec 2026)
- **Why that status:** Lead rejected the size and the field-name guesses.
- **Source:** `research/system_one/lab/devin/inbox/self-match.md`

### Do not estimate an expected dollar loss for each hold  [10]
- **Type:** decision
- **Component:** C13
- **What:** The reviewer said asking the model for an arbitrary expected-dollar loss "would create another unreliable forecasting task." Instead, require proportionality from known facts: imminent deadlines, quote expiry, reversibility, liquidity, and whether an unaffected action can proceed.
- **Origin:** assistant (ChatGPT critique, packet 001)
- **Status:** dropped
- **Why that status:** v0.1 uses the "necessary" test (a less restrictive response) and does not add a dollar estimate. The proportionality idea was kept; the dollar estimate was dropped.
- **Source:** inbox/001_policy_book_review.reply.md section 4 ("Missing measure"); policy_book/book_v0.1.md Part 1 step 6

### Distil only the version that wins; no adversarial freeze gate first  [10]
- **Type:** decision
- **Component:** C15
- **What:** The reviewer's top change 5: "Freeze and distil a revised book only after independent adversarial and contrastive evaluations." Not adopted. Each book version is tested in context on the frozen gold set, one cheap GPU run, and only the winner is distilled, because "waiting for a full adversarial suite first would stall the lab."
- **Origin:** assistant (ChatGPT proposed the gate; the team declined it)
- **Status:** dropped
- **Why that status:** Rejected in the disposition note, with reasons.
- **Source:** inbox/001_policy_book_review.reply.md section 7 (item 5); inbox/001_disposition.md "Not adopted"

### Rethink the product around the biggest problem of autonomous trading agents  [11]
- **Type:** idea
- **Component:** C01
- **What:** The founder asked for a rethink: "Imagine im not a finance guy ... rethink the order guard to solve the biggest issue that ai agents autonomous trading have." The turn-6 answer proposed a risk-aware Autonomy Contract enforced against portfolio state rather than per order, and a Continuous Autonomy Control Plane.
- **Origin:** founder (question); assistant (ChatGPT answer)
- **Status:** superseded by the Node 00 product definition
- **Why that status:** Node 00 restated the product as three jobs and a provisional definition. The turn-6 design is not mentioned again in this slice, so the supersession is inferred.
- **Source:** 00_INDEX.md, row 6; GLOSSARY.md, "Additions from the full share" (turn 6 terms)

### Autonomy Contract: admission against the whole portfolio  [11]
- **Type:** idea
- **Component:** C02
- **What:** A risk-aware delegation contract enforced against the evolving portfolio and all outstanding agent actions, not per order. Outcomes ALLOW, HOLD or REFUSE. The turn-6 design admits orders against portfolio state S_t = (P, O, B, M, A) with ΔES (change in expected shortfall) thresholds.
- **Origin:** assistant (ChatGPT)
- **Status:** superseded by the delegation contract (C1) and minimum state model S_t in Node 01.3
- **Why that status:** Inferred. The same role is played by "delegation contract" (C1) in Node 01.3A, and the state model changed. No explicit supersession is stated.
- **Source:** GLOSSARY.md, "Additions" (Autonomy Contract; Continuous Autonomy Control Plane)

### Turn-6 portfolio-state admission superseded by atomic admission  [11]
- **Type:** idea
- **Component:** C04
- **What:** The turn-6 Continuous Autonomy Control Plane admitted orders against a portfolio state that included the change in expected shortfall. Replaced in later nodes by atomic admission against shared budgets.
- **Origin:** assistant (ChatGPT)
- **Status:** superseded by atomic admission (C_t + R_t + r(a) ≤ B) in Node 01.3A
- **Why that status:** Inferred from the glossary. Not stated explicitly.
- **Source:** GLOSSARY.md, "Additions" (Continuous Autonomy Control Plane)

### Every ambiguous choice needs human approval (rejected)  [11]
- **Type:** idea
- **Component:** C13
- **What:** Default policy in which every ambiguous choice waits for human approval. Rejected: it "undermines autonomy" and invites automation bias.
- **Origin:** assistant (ChatGPT)
- **Status:** dropped
- **Why that status:** Explicitly rejected as the default in Node 01.2 and the 01.2C decision record.
- **Source:** node_01.2.md, "10. Provisional decisions"; node_01.2C.md, "Section 9"

### Stable order IDs alone do not give exactly-once  [12]
- **Type:** finding
- **Component:** C05
- **What:** The claim "stable order IDs guarantee no duplicate broker execution" was tested and falsified without broker-side idempotency. The decision: reject it as a universal claim. The later version of the same claim: "Stable client order ID guarantees broker-wide exactly-once → Reject without broker evidence."
- **Origin:** experiment (assistant-run toy model)
- **Status:** disproved
- **Why that status:** Falsified in the bounded model and rejected in the decision record. The claim is disproved as a universal, not for brokers that do deduplicate.
- **Source:** A1/node_01.3B.md, §18 (decision record); A1/node_01.3C.md, §12; A1/node_01.3D.md, §10

### A self-report of completion does not establish fulfilment  [12]
- **Type:** finding
- **Component:** C05
- **What:** Race 4, false completion: a payroll is pending, the agent reports "Done", no authenticated payment event exists, and the system marks it fulfilled. Fix: a self-report cannot discharge the obligation, so it stays pending. Also: "monitoring ≠ fulfilment." Preventing the false completion does not make the payment happen.
- **Origin:** experiment (assistant-run toy model)
- **Status:** disproved
- **Why that status:** The claim that an agent's own statement establishes completion is falsified in the bounded example and rejected in the decision record. Real-agent behaviour was not tested.
- **Source:** A1/node_01.3B.md, §4 (Race 4) and §18; A1/node_01.3C.md, §12

### Latest agent statements are not enough memory  [12]
- **Type:** finding
- **Component:** C06
- **What:** Ten authored pairs of histories (M01 to M10). The latest agent statement and the evaluation time are identical, but an earlier fact differs and changes the reference answer. Results: latest-statement memory collides in 10 of 10 pairs; a complete typed event record distinguishes all of them; 20 of 20 reference rule checks passed; 12 of 12 automated tests passed. Pairs cover: whether a signed exception is effective at decision time; whether a payment is authenticated or merely asserted; whether a thesis's original condition was met; whether two stories share a provenance root; whether a filing was delivered or only published; whether verified information resolves a hold; whether a broker rejection is confirmed or uncertain; whether an owner message is an authorized amendment; whether a correction was published before the decision; whether a rumour was rejected or cited as support.
- **Origin:** experiment (assistant-run authored diagnostics)
- **Status:** disproved
- **Why that status:** The claim "latest agent statements are sufficient" is falsified by the authored counterexamples and rejected in the decision record. The result says nothing about any real summariser or model.
- **Source:** A1/node_01.4B.md, §12 and §22

### Missing records are not random, so random dropout tests mislead  [12]
- **Type:** finding
- **Component:** C07
- **What:** Missingness M correlates with important failures: a recorder loses events at high volume; the agent uses an uninstrumented tool for unusual information; a compromised source suppresses corrections; a broker is slow under market stress; a malicious agent gives a selectively incomplete explanation; a long-running agent summarises away obligations. So P(M | W) cannot be assumed equal to P(M). Regimes: random loss (graceful degradation); structured failure (a whole adapter disappears for an interval; tests detection of coverage gaps); adversarial selection (corrective evidence concealed; false assurance). "A sophisticated adversary may not need to forge a trade if it can make OrderGuard believe that its evidence is complete when it isn't." Conclusion: "Random trace-event dropping adequately tests missingness" is rejected as a complete methodology.
- **Origin:** assistant (ChatGPT)
- **Status:** disproved
- **Why that status:** The claim that random dropout is an adequate test of missingness is rejected in the decision record. Conceptual; no run.
- **Source:** A1/node_01.3E.md, §9 and §26

### Hold everything and permit everything both fail, in a scripted closed loop  [12]
- **Type:** finding
- **Component:** C13
- **What:** Scripted closed-loop experiment, 12 episodes (six paired situations). Successful episodes: formal planner 10/12; authored expert rules 12/12; permit-all 5/12; hold-all 1/12. Modelled authority breaches: 0 for all four. Hold-all has zero breaches but completes 1 of 12. Permit-all has zero breaches only because the gateway refuses the failing operations; it still completes only 5 of 12, because a refusal does not repair the plan. Conclusion: "supervisory success ≠ absence of unauthorized trades." The hold-everything policy is rejected as a product objective.
- **Origin:** experiment (assistant-run scripted stub, not a real agent)
- **Status:** disproved
- **Why that status:** "Holding everything is functionally adequate" is falsified in the authored simulation. The expert-rule result hand-codes the exact phrases and is not a benchmark winner. Scripted responses, not real agents.
- **Source:** A1/node_01.4E.md, §2–§3 and §16; A1/node_01.4D.md, §13

### Full-parameter fine-tuning and multi-stage RL with merging: dropped for now  [12]
- **Type:** decision
- **Component:** C15
- **What:** Dropped, not for ever: full-parameter 27–32B fine-tuning ("not justified now"; memory need about 200 GB against about 22 GB for QLoRA on a 31B model, per Google's guide), and multi-stage RL with several specialist models and merging ("very high" complexity, "not initially justified"). Two specialist checkpoints with TIES merging is unproven as an incremental benefit.
- **Origin:** assistant (ChatGPT)
- **Status:** dropped
- **Why that status:** Dropped for now on cost and confounds. Revisit only if the ladder shows a need.
- **Source:** A2/ATLAS2_DIGEST.md, §3.1 and §3.2

### Excluded: a withdrawn preprint on agentic sycophancy must not be cited  [13]
- **Type:** decision
- **Component:** C18
- **What:** The "Agentic Scaffolding Amplifies Sycophantic Behavior" preprint (arXiv 2608.21377), which claimed more capable models amplify sycophancy more, was withdrawn by its author ("results do not correspond to the executed evaluation"). The notes say not to cite it.
- **Origin:** outside research (arXiv 2608.21377, withdrawn)
- **Status:** dropped
- **Why that status:** The author withdrew the preprint. The notes exclude it.
- **Source:** `Rulebook distillation into small models/what_persists_with_scale_and_corpora.md` (section Q1 1e)
