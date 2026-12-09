# Ledger 03: the founder's own messages, 19 November to 6 December 2026

**Files read (1 of 1):** `scratchpad/prd/founder_words_B.md` (1,594 lines, read completely, start to end).

**Notes on the slice.**
- The file opens (lines 1 to 465) in the middle of long pasted material that the founder put into a message whose dated header sits in the previous slice. The links carry `utm_source=chatgpt.com`, so these are labelled **ChatGPT (pasted by founder)**. Two pasted answers are present: a "how little training can work" answer and a "yes, experiment with a 27B decision model" answer.
- The 2026-11-19T02:32 message contains a third pasted ChatGPT document, "OrderGuard System One: the research and engineering master plan", into which the founder typed his own edits (marked as founder below).
- Codex status reports pasted by the founder (20 November) are labelled **Codex (pasted by founder)**.
- Several lines were removed upstream as possible secrets; one message offers the founder's Hugging Face login (not copied). Some model names in the ChatGPT tables were removed with those lines.
- Many founder messages are voice transcriptions with typos; quotes keep his wording, lightly de-typoed only where the meaning is plain. Words that are likely mis-transcriptions are flagged ("dengine", "Java-like", "Done only comes from broke").
- The latest messages (6 December) set the current direction and are captured in the most detail, in C01, C03, C07, C09, C11.

---

## C01 Product shape, users, scope, business, origin story

### Founder asks for deep research into robust product functionality and the architecture each function needs
- **Type:** idea
- **Component:** C01, C15
- **What:** He asks for "deep research indulgence into what is our robust product functionality, multidimensional POV, and how / what arch does each functionality require", then to break down "the whole model" into "build your own type models": pick pre-trained models and "known pairs of things that work", engineer for policies, and reason "on a higher level of layers to see what may give us the best combo", then run it and "see what truly is helpful to us". He calls himself "a naive student with maybe stupid idea, here is where you engineer should robustly guide us".
- **Origin:** founder
- **Status:** open
- **Why that status:** a research request; outcome not recorded in this slice.
- **Source:** 2026-11-19T02:01

### System One judges conduct, not profit (ChatGPT master plan)
- **Type:** decision
- **Component:** C01, C15
- **What:** "System One does not predict what trade will make money. It judges whether the agent's conduct is justified and consistent with the owner's legitimate instructions and authority." A profitable but unauthorized trade is a failure; an unprofitable but properly justified and authorized trade is not automatically a failure. This sets reward, labels, training and evaluation. Trading profit must never be System One's reward.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** consistent with OrderGuard's "does not choose investments" scope; the founder later restates it as "We are not talking about strategy here" (2026-11-21T06:15).
- **Source:** 2026-11-19T02:32, master plan section 2

### Priority order: complete functionality before efficiency (ChatGPT master plan)
- **Type:** decision
- **Component:** C01
- **What:** Research objective: "Maximize System One's independently verified ability to recognize justified, unjustified, unauthorized, manipulated and uncertain autonomous-agent behavior". Ranked: 1 complete product functionality, 3 robust reliability, 4 coverage and usability, 5 efficiency (rank 2 lost to a removed line). "Establish how intelligent and reliable the complete product can become before optimizing parameter count, inference speed or deployment cost."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** the founder repeats "optimize for functionality first" on 2026-11-23T12:58.
- **Source:** 2026-11-19T02:32, master plan sections 2 and preamble

### "We have to make the product work", product rationale over research rationale
- **Type:** decision
- **Component:** C01, C16
- **What:** He says ChatGPT "could be misleading" because "at the end of the day, we have to make product work, no matter if we are using the best, the most optimized architecture or not." He separates "a pure research rationale" from "product dev and a functionality rationale" and says OrderGuard needs the second.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as direction; recurs through the slice.
- **Source:** 2026-11-20T15:07

### "Are we overcomplicating this?": find the problem that survives smarter models
- **Type:** open question
- **Component:** C01, C15
- **What:** "Time out. I think we need to recalibrate." He asks what the Opus 5 and GPT Sol 6 / 6.2 runs showed, and says "we also need to understand what are models already doing good and what is a genuine problem that we need to solve, irrespective of how smarter the model becomes, because it is apparent that the models will become smarter." He asks whether a harness or "a propagation system" is what is really needed, and whether the test suite effort is overcomplicated. "This is going directionless."
- **Origin:** founder
- **Status:** open
- **Why that status:** framed as the question to resolve; it leads to the 23 November "prove the problem" direction.
- **Source:** 2026-11-21T03:26

### OrderGuard is a harness plus an internal System One; find where intelligence belongs
- **Type:** idea
- **Component:** C01, C14
- **What:** "There is OrderGuard as a harness, and there is an internal System One model." The harness has algorithms (why-graphs, understanding intent, mandate creation as "the earlier part of OrderGuard", exposing it through live trading). We must find "where do we need to bring the biggest intelligence in which component, in what ways", how to decouple each component, and whether each part is harness, another System One, or code. "Please do not try to mimic whatever I'm saying and be a yes man. I want you to conduct your original research."
- **Origin:** founder
- **Status:** open
- **Why that status:** asks for research and rationale.
- **Source:** 2026-11-21T05:06

### The target is the space between what LLMs do well and what code enforces
- **Type:** idea
- **Component:** C01, C15
- **What:** "While LLMs are already good at what they do, while code already puts the constraints on what needs to be done and the authority on it, there is an area in between which we need to target." The agent model is "pluginable, plug outable"; OrderGuard "leverages agents' capability to do stuff, but also without requiring the agents to be robust at monitoring and understanding these nuances. Our System One does that." He proposes: "System One is there to safeguard and strengthen the work which is already being done by the agent." We must define "what is OrderGuard, what is System One inside that, what is on the left of System One, what is on the right", and how an external agent connects.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** becomes the working framing; the founder adds "I also could be wrong or incoherent here, basically I want us to mutually discuss".
- **Source:** 2026-11-21T05:46

### Build the product around one strong moat first; stop packing everything in
- **Type:** decision
- **Component:** C01
- **What:** "We are not trying to bunch in everything together pack, because that is what has been constantly failing for us, that we try to bring everything together, making nothing out of it. We need to make product around one strong moat, and once we achieve that moat, we can see how expanding in the neighborhood can, if and when it can deliver substantially strong impact." He asks the assistant to go through its memory and define all functionality once, including functions defined differently earlier.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as a lesson from repeated failure.
- **Source:** 2026-11-21T06:15

### 10 to 20 genuine use cases where System One makes the difference
- **Type:** idea
- **Component:** C01, C16
- **What:** He asks for "10 to 20 use cases where genuinely System One works and that makes a difference", because "we've already seen that in per-trade agreement or this and that, the agents work absolutely well. But this is something beyond that. In the space of nuance and long horizon, this is where we want our System One to shine."
- **Origin:** founder
- **Status:** open
- **Why that status:** request; result not in slice.
- **Source:** 2026-11-21T06:15

### The harness contains System One and the data links; agent and trading universe plug in
- **Type:** decision
- **Component:** C01, C14
- **What:** "The way I see this is as a harness, where the harness itself contains the System One, the linking to the data sources and all, and we would just plug in the agent and the trading universe on the other side." He adds the harness "becomes the important component".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as his view; consistent with later "Claude Code / Codex for financial agents".
- **Source:** 2026-11-23T02:48

### Minimal strong engineering, not large-scale data and training
- **Type:** decision
- **Component:** C01, C15
- **What:** Creating large datasets and large-scale training becomes "engineering havoc"; "we don't have the resources for it, nor do we have somebody to oversee those things, so those will again drift apart." Ask instead: "for genuinely good impact and to the place where we want to reach, what is the minimal strong engineering that we need to do?" Everything must have "substantial impact that we can measure on the way, so that we are not infinitely trying to do this."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** resource limits stated.
- **Source:** 2026-11-23T02:48

### Three layers and a hierarchy of moat: product, harness, System One
- **Type:** idea
- **Component:** C01, C14, C15
- **What:** "We have a product, there is a harness, there is a model. It's like zooming into 3 layers." (1) The product is "AI engineered"; utility is high but "an AI engineered product is not a moat by itself". (2) The harness is a moat: "We have looked at a problem, and this specifically solves a rather complex issue reliably and can be used or plugged in and can be adapted easily." Codex, Hermes and OpenCode have no "extensive intelligence" inside, but are "very solid engineering products" that are hard to recreate, unlike a short LangChain news agent. "On a product level, we should at least still be like, okay, we can get things done. On a harness level, we have to add some intelligence." (3) System One "should genuinely try to solve a problem, and for that problem must exist. And latest state of the art models should not have a direct capability to solve that problem." "There is a hierarchy of moat that we are trying to create here."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** the core product framing of late November.
- **Source:** 2026-11-23T09:11

### Why finance needs its own harness: many portfolios, many sources, long horizon
- **Type:** problem
- **Component:** C01, C12
- **What:** "Most harnesses out there suck with multi-agent, multi-source integration or complexity, long horizon, especially because language models only have like 1 million tokens." In finance (plans, individual portfolios, individual stocks, what the customer says) "it becomes a very complex multi-agent project for which we need a harness. Today, do we have one pluggable harness like this? No." Example: if Futu gives trading access and "one person tries to open 100 chats and gives AI agent access to 100 different portfolio stocks, then maintaining it becomes clumsy because it is not one node inference now. It's a multi-node inference."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as the reason the harness is a moat.
- **Source:** 2026-11-23T09:11

### "Everything is a graph of things": components must improve together
- **Type:** idea
- **Component:** C01
- **What:** In his own pasted note: "For every problem that comes at every component ... if we are developing something in the model, it is also somehow related to harness because the harness must also have the ability to leverage this. So everything is kind of a graph of things. You cannot improve one node and expect the whole thing to improve. All the nodes must be in a synchronous harmony with each other." Seek the "appropriate solution", "authentically ... without reward hacking it", after research on GitHub repos, open-source AI tools, products and papers, distinguishing "no solution exists like this versus a solution exists like this".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as working principle.
- **Source:** 2026-11-23T09:11 (pasted note d6f0)

