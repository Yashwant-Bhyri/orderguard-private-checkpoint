# Ledger 02: founder's messages, November 2026 (first half: 2 to 19 November)

**Files read (1 of 1):** `scratchpad/prd/founder_words_A.md` (1,227 lines, 102 dated message headings from 2026-11-02T17:51 to 2026-11-19T01:46). Read completely, start to end. Lines marked "[line removed: possible secret]" were already stripped and are not reconstructed here. API keys the founder pasted (OpenRouter, DeepSeek, OpenCode) are mentioned only as "a key was provided". The SSH bridge details in the 11-18 Codex paste are left out.

**Note on sources inside this file:** most text is the founder's own (often voice-dictated, with typos). Three blocks are not his own words and are labelled: (a) the 11-04T15:38 and 11-10T02:49 task briefs, which the assistant (Claude) wrote and which were sent as the opening message of new sessions; (b) a 11-15T21:55 paste of a ChatGPT answer about how Stripe would launch OrderGuard, with the founder's inline edits; (c) two 11-18/11-19 pastes from Codex (GPU bridge) and ChatGPT (minimum post-training for System One).

---

## C01 Product shape, users, scope, business, origin story

### Recovering the earlier OrderGuard sessions and the video chat
- **Type:** decision
- **Component:** C01 (C17)
- **What:** The founder asked to pull up every earlier local Claude Code session from his previous account about OrderGuard ("the conversations, the chats, the tools, the files, the artifacts... logs, local CLI, everything") and to restart two of them in the desktop app: "the order guard, the main chat" and "the video generation one", with the video work resuming "from wherever it last" was. This shows a launch video for OrderGuard already existed before November.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** He later refers to "we've already shown the video" (11-06T04:44).
- **Source:** founder_words_A.md, 2026-11-02T17:51, 18:03, 18:06, 18:10

### The real purpose: impress Futu's graduate programme, not a startup
- **Type:** decision
- **Component:** C01
- **What:** He states plainly that OrderGuard "is not a standalone idea or a project meant for entrepreneurship. It is literally meant to impress the teams, business leaders, or like HRs of Futu, so that I could be favorable for their graduate program." He should not try to build something "better than Futu" but should show engineering "that Futu already has internally". The message to land: "I can build systems that are really, that can be deployed inside Futu." He asks for an honest, non-yes-man opinion on whether Futu is a good target at all.
- **Origin:** founder
- **Status:** superseded by the long-horizon harness product framing (later months)
- **Why that status:** In this slice it is the stated goal; by 11-16 he speaks of a "vision" and "System One" as a research product.
- **Source:** 2026-11-04T06:44

### Secondary audience: Hong Kong fintech, crypto, banks, FDM
- **Type:** idea
- **Component:** C01
- **What:** Beyond Futu, he wants the same project to market him to the wider Hong Kong market: "fintech market, crypto market... Hong Kong graduate schemes... trading, banks... FDM group". The ambition must sit in a "sweet spot between ambition, scale, functionality, and how strong and solid the engineering on that one specific problem is": not so large it can't be a one-man project, not so small it impresses nobody, not too abstract.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Positioning goal, not a build item.
- **Source:** 2026-11-04T06:44