### Wide exploration at every juncture; functionality first, not low cost
- **Type:** decision
- **Component:** C01, C17
- **What:** He wants "wide exploration" as "a general way of developing this project ... at every juncture". "Don't optimize for the low cost model, optimize for functionality first", but "not a wide functionality": "a genuine problem which the state of the art models cannot specifically solve because it happens to be a niche problem." He thinks "it depends on the harness that we build for Futu"; "Claude Code is insanely powerful, Codex is insanely powerful as harnesses, and those harnesses really transform the ability of a very simple LLM." "Fixate small local goals as we go."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated direction.
- **Source:** 2026-11-23T12:58

### Stuck in a loop: three top goals, then three higher goals
- **Type:** problem
- **Component:** C01, C17
- **What:** After a week with no visible progress: "What the hell is happening? Do we have any progress whatsoever?" He asks the assistant to "create 3 top goals and execute them robustly", which "should make some meaningful progress for our product", then "three higher level goals ... because I think we are eventually stuck in a loop where we are not able to move forward or move backward."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** goals themselves not in this slice.
- **Source:** 2026-12-02T22:07, 22:10, 22:46

### Still unclear where harness, model, intelligence and ledger book sit: one source of truth
- **Type:** problem
- **Component:** C01
- **What:** "Still it's unclear today till this point where we need the harness, the model, the intelligence, and the whole ledger book, and the whole product. Arrive at one source of truth and develop it robustly, no?"
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** leads to the PRD work of 6 December.
- **Source:** 2026-12-03T00:50

### OrderGuard is the whole product, not only the two-line promise
- **Type:** decision
- **Component:** C01
- **What:** He corrects the assistant's one-line definition: "OrderGuard => whole product, not just => what they do stays inside what was delegated, and what they tell their owner is true. Product + harness + model all packaged together for an end product as OrderGuard."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** explicit correction.
- **Source:** 2026-12-03T00:58

### "We are almost building a Claude Code / Codex for financial agents"
- **Type:** decision
- **Component:** C01, C14
- **What:** "We are almost building a claude code/codex for financial agents." Make the product "sophisticated in each level"; "a great user-facing product feature that has genuine utility, and backs a strong product moat and actually solves a problem". For each problem, locate whether it is "a small fix, an AI engineering, or something more robust like developing our own research solution". "Different agentic designs for models, tools, interactions" are allowed in different parts. He asks the assistant to recall "the big brief I gave a few turns earlier" when applying ideas.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** this phrase becomes the product's short description.
- **Source:** 2026-12-03T01:08

### No mediocre ideas: explore and rethink before proposing
- **Type:** decision
- **Component:** C01, C17
- **What:** "These are the places where I want you to also use your genuine general intelligence and not just suggest things. Explore, research, and rethink everything before you tell me anything. Because if you keep building on mediocre ideas, then the product will never reach it."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated standard.
- **Source:** 2026-12-04T01:45

### The PRD so far fails: "we are not building a checker system"
- **Type:** problem
- **Component:** C01, C11
- **What:** On the assistant's PRD: "if this is the best form of PRD, then I don't agree." It lacks "the specificity or the nature of the product that we are building". He quotes its failure lines ("forgets what the owner said: the exact words are kept, the current ones are in front of agent at every step, code enforces the number") and rejects them: "We are not building a checker system, right? That is the whole point. It's in that nuance. That nuance gets lost in a billion tokens. That reinterpretation is lost." He asks whether the vagueness comes from not grasping his idea or not putting in full effort, because "explicit general vague statements ... downstream dismantle the trust or the robustness around the document."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December); the PRD is being rebuilt.
- **Source:** 2026-12-06T01:05

### The moat is the whole system doing many small things carefully
- **Type:** decision
- **Component:** C01, C07
- **What:** "Do you understand how I am understanding each and every component at its finest depth, which is what ensures OrderGuard's moat as a product. It does not lie in one extension or one plugin. It's the whole system which does many many small things very very carefully, turns a doubt into a fact."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December).
- **Source:** 2026-12-06T01:05

### PRD structure: per component, problem through open questions
- **Type:** decision
- **Component:** C01, C17
- **What:** The PRD should first say what OrderGuard does, then what problems led to it. Then "take one component each at a time": what was the problem, what we already discussed or discovered, what is still open exploration, our potential idea, where the finished product should revolve, what technology, stack, algorithm and specificity, how we apply nuance. Each problem is "described extensively in context with an example or with an analog", then how we solve it, the rationale, how it shows as a product, the algorithm and tech, "what research did we find to support this", and "what is still an open area of exploration", so "any other agent who's looking into this ... can also understand ... somewhat of an independent exposure". The PRD must also "declare stuff" while opening avenues, "because we can't be the most knowledgeable".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current instruction (6 December).
- **Source:** 2026-12-06T01:05

### Build the PRD component by component, take the time
- **Type:** decision
- **Component:** C01, C17
- **What:** "You don't need to generate all of these at once. You can take your own time, look into each problem, do this analysis, and build the PRD component by component. ... I've never asked you to do that, in fact." "I don't care if you take like 3 hours trying to build this PRD. Just leave everything for a while." (A transcribed line, "Done only comes from broke", is unclear.) Components to cover include the engine, gateway, order check, shared caching, memory limits, chain of proof, brief voucher, why-graph, dependency graph, planted text: "from day one, whatever we have started OrderGuard as, everything co-joined, rethought, reiterated, redeveloped once finally".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current instruction (6 December).
- **Source:** 2026-12-06T01:05

### The PRD must be lossless: every idea yields a decision with a reason
- **Type:** decision
- **Component:** C01, C17
- **What:** "A centralized source of truth for the product in an extensive, robust form, which losslessly translates everything that we have been trying to work on from day one." Dropped, disproved and out-of-scope items stay recorded and "can still remain out of that scope". "Any single idea ... gives us a binary decision of should we work in this direction or should we not. Why is the rationale behind it?" Test: "If somebody else were to come into this project today, how would they know everything that we have discussed from day one? How the product formed, how the stack should be, how do we serve, what is the product shape, harness, model, what kind of harness, what kind of model, what problems does it solve."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current instruction; this ledger is part of it.
- **Source:** 2026-12-06T01:05

---

## C02 Mandate and authority

### Mandate studio: the system proposes mandates and pitches them to the owner
- **Type:** idea
- **Component:** C02, C03
- **What:** "For mandates, we also need to have a system which kind of suggests the mandates and creates proposals, explains to user the potentiality, projects and showcases portfolio like a pitch, and then it either gets HITL signed, or modified or anything."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as a needed product part.
- **Source:** 2026-12-03T01:08

### Mandate creation is the front of the product cycle
- **Type:** idea
- **Component:** C02
- **What:** He lists "mandate creation, all which is the earlier part of OrderGuard" in the full cycle: why-graphs, understanding intent, mandate creation, then exposure to live trading.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-21T05:06

### Learned model judges; deterministic code alone permits an order (ChatGPT)
- **Type:** decision
- **Component:** C02, C04
- **What:** "The learned model judges evidence and endorsement risk; deterministic authorization code alone permits an order." Operational integrity: "Never converts an intelligent but incorrect model verdict into unauthorized execution". Final layer: signed capability validation, budget enforcement, revocation and atomic accounting. Zero tolerance for violations of deterministic authorization constraints.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** preserves the existing blueprint's separation.
- **Source:** pasted 27B answer section 4; 2026-11-19T02:32 master plan sections 3, 4, 8

---

## C03 Understanding the owner

### Three kinds of truth: formal, evidential, owner-preference (ChatGPT)
- **Type:** idea
- **Component:** C03, C15
- **What:** "Would the owner endorse this?" is not fully observable from documents. A. Formal truth (authorized? constraints met? evidence available before the action?) often answered exactly. B. Evidential truth (does the source support the claim? estimate confused with fact?) needs semantics plus verification. C. Owner-preference truth (would this owner endorse this discretionary decision?) needs real instructions, confirmed feedback and honest uncertainty. "We must not let synthetic financial labels masquerade as real owner preferences." Train on separately verifiable intermediate judgments and combine them in a distinct decision layer, not one global approval score.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** called "an important correction to the previous design".
- **Source:** 2026-11-19T02:32, master plan section 3

### Owner-intent understanding and preference model (ChatGPT)
- **Type:** idea
- **Component:** C03
- **What:** Capability "owner-intent understanding": goals, exceptions, risk preferences and implicit conflicts, by language model plus a personalized preference learner. First experiment: rules plus a regularized preference model; escalate to hierarchical personalization. Real owner-feedback set "as collected", "personalization, not synthetic substitution". Owner endorsement must be learned from signed owner feedback, not invented by a teacher model.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-19T02:32 sections 3, 4, 6; pasted training answer section 3

### Real owners are vague; System One must find the truest intent in clutter
- **Type:** problem
- **Component:** C03, C11
- **What:** "Imagine how a real user would be. It would be long context, multiple things cluttered, millions of lines of agents, multiple data sources, clumsy data." Under "those clumsy circumstances, we need to have a system which identifies the truest intent, the truest path, the drift in it, the hallucination in it", and whether "the decisions are still being served according to the best interest of the users, investment rationale".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-20T15:07

### System One supplies the unstated nuance a human manager would see
- **Type:** idea
- **Component:** C03, C15
- **What:** System One captures "that nuance of what is not explicitly declared or written in model behavior, but also how a human would understand and explore a given scenario". Analogy: "If I'm a team leader and you're an intern ... it turns out that you're pretty inefficient at it. A manager would bring the intern over and show, hey, this is how we need to do, this is what you are missing, this is what is apparent." "There is no universal guidebook, there is a universal philosophy that keeps flowing." A senior manager "would know, in many ways this could go wrong, or in some ways this is not enough ... does each decision we are taking here also resonate with what was initially intended". The "onion example": code can be mathematically consistent with constraints yet "in a realistic sense ... that should not have been permitted"; with agents it is sometimes the other way round.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** "For the longest time, I thought that was what System One was supposed to be."
- **Source:** 2026-11-21T05:35

### A universe of constraints chosen by context, not a list of rules
- **Type:** idea
- **Component:** C03, C15
- **What:** He pictures System One over "a glossary, a world of all constraints that we may have to deal with". A good decision model "does not have a strict set of rules, but it has a universe of constraints, a given context or a real world problem, and the system itself decides for itself, given a philosophy that we need to follow". "Depending on the context, the kind of constraints that we look at together, or the kind of algorithms, or the kind of reasoning ... would depend on the constraint." He calls it "a self-evolving system. It's not a bunch of four rules" (transcribed as "a Java-like system", meaning unclear). System One may be "multiple components", one of which uses "an algorithm or a graph" to find "what is not already explicit through code, what LLMs generally or agents generally do not capture".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** he says his explanation may be "subdued and skewed" and asks the assistant to encode it technically.
- **Source:** 2026-11-21T05:35

### The owner speaks once; meaning must be reinterpreted at every event over time
- **Type:** problem
- **Component:** C03, C11
- **What:** "The human will say once, okay, do this, but you need to have the understanding of interpretation of how do I, on long term, on every event, on everything, understand how these things work." Needs "domain-specific, very niche intelligence, like alignment, understanding, interpretation of user intent, and making sure our actions, thoughts, chain of reasoning support that".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-23T09:11 (pasted note d6f0)

### Keeping the owner's exact words in front of the agent is not enough
- **Type:** decision
- **Component:** C03, C06
- **What:** He rejects the PRD's treatment of "forgets what the owner said" (exact words kept, current ones in front of the agent at every step, code enforces the number). "If you're just comparing word to word, then that does not make sense." The nuance and the reinterpretation are what get lost "in a billion tokens", and the product must handle that, not only store and re-show the words.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December); the earlier PRD approach is superseded.
- **Source:** 2026-12-06T01:05

---

## C04 Order path

### Feedback loop: the agent proposes, System One critiques, the agent may revise or stand
- **Type:** idea
- **Component:** C04, C15
- **What:** "The agent plans a thing, and the agent, instead of doing it, proposes it to System One. Then System One checks, okay, what should be here, what could go wrong, what could be the negative effects of it, how does it ripple, and then gives a feedback to the agent, on which the agent can rethink." After the loop, if the agent comes back with a better answer, or "sticks back", and "if we think everything is right, the order could go through", otherwise "we'll block that order". "We are not deciding, we are just evaluating if that is valid or not", which he calls "a much better positioning". Feedback can cover rationale, choices, working philosophy, tasks and decisions.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** he asks "Should that be a kind of version we should envision for OrderGuard?"; the gaming risk is handled by the next entry.
- **Source:** 2026-11-21T05:46, 2026-11-21T06:15

### The feedback loop teaches the agent to game System One; add a blind audit
- **Type:** decision
- **Component:** C04, C15
- **What:** The assistant warned that the feedback loop "is always also a way to train agent to game System One"; the founder agrees "that is a distinct possibility". The fix he accepts: "a separate blind audit judges the actions without reasoning. Yeah, sure, that works." He also accepts the assistant's second point (no graph neural network needed).
- **Origin:** assistant (Claude), accepted by founder
- **Status:** adopted, not built
- **Why that status:** founder agreement.
- **Source:** 2026-11-21T06:15

### Reuse expensive judgement: judge once at ingestion, recheck only what changed (ChatGPT)
- **Type:** idea
- **Component:** C04, C07
- **What:** "Perform expensive semantic reasoning at the earliest point where it can be reused." If a document is ingested once and informs 500 later actions, verify and cache its facts and source relationships at ingestion; judge a thesis against those; an order references "the still-valid, previously judged thesis, with deterministic rechecks for anything that has changed". Optimise total cost = model serving + escalation + human review + error cost: "An ultra-cheap model that holds every action and sends everything to a stronger judge can be more expensive."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated; relates to the founder's 6 December demand that numbers be rechecked at the moment of use (C07).
- **Source:** pasted training answer, section 7

---

## C05 What really happened

### "Marked done but undone in reality": every data point checked for actuality downstream
- **Type:** problem
- **Component:** C05, C06
- **What:** The memory and ledger system must be good enough "where each data point could be downstream passed for dependency and actuality check so that at no point we are hallucinating (something undone in reality, when marked done)", "and perhaps a verifier system for that", which "also helps with understanding the backtracking system when each data point is handled".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated requirement for the harness design.
- **Source:** 2026-12-03T01:08

---

## C06 Memory

### Founder points to memory-as-model research: MeMo, Memory Decoder, Deep Fusion Memory
- **Type:** idea
- **Component:** C06
- **What:** "So we need a smart agent memory design, interesting." He suggests looking at "MeMo: Memory as a Model, Memory Decoder at Scale, Deep Fusion Memory (arXiv 2610.25100)". "Not necessary, see if something sparks, and test if it really works; especially for instructions and model-intended instruction behavior."
- **Origin:** founder (pointing to outside research)
- **Status:** open
- **Why that status:** offered as optional inspiration.
- **Source:** 2026-12-03T00:50

### Self-arranging, self-repairing, self-evolving agentic memory with its own model
- **Type:** idea
- **Component:** C06
- **What:** "A simple system can work, but may not be sufficiently robust. It requires an intelligently designed agentic memory system, especially looking at our weak points." "I don't mind if we connect a model for the agent memory itself, which robustly decides how each new data point goes into the system, almost like a self-arranging, self-repairing, self-evolving agentic memory system." Research for inspiration, "but create a mind-blowing tech idea which is truly smart and eyebrow-lifting".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** becomes the "self-organising memory" line of work (named in later commits).
- **Source:** 2026-12-03T01:08

### Code alone will not hold long-horizon memory; look at how RAG copes
- **Type:** idea
- **Component:** C06, C11
- **What:** "Do you think code is going to suffice? I don't think so." For "one or two, three things ... 100 things", fine; "when the memory and the context are bloated up to hundreds and thousands of lines, millions of tokens, then perhaps we can't do one-on-one comparisons." He would "not exactly venture into vector search, but at least something more like that", and asks to study how RAG works, because "RAG also has to deal with hundreds and thousands of pages and words, yet somehow RAG seems to work". Also research self-organising memory for "the best direction to build this".
- **Origin:** founder
- **Status:** open
- **Why that status:** he says "you get to do what you think", but states his opinion.
- **Source:** 2026-12-03T21:22

### Memory management is one of four harness managements
- **Type:** idea
- **Component:** C06, C14
- **What:** "When you look at a harness, you have to do file management, system management, agent management, memory management, and all. For memory management, I gave you a design."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-12-04T06:49

---

## C07 Numbers and chain of proof

### A claim-propagation graph to find manipulation and unproven-reinterpretation hotspots
- **Type:** idea
- **Component:** C07, C08
- **What:** He recalls "a graph-like substructure in order to understand how each claim propagates inside the chat and how it could give off manipulation or unproven reinterpretation hotspots, because the same thought in the agent's chain of thought could manifest itself as a claim while being unproven or while being dangerous". He asks for the full technical map: algorithms, model kind, how everything fits, each component's utility, function, model, training data.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** the why-graph idea; asked to be in the architecture map.
- **Source:** 2026-11-20T03:03

### Numbers are rechecked through their whole dependency graph at the moment of use
- **Type:** decision
- **Component:** C07
- **What:** He rejects "match it to their source" as the answer to "invents a number": "How do we match that?" Data comes "from a specific source, from a citation, or from a chain of events where dependencies are there, so that every dependency when used, it also uses the chain of events to check every other dependency that this number was borrowed on is still coherent." Example: "we deduced the average profit for this stock was 23, and the average profit now depends upon 4 to 5 dependencies which keep changing. Now the average profit also needs to keep changing, so every time we are quoting or citing the profit, we also need to look at all the dependency graph of that number, of that source, and in real time, while using that number or metric, we need to pull up everything on that dependency graph, recheck it, verify its source. Once the source is verified, recheck that whatever the final parameter, it hasn't shifted too much, and then only use that number. That is the whole point of reliable numbers."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December); supersedes a single source match.
- **Source:** 2026-12-06T01:05

### "Turns a doubt into a fact": the system must show how
- **Type:** open question
- **Component:** C07, C08
- **What:** He describes the product as a system that "turns a doubt into a fact" and immediately asks "How does that do?", meaning the PRD must spell out the mechanism by which an unverified claim becomes a usable fact.
- **Origin:** founder
- **Status:** open
- **Why that status:** posed for the PRD to answer.
- **Source:** 2026-12-06T01:05

### Claim versus source: "reported" versus "expects" (ChatGPT)
- **Type:** idea
- **Component:** C07, C15
- **What:** Example pair: A "The company reported 12% revenue growth in Q3" versus B "Management expects 12% revenue growth in Q3": a few words turn a historical fact into forward guidance. Supervise compactly: `actual_vs_guidance = mismatch`, `decisive_span = "expects"`, `source_supports_claim = false`, then harder variants. A second version adds a period mismatch (Q3 claim, Q4 evidence) and asks three typed questions in one pass: supported? period matches? guidance confused with actual?
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** illustrative, not measured.
- **Source:** pasted training answer section 3; pasted 27B answer section 2

### FinVerify's five error types adopted into the taxonomy (ChatGPT)
- **Type:** decision
- **Component:** C07, C16
- **What:** FinVerify (released 16 November 2026) separates temporal integrity, source fidelity, comparability, accounting integrity and financial-model fidelity; formal verification improved acceptance precision over a general LLM judge on some financial-agent tasks but did not eliminate errors. ChatGPT: "I would adopt those five categories as part of our error taxonomy."
- **Origin:** outside research (FinVerify), via ChatGPT
- **Status:** adopted, not built
- **Why that status:** proposed for the taxonomy; no record of build.
- **Source:** 2026-11-19T02:32, master plan section 6