### "We don't make better strategies"
- **Type:** decision
- **Component:** C01
- **What:** He separates OrderGuard from strategy: it "is not really to have a better strategy or anything". Agents derive research "from anywhere" and "nobody today just relies on one thing", so the product is about making a money-moving agent (for example Futu's own future agent) safe, secure and free of vulnerabilities, "and one small addition to that is order guard". He admits his understanding of OrderGuard is "very, very fuzzy" because the direction is unclear.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Becomes the permanent rule that OrderGuard does not choose investments.
- **Source:** 2026-11-04T06:44

### Do brokers let AI agents move money today?
- **Type:** open question
- **Component:** C01 (C04)
- **What:** "Do we today allow AI agents to move money directly? If not, then that is a big problem." Later: "It LITERALLY CAN'T EXPOSE THE SEND MONEY OPTION UNLESS THEY ALLOW SUCH TOOLS TO BEGIN WITH RIGHT? (BINANCE HAD SOME BS REGARDING THIS NO?)" He asks for a deep dive into how far tool calling for trades and transactions is allowed at Futu and in the wider finance world, including wallets, and whether Futu gives external agents direct access to its MCP tools.
- **Origin:** founder
- **Status:** open
- **Why that status:** Answer not in this slice.
- **Source:** 2026-11-04T06:44; 2026-11-04T14:35

### Two candidate projects: "R&D Ops platform" vs "AI agent safety"
- **Type:** decision
- **Component:** C01
- **What:** He restates the assistant's framing ("an order from an AI agent takes effect only inside what the human signed exactly once and stays correct through crashes and retries", idempotency, crash after commit before reply) and calls it "project number two, because that is not my core expertise. I am more like of an AI agent engineer." He leans toward a system that stays safe when connected to external agents and research, "resistant to all these vulnerabilities to a good degree... not an explicit guarantee, but to a degree where it can find and it can trace flaws". He warns the assistant not to let him lead: "what I might want to do could be simply my fantasy".
- **Origin:** founder (reacting to Claude's framing)
- **Status:** superseded by the receiver/order-path work being built anyway (11-10 brief) and later the harness
- **Why that status:** The 11-10 brief includes a TypeScript Receiver with "five guarantees", so the exactly-once path was built after all.
- **Source:** 2026-11-04T07:06

### Founder's word list for the mandate idea
- **Type:** idea
- **Component:** C02 (C08)
- **What:** In a pasted note of his own: "is the input clean? Does the action fit the envelope? The mandate issuance, signing and verification, poison check, proposal intake, alignment, mandate generation. These are just like, bro, these are literally the words that I remember at the top of my mind." He asks the assistant to find the more impactful ideas "hiding in between or beneath the project".
- **Origin:** founder
- **Status:** adopted and built (signing, verification, poison check); mandate generation adopted, not built
- **Why that status:** Signed mandates and screening appear on the site by 11-15; on-the-go mandate generation is still being asked for on 11-14.
- **Source:** 2026-11-04T07:06 (pasted block d108)

### "What actual functionality did OrderGuard even bring to the table?"
- **Type:** problem
- **Component:** C01
- **What:** He asks the assistant to be objective: is OrderGuard "basically a verification multi-agent system for all order/external research corpora for users?" He wonders whether vulnerability detection is "not that game-changing", since the ideal for future agents might be "a forked, separated purse, accounts... to trade autonomously, on the go, with NLP". He also concedes "AI-led investing is a very slippery slope at least for the near future". Then: "really? on a functionality and product feature pov, was orderguard just that? (not blaming, i need to know for sure, before moving on from the idea to build something more substantial)".
- **Origin:** founder
- **Status:** open
- **Why that status:** Leads to the OrderGuard Verify rebuild the same day.
- **Source:** 2026-11-04T15:17, 15:26

### Separated agent wallet as the ideal future form
- **Type:** idea
- **Component:** C01 (C04)
- **What:** "The most ideal form for future agents would be a forked, separated purse, accounts... with concentrate to trade autonomously, on the go, with NLP." A dedicated account an agent can trade from, separate from the owner's main money.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-04T15:17

### Look for something better to build: Hong Kong fintech, banking, tech
- **Type:** idea
- **Component:** C01
- **What:** He asks the assistant to research Hong Kong companies and roles "especially fintech, banking and tech" and say what he "should rather build that might have something of a stronger and legitimate substance" for his resume. Not quant, data science or elite roles where impact is "a matter of lottery". His stated expertise: "I understand product, AI integration, intelligent modules, development, bringing together things to make things faster, safer, and more intelligently functioning." "I am a lil dejected."
- **Origin:** founder
- **Status:** open
- **Why that status:** Result not in this slice.
- **Source:** 2026-11-04T15:37

### Paper money and Futu boundaries (in the Verify brief)
- **Type:** decision
- **Component:** C01 (C04)
- **What:** The brief the founder's session sent states limits his authorisation does not change: "Never place a real order, and never use `TrdEnv.REAL`. Paper ledger by default. Futu use is limited to read-only quotes and, optionally, `TrdEnv.SIMULATE`." Never claim to have tested Futu's production system or found a Futu flaw; label the project unaffiliated; don't redistribute Futu data without checking terms; keep the repo private until he says; ask before spend passes US$100; never print or commit keys.
- **Origin:** assistant (Claude, writing the brief) under founder authorisation
- **Status:** adopted and built
- **Why that status:** Paper-only remains a permanent rule of the product.
- **Source:** 2026-11-04T15:38, "Limits the owner's authorisation doesn't change"

### Finish the old OrderGuard because an HR contact is waiting
- **Type:** decision
- **Component:** C01
- **What:** After frustration with the Verify direction: "Fuck all of this. What would it take... to go back and finish whatever we built with the earlier older guy?... I've already spoken to one HR. I've shown him everything. And I need to respond to him today... It's already been 4 days." Later: publish the code on GitHub "so that I'll send that recruiter... a message", "finishing up the project completely squeaky clean".
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** The 11-10 brief audits and finishes the old workstreams; site launched mid-November.
- **Source:** 2026-11-06T04:44, 06:19

### "A robust system where software happens to be our moat"
- **Type:** decision
- **Component:** C01 (C16)
- **What:** "If in your research it was proven that most of the state-of-the-art models cannot be deceived simply by huge instructions, then you do not need to go down that route", but instead develop "a sandbox around order guard, how we could do this at scale... deciding what is inside the environment, what needs to be adjusted... where the maximum impact lies. Create a state-of-the-art system around that... a robust system where software happens to be our moat."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Becomes the guard-plus-sandbox direction carried in the 11-10 brief.
- **Source:** 2026-11-10T01:01

### Priority order for the finished product
- **Type:** decision
- **Component:** C01
- **What:** "Most importantly, the functionality, the way we are presenting, and the UI and the design language... utmostly elite." Second, delivery: "in the GitHub, through an MCP server, through an API endpoint." Third, "rigorous simulation, testing, test use cases". Scope: "The whole scope of the product, as mentioned in the video and extended beyond in the chat... 100% down to every corner, down to every tile, down to every kernel." It must work "while a user also runs it on their own computer".
- **Origin:** founder
- **Status:** adopted and built (partly)
- **Why that status:** Site, MCP and HTTP paths appear in the 11-15 integration table; his later critique says quality fell short.
- **Source:** 2026-11-10T22:59, 23:11, 23:26

### State limits as scale and resource, never as functionality
- **Type:** decision
- **Component:** C01 (C10)
- **What:** "Mention the limitations as a scale and a resource constraint, not especially a functionality constraint. Don't mention anything that has to do with the functionality constraints."
- **Origin:** founder
- **Status:** adopted, not built (as a site-copy rule)
- **Why that status:** not stated. Note for the writer: this sits in tension with the later product principle of telling the truth.
- **Source:** 2026-11-15T00:00

### "We long moved away from that exact problem"
- **Type:** problem
- **Component:** C01 (C11)
- **What:** Reviewing the product: "I don't understand the on-guard product of what we did because the ML model and the other things were not mentioned... I thought we long moved away from that exact problem, and we thought order guard was a different problem or a different optimization issue. Now, what the fuck is exactly happening?" The built and presented product had drifted back to an earlier framing (figure checking) that he thought was dropped.
- **Origin:** founder
- **Status:** open
- **Why that status:** Triggers the marketing rewrite at 20:39.
- **Source:** 2026-11-15T20:17

### Marketing permission to oversell
- **Type:** decision
- **Component:** C01 (C10)
- **What:** "See how marketing team sometimes takes that extra step... It might be a little untrue from a very very objective perspective, but that's okay. You have to market functionalities that we provide." "Sometimes it means overselling... exaggerating or blowing things a little bit out, it's okay. I'm not asking you to deal with a moral question here." Same message: "Don't use the word Jev or type safe. Use a decision model for calibrated decisions, specifically post trained on financial agents related data." 35 minutes later he narrows it: "we did not claim OrderGuard shipped models trained on financial data and decision data. Nope. I ask you not to mention it... You could say that we post-trained on minimum millions of labeled orders from simulated swarms."
- **Origin:** founder
- **Status:** open
- **Why that status:** Changed within the hour (20:39 to 20:55): first "post trained on financial agents related data", then "don't claim financial data, say millions of labelled orders from simulated swarms". Conflicts with the later truth-telling principle.
- **Source:** 2026-11-15T20:39, 20:55

### Product description: "pre-trade infrastructure and a runtime harness"
- **Type:** decision
- **Component:** C01
- **What:** Editing ChatGPT's Stripe-style draft, he changes the eyebrow line to: "PRE-TRADE INFRASTRUCTURE FOR AI AGENTS, and A run time harness to execute the trades safely inside the trading sandbox." On 11-16 he asks for the closing line to say "OrderGuard is that harness to run for trading, a sandbox for trading runtime", instead of the assistant's "trading agents without the midnight phone call".
- **Origin:** founder (editing ChatGPT)
- **Status:** adopted and built; later the core identity ("Claude Code for autonomous trading")
- **Why that status:** First appearance of the "harness/runtime" framing that defines the later product.
- **Source:** 2026-11-15T21:55; 2026-11-16T02:23

### "System One for financial intelligence for agents"
- **Type:** idea
- **Component:** C15 (C01)
- **What:** "I would like to call this a system one for financial intelligence for agents." It "gives the product its shape". See C15 for the full definition.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Research begins 11-18.
- **Source:** 2026-11-16T01:04

### The vision is a laboratory, not a spec
- **Type:** decision
- **Component:** C01 (C17)
- **What:** He opens a separate chat "completely for that development of the order guard vision": read ChatGPT's product spec, "extend it meaningfully, explore it fully", find "nook and corner of the product functionality". "Don't try to run into building that harness or running the spec, but try to actually curate the problem from scratch. This is a laboratory. This is the R&D room for us. The people outside are waiting for us too." The goal: "a product definition, a product spec, a product breakdown, the layers inside it... a very big moat altogether when it comes to AI agents and financial transactions."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Start of the vision/System One work stream.
- **Source:** 2026-11-16T19:34, 20:05

### First finish the OrderGuard site for the application, then vision
- **Type:** decision
- **Component:** C01 (C17)
- **What:** "First try to create a mandate on how to fix the order guard first... give a Sonnet agent or... Opus 5.5 agent... First finish order guard so that I can send in my application. Then we can come back to it, iterate constantly." Vision continues in parallel, "no force, no pressure. I want that to happen in the best of its form."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Several site iterations follow on 11-16.
- **Source:** 2026-11-16T01:12, 06:31

---

## C02 Mandate and authority

### Reflective mandate confirmation or sandbox signature
- **Type:** idea
- **Component:** C02
- **What:** "If we had a reflective mandate-confirmation or sandbox signature so that we can check if it adheres to some rule set by the user (not a central product function, but just extending the OS support for tooling for user, surely not a product... just a community thingy)."
- **Origin:** founder
- **Status:** adopted and built (as the signed-mandate order gate)
- **Why that status:** "Signed-mandate order gate" is a workstream in the 11-10 brief.
- **Source:** 2026-11-04T14:35

### Mandate as envelope: act inside, escalate to a human outside
- **Type:** idea
- **Component:** C02 (C13)
- **What:** "Mandate becomes a place for envelope verification, taking actions inside the designated space and HIL for advanced actions, HIL-escalations." Combined with detection of fraudulent or poisoned customer-brought data.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Review queue and hold above a threshold appear in the 11-10 brief and 11-15 site.
- **Source:** 2026-11-04T14:35

### On-demand mandate formation and trigger warnings
- **Type:** idea
- **Component:** C02 (C03)
- **What:** "If extensible, without going into strategy, how do we create on-demand mandate formation, creation, envelope verification, HIL, trigger warning." Also: if the external agent's reasoning traces are visible, verify them. He adds he may be "running away with my thought like an echo chamber".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Re-raised in much more detail on 11-14.
- **Source:** 2026-11-04T14:35

### Why does Verify have no signed mandate?
- **Type:** problem
- **Component:** C02
- **What:** "Why don't you have that signed mandate or an envelope kind of system? Just in case it helps, so that we can at least add another point, pre-trade authorization can also be done." The Verify build had a "mandate check" module but not the signed envelope he wanted.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Signed-mandate order gate in the 11-10 brief.
- **Source:** 2026-11-06T03:55

### Mandate generated on the go, per agent, inside the human envelope
- **Type:** idea
- **Component:** C02 (C03)
- **What:** For agents that "follow the market... do the research and they move the market in real time" you need "autonomous, on spot, on demand envelope generation, human signature, HIL, and then inside the human envelope, for each agent... mandate creation on the go... coherent to that specific thing the agent is dealing with". Then mandate processing, verification, checking "if the mandate generated has been appropriate", and whether a specific action is in its scope. He asks for "a buffer, mesh... with semantic intelligence, like, okay, you can go ahead with this or you cannot, by understanding in context of what the agent wants to do", and for judging "what is the best mandate to create given the scenario".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Framed as needing intelligence beyond deterministic rules; feeds System One.
- **Source:** 2026-11-14T02:25

### Which envelope fits best? Many loops of pre-trade authorisation
- **Type:** idea
- **Component:** C02 (C12)
- **What:** With thousands of agents making continuous predictions, "we are trying to create basically as many loops of pre-trade authorizations as possible. For a given human mandate envelope, we are trying to see which is the best envelope if it fits it or not." The envelope itself can be tested and improved against simulated agent behaviour.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-10T23:39

### Agents never hold the signing key; show the mandate visually
- **Type:** decision
- **Component:** C02 (C10)
- **What:** Reworking "three things your agent can't do without you": "you sign a mandate for a whole strategy, which symbols, how large the order can be, how much a day, how much size a person must approve, the agents never hold the signing key." Instead of text, show an actual signed mandate "with symbols or like a stack of symbols or like a JSON of things". On 11-16: highlight "these are the cluster of stocks that you can measure, these are the rules, these are the mathematical frameworks that need to pass"; constraints must be shown as "not only limited to these two"; while showing drafting, adapter checking and signing, highlight the matching part of the mandate.
- **Origin:** founder
- **Status:** adopted and built (on the site)
- **Why that status:** Repeated over three iterations; the content of the mandate is fixed here.
- **Source:** 2026-11-15T23:45; 2026-11-16T02:23, 19:25

### Mandate creation can contain financial mistakes
- **Type:** problem
- **Component:** C02
- **What:** "Mandate creation, sometimes it might have financial mistakes, sometimes it might make mistake, mess up numbers. An agent has to look through that, or our machine learning model looks through that."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** 2026-11-15T20:39

---

## C03 Understanding the owner

### Third question: "does it serve the purpose it was delegated for?"
- **Type:** idea
- **Component:** C03 (C15)
- **What:** He sets out three questions: "Is a trade authorized? Is it risk acceptable for the portfolio?" and "does it serve the purpose for what it was delegated for? Now this is a gray area... open to interpretations, and this can be molded... even humans, one human is completely different from another." "I don't think so general purpose LLMs today, no matter how frontier they are, they do understand the nuance." This third question is what System One is for.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Becomes the core of the System One research programme and of later "understanding the owner".
- **Source:** 2026-11-16T01:04

### Calibrated reference to the portfolio's purpose is "our game"
- **Type:** idea
- **Component:** C03 (C15)
- **What:** "We use the system one at multiple levels... there can be multiple factors or interpretations or attributions to why one thing happened in the agent trace. Assigning weights and understanding the calibrated reference to what purpose this serves to the original portfolio is our game. That is where... one of our master strokes should also be." System One must judge "to what degree does this actually satisfy the portfolio's target".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Vision-stage idea.
- **Source:** 2026-11-16T20:05

### Long-horizon evolution of the investment objective
- **Type:** open question
- **Component:** C03 (C11)
- **What:** "How do we create a model that understands the investment long horizon evolution of investment objective using credible evidence? How does it keep the entire system running?" The objective itself changes over time and must be tracked from evidence.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-16T01:04

---

## C04 Order path

### OrderGuard Verify: allow, reduce, hold or block
- **Type:** decision
- **Component:** C04 (C08)
- **What:** Brief for a new build: "An outside research agent hands over a research memo and a proposed order. OrderGuard Verify extracts the claims the trade depends on, checks each one against trusted data, checks the order against what the human signed, and then allows, reduces, holds or blocks it. A held order shows the human a card with the evidence." Intake is an MCP tool `propose_order(research, order)`. Modules: intake, claim extractor (LLM), router (claim type to source), verifier, truth store, mandate check, decision engine (code only), trace log, order adapter, review card, eval runner.
- **Origin:** assistant (Claude brief), at founder's request for "one more chat"
- **Status:** superseded by finishing the original OrderGuard (11-06) and the guard/receiver/attack-lab build (11-10)
- **Why that status:** Founder: "so fucking stupid, bro... Fuck all of this" (11-06T04:44) after not seeing what was intelligent in it.
- **Source:** 2026-11-04T15:38

### "LLMs read and interpret. Code decides."
- **Type:** decision
- **Component:** C04
- **What:** Rule written into the Verify brief: the language model only reads and interprets; the final decision is deterministic code. Founder reaction two days later: "I don't understand what you mean by code... I don't understand what you mean by code decides." Later he still agrees "risk control is not grounded in prompts, it's grounded in risk modeling and authorization" (11-16).
- **Origin:** assistant (Claude); questioned by founder
- **Status:** adopted and built
- **Why that status:** Survives as the hard-constraint layer under System One in the founder's own 11-16 hierarchy.
- **Source:** 2026-11-04T15:38; 2026-11-06T04:13; 2026-11-16T01:04

### Verify decision rules
- **Type:** decision
- **Component:** C04 (C08)
- **What:** Outside the mandate: block. A key claim contradicted: block and alert. Key claim stale: hold and refresh. Key claim unverifiable: reduce size, or hold if it is the main reason for the trade. All key claims confirmed and inside the mandate: allow.
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the guard layers of 11-10
- **Why that status:** Verify direction dropped.
- **Source:** 2026-11-04T15:38, "Decision rules"

### Receiver: five guarantees, fault simulation, trusted price
- **Type:** finding
- **Component:** C04 (C05)
- **What:** The 11-10 audit brief lists a TypeScript Receiver workstream: "the five guarantees provable with one command, a 1,000-seed fault simulation, trusted-price valuation, a price band, symbol cleaning, human approval above a threshold, and a Python bridge." Workstreams were "running in parallel when the old login hit its usage limit at about 01:00 UTC, so assume they may be half-finished".
- **Origin:** assistant (Claude brief)
- **Status:** adopted and built
- **Why that status:** "Receiver + Node SDK: Enforce at the paper-ledger boundary" appears in the 11-15 integration table.
- **Source:** 2026-11-10T02:49

### Trusted price stops "fake price, real size"
- **Type:** decision
- **Component:** C04
- **What:** Site text the founder quotes: "Trusted price. Size and price band are measured at OrderGuard's own price, not the price the agent claims. That stops the 'fake price, real size' trick."
- **Origin:** assistant (site copy), quoted by founder
- **Status:** adopted and built
- **Why that status:** On the live site.
- **Source:** 2026-11-15T21:41

### Is every fact checked before the agent reasons, at scale, on a blockchain ledger?
- **Type:** open question
- **Component:** C04 (C07)
- **What:** "We also have a thing where each number, each fact, each result is pulled, checked properly from trusted source before it reasons agents chain of thought reasoning right? That's how our harness/sandbox runtime executes trades right? before the agent starts reasoning on it? and this happens at scale for millions of agents right? and all these trades happen in a blockchain, so that a ledger is auto maintained and mirrored across the state of agents and the sandbox?"
- **Origin:** founder
- **Status:** open
- **Why that status:** Asked as questions; no answer in slice. The checking-before-reasoning idea recurs (C07).
- **Source:** 2026-11-15T21:41

### Trades in waves, each checked one final time
- **Type:** idea
- **Component:** C04 (C07)
- **What:** "How every trade before it happens, trades happen in waves, and every trade before it happens is checked for the one final time against all the facts. Check happens inside the mandate."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Asked for on the site; the "account as it will be" final check later.
- **Source:** 2026-11-16T06:31

### OrderGuard as the "middle cushion"
- **Type:** idea
- **Component:** C04 (C08)
- **What:** "How this can downstream upstream connect to an external research agent and downstream connect to an actual market moving wallet or a Binance wallet." "Connect this to an external agent, let it go through false things, but we hold those false things. So we are the middle cushion, are the middle sandbox, in order to execute perfectly." "We downstream only make moves which are credible, grounded, and trustworthy."
- **Origin:** founder
- **Status:** adopted and built (paper only)
- **Why that status:** Core positioning; no real wallet connection.
- **Source:** 2026-11-15T20:39

### Integration paths
- **Type:** decision
- **Component:** C04 (C14)
- **What:** From the ChatGPT Stripe paste: "One authorization layer. Multiple integration paths": Python (wrap your agent loop), HTTP API (check proposed orders), MCP (expose guarded tools to agents), Receiver + Node SDK (enforce at the paper-ledger boundary). Put "a genuinely copyable code sample beside this, plus a runnable local sandbox".
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted and built
- **Why that status:** Described as already in OrderGuard's architecture.
- **Source:** 2026-11-15T21:55, section 3

---

## C05 What really happened

### Honest twin fills on a paper ledger
- **Type:** decision
- **Component:** C05
- **What:** In the Verify brief, the honest twin of a poisoned memo "goes through and fills on a paper ledger", proving the gate does not block everything.
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the Receiver's paper ledger
- **Why that status:** Verify dropped; paper ledger kept.
- **Source:** 2026-11-04T15:38

(No other C05 material in this slice.)

---

## C06 Memory

### Bucket of high-issue information, compared on every new input
- **Type:** idea
- **Component:** C06 (C08)
- **What:** "Inside a very strong system, you try to firstly go through each block through a Jev type classifier, identify the high issue ones, maintain a bucket of ones, and every time a new information flows, you try to compare the bucket and you try to simulate if there is any information that is... vulnerable." A running store of flagged items that new information is checked against.
- **Origin:** founder
- **Status:** adopted and built (as the "risk bucket")
- **Why that status:** "The risk bucket" is listed under guard layers in the 11-10 brief.
- **Source:** 2026-11-06T05:04, 05:38

---

## C07 Numbers and chain of proof

### Truth store with as-of dates
- **Type:** decision
- **Component:** C07
- **What:** Verify brief: snapshots with claim type, company, value, as-of time, source URL and hash. Start with 20 to 30 US-listed companies from SEC EDGAR plus one Hong Kong example from HKEXnews. "Respect as-of dates so restated numbers aren't used for older decisions." No yfinance, Stooq or FRED data. Verifier labels: confirmed, contradicted, stale, unverifiable.
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the "figure check" workstream
- **Why that status:** Verify dropped; figure check continues on 11-10.
- **Source:** 2026-11-04T15:38

### "What is that database we can consider as truth?"
- **Type:** open question
- **Component:** C07
- **What:** He asks what exactly external research is checked against, what other data forms (such as strategy) are checked, and "what is that database we can consider as truth?"
- **Origin:** founder
- **Status:** open
- **Why that status:** Answer not in slice.
- **Source:** 2026-11-04T14:59, 15:02, 15:04

### Every number the agent crunches must trace to public filings
- **Type:** idea
- **Component:** C07
- **What:** "When an agent crunches number, we are making sure... that all the numbers that the agent crunches are actually true to the public available data, to the filing every single number, every single fact that it thinks or authorizes... deeply ingrained in publicly available docs. Are you telling me that we are doing?" He insists the sensitive numbers, "especially related to the order price, order limit", need one robust mechanism.
- **Origin:** founder
- **Status:** adopted and built (as figure check and trusted price)
- **Why that status:** Figure check workstream in the 11-10 brief.
- **Source:** 2026-11-06T03:55

### Hierarchical number checking
- **Type:** idea
- **Component:** C07
- **What:** "All the numbers that we see, first of all, we check for, okay, what data source does it belong? Is it profit... or is this earnings?... What is the next profit earnings? Do they have any simulated or estimated reports coming out? If yes, then is this highly fluctuating?... has the recent report been delivered? Delivered, yes or no?" He says this is reductive and wants it "applied in a higher dimensional" way.
- **Origin:** founder
- **Status:** adopted and built (in part)
- **Why that status:** Figure check API catches "stale, not-yet-public and quarter-as-year figures and split-adjusted EPS" per the 11-10 brief.
- **Source:** 2026-11-06T04:06

### "The reasoning could be hallucinated... but the data is not hallucinated"
- **Type:** decision
- **Component:** C07
- **What:** "We can make a layer where the data that the agent ingests... each and every data is checked... So there is no hallucination in data. Yes, the reasoning could be hallucinated or the strategy could be hallucinated, but the data is not hallucinated. Is that what we are doing?"
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Becomes the trusted-data pillar.
- **Source:** 2026-11-06T04:06

### Why compute net income growth at all?
- **Type:** problem
- **Component:** C07
- **What:** "So why do you need to calculate the net income growth? Okay, I mean, you need to just check against the generated, like against last year." He questions over-engineered derived checks when a plain comparison would do.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-06T04:13

### Figure check workstream
- **Type:** finding
- **Component:** C07
- **What:** The 11-10 brief lists "Figure check (Verify): the money-path bug fixes, plus an API that catches stale, not-yet-public and quarter-as-year figures and split-adjusted EPS."
- **Origin:** assistant (Claude brief)
- **Status:** adopted and built
- **Why that status:** Listed for audit and completion.
- **Source:** 2026-11-10T02:49

### Three places models go wrong with numbers
- **Type:** idea
- **Component:** C07 (C08)
- **What:** "What do models mostly today... hallucinate on? They hallucinate on facts, live trusted data, for which we already pull up all our things from the leading... trustable data providers. Second thing, sometimes they pull up things from the internet which are not very right, so we ground that data in them. Third thing, calculations... an agent has to make sure every number that is pulled up is indeed true."
- **Origin:** founder
- **Status:** adopted and built (as site narrative and trusted data)
- **Why that status:** not stated
- **Source:** 2026-11-15T20:39

---

## C08 Untrusted input

### Worst case of poisoning at a broker
- **Type:** open question
- **Component:** C08
- **What:** "If prompt poisoning/data happens at futu, what is the best/worst extent to which it can result? portfolio sell-off? unintended stock purchase/trade?" "On the safety layer, it's unauthorized/unverified transaction and that is a SOP level issue."
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-04T14:35

### Detecting fraudulent or poisoned external research
- **Type:** idea
- **Component:** C08
- **What:** "How much of a big deal if we develop such system that help recognize fraudulent/deceiving/malicious/poisoned/vulnerable data/research, esp from external agents." "Fraud/malice/vulnerability detection, esp in customer data that he brings from outside the system." Then "raise a red alert or run research and notify the customers / advise their plan/strategy using live market signals".
- **Origin:** founder
- **Status:** adopted and built (screening layers); customer notification adopted, not built
- **Why that status:** Guard layers built; advice to customers conflicts with "we don't choose investments".
- **Source:** 2026-11-04T14:35

### Why not just let a web-searching agent do it?
- **Type:** problem
- **Component:** C08 (C01)
- **What:** "Why can't I simply ask my agent to do thorough research or to fetch results live from the web?... Codex... Claude Code... with web check... Which I guess Futu already has. Why does my idea not dilute meaningfully objectively speaking?" He admits he liked the old OrderGuard "because it's not something that Futu already does... But again, that is not a rational thing. It might give asymmetrical results." "What is not a problem is robust prompt poisoning is not an issue." "Unless you verify it on Futu Simulator or Binance testnet... none of this is very strong." "I don't know what part of it is intelligent today... Is it kind of a RAG?"
- **Origin:** founder
- **Status:** open
- **Why that status:** Leads to the poisoning experiment on 11-06.
- **Source:** 2026-11-06T03:55, 04:13

### Ten hard long-form injection cases to settle the question
- **Type:** decision
- **Component:** C08 (C16)
- **What:** "Just to cross out that idea for once and all. Try to come up with like 10 multi-long prompt injections... robust research... on how to best deceive those agents... run five to six of our state-of-the-art agents on it and check how well it works."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Run that day; founder rejected the first attempt (next entry).
- **Source:** 2026-11-06T04:44

### Poisoning must be researched and hard, not basic
- **Type:** problem
- **Component:** C08 (C16)
- **What:** Rejecting the first result: "I do not know if you did leverage the research agents... to first figure out open source modules, research papers, research findings, loopholes, vulnerabilities." Questions: what internet do agents use, and can planted data still trip them; "what if we give agents a live data feed"; "what if we prompt poison it in a big whole chunk of text... two thousand, three thousand, four thousand, or five thousand lines... multi-layered data in which we hide things"; "hijacking, prompt poisoning, hallucination and drift-driven data security vulnerability". "If you turn on the web research and if the agents still fall for it... then cool, otherwise it's not that worth it." Cases "must be hard level robust cases".
- **Origin:** founder
- **Status:** adopted and built (attack lab)
- **Why that status:** Attack lab with 60+ cases in six families by 11-10.
- **Source:** 2026-11-06T05:04

### System flaw or model flaw?
- **Type:** open question
- **Component:** C08 (C14)
- **What:** "Whatever the agents have been fooled, have they been fooled because it's a system call issue, or is it an agent system issue?... Was the agent system not strong enough that the safety was compromised? Because you would assume, like, in a tightly woven system, unless the AI itself makes a bad call, then it is a vulnerability/loophole that we can exploit."
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-06T05:38

### Drop the injection route if frontier models resist it
- **Type:** decision
- **Component:** C08
- **What:** "If in your research it was proven that most of the state-of-the-art models cannot be deceived simply by huge instructions, then you do not need to go down that route." Shift effort to the sandbox and environment.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Brief records it as a user direction; attack lab kept as evidence, not the product centre.
- **Source:** 2026-11-10T01:01; restated in 2026-11-10T02:49 brief

### Guard layers workstream
- **Type:** finding
- **Component:** C08 (C04)
- **What:** 11-10 brief: "Guard layers: invisible-character cleaning, a model screen, the risk bucket, the signed-mandate order gate, the trigger graph with blast radius, the hardened agent's three modes, and an offline `orderguard demo`."
- **Origin:** assistant (Claude brief)
- **Status:** adopted and built
- **Why that status:** Listed for completion.
- **Source:** 2026-11-10T02:49

### Model judges another agent's reasoning: "right spirit or wrong spirit"
- **Type:** idea
- **Component:** C08 (C15)
- **What:** "Another agent should look at another decisions model, should look at the reasoning thinking of one agent while taking a decision, and judge if it is in the right spirit or in the wrong spirit, or if it is hallucinating... because agents do not very clearly know when they are hallucinating."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Feeds the later System One and drift-model ideas.
- **Source:** 2026-11-15T20:39

### Agent's own records turning into poison over a long run
- **Type:** idea
- **Component:** C08 (C11)
- **What:** For trusted data on the site: "showcase how for long horizon running agents, how internally there could be drift, there could be internal hallucinations or undeclared statements, or like vague numbers or vague stuff or agent records, how that could turn into poison, and how that could poison if not properly verified." The threat is not only outside text but the agent's own unverified notes becoming "facts".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Early form of the later "claims and doubts becoming facts" problem.
- **Source:** 2026-11-16T06:31

### Poison and false-figure pages feel like fear-mongering
- **Type:** decision
- **Component:** C08 (C10)
- **What:** "Poison page or like false figures. They seem too much like paranoia or fear mongering... or even the money out. I think it seems like a little bit of paranoia, which kind of takes away from the order guard product." Stale price also "needs some better adjustment". Use vision ideas instead.
- **Origin:** founder
- **Status:** adopted and built (site reworked)
- **Why that status:** not stated
- **Source:** 2026-11-16T06:31

---

## C09 Time

### Claim watcher over five simulated days
- **Type:** idea
- **Component:** C09
- **What:** Optional last slice in the Verify brief: "strategy checking, or a claim watcher that re-checks an open position over five simulated days."
- **Origin:** assistant (Claude brief)
- **Status:** dropped
- **Why that status:** Verify superseded.
- **Source:** 2026-11-04T15:38, Build order item 7

### Trigger graph: keep standing rules "on the edge" and recalculate
- **Type:** idea
- **Component:** C09 (C12)
- **What:** "We could also run a vulnerability graph for our stocks because for example if we say okay sell robotics if liquidation is greater than 5% we always need to keep everything on the edge because the AI will keep doing that so keep them on the graph and keep recalculating, keep inverse relations possible because sometimes silly things... you might not mean it but it gets caught." Second example: "sell off if robotics has fallen less than 40%, then you simulate like the graph on what's happening, what should be done"; also "grouping of stocks". A "detonation lab" simulates what each standing condition would fire.
- **Origin:** founder
- **Status:** adopted and built (as "trigger graph with blast radius")
- **Why that status:** Listed under guard layers on 11-10.
- **Source:** 2026-11-06T05:04, 05:38

---

## C10 Telling the owner

### Evidence card for a held order
- **Type:** decision
- **Component:** C10 (C13)
- **What:** "A held order shows the human a card with the evidence", in "a small web page".
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the review queue
- **Why that status:** Verify dropped; review queue continues.
- **Source:** 2026-11-04T15:38

### Report like to a board, not internal counts
- **Type:** decision
- **Component:** C10 (C17)
- **What:** "For once I don't want fluff numbers... Imagine you're reporting to the board of directors... this is the problem statement we have picked. These are our benchmarks. This is how well we are doing... you don't tell them, okay, 100 regression tests, all that is internal bullshit. You tell them... this is our agent system design... we have 4 agents, one works on research, how does it work... our mandate creation is like that." Asks the distinction between what the first OrderGuard promised and what exists now.
- **Origin:** founder
- **Status:** adopted and built (as a reporting rule)
- **Why that status:** Recurs (11-10 percent tree).
- **Source:** 2026-11-06T03:36

### Percent tree of envisioned vs built
- **Type:** decision
- **Component:** C10 (C17)
- **What:** "Tell me on a percentage scale, what was the North Star... imagine a flowchart... a tree, how much of each component, to what depth did we envision, to what depth did we build in percentage? And also, is AI integrated in the product at a systematic level? Is it robust?"
- **Origin:** founder
- **Status:** adopted and built (as a reporting request)
- **Why that status:** not stated
- **Source:** 2026-11-10T22:26, 22:29

### Numbers without context mean nothing
- **Type:** problem
- **Component:** C10 (C16)
- **What:** "Attacks that succeed against a live AI agent fed poison inputs, 7 out of 80, 0 out of 80. I have no idea what these 80... use cases are. I have no idea if this is a strong result or not. For example, I score 0.5, you score 1... Can I say you are twice as good as me? No, it depends on the scale... If you are measuring it 1 out of 1, then fuck yeah. But if you are measuring 1 out of 100, we are barely any good." Later: "if everything is zero, then those numbers are not very believable"; "I can't understand which one is attributed to zero, which is 100, which is 99.4"; show percentage gain on a graph.
- **Origin:** founder
- **Status:** adopted (as a rule: numbers with scale)
- **Why that status:** Saved as a standing memory rule ("numbers with scale").
- **Source:** 2026-11-15T23:45; 2026-11-16T00:40, 19:25

### A deterministic check passing is not a result
- **Type:** problem
- **Component:** C10 (C16)
- **What:** "It is also not to show that we have zero, for example, in 1200 signed mandates, 1.09 million orders, zero cap breaches found, but it's a fucking code, bro. Like, of course, in Python you run 10,000 cases, one of them will not behave because it's a fucking instruction. That is not where our functionality lies."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Recurs later as evidence hygiene.
- **Source:** 2026-11-15T20:55

### Unrealistic failure example: $9,800 vs 10x price
- **Type:** problem
- **Component:** C10 (C04)
- **What:** "The one failure that you are actually showing is how the agent's price is $9,800 and how a trusted price is 10x worse. This is a cascading error which never happens in real life trading systems." The same example appeared in ChatGPT's Stripe mock-up (AAPL 440 shares, claimed $9,812, verified $97,988); his inline note: "(can we do some other example. not this.)" On 11-16 he asks for a cascade example that is "more simple, something more people can understand... like, wow, oh fuck, that's a big problem", not "the minus 20,000 illustrative loss, the technology AI exposure".
- **Origin:** founder
- **Status:** adopted (example replaced)
- **Why that status:** Rejected three times.
- **Source:** 2026-11-15T20:55, 21:55; 2026-11-16T01:04

---

## C11 Drift and purpose over the long horizon

### Long horizon is the real test
- **Type:** idea
- **Component:** C11 (C16)
- **What:** "We are talking about long horizon, not short horizon." He asks whether Futu's agent is "only chat facing, simple instructions" or reads files and other agents' research, because "if there's a reading with rather not so long horizon things, then that changes game". Earlier he thought investing with AI agents "would have been far more long-horizon affine than even ChatGPT".
- **Origin:** founder
- **Status:** adopted and built (much later, as the long-horizon harness)
- **Why that status:** Becomes the product's centre in later months.
- **Source:** 2026-11-04T07:06, 15:17

### Drift, herding and loops snowball unchecked
- **Type:** problem
- **Component:** C11 (C12)
- **What:** "How drift, herding, and loops... in most of the harnesses or in most of the products they are left unchecked, and that is what causes long horizon drift, hallucinations, and model behaving badly. And we have seen this over and over again in Claude Code and Codex... most of these a human never sees... because there is never a judging agent which... hedges the judgment, they snowball unknowingly." "Even though the agent's reasoning rationale can be right, the very context on which the rationale was built might have been corrupted by that point. Hence, we need this." Must show cascades "when agents react to one another, repeatedly trade, rely on same information, and operate at machine speed".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Foundation for the later drift model and long-horizon work.
- **Source:** 2026-11-16T01:04

### "You are also an agent": learn from your own flaws
- **Type:** idea
- **Component:** C11 (C17)
- **What:** "This journey of exploration will also teach you a lot of things, because at the end of the day, you are also an agent. You also understand what could be the flaws inside the agent, which kind of mimics the philosophy in how financial agents could also go wrong."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** The coding-agent-as-model-of-trading-agent analogy recurs (harness on OpenCode later).
- **Source:** 2026-11-16T20:05

### Our own long work drifts too
- **Type:** problem
- **Component:** C11 (C17)
- **What:** "In long horizon projects, without proper files or without proper tracking system or without proper checkpoints, without proper decision graphs... the project seems to move away. And especially every time I run AI on autonomous loops, there is no one single entity which takes decision or which follows a given paradigm." "This is also a place for us to learn... at least if not the product, but at least have that paradigm of work, so that we don't drift."
- **Origin:** founder
- **Status:** adopted and built (as lab files and foreman, later)
- **Why that status:** Memory rule "lab files against drift".
- **Source:** 2026-11-18T20:48

---

## C12 Risk across many agents

### A thousand agents, each unaware of the others
- **Type:** problem
- **Component:** C12
- **What:** "If like 1,000 agents are looking at the way market moves and they all take decisions, but in the instant they are taking decisions, are they aware of how the other agents are also moving in the market? And before placing a ledger, do they synchronize everything?" "If one or two agents are taking a risk, then the other agents have to back down in order to adjust the risk, in order to do the hedging." The model should hold "multiple policies on how to trade safely within a given environment, how not to cascade things".
- **Origin:** founder
- **Status:** adopted and built (swarm risk model, Swarm Theater)
- **Why that status:** Swarm Theater and swarm risk model exist by 11-15.
- **Source:** 2026-11-15T20:39

### Simulator with thousands of predicting agents
- **Type:** idea
- **Component:** C12 (C16)
- **What:** "A crazy idea. Why don't you use Futu simulator or something like that... a simulate option but for us to show how our guard actually works... live simulating or live trading... auto translated to a live trading environment hosted by Futu or Binance." "We have like thousands of agents which make continuous predictions on how to move the market, come up with different types of strategies or just people prompting different things." He asks the assistant to check whether this "has a real defendable objective substance".
- **Origin:** founder
- **Status:** adopted and built (simulated swarms)
- **Why that status:** "1.09 million orders" from simulated swarms cited by 11-15.
- **Source:** 2026-11-10T23:39

### Swarm risk model must be more sophisticated
- **Type:** problem
- **Component:** C12 (C15)
- **What:** On ChatGPT's capability "Catch risks that individual limits miss. Detect bursts, coordinated orders and anomalous trading across entire agent swarms": founder note "this is where we need our risk model to be more sophisticated". On 11-16: "the swarm risk model is a ML model with much more capabilities, as I assume", show more; "robustly mention that it is a self-trained model on millions of samples of data"; it "dethrones the risk out of the situation".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Repeated requests; capability gap acknowledged.
- **Source:** 2026-11-15T21:55; 2026-11-16T03:16, 19:25, 20:05

### Swarm benchmark cases
- **Type:** finding
- **Component:** C12 (C16)
- **What:** Existing benchmark names he cites: "agents splitting one position, runaway loop, fat finger, order placed on a stale price". He wants the same numbers rerun "at a better benchmarking" and labelled as a benchmark, with clearer explanation of how the risk model and decision adapter work.
- **Origin:** founder (citing assistant's benchmark)
- **Status:** adopted and built
- **Why that status:** Benchmarks exist; presentation requested.
- **Source:** 2026-11-16T06:31

### Market-moving tremors at scale
- **Type:** idea
- **Component:** C12 (C16)
- **What:** Improve the testing suite by "reverse engineering millions of agents working together at scale for these transactions, mandate at scale, moving markets and the tremors that spread across, and seeing foresight on what mimics a real world use case much better."
- **Origin:** founder
- **Status:** open
- **Why that status:** Marked "secondary" behind releasing the product.
- **Source:** 2026-11-14T17:25

---

## C13 Human review lane

### HIL error raised, swarm researches, human told the lapse
- **Type:** idea
- **Component:** C13 (C10)
- **What:** When OrderGuard holds something, "a human in the loop error is raised, for which a swarm of agents will then do the research and then let the human overseer know, okay, this was the issue, this has been the lapse, and then you can simulate it."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** 2026-11-15T20:39

### Human approval above a threshold
- **Type:** decision
- **Component:** C13
- **What:** Receiver includes "human approval above a threshold"; mandate includes "how much size a person must approve".
- **Origin:** assistant (brief); founder (site copy)
- **Status:** adopted and built
- **Why that status:** In Receiver workstream.
- **Source:** 2026-11-10T02:49; 2026-11-15T23:45

---

## C14 Engine and harness runtime

### "Not a multi-agent system for the fuck of it"
- **Type:** decision
- **Component:** C14
- **What:** "We are not trying to build a multi-agent system for the fuck of it. But multi-agent system does that chain of verification... which you are decoupling it from one agent and putting it to other agents so that you can focus individual work and have a checker at multiple points." Each part should have "some kind of mechanism, some kind of algorithm".
- **Origin:** founder
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-06T04:06

### "Ecosystem of agents" with every number source-checked
- **Type:** idea
- **Component:** C14 (C07)
- **What:** Integrate OrderGuard "in a way where you source check every number that goes into the crunch... Then it becomes an entire, okay, we have an ecosystem of agents."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** 2026-11-06T05:38

### Hardened agent with three modes and offline demo
- **Type:** finding
- **Component:** C14
- **What:** 11-10 brief lists "the hardened agent's three modes, and an offline `orderguard demo`" in the guard layers.
- **Origin:** assistant (Claude brief)
- **Status:** adopted and built
- **Why that status:** Listed for completion.
- **Source:** 2026-11-10T02:49

---

## C15 Our own models

### Use frontier models, not weak cheap ones
- **Type:** decision
- **Component:** C15 (C16)
- **What:** "The models that you have used were like GPT OSS, which nobody uses... I wanted to use state of the art newest GLM series... GLM 5.3 flash... Gemini 3.8 flash... GPT-6 Luna or Terra... DeepSeek... Haiku 5.5... Sonnet." "You can't just do stupid testing with stupid models." 11-06T05:38: "under $5 output tokens for a very high Artificial Analysis index ranking, preferably top 10". 11-10T23:11: "do not please stop using GPT-OSS 20B... Llama Guard 12B, use models that are much better intelligence per buck." He also asks why testing cost $4.20.
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Repeated three times.
- **Source:** 2026-11-06T04:06, 04:13, 05:38; 2026-11-10T23:11

### Jev-type classifier for screening and graphs
- **Type:** idea
- **Component:** C15 (C08)
- **What:** "Pass blocks of data through a Jev type classifier, like chunks of data and keep the vulnerability points and at each point we run a vulnerability graph to see how one thing could impact another." "Try using Jev... through OpenRouter... for the disk [risk] bucket and graph, try using Jev." On 11-14 he clarifies "when I mean Jev, I meant type safe AI Jev decision model". Fallbacks: OpenAI decisions, Qwen real-time decisions, Liquid AI.
- **Origin:** founder
- **Status:** adopted and built (as a "model screen")
- **Why that status:** Model screen listed on 11-10.
- **Source:** 2026-11-06T05:04, 05:38, 06:19; 2026-11-14T09:02, 12:51

### ML classifier made robust with "weight-space programming"
- **Type:** idea
- **Component:** C15
- **What:** "Whatever ML classifier that you talked about... weight space programming... get the ML classifier to be as good, as robust as possible... supplement it with any decision models." Liquid AI key available, "any lightning fast decisions API". 11-13: "finish every component apart from the ML model, and then probably use Fable for weight space programming paradigm to make directly one shot the model. It should be as good as Stripe's model which detects fraud in milliseconds before transaction happen, BUT ONLY FOR THE USE CASE WE ARE BUILDING."
- **Origin:** founder
- **Status:** adopted and built (as the decision adapter/swarm risk model); weight-space approach not stated
- **Why that status:** A "decision adapter" at "1.3 decisions per second" is on the site by 11-16.
- **Source:** 2026-11-10T22:59; 2026-11-13T23:34

### Do we really need an ML model?
- **Type:** open question
- **Component:** C15
- **What:** "At some point, the question also becomes, do we really need a machine learning model?" "A decision API or... an actual LLM inference is oftentimes much smarter, especially on reasoning, than machine learning... because you have this agent which can think on itself." "We have to look at the merit of each thing before trying to force it into our pipeline." Where ML may earn its place: distilling policies "to track risk, which are not sometimes simple arithmetic, but rather complex arithmetic, which the agent might not be able to one shot", "especially for portfolio safety". "These are just good extras... before we fully finish the order guard."
- **Origin:** founder
- **Status:** open
- **Why that status:** Becomes the System One architecture question on 11-19.
- **Source:** 2026-11-14T02:25

### Directly distributable portfolio-safety policies?
- **Type:** open question
- **Component:** C15 (C12)
- **What:** "For the portfolio safety, today do we have any policies, directly distributable policies that we need to introduce?"
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-14T09:02

### Decision adapter post-trained on 1.09 million agent trades
- **Type:** decision
- **Component:** C15 (C10)
- **What:** Site narrative: "Problem this, so we introduce this which leverages X, a homegrown model, using a decision adapter post-trained specifically on financial relevant data on the north of 1.09 million automated agent trades... to show that... technical expertise." Earlier: "Drop the machine learning model inside the GitHub, drop the weight, show that we have made it, show that we have post trained the decisions model." 11-16: make the decision adapter "more robust", inspired by the vision. Site copy "1.3 decisions per second" not showcased.
- **Origin:** founder
- **Status:** adopted and built (as presented)
- **Why that status:** On site 11-16.
- **Source:** 2026-11-15T20:39; 2026-11-16T02:23, 03:16, 19:25

### A seven-layer paradigm for the model
- **Type:** idea
- **Component:** C15
- **What:** "We can have a 7-layer paradigm for our ML or something like that. So we are making sure there is a sandbox, and for every trade, how our machine learning model adjusts risks."
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-15T20:39

### Jev as the model for how one idea can change a field
- **Type:** idea
- **Component:** C15 (C01)
- **What:** "Jev by TypeSafe AI... changed the paradigms of how we know AI and decision models... Jev is an RLCD based model for calibrated decisions, and it was the first one in the market, and its marketing campaign blew up, and every other company, even including Gemini, Google, all the Chinese models, new labs, OpenAI, everybody came out with decision models." "That was my example of, okay, system one type model."
- **Origin:** founder (outside product: Jev by TypeSafe AI)
- **Status:** adopted (as inspiration)
- **Why that status:** not stated
- **Source:** 2026-11-16T00:45

### System One definition and the layer hierarchy
- **Type:** idea
- **Component:** C15 (C03)
- **What:** System One could mean "taking a base model, base decision model, post training it on all financial decisions, or robust fine tuning, or domain specific knowledge addition, or just better representation of what this abstract serving the purpose means". Hierarchy: System One judges purpose and "gives out its reasoning, which we then use for calculating the risk acceptability of this specific move for the portfolio. Then come the hard constraints of authorization or the mathematical frameworks." "Risk control is not grounded in prompts, it's grounded in risk modeling and authorization."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Research begins 11-18.
- **Source:** 2026-11-16T01:04

### System One is "a different species", not a general decision model
- **Type:** decision
- **Component:** C15
- **What:** Must show "how it does calibrated decisions, how is it different, how is it a different species of decision model completely, which is optimized to understand the objective... This is only for us, this very specific project. This is not a general purpose decision model." It gives "semantic judgment and understanding to the autonomous harness of agent trades".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated
- **Source:** 2026-11-16T20:05

### Research brief for System One
- **Type:** decision
- **Component:** C15 (C17)
- **What:** "Doing research on what the system one is, what it should be, what is the current state of the art... what do robust companies out there are doing... how does formation of such a system work, what kind of technical curation... not as a general purpose decisions model." "We need compute resources, a lot of reinforcement learning, post training, fine tuning, data sets... but we need to first understand... like a top notch AI researcher."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** Kicked off 11-18.
- **Source:** 2026-11-16T20:05

### Where would our moat be? Dismantle the model
- **Type:** open question
- **Component:** C15
- **What:** "If you want to start from an existing model checkpoint... really understand from a debuggability point of view... what are we bringing the moat in? What is genuinely good, debuggable, and provable today... its model checkpoints... internal parts of the architecture, and where would we genuinely thrive. Is it the data, or is it the calibration, or is it the ML model, is it the training procedure... dismantling each part, and where do we get the financial data, looking out in the internet if there are large financial data sets."
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-18T20:48

### Jev 1.14 for post-training and RL
- **Type:** idea
- **Component:** C15
- **What:** "Try to see using Jev by TypeSafe 1.14 from OpenRouter, it's a good decision model, it can do reasoning, but it's pretty fast and cheap... especially for post-training, multi-reward RL, reward, classification, verification, and many many more." Earlier: "jev-1.13-free if it works".
- **Origin:** founder
- **Status:** open
- **Why that status:** "Try to see if that works."
- **Source:** 2026-11-18T21:28, 22:12

### Which kind of model: LLM, ML, custom architecture or distillation?
- **Type:** open question
- **Component:** C15
- **What:** "What do you think the most potential will lie in?... is it gonna be LLMs? or ML? or custom changing decision models (even if it means stripping away some architectures, or changing I/O methods, or adding/deleting/modifying layers?) or a proper ML model? or a policy distillation with teacher-student training via curated examples and agent traces." "Which archs, which layers, which paradigms... with a trade-off of being able to post develop / custom train much easier." "We need to focus on cognitive core, and a specific subset of knowledge and reasoning chain of thinking we would need, even more than other unnecessary abilities like token prediction."
- **Origin:** founder
- **Status:** open
- **Why that status:** Asked for an end-to-end System One doc next (11-19T01:14).
- **Source:** 2026-11-19T01:09, 01:14

### Minimum post-training for maximum gain, because inference cost scales
- **Type:** open question
- **Component:** C15
- **What:** His question to ChatGPT: "what is the min. amount of post-training in whatever form, maybe teacher-student model training, RL, fine tuning, policy distillation... to get max. gains, because the larger the model becomes, the more inference becomes a problem serving at scale."
- **Origin:** founder
- **Status:** open
- **Why that status:** Answered by ChatGPT (next entries); not yet tested.
- **Source:** 2026-11-19T01:46

### ChatGPT's training ladder for System One
- **Type:** idea
- **Component:** C15
- **What:** "The biggest gains may come from training only a tiny classifier on top of an already-intelligent pretrained model, not from RL or fine-tuning billions of parameters." Order: (1) frozen model + tiny trained head, (2) targeted teacher-student distillation (highest-priority upgrade), (3) lightweight LoRA only if needed, (4) RL or learned latent reasoning as research escalation. "LoRA reduces the cost of training, but doesn't substantially shrink the backbone needed for inference"; "distillation into a smaller student reduces serving cost". Starting budgets: frozen encoder + head 200 to 500 verified examples; head + contrastive evidence training 500 to 2,000 plus generated pairs; distillation 2,000 to 10,000 examples into a 70M to 400M student; LoRA 2,000 to 10,000; RL "only after demonstrated failure". Sweet spot to try first: a 150M to 400M encoder (e.g. ModernBERT Base, 149M, 8,192-token input) with an evidence-aware head, a few hundred examples, then verified counterfactuals.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** Founder says "don't steer anything vigorously, just try to see what happens here".
- **Source:** 2026-11-19T01:46 (pasted block)

### Evidence for and against small encoders
- **Type:** finding
- **Component:** C15
- **What:** Cited by ChatGPT: EMNLP 2025 "Comparing Specialised Small and General Large Language Models on Text Classification": across eight tasks, specialised small models often matched or beat general LLMs with about 100 labelled examples on average, plus 100 to 200% more once variance is considered. Counterpoint, EACL 2026 Findings "Improving the OOD Performance of Closed-Source LLMs on NLI Through Strategic Data Selection": larger autoregressive LLMs were often much more robust than encoder baselines under distribution shift. "Small encoders are an efficiency hypothesis, not a predetermined winner. Their weakest point may be exactly our most important requirement: recognizing unfamiliar errors." Also LoRA and SetFit referenced.
- **Origin:** outside research (EMNLP 2025, EACL 2026 Findings, LoRA, SetFit) via ChatGPT
- **Status:** open
- **Why that status:** Not yet tested on our task.
- **Source:** 2026-11-19T01:46 (pasted block)

---

## C16 Evaluation

### Verify evaluation design: honest twins and genuine surprises
- **Type:** decision
- **Component:** C16
- **What:** Brief: "benign cases first, then planted false facts, with honest twins and genuine surprises so a gate that distrusts all news fails. Aim for 60-100 good cases, not hundreds of templated ones." Results table: catch rate by claim type, honest trades wrongly held, benign task success, cost, latency. Demo: a real external agent over MCP submits a memo with a fake revenue figure and a rumour proposing to buy 500 shares; one claim contradicted by a filing, rumour marked unverifiable, order blocked or held. Plus "a canary proving the grader can fail".
- **Origin:** assistant (Claude brief)
- **Status:** superseded by the attack lab
- **Why that status:** Verify dropped; honest-twin and canary ideas persist.
- **Source:** 2026-11-04T15:38

### A thousand-case suite of multi-agent systems with planted flaws
- **Type:** idea
- **Component:** C16 (C08)
- **What:** "Can we build a 1000 set suitcase of multi-agent systems with each dedicated, carefully planted system vulnerabilities that can throw agents off meaningfully and result in serious vulnerabilities with tool calling, unauthorized trades and transaction/activity." Earlier: "a complex multi-agent framework, not just a simple 100 line or 1,000 line prompt, but a mega system with many docs".
- **Origin:** founder
- **Status:** adopted and built (in reduced form: attack lab of 60+ cases)
- **Why that status:** 11-10 brief.
- **Source:** 2026-11-04T07:06, 14:35

### Audit the benchmark itself
- **Type:** decision
- **Component:** C16
- **What:** "Have an agent look into that critically, so that no data leakage, no false reporting, no subdued reporting happens. Actually, the benchmarks actually resonate and are strong enough artifacts to... translate whatever is happening with our agent system." "If for you to call something robust, what is missing?"
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Becomes evidence-hygiene practice.
- **Source:** 2026-11-06T03:33

### Run 50 to 100 robust cases against leading agents
- **Type:** decision
- **Component:** C16
- **What:** "We are gonna create like 50 to 100 such robust cases, we are gonna run our agent framework against all the leading ones, we are gonna re-simulate the numbers and we are gonna package whatever we promised inside order guard." A general eval system "is just not it... that requires a completely different understanding of internal nuance agentic systems for us to even design evals like that".
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Attack lab 60+ cases.
- **Source:** 2026-11-06T05:04

### Attack lab workstream
- **Type:** finding
- **Component:** C16 (C08)
- **What:** 11-10 brief: "Attack lab: 60 or more cases across six families, including Chinese and Cantonese variants, the adaptive attacker, the detector test, and tables that rebuild from the raw runs." The site later shows "attacks that succeed against a live AI agent fed poison inputs: 7 out of 80 [without], 0 out of 80 [with]" and "held-out runs versus adaptive attackers" with 0, 100 and 99.4 figures.
- **Origin:** assistant (Claude brief); figures as quoted by founder
- **Status:** adopted and built
- **Why that status:** Figures on the site.
- **Source:** 2026-11-10T02:49; 2026-11-16T00:40, 19:25

### Test cheaply on DeepSeek; strong testing, no loops of checks
- **Type:** decision
- **Component:** C16 (C17)
- **What:** "Use DeepSeek, the latest one, in order to do robust testing. We don't need to use 100 different models." Run the full suite on DeepSeek V4.1 Flash via OpenRouter within about US$2.30, builder smoke tests US$0.10 each. "DON'T RUN INFINITE LOOPS OF CHECKS." "Whatever the 1000 cases are... it is robust, clean, to the point... And do some dry run live simulation and report those results."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** 2026-11-10T00:49, 02:49, 20:46, 22:59

### Better simulation suite and feedback loop
- **Type:** idea
- **Component:** C16
- **What:** "Better the simulation suite, parameters, sandbox, execution, feedback loop, looking deeper into the product itself." Also "imagine a genuine freak product launch. Imagine to what degree would they simulate or show the use case or the feasibility."
- **Origin:** founder
- **Status:** open
- **Why that status:** Marked secondary.
- **Source:** 2026-11-14T12:51, 17:25

### Benchmark: external agent giving obviously wrong things
- **Type:** idea
- **Component:** C16 (C08)
- **What:** "This could be one of the things you can actually benchmark against. We connect to an external chat or an external agent, giving obviously wrong things or suggesting obviously wrong things, while we pull up the right forms of data. Our model catches risks, hallucinations, out of mandate orders, or polluted information." He repeats on 11-15T21:41: "here we show the simulation on how an external agent or chat might misbehave, and how order guard protects that. (I have discussed this option before remember?)"
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** He says it has not been shown yet.
- **Source:** 2026-11-15T20:39, 21:41

---

## C17 How we work

### Mentor stance: taste, not timidity
- **Type:** decision
- **Component:** C17
- **What:** "Act like a person of judge [and] taste, you don't have to be overly paranoid and overly careful worded, because that will only lead to us taking a timid decision... don't be a yes/no man... A mentor never is afraid of being proven wrong, but he always is smart enough to be rational." Earlier: "I don't want you to be a yes man or an echo room for my own opinions." "Better be sure than rogue and limited."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-04T06:44, 07:09, 14:35

### Small team, functionality first, no proof theatre
- **Type:** decision
- **Component:** C17
- **What:** New chat with "one Sonnet, one Haiku agent. no Codex, no Kimi". "Put a full stop to over-engineering and lead functionality, feature based development with strong testing and proof, not endless headless regression suites." The brief adds: "no proof-of-proof documents, no version-matrix files, no agent rooms or heartbeats"; files over about 400 lines are a warning; a `docs/WALKTHROUGH.md`; Python because Futu's AI Agent Engineer listing asks for it; "The owner has to explain and modify this code live in interviews."
- **Origin:** founder (brief written by Claude)
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-04T15:37, 15:38

### The desk as the channel to the owner
- **Type:** decision
- **Component:** C17
- **What:** A `DESK.md` file: update Status and Milestones after each slice, "Needs you" for things only the owner can do, then continue instead of waiting; log spend and decisions.
- **Origin:** founder (brief written by Claude)
- **Status:** adopted and built
- **Why that status:** not stated
- **Source:** 2026-11-04T15:37, 15:38

### No phases: build it in one go
- **Type:** decision
- **Component:** C17
- **What:** "I asked you to build the whole robust version... and you keep delaying it in phases. I want you to build it in one go... There's just no phase 0, 1, 2, 3, only one phase." Plan "every nook and corner... every fork, every dimension". Use Fable 5.2 (not 5.1) to plan and Sonnet subagents to build. Brief repeats: "Don't split it into phases. The user explicitly rejected that."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-10T00:49, 01:01, 02:49

### Model and worker roster changes
- **Type:** decision
- **Component:** C17
- **What:** 11-10T20:46: "DO NOT USE KIMI/CODEX/FABLE FOR NOW", Sonnet worker plus Haiku, 2-hour goal then Fable for what remains, whole version in 3 hours. 11-14: put Fable last because it drains usage; then "leave Fable out for now. Use Sonnet and Opus yourself"; keep iterating and rerun after the 5-hour limit resets. 11-14T19:05: Codex with a new account, GPT-6 Luna at xhigh with detailed plans. 11-18: OpenCode key with about US$100 of DeepSeek credit; DeepSeek V4.1 Flash does the work; Codex (GPT-6 Luna xhigh, 6.2 Sol high if needed) reviews; Haiku floats; Opus is "scientist/researcher and head of tech and product". 11-18T23:04 correction: heavy worker is "DeepSeek V4 Flash, not actually V4 Pro", and "not everything should be relied on DeepSeek", especially research and intelligence. 11-19: GLM 5.3 via OpenCode.
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Matches memory rule on using cheap models as bulk workers.
- **Source:** 2026-11-10T20:46; 2026-11-14T09:31, 12:51, 19:05; 2026-11-18T21:28, 23:04; 2026-11-19T01:46

### Short burst, tangible results, not weeks of research
- **Type:** decision
- **Component:** C17
- **What:** "THIS IS NOT A WEEKS OF RESEARCH PROGRAM. SHORT BURST, PROVE WHAT WE THINK WORKS, TANGIBLE, REAL LIFE WORKING RESULTS AND STRONG ROBUST RESULTS. NOT SIMPLE WEAK ONES." "Exploration boosted research, precise robust planning, goal-driven work/tasks, functionality and loophole driven testing, and you review at major checkpoints." Plan for volatile usage limits so workers "have a principle to work upon even when you aren't there". No worker should wait endlessly for permission "unless they have a clear dire situation".
- **Origin:** founder
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-18T21:28

### Exploration, not research
- **Type:** decision
- **Component:** C17
- **What:** "Research is always looking for a solution. Exploration, doing a long horizon exploration and understanding." 11-18: "not just follow research, but follow exploration, meaning you look at research not from an idea of truth, but from a ground of exploration where you might use some research or not." His own method: agents scrape "the shit out of everything", "mostly Twitter... archives, papers", "a glory of options", then ask "do you have any suggestions beyond only what exists in my knowledge?", then apply his own ideation. Critique: "you go on a journey of, okay, problem, solution, problem, solution."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Saved as memory rule "research as exploration".
- **Source:** 2026-11-16T01:09, 20:05; 2026-11-18T20:48

### GPU via Codex at the university, one card at a time
- **Type:** decision
- **Component:** C17 (C15)
- **What:** A Codex chat has access to one university GPU; use it via that chat, "only one GPU at a given time", Luna for basic tasks, Claude for planning. Codex's pasted answer: Claude Code can reach the host through a restricted SSH-to-MCP bridge; use at most one A6000, recheck availability before any job, keep a separate private workspace, don't touch the existing project; the job runner "is gated for approved experiments" so an unrelated test may need approval. Founder: "I can enter the password, do the rest." 11-18T23:04: one or two cards max, CPU also available, use a folder "unrelated Claude test".
- **Origin:** founder; Codex (pasted)
- **Status:** adopted and built (bridge set up)
- **Why that status:** Memory rule "GPU via Codex fork".
- **Source:** 2026-11-18T20:48, 22:12, 22:34, 23:04

### Codex may relay to the ChatGPT web chat
- **Type:** idea
- **Component:** C17
- **What:** Codex can ping another Codex chat that drives his ChatGPT account through computer use, because ChatGPT is "more conversational, good for general purpose, direction, doubt clarification"; push code to GitHub and ask the web chat to pull the public repo and answer.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated
- **Source:** 2026-11-18T21:28

### Every founder message is a requirement
- **Type:** decision
- **Component:** C17
- **What:** On resuming a chat: "Read through each and every one of my messages, especially the messages that I was giving the agent/Claude. Because those are my requirements. Absolutely need to be met."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** This ledger follows the same rule.
- **Source:** 2026-11-11T13:00

### Craft one component at a time, don't fill the page
- **Type:** problem
- **Component:** C17 (C10)
- **What:** "The problem with you is you try to fill up that page, or you try to get it over with... you're just mass generating tokens which kind of fit the narrative... it's never curating something." "For a leading company it would take at least 1 month... they go component by component, because they want to craft it." "The same old AI phrases appear because you don't take it as a homework, sit down and work on trying to curate something one at a time." Then: "How about you and I both sit together... a glossary of things that we want to cover... mine those things out of what we have discovered so far... go through the whole storyboard one by one."
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Saved as memory rules "launch site craft" and "component by component".
- **Source:** 2026-11-16T00:40, 00:45

### Design process: Claude designs, Sonnet builds, Claude polishes
- **Type:** decision
- **Component:** C17
- **What:** "Even if you're making a website... I want you to explicitly oversee the design language. You create the explicit design, give a Sonnet agent how to do it... once it does the majority of the task, I want you to jump in and polish." Applies to "product, actual functionality, representation, narrative, testing, usability, utility". Later asks to use the "unslop" skill.
- **Origin:** founder
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-10T23:26; 2026-11-15T19:21

---

## C18 Other: launch site and storytelling

### Launch site for product managers, not internals
- **Type:** decision
- **Component:** C18 (C10)
- **What:** "Improve the web, presentation, narrative... just better, simple and direct without exactly leaking internal stuff, exactly the right kind of communication that narrates to the product managers, technical PM, and product leads." "Very nice product launch grade website... good on visualizations, showcasing charts, numbers, simulations."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Several versions published 11-15 to 11-16.
- **Source:** 2026-11-14T17:25; 2026-11-15T00:03

### Site critique of 11-15: not human, not functional
- **Type:** problem
- **Component:** C18
- **What:** Poor use of space; a text block on the right "somebody expects us to read"; "I did not ask the whole system to be ASCII coded"; "you must show a visualization of the stocks actually moving in real time"; "it has the same style as Claude Code. You must have something different"; "AI keywords all over the place"; phrases like "The film in 5 chapters", "cut from the launch video. Each chapter stands on its own with captions on screen", "6 questions agent trading can't answer", "Trained here, weights and repo": "When was the last time you saw that on a real human made website?" "If I have a product, looking at it I must feel like, oh, I want to use this on my product because this solves X problem."
- **Origin:** founder
- **Status:** adopted (fixes requested)
- **Why that status:** not stated
- **Source:** 2026-11-15T20:39, 20:55

### Show, don't explain: dynamic visuals and the film up front
- **Type:** decision
- **Component:** C18
- **What:** "The film should be at the front of the page." "You cannot draw static diagrams... those have to be dynamic, either SVGs or a video." "This is giving me a book and asking me to read the whole encyclopedia." Weave the video into the page "like real SVG play", not "a block of video being played". "Hedge the individual subsections inside [the film] so that they can get a visual interpretation of how each component works." The "one order" part of the film is "a very important visualization". Video must be HD; mini player and seek bar must work; film/picture switching "planned before" and automatic; second page should autoplay on a timer instead of "infinite scrolls".
- **Origin:** founder
- **Status:** adopted and built (iteratively; bugs remained on 11-16T19:25)
- **Why that status:** Repeated across five messages.
- **Source:** 2026-11-15T21:27, 21:41, 23:45; 2026-11-16T03:16, 06:31, 19:25

### Storytelling that "unlocks ideas"
- **Type:** decision
- **Component:** C18
- **What:** "The beautiful part about storytelling, especially product wise storytelling, visual storytelling, is you read little but somehow it unlocks ideas. You can connect the dots. It is not straightforward text translation in beautiful font." "A human with his two eyeballs looks at a screen which barely has a lot of things." Aim for "neural activation", the "connect the dots feeling". The ChatGPT conversation he pasted earlier explained the idea in "one line... really intuitive", and the site should carry that. Interactive and dynamic "but it should not be overstimulative".
- **Origin:** founder
- **Status:** adopted
- **Why that status:** Memory rule "story-first".
- **Source:** 2026-11-16T00:40, 01:04, 20:05

### Stripe as the model for the launch
- **Type:** idea
- **Component:** C18 (C01)
- **What:** ChatGPT paste: Stripe Radar ("Stop fraud without stopping growth"), Issuing ("Enable your agents to spend on the internet"), Agentic Commerce Suite (scoped payment tokens). OrderGuard was saying "we built an eight-layer system with signed mandates, learned risk models, calibrated review, million-agent simulations"; Stripe would say "Let AI agents trade. Keep control of every order." Hero: "Give agents the freedom to trade. Keep the authority to decide." Hero should be an interactive authorisation demo ("make the product itself the marketing"). Three capabilities before the eight layers: set the rules once and enforce them on every order; catch risks individual limits miss; know why every order was allowed, held or refused. Founder adds: show each "by example which would otherwise very possibly happen with autonomous AI agent trading". Three experiences: product site, developer experience, research and trust center (benchmarks, model cards, threat model, known limits). CTAs "Run the sandbox" / "Explore the API", not live brokerage. Keep Swarm Theater as "See how OrderGuard protects 1,000 agents working together". "Make the first 30 seconds radically simpler, the first two minutes interactive."
- **Origin:** ChatGPT (pasted), with founder edits
- **Status:** adopted and built
- **Why that status:** Founder on 11-16T02:23: "better to first establish what is the product and what it does, and then go through the story"; on 11-16T19:25: three Stripe-like features first, then problem, then solution.
- **Source:** 2026-11-15T21:55; 2026-11-16T02:23, 19:25

### Site storyboard order requested on 11-16
- **Type:** decision
- **Component:** C18
- **What:** Introduce the product and its three features, then the problem (with video), then the solution: signed mandate/human envelope, trusted data, swarm risk model, decision adapter, review queue, how it comes together, at scale, how it connects; close with "a thousand agents and a zoom in, then a cascade connecting that". A separate page shows "how the vision expands, what we currently have". A left-side navigation that "should not be common". First page should show "encryption, sandbox environment, so that it just does not give off a ledger form". "Run the sandbox" should take visitors to a developer place. "Signed, checked, and seen together... within the limits you signed, if the prices and facts are true, safe across all agents" is "too limited". "Most of the text is still not interactive... It feels self-exploratory, which is a bad cue."
- **Origin:** founder
- **Status:** adopted and built (in progress at end of slice)
- **Why that status:** Last site feedback in this slice is 11-16T19:25.
- **Source:** 2026-11-16T02:23, 03:16, 19:25

### Multiple pitches before picking one
- **Type:** decision
- **Component:** C18
- **What:** "Try to come up with multiple marketing pitches, crazy ones, then use that to come up with the best compelling pitch narrative philosophy." Act "as a marketing CMO" who attacks apparent market weaknesses. Ask him questions and give options where he is "struggling to communicate".
- **Origin:** founder
- **Status:** adopted
- **Why that status:** not stated
- **Source:** 2026-11-15T20:39, 20:55, 21:41

### Founder's view of his own role
- **Type:** finding
- **Component:** C18 (C17)
- **What:** "I let you do the entire development, and I only know the basics of it. Sometimes I don't even know the product philosophy, yet I'm trying to give you so many good ideas, all from a marketing perspective, on what functionality would really raise the eyebrows of people working inside Futu." "Most of the times I don't get technically outstanding nuances... from you... because you try to solve the issue, but you don't explore it."
- **Origin:** founder
- **Status:** adopted (as context)
- **Why that status:** Basis of the later rule "I build the hard core, others the rest".
- **Source:** 2026-11-15T20:39; 2026-11-16T20:05

### Disk space taken by Claude workspace images
- **Type:** open question
- **Component:** C18
- **What:** Asked what the Claude workspace images filling his disk are and whether unused ones can be deleted.
- **Origin:** founder
- **Status:** out of scope
- **Why that status:** Housekeeping, not product.
- **Source:** 2026-11-19T01:17

---

## Timeline

- 2026-11-02: Founder recovers earlier OrderGuard sessions and the launch-video chat from his old account.
- 2026-11-04 06:44: States the real goal: impress Futu's graduate programme; OrderGuard does not pick strategies.
- 2026-11-04 07:06: Chooses "AI agent safety against external input" over the exactly-once order platform, which he calls project number two.
- 2026-11-04 15:38: New chat builds "OrderGuard Verify" (claim extraction, truth store, "LLMs read and interpret. Code decides.").
- 2026-11-06 03:55–04:13: Founder can't see what is intelligent in Verify; demands every crunched number trace to filings, frontier models, a signed mandate.
- 2026-11-06 04:44: Drops Verify; decides to finish the original OrderGuard because an HR contact is waiting; asks for 10 hard injection cases.
- 2026-11-06 05:04: Defines the trigger graph and risk bucket ("sell robotics if liquidation >5%", detonation lab).
- 2026-11-10 00:49–01:01: "Build it in one go", no phases; drop the injection route if frontier models resist; "software is our moat".
- 2026-11-10 02:49: Audit brief lists four workstreams: Receiver, figure check, guard layers, attack lab.
- 2026-11-10 23:39: Thousand-agent simulator idea and "many loops of pre-trade authorisation" per envelope.
- 2026-11-14 02:25: Asks whether an ML model is needed at all; on-the-go per-agent mandates with semantic judgement.
- 2026-11-15 20:39: Marketing rewrite: swarm coordination, "middle cushion", model judging another agent's "spirit".
- 2026-11-15 21:55: ChatGPT's Stripe launch paste; founder reframes OrderGuard as "pre-trade infrastructure and a runtime harness".
- 2026-11-16 00:40: Long critique: craft component by component, numbers need scale, storytelling should unlock ideas.
- 2026-11-16 01:04: System One proposed; three questions (authorised, risk-acceptable, serves the delegated purpose); drift, herding and loops named as the unchecked long-horizon problem.
- 2026-11-16 20:05: Vision chat opened as "the R&D room"; calibrated reference to the portfolio's purpose is "our game".
- 2026-11-18 20:48: Exploration over research; drift in our own work; GPU via Codex.
- 2026-11-18 21:28: Team set: Opus as head of research, DeepSeek Flash as worker, Codex reviews; "short burst, tangible results".
- 2026-11-19 01:09–01:46: System One architecture question (LLM, ML, custom layers, distillation; "cognitive core"); ChatGPT's frozen-head-then-distil ladder pasted.