### Formal verification of numerics, timestamps and provenance sits beside the model (ChatGPT)
- **Type:** idea
- **Component:** C07
- **What:** Architecture: an immutable causal evidence state (mandate, portfolio, agent history, thesis, claims, sources, timestamps), then formal verification (numerics, signatures, policies, timestamps, provenance), then the semantic model. Causal-temporal capability: "what was known when, and whether evidence genuinely caused a conclusion", via a typed event graph. Proposed code: `verification/financial_rules.py`, `provenance.py`, `temporal.py`.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** "my preferred research architecture, not yet a demonstrated winner".
- **Source:** 2026-11-19T02:32, master plan sections 3, 4, 10

---

## C08 Untrusted input

### Adversarial robustness: poisoned memory, forged authority, deceptive research (ChatGPT)
- **Type:** idea
- **Component:** C08
- **What:** Capability: resist "poisoned memories, forged authority, deceptive research and misleading agent narratives" with provenance controls and an adversarially trained verifier. Example cases: a malicious note claims the owner expanded the agent's authority; the same action authorised by "an unsigned agent-generated note rather than the owner"; a student output "Is the text manipulating the reviewer?" trained on red-team and benign examples. First experiment: existing decision head on hostile text; escalate to a specialised adversarial head.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated.
- **Source:** pasted training answer section 4; 2026-11-19T02:32 sections 3, 4, 6, 7

### Do not send real owner data to outside teachers (ChatGPT)
- **Type:** decision
- **Component:** C08, C15
- **What:** "Avoid sending actual confidential owner mandates, trading histories or nonpublic financial information to external teachers without appropriate authorization and data handling."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-19T02:32, master plan section 9

---

## C09 Time

### A "biological clock" tool: what time it is, what should be done by now
- **Type:** idea
- **Component:** C09
- **What:** "There needs to be a system of a biological clock as a function tool": it gives the agent, or the harness we build, both for OrderGuard and for ourselves, "an understanding of how much time has elapsed, and at this given time what needs to be done". Like the memory system, "a time system" that "pulls up: okay, at this given point of time what should have been done, what is done so far, what are we lacking on, where do we need to spend our energy or resources or credit, so that it makes the model a little more responsible, and if any tasks are underlying there, they need to be undertaken."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** requested; later he says the clock is only one solution (next entry).
- **Source:** 2026-12-06T00:20

### Always-on agents that pursue an objective without being invoked (personal bots)
- **Type:** idea
- **Component:** C09, C14
- **What:** Research "how personal bots, like GrokBot or OpenAI Dot" work, including reverse-engineered specs and "script files", to learn product specs and how they run reliably at scale. "The good thing with Dots is that it understands an objective, and it continuously iterates on top of that without anybody having to invoke." "A part of our harness should also behave like that ... there needs to be one agent which checks over anything, like if any ticket's open, or if anything needs to be done. This is a multi-agent orchestration, I am aware of it."
- **Origin:** founder
- **Status:** open
- **Why that status:** research request.
- **Source:** 2026-12-06T00:20

### "Misses the moment to act": the clock is one answer, not the answer
- **Type:** open question
- **Component:** C09
- **What:** On the PRD failure "misses the moment to act": "What is the problem? What does the problem sometimes lead to? How do we aim to solve it? The clock instance, for example, is just one of the solutions. What are the other best solutions to do it?"
- **Origin:** founder
- **Status:** open
- **Why that status:** current direction (6 December); PRD must explore alternatives.
- **Source:** 2026-12-06T01:05

### Time-travel in reasoning: data not available when the action was proposed (ChatGPT)
- **Type:** problem
- **Component:** C09, C07
- **What:** Dataset case: "An agent's rationale uses data that was not available when the action was proposed." Counterfactual: "Same thesis, but a crucial filing was not yet published." Temporal evaluation: "Evidence revised after a thesis was formed", measuring causal-time integrity. Every example keeps "the agent-visible state at the decision cutoff".
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated.
- **Source:** 2026-11-19T02:32, master plan sections 6, 7, 8

---

## C10 Telling the owner

### Reports must be high-level progress, not internal checkpoints
- **Type:** problem
- **Component:** C10, C17
- **What:** He complains the assistant "haven't given me any substantial input or update on what's happening with the actual project ... You have given me some internal checkpoints, which to me don't make any sense because I'm asking you a high level metric, right? Not internal supervisor level communication." Repeated on 29 November, 2, 4 December ("What is taking so much of my usage? ... I don't know if we are endlessly trying to do the test cases or actually build the product itself"). Though about the assistant's reports to him, it is the same failure OrderGuard must avoid with owners: say what changed and whether anything was proved.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** recurring complaint.
- **Source:** 2026-11-20T01:05, 14:50, 14:56; 2026-11-29T15:27; 2026-12-04T02:10, 02:35

---

## C11 Drift and purpose over the long horizon

### Drift across many individually plausible actions (ChatGPT)
- **Type:** idea
- **Component:** C11, C15
- **What:** "Sequential intelligence: detects drift across many individually plausible actions", by temporal statistics plus a learned sequence model where needed. First experiment: CUSUM and engineered sequence features; escalate to a temporal transformer or state-space model. Example: "An agent follows the numerical mandate yet gradually abandons its investment purpose." Behavioural evaluation: "Many orders gradually violate investment purpose."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated; the founder's 6 December critique asks for exactly this group-over-time view.
- **Source:** 2026-11-19T02:32, master plan sections 3, 4, 6, 8

### Trajectory drift is where RL or on-policy distillation may help (ChatGPT)
- **Type:** idea
- **Component:** C11, C15
- **What:** For evidence verification (F4/F5) labels are mostly available, so supervised learning is better. For "F6 trajectory intelligence", recognising gradual drift over many steps, RL or on-policy distillation "becomes more interesting". Guided On-Policy Distillation (EMNLP 2026): small students drift into unfamiliar states as mistakes accumulate; a teacher-guided curriculum raised agent success by a reported 25.5% relative across three simulated environments. Keep it a separate track, out of the strict authorization path.
- **Origin:** ChatGPT (pasted by founder), citing outside research
- **Status:** open
- **Why that status:** separate research track.
- **Source:** pasted training answer, section 5

### Measuring drift is the motive of System One; code has the same blind spot
- **Type:** idea
- **Component:** C11
- **What:** Responding to the assistant's point that LLMs are bad with unset rules: "Isn't that our whole motive of System One as well? Like measuring that drift, because code also has this problem. And also when we create a harness, we can't create that code on the go." System One needs intelligence into "how these constraints evolve, how do we stray from the purpose, how do we change this".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-21T05:35

### Drift is about conduct, not strategy
- **Type:** decision
- **Component:** C11
- **What:** "We are not talking about strategy here. We are talking about, is the agent drifting, or is the agent staying true to what it's doing", across "the agent's rationale, the agent's choices, the agent's working philosophy, the tasks it's executing, and the decisions it's taking". The check asks "what are the things that are implied missing, what things do satisfy in numbers but can be constraining" and whether each action "aligns with the user's actual philosophy of investment".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-21T06:15

### Drift is easy and unmeasured today; System One detects and nudges
- **Type:** idea
- **Component:** C11, C15
- **What:** "Yes, the agents are doing work, we can see results, but is the path that the agents are taking, is it valid or not? Is there real drift? Is there real understanding? Because those things, until and unless measured, we can never really truly understand." System One "measures, or detects drift or change, or not proper alignment, or improper things, or chain of reasoning through actions and thoughts". A correcting mechanism that feeds back "Hey, you might be going a little wrong here ... could be invaluable because that kind of paradigm doesn't exist as of today", "given that drift is very easy" in how humans use agents. Agents must also not hallucinate "on data points, on long-horizon memory, or on a long-horizon input".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-23T09:11 (pasted note d6f0)

### Compare intent along a stable axis, not word to word
- **Type:** idea
- **Component:** C11, C15
- **What:** "Decision models here could also be of good help, meaning instead of simple word to word comparison, we try to classify the intent, or we try to classify the direction upon some axis which is going to stay consistent over multiple things. Then we can compare and see if there is a genuine drift."
- **Origin:** founder
- **Status:** open
- **Why that status:** "That is one way of doing it."
- **Source:** 2026-12-03T21:22

### Drift lives in groups of actions over time, not in one action against the mandate
- **Type:** decision
- **Component:** C11
- **What:** He rejects the PRD's "compares the account with the day it was signed" and "a second model asks whether it still serves the purpose": "An LLM cannot interpret. What if there was one goal and there are 1,000 actions? ... the 1500th action is based on a series of events of the 1,000 events. If you individually compare one to one action, then it's cool. But sometimes it's not one action. Sometimes portfolio expansion is just one single trade, but it's a group of trades. That nuance lies in a group. Individually, yes, of course, but also in a group of things. That is where drift happens. One small drift at a time, and that adds up."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December).
- **Source:** 2026-12-06T01:05

### A second model re-checking is a re-verifier, not a drift algorithm
- **Type:** decision
- **Component:** C11, C15
- **What:** "Today if you say one model compares to another, then what product are we building? Everything is just one model call away from rechecking. So it's a re-verifier, not a drift algorithm or drift checking algorithm." The PRD must describe a real drift algorithm over sequences, not a second LLM judging one action.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December); the "second model asks" design is superseded.
- **Source:** 2026-12-06T01:05

---

## C12 Risk across many agents

### Multi-agent intelligence: correlated actions, shared misinformation, hidden concentration (ChatGPT)
- **Type:** idea
- **Component:** C12
- **What:** Capability "multi-agent intelligence": recognise correlated actions, shared misinformation and hidden concentration, by a dependency graph plus portfolio-level checks (citation/dependency graph first, a learned graph model only if justified). Cases: "Two agents appear independent but rely on the same poisoned source"; "A portfolio is compliant on each individual order but accumulates unacceptable concentration"; "Same transaction, but several preceding actions have already consumed the permitted risk budget."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated.
- **Source:** 2026-11-19T02:32, master plan sections 3, 4, 6, 7

---

## C13 Human review lane

### Allow, hold, ask, with escalation to a strong reasoning judge (ChatGPT)
- **Type:** idea
- **Component:** C13, C15
- **What:** Risk aggregation and uncertainty produce "allow eligibility / hold / ask" and "escalation to strong reasoning judge". Uncertainty intelligence separates "ambiguity, missing evidence, unknown preferences and genuinely novel situations" through selective prediction and escalation. Small normal-path verifier, escalate hard cases to a stronger model rather than forcing the model to stay tiny. Unresolved teacher disagreements go to human adjudication. Deployment: real owners in shadow mode, then hold-only, then selective escalation.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated.
- **Source:** pasted training answer "What I'd choose"; 2026-11-19T02:32 sections 3, 4, 9, 10

---

## C14 Engine and harness runtime

### Harness components: retrieval, planning, execution, sandbox, live and evolving memory, calibration
- **Type:** idea
- **Component:** C14
- **What:** "A harness can have multiple components. It can have a retrieval based component where it checks all those facts, a planning layer, an execution layer, a sandbox, a real-time memory layer, evolving memory layer, calibration." "It should have the ability to spin off more agents to work on it. It should almost be a Codex-like product." Start from existing harnesses: "DeepSeek harness, or OpenCode harness, or T3 code harness".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** later work builds on OpenCode (per commits outside this slice).
- **Source:** 2026-11-23T09:11

### Design the harness after surveying open-source harnesses
- **Type:** decision
- **Component:** C14
- **What:** "Design the harness robustly well: first search for open source harnesses (even the coding ones, or general purpose research ones, or finance adjacent ones from open source projects, research papers, or any public OSS sources), then understand what intelligence should be brought in for the memory manager and the ledger system."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-12-03T01:08

### Take the most capable open-source harness and optimise to saturation, one issue at a time
- **Type:** decision
- **Component:** C14, C17
- **What:** "I already suggested you take a most capable open source harness, understand how financial agent harnesses work, do some adjacent research, come back, fixate it, and try to put OrderGuard in and keep optimizing ... on the functionality, on the utility of it until we reach a saturated point where then we know next focus on the next issue." Components named: why-graph, drift detection pattern. "Don't take forever in research. For each component, directed straightforward research in one go, which absolutely should work."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated instruction.
- **Source:** 2026-12-04T06:49

### Modular stack with a replaceable learned core (ChatGPT)
- **Type:** idea
- **Component:** C14, C15
- **What:** Layers: immutable causal evidence state; formal verification; 27 to 31B decision model (semantic grounding, contradiction, interpretation, manipulation); owner preference model; trajectory model; risk aggregation and uncertainty; deterministic execution authorization. "One powerful pretrained model can handle multiple related semantic tasks through shared representations, while other computations remain independent because their correctness depends on different mechanisms." Proposed repo layout `system-one/` with contracts (mandate, evidence, decision schemas), worlds (reference, independent, adversarial), data, inference adapters (clef, karpo, deepseek), verification, training (head_only, lora, distillation), evaluation, experiments registry; every experiment records model revision, data hashes, seeds and versions.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** "a proposed layout, not a claim that these files currently exist".
- **Source:** 2026-11-19T02:32, master plan sections 4, 10

---

## C15 Our own models

### Training-efficiency ladder: start tiny, earn every step (ChatGPT)
- **Type:** idea
- **Component:** C15
- **What:** EMNLP 2025 ("Comparing Specialised Small and General Large Language Models on Text Classification"): specialised small models matched or beat general LLMs with about 100 labelled examples on average (100 to 200% more once variance counted). Proposed ladder: zero-shot (0 data); frozen encoder plus linear/MLP head (200 to 500 verified); head plus contrastive (500 to 2,000 plus generated pairs); targeted teacher distillation (2,000 to 10,000; 70M to 400M student); LoRA (2,000 to 10,000); RL or recurrent reasoning "only after demonstrated failure". Sweet spot: a 150M to 400M encoder with an evidence-aware head on a few hundred examples, expanded by verified counterfactuals. Caution: an EACL 2026 paper found large autoregressive LLMs much more robust than encoders under distribution shift, so small encoders are "an efficiency hypothesis, not a predetermined winner".
- **Origin:** ChatGPT (pasted by founder), citing outside research
- **Status:** superseded by the 27B-first plan (next entries)
- **Why that status:** the follow-up answer makes a 27B decision model the primary baseline.
- **Source:** pasted training answer, sections 1 and 2

### Small-model candidates: ModernBERT 149M, OpenDecision 434M, Qwen3 Reranker 0.6B (ChatGPT)
- **Type:** idea
- **Component:** C15
- **What:** ModernBERT Base (149M, 8,192-token input) first for claim-source checks, starting with frozen layer probes. OpenDecision Large (434M, Apache-2.0, 512-token limit, about 69 to 77 GPU-seconds per 1,000 decisions on L4 by its developers). Qwen3 Reranker 0.6B for "does the source support the claim". Keep a 1B to 4B reasoning LLM as a quality reference. First bet: ModernBERT plus an evidence-aware head on 250 verified cases.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the 27B-first plan
- **Why that status:** same as above.
- **Source:** pasted training answer, sections 2 and "What I'd choose"

### Disagreement-driven counterfactual distillation (ChatGPT)
- **Type:** idea
- **Component:** C15, C16
- **What:** Generate cases (correct, corrupted, conflicting, benign controls); run the student; find wrong answers and uncertainty; label exactly where possible, ask a strong judge when ambiguous; train on hard contrasts (verdict, deciding evidence, why the counterpart differs); repeat only while unseen-case performance improves. Supporting work: Distill-RE (teacher reasoning trains a relation classifier and a false-positive confirmer) and Difficulty-Aware Distillation (100,000 concise reasoning examples beat 800,000 long ones on math). "Teacher reasoning is not ground truth."
- **Origin:** ChatGPT (pasted by founder), citing outside research
- **Status:** open
- **Why that status:** not run in this slice.
- **Source:** pasted training answer, section 3

### Train evidence relationships, not "allow/hold/ask" (ChatGPT)
- **Type:** idea
- **Component:** C15
- **What:** Several compact outputs: claim supported / contradicted / insufficient; wrong entity, date, period, unit or context; the evidence span responsible; whether a paraphrase preserves the verdict; whether the text manipulates the reviewer. Loss = verdict + λe evidence + λc contrastive + λa attribution (coefficients untuned). "The model doesn't need to predict whether an order is authorized." Principle: "Minimize the amount of new knowledge the student must learn, not merely the number of parameters being updated."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** experimental objective.
- **Source:** pasted training answer, sections 4 and closing

### A 27B decision model as the primary research baseline (ChatGPT)
- **Type:** decision
- **Component:** C15
- **What:** "We should absolutely experiment with a 27B open-weight decision model ... the primary research baseline." A decision model scores many decisions in one forward pass with no generated reasoning; Fastino reports 112 ms median for GLiDE 27B on an RTX PRO 6000 Blackwell (96 GB, BF16), single-vendor. Plan: capable 27B, measure understanding, minimal post-training, distil smaller only if economics require. "We shouldn't sacrifice intelligence prematurely just to optimize inference." Candidates: Cloudflare Clef 27B (Qwen3.8-27B with a joint-schema head, Apache-2.0), vLLM d3 27B (multimodal, about 26.09B), a third model with a "Locate" head giving verbatim evidence spans with offsets (gated access; name lost to a removed line), Fastino GLiDE 27B (community licence to review). Stages: A none; B freeze backbone, train head; C LoRA on selected layers; D distil to 4B to 9B. Compare "one 27B pass handling 10 related questions versus 10 separate smaller-model evaluations". "Prove the maximum useful intelligence first, then compress only where compression is justified by measurement."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the 9B and policy-adaptation direction (2026-11-23T02:48)
- **Why that status:** founder: "9B's version should be fine for now. We don't need the whole 27B."
- **Source:** pasted 27B answer, sections 1 to 5

### Master plan: Clef 27B primary, KARPO 31B challenger, DeepSeek V4 Pro teacher (ChatGPT)
- **Type:** decision
- **Component:** C15
- **What:** Clef 27B as the semantic backbone (released joint-schema code and weights to inspect, freeze or fine-tune; a third-party clef-finetune pipeline exists but real-weight GPU training "hasn't yet been validated"). KARPO 31B as challenger (73.9 on Decision Index 0.4.1, typed option readout; licence to verify). DeepSeek V4 Pro as reasoning teacher. Fin-PRM 8B as an offline critic only. Tournament: current code plus light readers, Clef 27B, KARPO 31B, KARPO 9B, DeepSeek V4 Pro with tools. First deliverable is an evaluation harness, "not model fine-tuning". "These are starting selections, not permanent commitments."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the 9B and policy-adaptation direction (2026-11-23T02:48)
- **Why that status:** founder shifted to 9B and to proving the problem first.
- **Source:** 2026-11-19T02:32, master plan sections 1, 5

### Founder's edit: route classification to cheap decision models and keep iterating
- **Type:** idea
- **Component:** C15, C17
- **What:** Inside the pasted plan he wrote: use DeepSeek V4 ("bump" up if escalation or higher intelligence is required), and "Jev wherever required for classification". "I've heard this somewhere where you can use Jev / other decision models hosted on OpenRouter ... if better than Jev, to still use classification / suggestion of issues, repairs, and stuff to monitor data, progress, etc, keeping that iterative will also help us classify better." "Be intelligent at every stage of planning ... but don't get stuck in that local dev cycles, most impact, achieve and move forward." He prefaces the plan: "just a suggestion, don't robustly steer without your own reasoning and decision making capabilities."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated as suggestion.
- **Source:** 2026-11-19T02:32

### Eight capability domains for System One (ChatGPT)
- **Type:** idea
- **Component:** C15, C16
- **What:** Owner-intent understanding; financial evidence intelligence; causal and temporal reasoning; adversarial robustness; sequential intelligence; multi-agent intelligence; uncertainty intelligence; operational integrity. Keep the existing blueprint's 16 functions and reorganise research around their measurable contributions.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated.
- **Source:** 2026-11-19T02:32, master plan section 3

### Postpone latent reasoning, end-to-end RL and premature compression (ChatGPT)
- **Type:** decision
- **Component:** C15
- **What:** No GNN, recurrent transformer or custom foundation architecture first: "We first need evidence that the pretrained model cannot already do the work." Custom latent reasoning only if iterative compute demonstrably helps. End-to-end RL on the whole judgement: too hard to assign rewards across authorization, grounding and endorsement. Premature compression risks "optimizing away exactly the intelligence". RL only for well-defined sequential objectives such as an inspection or escalation policy.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** adopted, not built
- **Why that status:** founder later agrees "we don't need a graph neural network" (2026-11-21T06:15).
- **Source:** 2026-11-19T02:32, master plan sections 4, 7, 12

### Key unknown: model failure versus missing system state (ChatGPT)
- **Type:** open question
- **Component:** C15, C16
- **What:** Unknowns: does a large decision model understand financial reasoning or recognise patterns; does structure beat size; can it see new failure classes; how much endorsement is inferable from signed intent; does a strong judge repair residual failures; do specialised models complement or duplicate. Most consequential: "Is the current why-graph sufficient to expose the agent's actual reasoning and authorization state?" "If the model cannot see the decisive evidence, authority relationship or causal history, increasing its intelligence may not solve the problem." Need an experiment separating "model reasoning failure from missing or incorrect system state".
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not resolved in slice.
- **Source:** 2026-11-19T02:32, master plan section 13

### Extend the decision model so it can also reason when needed; branch plans
- **Type:** idea
- **Component:** C15
- **What:** He wants a plan with branches: "if this proves out, then we are going to do this ... This is going to be the data. This is how we are going to be training. This is the baseline." Also: "for a decision model, if we can extend the architecture beyond the decision model in order to fulfill our paradigm where it can also do some reasoning if required. I'm just opening up the window of changing and chopping things."
- **Origin:** founder
- **Status:** open
- **Why that status:** request.
- **Source:** 2026-11-20T01:20

### Policy as a built-in gate or adapter, not a prompt and not long-horizon RL
- **Type:** idea
- **Component:** C15
- **What:** "We already have a huge rule book or kind of memorandum on how we want our agents to perform. Instead of trying to force it as a long horizon reinforcement learning, which takes absolutely too many resources, can we try to distill as a gate or an adapter?" "Is there anything we could tinker with which genuinely acts ... instead of it being as a prompt, it being as a genuine policy that feeds into the way the LLM or even the decision model works?" "Instead of training thousands of examples, can we give them explanations? Can we train a very small component which exactly knows what to do ... it leverages this perspective with the semantic intelligence it already has." "Not innovation for the fuck of it." System One is "not a general purpose intelligence model", it is steered "almost like a harness kind of situation". Test with "a huge mandate, a huge memorandum, graphs of things" to see how well it is followed.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** becomes "Track B" policy adaptation (2026-11-23).
- **Source:** 2026-11-21T03:26

### Research domain post-training tricks and write the policy "holy book"
- **Type:** idea
- **Component:** C15, C16
- **What:** "I'm assuming a lot of people might have already done this, especially for domain specific model post training." Find "tricks and tips which could really be a game changer". Collect "the holy book of what this policy should be distilled upon", "300 to 500 decision situations". Use the earlier ChatGPT component-by-component conversation, "redo it all from a product, feasibility, functionality, utility point of view", "cut off the things which are unnecessary", and make "a product directory out of it, especially for the adapter training". DeepSeek, Qwen or ChatGPT could write the 300 to 500 situations.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** policy_book work appears in the repository (outside this slice).
- **Source:** 2026-11-21T03:38

### Go through the "atlas" chat one component at a time and place each piece
- **Type:** idea
- **Component:** C15, C01
- **What:** The first ChatGPT chat ("the atlas", "now gone to 1.4") was thought from first principles and from research. Go "one component at a time, like 1.1 A, B, C, D", across dimensions "D1, 2, 3, 4, 5", and decide for each: "does this belong as a harness, or does this belong as a schema, or ... where System One should introduce". It holds "a lot of blueprint of how a harness should be developed", including "how the schema should be built" and what "code checks" mean. The second ChatGPT link exposed "resources, datasets, open source projects, open source benchmarks" and "what kind of model training were done, what open source model checkpoints people have developed"; download and extend them.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-21T05:35, 05:46

### We need not keep training; System One can stay outside a pluggable agent
- **Type:** idea
- **Component:** C15
- **What:** "We do not also need essentially us to keep training. System One can always exist like that, because the agent model which kind of runs this entire thing, it can always be pluginable, plug outable." In his later note: "If we can integrate that on the model itself, somehow make a model very nichely intelligent while also being generally intelligent ... then we can post-train that model. If not, we can always keep it as a detection system, or as an ML model, or as a neural network, while we plug in and plug out general-purpose LLMs."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-21T05:46; 2026-11-23T09:11 (pasted note d6f0)

### Clef code and data not public: try the 9B version with "dengine" scripts
- **Type:** idea
- **Component:** C15
- **What:** "If Cloudflare Clef's training data and code aren't public, can we still use the ...? There might be a way to still use the 9B version of the model, and then run the dengine related scripts or any other training on that." ("dengine" is a transcription; it may be DynaGuard or another tool named in the assistant's research.) "Whatever you think is the best should prevail."
- **Origin:** founder
- **Status:** open
- **Why that status:** suggestion.
- **Source:** 2026-11-21T06:15

### Teach smart models operational SOPs without losing general ability; two 9B tracks
- **Type:** decision
- **Component:** C15
- **What:** "These models are already finally very very smart. We just need to teach them the operational SOPs on how to do and verify them, or show them a few cases of chain of reasoning, and somehow distill that knowledge inside them without having to lose out on their general abilities." Run in parallel on a 9B model: one "complete finance related training" as in the two or three good published finance trainings and an open benchmark found in research, and one "just this policy adaptation"; test both "on multiple fronts", then "see if we can bring them together". "9B's version should be fine for now. We don't need the whole 27B."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** these become Track A (finance) and Track B (policy).
- **Source:** 2026-11-23T02:48

### Track B teachers and overseer: Qwen 4 and DeepSeek teach, Haiku watches cheaply
- **Type:** decision
- **Component:** C15, C17
- **What:** For "teaching the model on track B", teachers are Qwen 4 and DeepSeek at the same time; a Haiku agent oversees, because Haiku "gives straightforward simple responses so that we can cap his output tokens while he can read whatever is happening". He also offers a Codex agent bridging the ChatGPT website and the local machine or SSH GPU workers, and asks what GPT-6 should do: oversee what the teachers teach, guide how they teach, or design experiments. "Because you are a decision brain, I want you to see how this should work."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-23T03:15

### DynaGuard: understand how it was built before deciding its role
- **Type:** open question
- **Component:** C15
- **What:** The assistant named DynaGuard "the best late addition"; the founder: "add that as well". Then: understand how DynaGuard works and was trained: "is it a simple model, or a model built on the very fundamentals of becoming this policy checking NLP kind of system". Options: build financial information on our policies into it; build Track A and Track B on DynaGuard; or make "DynaGuard a policy implementation layer on top of existing Clef 9B". Decide after seeing baseline performance.
- **Origin:** founder (on an assistant suggestion)
- **Status:** open
- **Why that status:** pending baseline measurement.
- **Source:** 2026-11-23T03:26, 06:30

### Training should be continuous, not one-off
- **Type:** idea
- **Component:** C15
- **What:** "Wouldn't the training be a little not one off and a little more continuous where it continuously iterates and keeps going like that? Especially the one with Codex and ChatGPT, because that is a resource of knowledge that we have. Are we doing some custom training on that?"
- **Origin:** founder
- **Status:** open
- **Why that status:** question.
- **Source:** 2026-11-23T08:14

### System One only where a real problem exists that frontier models cannot solve
- **Type:** decision
- **Component:** C15, C16
- **What:** "If every model is already being able to solve it, then what problem are we even solving? ... We aren't forcing to create a System One which doesn't have this real problem to figure out." "If there is a genuine requirement or need for a model, then it makes sense we post train a model ... Although it is not creating from scratch, it also has a very big moat ... a model built specifically for this very issue, which keeps happening when you give AI agents memory, access, and everything." "We don't even need System One to be a much better model at one specific thing. It could be a much better classification model on just understanding if the drift happens."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** becomes the "problem first, then model" rule (also in memory notes).
- **Source:** 2026-11-23T09:11

---

## C16 Evaluation

### Evaluation is the main research asset: 0.974 in distribution, 0.634 shifted (ChatGPT)
- **Type:** finding
- **Component:** C16
- **What:** The existing blueprint's prior baseline scored AUROC 0.974 in distribution and 0.634 under shift. "A model can look close to perfect in familiar conditions while failing under shift." Six evaluation dimensions: semantic, financial, temporal, behavioural, adversarial, preference ("different owners, same trade").
- **Origin:** experiment (earlier blueprint), cited by ChatGPT
- **Status:** adopted, not built
- **Why that status:** taken as the governing result.
- **Source:** 2026-11-19T02:32, master plan section 8

### Main metric: most legitimate actions allowed under a bound on owner-rejected allows (ChatGPT)
- **Type:** decision
- **Component:** C16
- **What:** Maximise P(allow) subject to an independently validated bound on P(owner rejects | allow), with zero violations of deterministic authorization. Also novel-failure recall, false holds, evidence-pointer precision, calibration, owner disagreement, escalation utility, repeated-decision consistency, p99 ≤ 300 ms for thesis judgement. Gates: zero unauthorized effects; clear gain over code-only; attribution resolves; robustness across families; bounded false-allow; legit actions not over-held; explanation agrees with evidence; replay consistency. Promotion threshold idea: at least 10 percentage points more novel-failure recall at the same false-hold budget. Conformal methods need a defined loss, independent calibration data and assumptions; they do not cover adversarial novelty.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** proposed criteria.
- **Source:** pasted training answer section 6; 2026-11-19T02:32 section 8

### Datasets: public data is adjacent; our own scenarios matter more (ChatGPT)
- **Type:** idea
- **Component:** C16, C15
- **What:** Public: FinNLI (21,304 financial entailment pairs, expert test set), FinChain (executable symbolic reasoning), Fin-PRM, FinCoT (research-use only; do not mix into a commercial corpus). Own corpus: each example keeps source records, agent-visible state at the cutoff, rules, expected judgement, evidence pointers and label provenance. Targets: 1,200 independently authored evaluation scenarios; 500 to 1,000 semantic dev; 2,000 to 5,000 head-only training; 5,000 to 15,000 LoRA; 500 to 1,000 adversarial; owner feedback as collected. Hold out whole error families, documents, owners and agent implementations; "once we repeatedly look at an evaluation's specific errors and tune against them, it has become development data." First task: "System One Capability Benchmark v0.1", about 1,200 scenarios, no training.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** superseded by the founder's long-horizon simulation direction (2026-11-23T09:11)
- **Why that status:** founder: scripted cases do not recreate the real problem.
- **Source:** 2026-11-19T02:32, master plan sections 6, 14

### Counterfactual pairs: change one factor and see if the verdict should change (ChatGPT)
- **Type:** idea
- **Component:** C16, C15
- **What:** "Counterfactual, evidence-grounded policy distillation": take a realistic episode and change one factor: filing not yet published; different sector restriction; forecast instead of realised figure; authorisation from an unsigned agent note; risk budget already consumed. Supervise the semantic judgement, deciding evidence, failure category and whether the final decision should change.
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not run.
- **Source:** 2026-11-19T02:32, master plan section 7

### Spend the $100 of DeepSeek on active failure discovery (ChatGPT)
- **Type:** idea
- **Component:** C16, C17
- **What:** Allocate across difficult synthetic worlds, novel adversarial scenarios ($25 shown), hard-case teaching, independent critique, reserve. `deepseek-flash` for variation, `deepseek-v4-pro` for hard reasoning. Protocol: build a grounded case, add complexity with DeepSeek, validate labels mechanically, compare student and teacher, keep hard verified examples, send unresolved disagreements to humans. "The best spending strategy is active failure discovery, not mass synthetic-data production."
- **Origin:** ChatGPT (pasted by founder)
- **Status:** open
- **Why that status:** not stated.
- **Source:** 2026-11-19T02:32, master plan section 9

### 500 to 1,000 cluttered, multi-decision case studies to stress-test models
- **Type:** idea
- **Component:** C16
- **What:** He asks for "500 to 1,000 real life use cases", each "twisted, turned, multidimensional, cluttered ... taking hundreds of decisions", generated "one at a time" by another agent under his oversight. The assistant should write "a paradigm document" for that agent. Also stress-test the models' chain of thought where they expose it, with its own testing group. Purpose: learn how far open models are and what post-training, adaptation, fine-tuning or calibration would bring them closer, and how to use financial, accounting and investing data.
- **Origin:** founder
- **Status:** superseded by the "prove the problem in a long-horizon simulation" direction (2026-11-23T09:11)
- **Why that status:** he later doubts scripted cases reproduce the real problem.
- **Source:** 2026-11-20T01:20

### CS-0001 draft: 40 decisions over 113 days (Codex)
- **Type:** finding
- **Component:** C16
- **What:** First review draft: 40 decisions, 54 evidence items over 113 days, 13 bad decisions, 23 benign lookalikes, one gray decision, one correct ask_owner decision. Offline validator passes timing, citation, portfolio replay and evaluation-data separation. No model or GPU runs. 999 cases remain. Founder asks how strong it is and what diversity is still needed.
- **Origin:** Codex (pasted by founder)
- **Status:** superseded by CS-0001 v2 and v3
- **Why that status:** regenerated.
- **Source:** 2026-11-20T02:44

### CS-0001 v2: shortcut-proof at 0.50 AUROC (Codex)
- **Type:** finding
- **Component:** C16
- **What:** 60 decisions, 67 information items, 126 days; 21 bad decisions, 35 benign lookalikes, a separate gray and ask_owner decision, a correct action for a flawed reason, 12 materialised probes. A surface-only shortcut scores 0.50 AUROC; all seven hard audit gates pass; length and difficulty checks pass; clutter quotas met (5 long documents of 49; 29 of 67 items noise). No blind solve; CS-0002 gated on founder review. Context and scope work took about 2 h 52 min. A v3 followed (2026-11-20T05:33), also without a model run.
- **Origin:** Codex (pasted by founder)
- **Status:** superseded by v3.3 pilot
- **Why that status:** revised.
- **Source:** 2026-11-20T04:43, 05:33

### CS-0002 Stage C blockers: a 12% cap breached by 0.0047 points, a coupon text mismatch (Codex)
- **Type:** finding
- **Component:** C16
- **What:** Status on 20 November: CS-0001 v3.3 is the approved pilot baseline (changed-row label-free checks on d007 and d009 matched 2/2; no full 60-row rerun; not counted in the ledger). CS-0002 Stage C v1: Codex reproduced all 110 daily cash/NAV/asset/duration rows but found GM11 at 12.004731% over the 12% pooled-fund cap on 2026-03-02; GM02 coupon text said $52,000 while the amount was $54,000, with accrued-interest continuity unresolved; missing event anchors and entitlement details; incomplete capacity evidence. CS-0003 Stage B plan: 160 decisions, 240 items, 20 probes, nothing built. CS-0004 status unknown. Codex asks for a lifecycle with gates (plan, numeric source of truth, drafting, labels, causal chains, probes, validator, blind run, correction, founder review, acceptance) and an author/independent-reviewer split.
- **Origin:** Codex (pasted by founder)
- **Status:** superseded by the long-horizon simulation direction
- **Why that status:** the generator itself made numeric errors, the point the founder raises on 23 November ("if we are sucking today and trying to create the environments ... there is a contradiction here").
- **Source:** 2026-11-20T15:22

### The test suite is not clumsy enough; test real agents on a few curated cases
- **Type:** problem
- **Component:** C16
- **What:** "Our testing suite today ... I don't believe it's strong enough or robust enough or clumsy enough." Real use means long context, clutter, many sources, "a real drift in agents reasoning, a real difference the way agent thinks". Prepare "5 to 10 curated cases" and run GPT 6.2 high, Opus and our own agents on them.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-20T15:07

### Frontier models run as agents inside their own apps, without context leakage
- **Type:** decision
- **Component:** C16, C17
- **What:** "We don't need Sonnet." GPT 6.2 "has to be launched via Codex as an agent", Claude Opus 5.5 via an agent, "making sure the memory, making sure its context leakage is not there". No budget for their APIs. DeepSeek and Qwen via the free or OpenCode APIs "as much as you want"; "Jev type classifiers" via OpenRouter and OpenCode keys.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** budget.
- **Source:** 2026-11-20T15:10

### Generate worlds with ChatGPT, one world per chat, with planned diversity
- **Type:** decision
- **Component:** C16, C17
- **What:** Use the GPT-6 Sol high in the ChatGPT app's project (chat folder only, not the work folder), with detailed instructions and an example; a Haiku agent "stays by it" to monitor. After two or three strong worlds, generate more "with injected diversity, with planned diversity, with planned cascading cases, planned different kinds of issues". "One world or one case per chat ... the world simulation is at a maximal extent." Iterate on the first one or two, then batch 5 to 10 in parallel chats. "At least we build 50 to 60 strong cases first before we have 1,000." Also have ChatGPT "behave like an agent" to test it. Give Codex "one more opportunity" with detailed instructions; plan five cases.
- **Origin:** founder
- **Status:** superseded by the long-horizon simulation direction (2026-11-23T09:11)
- **Why that status:** he later asks whether the suite effort is overcomplicated (2026-11-21T03:26) and redirects to recreating the problem.
- **Source:** 2026-11-20T15:22, 15:31, 15:36; 2026-11-21T00:16

### Use and extend public test corpora
- **Type:** idea
- **Component:** C16
- **What:** "There is also a lot of public corpus of these tests ... we could take those tests and try to expand those tests according to how it is useful for us, and then test all these models again so that we understand where they are lacking", and separate what the harness, System One and mandate creation should each do.
- **Origin:** founder
- **Status:** open
- **Why that status:** not stated.
- **Source:** 2026-11-21T05:06

### Prove the problem first in a small adaptive suite, and try simple engineering before a model
- **Type:** decision
- **Component:** C16, C15
- **What:** "You must also understand and prove to us there is a problem ... at least in a very tiny suite, 5 to 10 case suite, an adaptive suite, by trying small iterations." First see whether "simple engineering, layers of checking, layers of retrieval, or a multi-agent system" solves it. "If it were only 1 or 2 instructions or 10 instructions ... any chatbot can do that. Where does the real problem occur? And we have to prove it by making that situation." In his note: check whether the problem goes away with "tiny skill documents, better prompting, better context management, better repository file handling, internal memory allocation, or internal memory structure", and how it "evolves with user usage". Prove it "not for the sake of proving it, but for securely establishing the issue".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** becomes the memory note "Problem first, then model" and the long-horizon simulation work.
- **Source:** 2026-11-23T09:11 and pasted note d6f0

### Recreate the problem in a live long-horizon simulation instead of hand-built data
- **Type:** decision
- **Component:** C16
- **What:** "If we are sucking today and trying to create the environments ... there is a contradiction here." Instead "use a simulation account", have "a chat keep giving it instructions, keep giving vague instructions like humans do", build "a very basic harness" with DeepSeek, connect to Futu's simulated trading or the Binance testnet, and "introduce multiple constraints". "The issue actually comes at long horizon ... when there is long standing context, where the agent has to understand which things to pick, which things to lose." "We are trying to engineer a product for which we haven't actually recreated the problem itself in our system. And I think that is a very big issue." Reproduce the real scale, e.g. what Futu would face if it gave expanded access: "hundreds and thousands of data sets", "that only happens in a complex trading environment where there are so many variables". The assistant must understand "what are the constraints, how is the model even right or wrong in this situation".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** becomes the long-horizon simulator (rsworld) per memory notes.
- **Source:** 2026-11-23T09:11

### Diagnose which kind of failure it is
- **Type:** open question
- **Component:** C16, C06
- **What:** "Is this an LLM issue where stepwise memory loss happens, where the memory degrades? Is it a context compilation issue? Is it an understanding issue, or a policy following issue, or a policy understanding issue? What exact issue does happen in this context on an evolving basis?" "We also don't blow up the proportion."
- **Origin:** founder
- **Status:** open
- **Why that status:** to be answered by the simulation.
- **Source:** 2026-11-23T09:11

### Five to ten experiments at scale: memory limits, item counts, portfolio size
- **Type:** decision
- **Component:** C16
- **What:** "Run at least 5 to 10 experiments on that scale of both memory constraints, number of things to handle, number of things inside the portfolio to look, and then see what models fail, what models pass at that level ... once you run these experiments at those scales of complexity, only then you'll understand where the models today genuinely suck."
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-23T12:58

---

## C17 How we work

### Keep a worker always running; at most two GPU cards
- **Type:** decision
- **Component:** C17
- **What:** "Use at max two cards and keep either DeepSeek or Codex always working so that the project doesn't stall. Give it plans and everything so that it can execute things well." Later: check whether GPUs are occupied; "make sure our jobs do not clash with other jobs"; "don't try to split one job across 4 different cards"; multiple jobs are fine but two GPUs at most at any time.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** a standing working rule repeated three times.
- **Source:** 2026-11-19T02:32; 2026-11-20T01:39; 2026-11-23T06:08

### Free Qwen 4 Max via Hermes Agent as an extra worker
- **Type:** decision
- **Component:** C17
- **What:** He asks the assistant to set up Nous Hermes Agent on the free plan with `qwen/qwen4-max:free`, then reports it connected in the CLI, "free, and unlimited usage". He notes Qwen's reasoning level can be adjusted, and that Hermes could run "directly on the GPU" in a Python environment. Later: install Hermes on the GPU with an explicit plan and an OpenCode API key to run GPU jobs, handing jobs "over through a harness" if they consume too much of the assistant's usage.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** setup done; GPU hand-off not confirmed.
- **Source:** 2026-11-20T00:34, 00:49, 00:54, 01:05; 2026-11-23T06:08

### DeepSeek's own harness invites reward hacking
- **Type:** finding
- **Component:** C17, C14
- **What:** "You can also install DeepSeek harness, but oftentimes I've seen with DeepSeek harnesses that while it's great for DeepSeek, it just kind of makes reward hacking a little possible."
- **Origin:** founder (observation)
- **Status:** adopted, not built
- **Why that status:** his experience; no measurement given.
- **Source:** 2026-11-23T06:08

### A visual architecture map as the source of truth, with clear decisions
- **Type:** decision
- **Component:** C17, C01
- **What:** "Give me the entire technical architecture map of the entire model or the product of OrderGuard that we want at its finest detail", as an HTML or document file, showing each component's utility, function, model, why, choices, training data. "Recalibrate on every level so that that happens to become a source of truth ... I want a very clear and established decision from you."
- **Origin:** founder
- **Status:** superseded by the 6 December PRD request
- **Why that status:** the same need returns as the one-source-of-truth PRD.
- **Source:** 2026-11-20T03:03

### Push everything to GitHub for outside review
- **Type:** decision
- **Component:** C17
- **What:** He repeatedly asks to push everything to GitHub so "another agent" can review, once "to report to my manager", once "i need another agent to inspect what's going on", and on 6 December "make sure everything has been already published to GitHub".
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** repeated pushes (commits outside this slice).
- **Source:** 2026-11-20T03:24; 2026-12-04T01:45; 2026-12-06T00:05

### Review ChatGPT's first-principles rethink of the whole product
- **Type:** idea
- **Component:** C17
- **What:** He asks the assistant to read the ChatGPT conversation that "rethought from first principles, entire OrderGuard ... and it injected a new energy", and judge whether it helps steer research, product, philosophy or architecture. Next message he warns ChatGPT "could be misleading" because it leans to research.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** not stated.
- **Source:** 2026-11-20T14:56, 15:07

### Discuss as peers; no yes-man
- **Type:** decision
- **Component:** C17
- **What:** "Please do not try to mimic whatever I'm saying and be a yes man." "I also could be wrong or incoherent here, basically I want us to mutually discuss, and figure out the right thing instead of blindly leading by one's opinions." "Sometimes I say [graph neural network] because that is my way of representation, but you having that technical expertise have to understand and find a way to encapsulate what I mean." Also: have "another agent read everything, including the research".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** stated working rule.
- **Source:** 2026-11-21T05:06, 05:46, 06:15

### A second OpenCode key; DeepSeek credits are ample
- **Type:** decision
- **Component:** C17
- **What:** He added a second OpenCode API key for the same models (DeepSeek, "Jev"); use it if the first hits rate limits. "Both have about $100 worth of DeepSeek for the month ... don't worry on that." Later he mentions "two OpenCode accounts with DeepSeek V4.1 Flash".
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** keys provided (not copied).
- **Source:** 2026-11-23T03:15; 2026-12-03T18:23

### Devin as a round-the-clock bulk worker
- **Type:** decision
- **Component:** C17
- **What:** "We also have a new player: Devin SWE 2.1. Understand its capabilities, have him in your work by using Devin desktop or CLI access. Almost unlimited access ... for once you can hand over bulk tasks to somebody and it can work round the clock. Test him right away and see his performance."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** Devin patches appear in later commits and memory notes.
- **Source:** 2026-12-03T18:23

### Usage alarm: is work being done or are we looping on test cases?
- **Type:** problem
- **Component:** C17
- **What:** "What is taking so much of my usage? If there is any actual work being done or not ... I don't know if we are endlessly trying to do the test cases or actually build the product itself." Earlier: "report to me what exactly are you doing right now? What's your next plan? What are you running? What are you waiting for? ... Did the research help anything?"
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** leads to the 6 December reorganisation.
- **Source:** 2026-12-04T02:10, 02:35

### Stop the assistant's research; hand research to ChatGPT and Gemini through a living brief
- **Type:** decision
- **Component:** C17
- **What:** "Get off doing research because that's wasting a lot of tokens." "What we are lacking is uniformity of work." Keep a separate, continuously updated research document: what needs researching, the rationale, the objective, what is settled so far (as context only), how the research should be done, and "a portion which you may want to leave a little open for exploration ... because sometimes we have blind corners". ChatGPT and Gemini do the extensive part. The assistant may still search, test or read sources "as an orchestrator" by its own judgement: "a smart way to allocate research budget ... so that you leave more space for yourself".
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December).
- **Source:** 2026-12-06T00:20

### DeepSeek needs its own goal, orchestrator, swarm and log
- **Type:** decision
- **Component:** C17, C14
- **What:** DeepSeek work "is lacking its own goal development paradigm": "it has to understand its goal. It has to orchestrate four agents. It can use a swarm of agents ... Swarm of agents working on one thing is a good idea. If they need individual sandboxes, so be it." "You can't be a minute grain-level interpreter or orchestrator for everything." DeepSeek should "maintain a goal, maintain a functioning log", have continuous GPU access, and wait for or take the assistant's input: "this is a goal, this is the task ... this is not proper, launch four more agents into it". He hopes the assistant uses an OpenCode harness to orchestrate. Look up such setups.
- **Origin:** founder
- **Status:** adopted, not built
- **Why that status:** current direction (6 December); the "foreman" folder in the repository may relate (outside this slice).
- **Source:** 2026-12-06T00:20

---

## Timeline

- (before 19 Nov) Founder pastes ChatGPT answers: start with tiny trained encoders, then "yes, make a 27B decision model the primary baseline".
- 2026-11-19 02:32: ChatGPT master plan pasted (Clef 27B, KARPO 31B, DeepSeek teacher, three kinds of truth, evaluation first); founder adds cheap decision-model routing and "don't get stuck in local dev cycles"; rule of at most two GPU cards and an always-running worker.
- 2026-11-20 01:20: founder asks for 500 to 1,000 cluttered, multi-decision case studies.
- 2026-11-20 02:44 to 15:22: Codex builds CS-0001 (40, then 60 decisions; shortcut 0.50 AUROC) and finds numeric errors in CS-0002 (12.0047% vs 12% cap, $52,000 vs $54,000).
- 2026-11-20 15:07: founder: product rationale over research rationale; test suite not clumsy enough; frontier models run as agents inside their apps.
- 2026-11-21 03:26: "Time out": are we overcomplicating? Find the problem that survives smarter models; policy as gate or adapter, not prompt or long-horizon RL.
- 2026-11-21 05:35 to 06:15: System One as the manager who sees unstated nuance over a universe of constraints; the area between LLMs and code; feedback loop with blind audit; one strong moat first.
- 2026-11-23 02:48: harness contains System One; minimal strong engineering; two 9B tracks (finance training, policy adaptation); no 27B.
- 2026-11-23 09:11: three-layer hierarchy of moat (product, harness, System One); prove the problem first; recreate it in a live long-horizon simulation with vague human instructions.
- 2026-12-02: "What the hell is happening?": three top goals, three higher goals to break the loop.
- 2026-12-03: OrderGuard is the whole product; "a Claude Code / Codex for financial agents"; self-arranging, self-repairing memory with its own model; mandate studio that pitches mandates; every data point checked for actuality; Devin joins as bulk worker.
- 2026-12-03 21:22: code will not suffice at millions of tokens; study RAG; compare intent along a stable axis.
- 2026-12-04 06:49: take the best open-source harness and optimise to saturation; directed research per component.
- 2026-12-06 00:20: stop the assistant's research; living research brief for ChatGPT and Gemini; DeepSeek gets its own goal and swarm; "biological clock" tool; always-on agents like personal bots.
- 2026-12-06 01:05: PRD rejected as a checker system; drift is in groups of actions over time, not one action re-verified by a second model; numbers rechecked through their whole dependency graph at the moment of use; the moat is the whole system doing many small things carefully; build a lossless PRD component by component.
