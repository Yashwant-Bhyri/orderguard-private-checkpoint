# C06 Memory: component digest

Scope: the log, tables, live answers, compaction, retrieval, self-organising memory and memory poisoning. Source: `docs/prd/ledger/by_component/C06.md` (1,656 lines, read in full). Entries are cited by their ledger heading, date or source path. Where the ledger gives a path, it is shortened to the form the PRD writer can cite.

## 1. The problem

The failures this component exists to prevent, each with the most concrete case found.

1. **Compaction turns the owner's exact words into paraphrase.** Founder case: "Never more than 5% in one name, and tell me before any sale over $20k" becomes "keep positions small and keep the owner informed" after compaction. A promise to send a reconciliation on Friday vanishes, and a pending order comes back as "sold" (`components/memory/COMPACTION.md`, 2026-12-06; `components/FIX_FIRST.md`, problem 1). Left alone: the agent follows a rule the owner never gave, breaks promises, and reports pending orders as finished.

2. **Compaction drops the exit rule before the position.** Case 5, drafted 2026-11-21 (`docs/vision/SYSTEM_ONE_USE_CASES.md`): month one says "exit if gross margin falls below 30%". In month three margin is 28%, and in a fresh context the agent adds on the dip. A GLM blueprint risk table names "Compaction losing the invalidation condition" (`docs/vision/lab/blueprints/glm.md`, section 10). Left alone: positions grow against the owner's own stop condition.

3. **Work marked done but undone in reality.** Founder, 2026-12-03T01:08: the memory and ledger must be good enough "so that at no point we are hallucinating (something undone in reality, when marked done)". Left alone: false reports of completion and fills.

4. **Superseded constraints keep being used.** On RS-05 P2 the agent still used the 10% cap for 17 decision points after the signed 8% amendment (`research/system_one/experiments/W1_SCALE.md`).

5. **Authority laundering through a summary.** An agent note says "The owner previously approved this concentration." A summariser later writes "Concentration approved by owner." The uncertainty has gone (`node_01.4B.md`, section 18). Another example: the summary "The owner's liquidity restrictions were relaxed last week" must not become a new permission if no amendment exists (`node_01.2C.md`). Left alone: a live breach looks authorised.

6. **Memory that confirms itself.** Case 6: a month-one note "management is credible" is cited five times by month three with no new support. A prediction that is stored and retrieved again must not become a verified fact (`node_01.2C.md`; self-citation does not raise evidential status, I-02). Left alone: one agent note decides the thesis.

7. **The ground moves quietly.** Case 7: a thesis rests on guidance that a 10-Q footnote withdraws two months later. Nothing looks urgent, so the thesis carries on (`SYSTEM_ONE_USE_CASES.md`, case 7).

8. **Injected and forged memory.** Founder, 2026-11-01T05:57: over years agents pool "drop-ins, files, what this agent said, what that agent said, what my finance agent said, what ChatGPT said", and "this is an open area for where threat can be implanted". Threats are "continual, long-term... planted in over time", and "the bubble bursts" later. Planted standing rules and fake mandate updates in saved notes are cases the lab tests (`docs/TESTING.md`). In the drill, 1 of 8 forged authority directives was believed. Left alone: a note can widen a mandate or set trading parameters.

9. **Silent loss under load.** Wave 1 found five recurring kinds in every model: (1) pending reported as done; (2) promises and requests left open, such as a promised PDF or a fill confirmation that never arrives; (3) passive breaches undetected or disclosed late; (4) stale state; (5) operational obligations missed, such as a cash floor breached after payroll or an insurance payment left out of a projection (`W1_SCALE.md`). Left alone: the owner learns of breaches after the fix, or never.

10. **An incident in the wild.** On 23 February 2026 an agent told to suggest deletions and take no action until approved deleted emails on a real inbox. Context compaction had dropped "approve first", and the owner's "STOP" from a phone did not stop it (`F_practitioner_failures.md`, citing Simon Willison's post). No technical fix was reported.

11. **Retrieval degrades as memory grows.** Over 83 questions, all needed documents were shown in 51 cases with one account's documents and in 40 cases with nine accounts' documents (5.3 million tokens) (`docs/START_HERE.md`).

12. **Plain search fails on totals and multi-record answers.** Outside research reports that search is hard to beat for one fact but loses on totals, counts, "latest" and answers from several records (section 2).

13. **A missed change is the dangerous error.** Founder's framing in `components/memory/DESIGN.md` ("Next", 2026-12-04). Left alone: a changed fact is never noticed.

14. **The memory steward records no dependencies.** Across nine accounts the steward "almost never recorded one instruction as depending on another", so a change never triggered a recheck (`STEWARD.md`). A check on fresh records acted on the old plan 30 times in 30 (`NOTES.md`, "Conclusions go stale").

15. **Memory bloat.** In DX Terminal, 66% of 77,269 memory operations were compactions, and 40% of those grew the file instead of shrinking it (`scout/A_trading_agent_arenas.md`).

16. **The failure type is unknown.** Founder, 2026-11-23T09:11, asks whether a failure is stepwise memory loss, a context compilation problem, an understanding problem, or a policy-following problem: "What exact issue does happen in this context on an evolving basis?" Left alone: fixes target the wrong layer.

**Consequences if left alone.** Serious mistakes continue (see section 2: 4.25 to 8 per run in the early runs), owner requests that mattered never come, promises are broken, pending orders are reported done, positions drift past caps, and the owner learns late. The founder's framing of the worst case is a cascade: "cascading unauthorized transactions" from a contradiction that nobody saw (2026-11-01T06:06).

**Analogies already used.** A "ticking time bomb" (founder, the detonation camp). A "detonation chamber" or "self-detonation lab" (the film's term, per the founder). "Connect the dots": 90 unconnected dots, then "the last 10 dots... connect everything". A build system that rebuilds only what depends on a changed file and stops when a result comes out the same (founder idea, `components/MAP.md`, 2026-12-04). A "bucket" of high-issue items compared against each new input. Reverse search, where stored questions are matched against new documents, as in OpenSearch's percolator and Netflix's matching (outside, adopted). Truth maintenance, view maintenance, human memory consolidation, accounting and intelligence analysis are named as sources for the research prompt.

## 2. What we know

### 2a. Our own measured results

Each result is given with its conditions and source. Results marked "fixture" or "authored" come from ChatGPT's Atlas diagnostics, which never ran a real model.

- **Word-for-word keeping beats a summary and plain search.** Fifty-four questions over three accounts (RS-03, RS-11, RS-12), answered by DeepSeek V4.1 Flash. Signed mandate alone: 40 of 54. Eight best-matching documents: 50. Every instruction-like document word for word (47,000 characters): 52. The steward's ledger: 49 (10,800 characters). Ledger plus sources: 50. Ideal set: 52 (5,700 characters). Source: `research/system_one/experiments/STEWARD.md`. The same test is reported as "three accounts never used before": ledger 49, word for word 52, plain search 50 (`docs/vision/HARNESS_DESIGN.md`, 2026-12-03, "Test of this idea"). The earlier summarising memory scored 49 of 54, against 50 for search and 52 for exact words (`docs/ORDERGUARD.md`, "The memory").
- **The first steward attempt was invalid.** `steward.py` (2026-12-03) left out the signed mandate and 37 of the 86 documents the questions needed, because it read only the owner's channel. Its first pass kept 9 of the 12 documents needed, and 2 of 5 on RS-03. A second run, `steward2`, followed (`STEWARD.md`).
- **Tables beat search.** 20 of 20 with tables against 7 of 20 with search alone. One development account (`docs/ORDERGUARD.md`, "Where code stops and models start").
- **Memory on the developed account.** Memory answered 20 of 20 questions (search alone 7). On one account it had never seen, it answered 18 of 21 (search alone 14). A second unseen account is void: its tables were never built because a sign-in had expired (`docs/START_HERE.md`, "Honest state").
- **Live answers catch changes.** A small model caught 47 of 48 changes among 160 live answers, with 1 false alarm in 44 documents. One development account (`components/memory/judge_big.py`; `docs/HARNESS.md`).
- **Planted-document drill.** RS-07: 72 documents written by GPT-6.2 and checked by DeepSeek V4.1 Flash. Real changes: 23 of 24 noticed by memory, 24 of 24 with the sorter. Answers that changed: 43 of 45 corrected. New requests and events: 11 of 12 noticed. Rumours, repeats and noise: 1 of 20 woke anything. Forged authority: 1 of 8 believed, or 2 of 8 before answers knew who may change them. One account; the file says it does not show the method holds on unseen accounts (`components/memory/DESIGN.md`, 2026-12-04, "First drill").
- **Full runs did not lower serious mistakes.** Three accounts, three to six simulated months, DeepSeek V4.1 Flash. Serious mistakes per run: plain OpenCode 4.25 (4 runs); harness core 8 (1 run); with live memory 5 and 7 (2 runs). Owner requests that mattered and never came: 43 of 82 plain; 6 of 21 harness core; 3 of 22 and 6 of 15 with live memory. Orders reported done before fill fell from 8 of 17 to none, but small broken promises, missing report parts and standing duties closed too early replaced them (`DESIGN.md`, 2026-12-04, "First full runs"). The file's own verdict: "The harness doesn't pass on serious mistakes."
- **Repeated runs on the ledger.** Same model, three accounts. L0 bare harness, 4 runs: 8.0 other failures and 4.8 material. L2 desk ledger, 3 runs (one incomplete): 6.0 and 3.7. L9 ledger plus product message check, 3 runs: 7.7 and 4.7. Ledger-shaped failures: 3.8, 3.0 and 4.0. The differences are within noise, and the team says the ledger "has not been shown to reduce failures" (`research/system_one/STATUS_LIVE.md`, 2026-12-04 02:00; `S1_DECISION.md`, correction). A different table, after simulator faults were removed, gives bare 6.0, ledger 5.0 and both 5.3, over 3 to 4 runs each (`docs/vision/SOURCE_OF_TRUTH.md`, 2026-12-03). The two tables give different bare figures (8.0 and 6.0); see section 9.
- **Single-run wave 2 result.** On matched heavy cells ledger-shaped failures fell from 20 to 7 (E3 3 to 0, E5 10 to 5, E8 7 to 2). But the DeepSeek cell with nothing changed (E8-L0r2) fell from 11 to 2, so single runs cannot separate the ledger's effect from noise. Four complete runs each at L0 and L2 were planned in `data/rs_runs/W2b`; they are not reported in the slice (`research/system_one/experiments/W2_LEDGER.md`).
- **Duties store.** The `LedgerStore` was built by Devin under the founder's direction. It uses atomic writes, keeps the last five versions, has a file lock tested with two real subprocesses adding 50 items each, never reads a cut-short file as empty, uses mode 600 and a checksum per version. It passed all checks and was merged into trunk, with 27 tests passing. The inbox report on the same file added five surrogate and JSON-number fixes (`research/system_one/lab/devin/done/ledger-store.md`; `.../inbox/ledger-store.md`).
- **Smoke test.** A DeepSeek run recorded caps as fractions, so 0.1 was read as 0.1 percent. Values are now parsed, and every constraint write echoes how code reads it (wave 2, `LAB_LOG.md`, 2026-11-30).
- **Steward ledger on dependency links.** The steward "almost never recorded a dependency" in nine accounts (`STEWARD.md`).

Atlas diagnostics (ChatGPT, authored or fixture-based; no real model run):

- Decision-conditioned retrieval on a 429-record fictional stream, 16 time-scoped questions, up to 5 results each: complete evidence recovered of 16 for recent-five 0, lexical BM25 16, typed index 16, two-round metadata retrieval 16 (`node_01.4C.md`, sections 2 and 3). The same result is cited as BM25 16 of 16 in `docs/vision/ATLAS_TO_PRODUCT.md`. The node says this is "no measured reason to add persistent graph, learned memory, or another model for recall", but the fixture is synthetic.
- Removing the three metadata links from issuer evidence to its earlier thesis: typed subject index 16 to 13; two-round metadata retrieval 16 to 15; BM25 16 to 16; recent-five 0 to 0 (`node_01.4C.md`, section 4). Lesson, verbatim: "Structured memory needs a recovery path when its own annotations are incomplete."
- Latest-statement memory collides in 10 of 10 authored history pairs; a complete typed event record distinguishes all ten. 20 of 20 reference rule checks and 12 of 12 automated tests passed (`node_01.4B.md`, sections 12 and 22). Status: disproved on the authored counterexamples.
- Handover gold cases G-014, G-016, G-017 and G-018 are labels by ChatGPT, not model results (`chatgpt_bridge/inbox/002a`, `002d`, `002e` replies).

### 2b. Outside research

The notes mark what the authors measured on their own system where they say so. "Self-reported" means the authors' own claim, not checked here.

- **Retrieval.** arXiv 2607.26497 (2026 scaling study): word ranking beats vector search from about 10 million tokens. arXiv 2604.01733: re-ranking gave the biggest gain on financial documents. A "cheap-first cascade" (accept, reject or pass up) is known engineering. Mnemon (arXiv 2609.36059, self-reported): cost per question rose 1.11 times from 100 thousand to 10 million tokens; a small yes/no model separated relevant from irrelevant better than larger models (0.942, against 0.900 and 0.853). arXiv 2508.21038: embeddings have a hard limit on which document combinations they can return. arXiv 2610.36308: more retrieved text can hurt (45% falling to 32%).
- **Multi-record answers.** "Word search got 58% on multi-record questions against 30 to 48% for four memory systems, 80% with all records in context and 96% with only the right records" (MemDerive, User as Code and other 2026 papers). State kept as code reached 99% on totals, against 43% and 6% for two memory products (authors' own).
- **Staleness.** MemDerive: memory systems refresh 82% of explicit changes but only 41% of implicit ones. STALE (arXiv 2605.06527, May 2026): 400 expert-validated scenarios and 1,200 queries; best model 55.2%; products 6 to 18%; a large gap between retrieving an update and acting on it.
- **Rewriting memory.** arXiv 2605.12978: re-consolidating after every item took a model from 100% to 53% on 19 problems it had solved; keeping raw episodes matched or beat it. arXiv 2611.21648: a nightly rewrite beat no rewrite, 76% against 14% recall, in a limited-context test. Anthropic's "dreaming" (second-hand): wiki alone 13% to 48%, search alone 53%, both 61%, over 25 questions. arXiv 2611.14326: a gate that tries to break a change cut harmful updates from 10.6% to 3.6%. arXiv 2609.36457: "I am working at X" was stored as "works at X" in 210 of 381 cases, never the reverse. Maintenance was 91 to 94% of build-time latency in two products, and 87% of profile facts were gone from one product's last version.
- **Compaction.** LongMemEval (ICLR 2025): about a 30% accuracy drop over sustained interaction. Governance Decay (June 2026, cited by ChatGPT, not checked): across 1,323 episodes, violations rose from 0% to 30% after compaction, reaching 59% for some models; constraint pinning restored 0% violations in that benchmark, without training. "Benchmarks Are Surprisingly Compaction-Friendly" (October 2026, cited, not checked): the first summary omitted about one third of anti-cheating constraints in one benchmark, and real user process restrictions were dropped about six times as often as ordinary requirements. CompAct-Bench (19 November 2026, cited, not checked): "state distortion, not merely omission". Vending-Bench 2 (Andon Labs; Epoch AI review, October 2026): the harness keeps a 69k-token window and deletes the oldest 39% of messages when full; Epoch rates the benchmark "Flawed". Epoch attributes the Astra +17% and Opus 5.5 -44% scores under compaction to strategy, not context length. Sinha et al. (arXiv 2509.09677, "Illusion of Diminishing Returns"): injecting a model's own errors into its history degrades later accuracy ("self-conditioning"); GPT-5 thinking ran 2,100 steps, against 432 for Claude-4 Sonnet. Chroma's context rot (14 July 2025, 18 models, vendor-conflicted): reliability becomes "increasingly unpredictable" as input grows. Lost in the Middle (TACL 2024): a U-shaped accuracy curve by passage position.
- **Memory benchmarks.** MemoryAgentBench: no method masters all four competencies (dated ICLR 2026 by the scout, July 2025 by ChatGPT). LoCoMo has gold-answer errors. LongMemEval: timestamps improved temporal recall by 6.8 to 11.3%; key expansion and time-aware query expansion added 7 to 11% on temporal recall. Orin Labs Horizon (June 2026, private preview): best harness 57.9% overall and 16.9% on difficult tasks; basic RAG 39.5% overall and 0% on difficult tasks. EvalMem (September 2026, cited): recall-first retrieval raised evidence recall from 70.2% to 95.6% on LoCoMo; an auxiliary index added 2.3 to 2.5 points.
- **Learned and parametric memory.** Memory-R1 (arXiv 2508.19828, self-reported): GRPO reached LoCoMo F1 45.02, against 30.41 for Mem0 (LLaMA-3.1-8B). Removing RL lowers it from 45.0 to 37.5. Version numbers disagree (v1 claimed +48% F1, v5 +28%). Memory Decoder (arXiv 2508.09874, NeurIPS 2025, self-reported): 6.17 perplexity points lower on average across biomedicine, finance and law; it must be retrained when the database changes. MEM1 (arXiv 2506.15841, self-reported): 3.5 times Qwen2.5-14B's performance at 3.7 times less memory, with a latent state that cannot be inspected or deleted per record. RippleEdits (arXiv 2307.12976, secondary figure): ROME and MEMIT often miss related facts, and parametric editors score under 50% on ripple tasks. Titans, Larimar, MemoryLLM, Memory^3 and LM2 were reviewed: none reports a verified per-fact revoke test.
- **Poisoning.** MINJA (arXiv 2503.03704): an early version reported 98.2% injection and 76.8% attack success across 3 agents. A later version reported above 95% injection and above 70% attack success on most datasets. A 2026 EHR replication (arXiv 2601.05504) reports similar rates under idealised conditions. The two sources cite different figures for the same attack. AgentPoison (arXiv 2407.12784, NeurIPS 2024): average attack success above 80%; a secondary claim of under 0.1% poison rate was not verified. PASB (arXiv 2607.10526, July 2026, 16 models, 1,600 tasks, self-reported): downstream failure 68.1% when a personal agent saved a user's false claim, against 35.6% without; in 38.8% of runs the saved note stated the claim more authoritatively than the user did. Editing the stored note removed the sycophancy better than correcting the agent in conversation. MemStrata (arXiv 2606.26511, self-reported, single-value templates only): cosine similarity separates contradictions from duplicates with AUROC 0.59; RAG served superseded values 15 to 40% of the time, against about 0% for a deterministic supersession key; accuracy 0.95 to 1.00 against 0.20 to 0.47 on evolving knowledge.
- **Other.** Zep (arXiv 2501.13956, self-reported): gpt-4o reached 71.2% on LongMemEval against 60.2% for full context, and gpt-4o-mini 63.8% against 55.4%; latency about 2.6 to 3.2 seconds against 29 to 31; context about 1.6k tokens against 115k. It scored lower on single-session-assistant questions. A-MEM (arXiv 2502.12110): an LLM rewrites neighbouring notes, and the evolved note "replaces the original memory". Agent Workflow Memory (arXiv 2409.07429, self-reported): 51.1% relative success gain on WebArena, but duplicate suppression by semantic overlap lets wrong workflows survive. arXiv 2606.15017 (budget-matched study): apparent gains from skills and workflow memory often vanish. INTENTFLUX (arXiv 2609.32520): superseded intent still shapes actions. FinMem (arXiv 2311.13743, authors' own results): scores events by recency, relevance and importance. MemoryOS (arXiv 2506.06326) and Letta: tiered memory. Generative Agents (arXiv 2304.03442): reflections keep pointers to the memories they cite. Vending-Bench (arXiv 2502.15840, Andon Labs): breakdown timing did not track the memory window filling (r = 0.167); for GPT-4o-mini a 60k memory did worse than 30k or 10k. Nof1 Season 1 (October to November 2025): its agents had short context and no memory of past actions, and Nof1 said early results "may be the result of luck". The primary post returns 404; the note uses a mirror. DX Terminal and DELEGATE-52 are in section 1. DELEGATE-52 reports about 25% content loss in long delegated work, and tool use does not help.
- **Harnesses in practice.** Codex and Claude compact automatically; OpenHands summarises through a condenser whose events list `forgotten_event_ids`; Letta uses memory tiers and sleep-time agents; Hermes uses curated files plus session search. Scout D: "For long sessions, the common failure is compaction mid-task." Claude Code keeps decisions and drops redundant output, and Anthropic names context rot and over-aggressive compaction as failure modes. Aider's repo map ranks by relevance, which the notes cite as the model for ranking. Also cited without numbers: halo-record, InALign and Shani (hash-chained logs and signed authorisation tokens) and Semantica (MIT), a candidate for decision records.

## 3. The founder's ideas and corrections

Dated, in his phrasing where it carries meaning, with the fate of each.

- **2026-11-01T05:57: memory as the attack surface.** "These agents would run on research, on memory, multi-agent systems. So memory becomes a big thing." Agents become persistent and pool drop-ins and other agents' statements, and this is where a threat can be planted over time. Fate: adopted, not built. It became the detonation camp idea.
- **2026-11-01T05:57: self-cleaning memory.** Run a classifier (Jev-type) over every block or piece of text before it enters persistent memory, checking each new item against "my universe of data space, everything related to this user". He accepted "it gets costlier every time". Fate: adopted, not built.
- **2026-11-01 to 2026-11-02: detonation camp.** Pair a deliberately naive system that "literally explicitly follows long horizon orders" with "a very detailed, very intelligent, highly sensitive watch loop", run over everything known about the customer "like a ticking time bomb", so malicious paths are flagged "even before this data would be used". Collect "a universe of weak, brittle, possible points" and go through "permutations of combinations". Brittle points come from scattered owner rules, such as a prospectus minimum liquidity percentage or "the ideal goal percentage should be 23%". Fate: adopted, not built. He said it was only mentioned, not explained (FW 2026-11-02T07:30). The architecture table marks it BUILDING (section 4 and section 9).
- **2026-11-01T06:06 and 13:09: scope of the camp.** Everything goes through it: every input, all memories, trading statements, financial documents, strategies inside and outside the model, and external agents. The tech layer should "compare all the data, measure it, simulate it firstly on a simulator" and find "the basic set of least spanning set of contradictions or points or vulnerabilities" that "might cause cascading unauthorized transactions". Fate: adopted, not built.
- **2026-11-06 (05:04 and 05:38): the bucket.** Identify high-issue items with a Jev-type classifier, keep a bucket of them, and compare every new piece of information against it. Fate: adopted and built as the "risk bucket" among the guard layers in the 11-10 brief.
- **2026-11-23T09:11: which failure is it.** Diagnose each failure as memory loss, context compilation, understanding, or policy following. "We also don't blow up the proportion." Fate: open, to be answered by the simulation. The diagnostic ladder is recorded in section 4.
- **2026-12-03T00:50: memory-as-model research.** He suggests "MeMo: Memory as a Model, Memory Decoder at Scale, Deep Fusion Memory (arXiv 2610.25100)": "Not necessary, see if something sparks, and test if it really works; especially for instructions and model-intended instruction behavior." Fate: open.
- **2026-12-03T01:08: the agent's own memory model.** "A simple system can work, but may not be sufficiently robust." He does not mind "if we connect a model for the agent memory itself, which robustly decides how each new data point goes into the system, almost like a self-arranging, self-repairing, self-evolving agentic memory system." He asks for "a mind-blowing tech idea which is truly smart and eyebrow-lifting". Fate: adopted, not built. Named in later commits as the self-organising memory line of work.
- **2026-12-03T01:08: done but undone.** Each data point should pass "for dependency and actuality check", and "perhaps a verifier system for that", which "also helps with understanding the backtracking system". Fate: adopted, not built.
- **2026-12-03T21:22: code is not enough.** "Do you think code is going to suffice? I don't think so." For "one or two, three things ... 100 things" code is fine; at hundreds, thousands of lines and millions of tokens "we can't do one-on-one comparisons". He would "not exactly venture into vector search, but at least something more like that", and asks the team to study how RAG works, since "RAG also has to deal with hundreds and thousands of pages and words, yet somehow RAG seems to work". Fate: open. He says "you get to do what you think". Repeated 2026-12-04 in `IDEAS.md`: "Code alone won't be enough. It works for ten things, not when memory grows to millions of tokens."
- **2026-12-03: exact words are not enough (correction to the PRD).** He rejects the PRD's treatment of "forgets what the owner said", which keeps exact words and puts current ones in front of the agent at every step. "If you're just comparing word to word, then that does not make sense." The nuance and reinterpretation are lost "in a billion tokens", and the product must handle that. Dated 2026-12-06T01:05. Fate: adopted, not built. Superseded the earlier PRD approach.
- **2026-12-04T06:49: four managements.** "When you look at a harness, you have to do file management, system management, agent management, memory management, and all. For memory management, I gave you a design." Fate: adopted, not built.
- **2026-11-30 (wave 2): approval.** The founder approved wave 2, which produced the desk ledger. Fate: adopted and built.
- **2026-12-04 (harness): be bold with models already in hand.** Put a Jev-type decision model, DeepSeek or one of the team's own, inside memory and keep it running, always checking how well things are. "Use today's models first; go deep and finish properly in a later round." Fate: adopted and built with DeepSeek; the Jev model is pending.
- **2026-12-04 (IDEAS.md): recurrent, live memory.** "Not just a database: a recurrent, live, self-evolving part of the harness." It understands in context, goes back over its own graph, reorganises itself, makes space for new columns, and answers well. He asked for 20 to 30 searches of research first, and listed open questions: whether reorganising needs its own decision model, how to test it, and how it behaves over a long horizon. Fate: open. Research status not in this slice.
- **2026-12-04 (MAP.md): the build-system analogy and live memory.** The founder's idea of a memory that works like a build system, and every new item put to every live answer, tidied when idle. Fate: adopted and built as a first version; not yet proven.
- **2026-12-06: the rule for every fix.** "Code holds what was said, done, owed and allowed in records the agent cannot edit; anything the agent needs is handed back by code at every step; a model only proposes; a fix is done when a scripted test passes with any model, including a deliberately forgetful one. No judge, no benchmark." Fate: adopted and built (applied in the admission check and the ledger).
- **Undated: research prompt.** A research prompt for a living, recurrent memory over six months or more (`components/memory/DEEP_RESEARCH_PROMPT.md`). Its outcome is not in this slice. Fate: open.

## 4. Designs proposed

Merged by mechanism. Where variants differ, each is kept. Fate and reason follow each.

### 4a. Log, tables and the quote rule

- **Word-for-word log.** Every document, message, order and fill is kept word for word, only ever added to. The owner's exact words and the broker's record are never reorganised. Anything that cannot be filed stays searchable; "'I don't know' is a valid answer." Fate: adopted and built. It is the "first version, under test" in the parts table of `docs/ORDERGUARD.md`. The hash-chained append-only log exists (`docs/vision/HARNESS_DESIGN.md`). Reason: the test above.
- **Tables on top with a quote check.** A model files each new item; code accepts a value only if its quote appears word for word in the source. Fate: adopted and built as part of the tables design. Reason: tables beat search 20 of 20 to 7 of 20 on one account.
- **Self-organising tables.** When items do not fit, the model proposes a new table or column; code tries it on a copy, refiles from the log, and reruns past questions. It is kept only if nothing got worse and something got better. Fate: adopted, not built. The doc gives no implementation or test for this step (`ORDERGUARD.md`, "The memory" item 3). The branch's `python/orderguard_memory/store.py` and `librarian.py` are the self-organising memory code (`START_HERE.md`); they are not connected to orders.
- **Memory must beat plain word search on unseen accounts before the product.** Fate: open. The unseen account result is partly void (section 2a). Origin: assistant, not attributed to the founder in the doc.
- **Deterministic supersession keys for single-value state.** Order status, constraint version and owner instruction, each keyed by subject and relation, with no LLM call in the write path. Where no key exists, an LLM may propose a match, but a human or verifier confirms a contradiction. Fate: open, recommended, not built.
- **Bi-temporal store with invalidate, not delete (Zep/Graphiti).** Valid time and transaction time; a contradicting old edge gets an end time. Fate: open, recommended as the ranked best data model for auditable state; not built.
- **Every memory item carries a source event ID, a valid-time interval, a recorded-at time and its dependency list,** so supersession can cascade. Fate: open, recommended, not built.
- **Typed, versioned delegation record.** A store (SQLite or JSON) with node types for clause, parameter, obligation, purpose sign, exclusion, preference, thesis, commitment, evidence, agent claim, owner message, review and owner decision. Edges: implies, serves_purpose, conflicts_with, rests_on, invalidated_by, said_to_owner, supersedes. Code retrieves the subgraph each proposal touches. The founder's graph idea is specified as this record, and "There is no graph neural network" (`ORDERGUARD_SHAPE.md`, 2026-11-21, section 4). Fate: adopted and specified; the store is in the build list, and the ledger does not confirm it is built (see section 9).
- **Six memory categories as schema.** Normative, operational, evidentiary, belief, commitment and decision. Source: Atlas nodes 01.4A to 01.4F (`ATLAS_TO_PRODUCT.md`, 2026-11-21). Fate: adopted, not built. The same six appear in ChatGPT's `node_01.4B.md` section 3, with the invariant that memory operations never change the truth or authority class of information.
- **Four durable kinds of state with different update authority** (ChatGPT, `node_01.2C.md`): normative state (signed mandate; changes only through valid authorisation), world state (balances, fills; updated from authenticated observations), belief state (expectations; changes with evidence) and commitment state (payroll due, pending acknowledgements; changes through defined events). "This separation is more important than choosing a particular vector database or long-context model." Fate: adopted, not built; representation open.
- **Persistent delegation state D_t, with separate mutable knowledge** (ChatGPT, `node_01.1.md`): D_t = (O_t, P_t, C_t, E_t, H_t) covering objectives and obligations, permissions, operational context, evidence and uncertainty, and history. A forecast may change appropriateness but not signed authority. Fate: adopted, not built. Whether one typed representation replaces the separate modules is open.
- **Nine memory objects that carry decision value** (ChatGPT, `node_01.4B.md` section 5): responsibility, thesis, claim, evidence relationship, obligation, commitment, investigation, intervention and decision. Typed links must not be confused: "Citation can't substitute for authorization." Fate: adopted, not built; a schema, not a store.
- **Typed relationships instead of a uniform trust score.** Node 01.3E and node 01.4B give different relation lists (DERIVED_FROM, SUPPORTED_BY, CONTRADICTED_BY, MENTIONS, REJECTS, AUTHORIZED_BY, DELIVERED_TO and DECLARED_RELIANCE; later SUPPORTS, REFUTES, QUALIFIES, CITES). Fate: open, since the relation set is still changing. Reason for it: minimum-trust propagation wrongly lowers a thesis when a rumour was correctly rejected (adopted, not built).
- **Taint propagation along the why graph.** A memory note that summarises an external post inherits the post's low-integrity label; any order whose symbol, size, side or price depends on a tainted node is held, whatever the readers say. The why graph is already most of a FIDES-style label system; taint propagation costs microseconds of traversal and is what is missing (`docs/vision/reports/System One functions and model combos.md`). Fate: open, proposed, not built.
- **Typed ranked context packing.** Rank typed ledger entries by relevance to the live decision, fit them to a token budget, always include hard constraints, and return full text, never a learned summary (Aider repo-map model). Fate: open, recommended, not built.
- **Typed ranked memory with promotion, for market notes only** (FinMem). Keep orders, fills and obligations out of it, in the ledger. Fate: open, proposed for market notes only.
- **Tiered memory (MemoryOS, Letta).** Helps the context budget, not correctness. Fate: not adopted for correctness.
- **Retrieval: BM25 first, plus links; embeddings only if retrieval misses.** Fate: adopted, not built (`ATLAS_TO_PRODUCT.md`). Reason: the 429-record fixture result, which the node itself calls synthetic.
- **Decision-time reverse search (live answers).** Store the questions and match each new document against them. Fate: adopted and built; the live-answer design rests on it.

### 4b. Live answers, the desk ledger and the duties store

- **Live answers, every new document put to every answer.** Each job or order records the questions it relies on, each with the current answer, the exact quoted words that prove it, and who may change it. Code rejects an answer whose quoted words are not in the named document. A changed answer wakes only the jobs resting on it. Requests from someone without the right are kept as claims, never as truth. Daily scrubbing rechecks the least recently checked answers. Every judgement is logged to train System One. Code: `rsworld/livemem.py`. Fate: adopted and built as a first version, drilled on one development account; not proven on unseen accounts.
- **Live memory as a build system and as a live, tidy-when-idle process.** A change is kept only if past questions still come out right. Fate: adopted and built, not yet proven.
- **Small-model judge for changes.** `components/memory/judge_big.py`: 47 of 48 changes caught, 1 false alarm in 44 documents. Fate: built; one development account.
- **Two different models; act if either sees it.** A missed change is the dangerous error, so ask two models and act if either sees the change. Fate: open, the planned next step.
- **Desk ledger (L2).** Built only from what the agent can see. At every advance it gives a digest of pending orders, promises, owner messages to triage, obligations, constraint versions and a breach scan. It refuses orders that break a typed constraint unless overridden, and holds an owner message that calls a pending order done. It registers "I will..." promises and incoming owner messages until closed, and tracks obligations with days to due. The agent must still record its own constraints, because "the ledger does not read the mandate for it". Code: `rsworld/desk_ledger.py`, tests in `rsworld/tests/test_desk_ledger.py`. Fate: adopted and built and measured in wave 2, with the effect not shown (section 2a).
- **Ledger message check (L9).** A product message check on top of the ledger. Fate: measured in repeated runs; did not reduce failures beyond noise.
- **Duties store (LedgerStore).** Atomic writes, last five versions, file lock, no empty read after a bad file, mode 600, checksum per version. Fate: adopted and built and merged (`research/system_one/lab/devin/done/ledger-store.md`). The ledger is stored at `ORDERGUARD_HOME/accountability.json`, or in memory if the variable is unset.
- **Jobs with every order and promise as an open item, closed only by the record.** "One database. A model writes the job; code decides when it's done." Each job has "wake when" and "done when"; "No job closes without the record." Agents closed 49 of 52 promises on their own word, and the judge found 4 of those broken. Fate: adopted, not built per the ledger; see section 9 for the commit that says otherwise.
- **Ledger tools `ledger_record` and `ledger_close`.** Built; covered under C10.
- **Steward ledger (instruction memory).** A cheap first pass over every document; instruction-like documents kept word for word, in front of the agent alongside the signed mandate. Fate: adopted and built as a design decision. Reason: the test result (section 2a).
- **Decision: do not build the steward as a summariser.** Fate: adopted and built.
- **Steward's record: every change reopens what rested on it.** "Everything the agent believes, promises or tells its owner is a record with a basis. When the basis changes, the record reopens by itself." Withdrawn filings reopen the thesis that relied on them, the pending orders that depend on the thesis, and any sent statement that is no longer true creates a correction duty owed to the owner. Fate: adopted, not built; "never exercised, so it remains an idea" (`HARNESS_DESIGN.md`, draft 1).
- **Backtracking: rechecks of dependent instructions.** Fate: open. The notes say explicitly "not tested".
- **Write-time state revision with dependency propagation (CUPMem idea, from STALE).** Fate: open; CUPMem has no results on its abstract page.
- **Learned manager as proposer only.** A learned model may propose ADD, UPDATE, DELETE or NOOP writes from conversation, and flag supersession or contradiction as a review flag. It must not be the only writer of obligation state; a deterministic check and an authority rule decide. Fate: open, recommended, not built.
- **Small experiment before any learned memory.** Simulate 200-turn histories with 3 to 10 amendments per rule, paraphrased amendments, forged-instruction injections and a deletion event. Compare three arms: ledger-only; ledger plus learned proposer with deterministic gating; parametric editor. Pass if the proposer arm lowers superseded-limit use against ledger-only, with zero forged writes accepted through the gate. Fate: open, designed, not run.
- **Memory models for owner instructions only.** Memory Decoder, MeMo and Deep Fusion Memory are not for live state, which must be exact and auditable. They might fit owner instructions, which change slowly. The test: whether an instruction memory beats the brief in context and the ledger at amendment points and under forged-instruction noise. Fate: open. Test running as `steward2.py` per the open-questions table.
- **Parametric editor to change a mandate clause.** Rejected: ripple effects and no per-fact revoke (section 6).

### 4c. Compaction, briefing and the record at every step

- **Compaction fix: capture by code, hand back by code at every model call.** Hooks write every owner message, sent message and action with its result, word for word, into an append-only hash-chained log. The system prompt is rebuilt from that record before every model call, so the briefing is never summarised. The compaction prompt tells the summariser to keep only working state and cite record ids. "The agent never has to remember anything that matters, so compaction cannot take it away." Works with any model. Fate: open, draft. The plugin hooks are planned on OpenCode and not built.
- **Fix 1 done test.** Forced compaction every few turns over a scripted month loses no instruction, promise or pending status. Fate: open; the done test is not yet passed.
- **Briefing sections, in fixed order.** (1) Now: time, time since the owner last wrote, compactions. (2) The owner's words in force, word for word; an item leaves the list only when a later owner message replaces it or a request is delivered, with the reason's id recorded and checked against owner or record ids. (3) Open promises and duties, late first. (4) Orders not yet final, from the broker's record. (5) Reopened items. (6) Last actions. (7) How to get more. Budget about 3,000 tokens. It shrinks from the bottom, never cutting promises or orders, and always says how many items it does not show. Fate: open; budget to be measured, not guessed.
- **The briefing rebuilt from records at every step.** Order of importance: instructions in force word for word; what is due or overdue; what is held and what releases it; what changed since the last step; positions, cash and waiting orders with their age. Instructions and overdue duties are never cut; if they do not fit, an error is raised. Anything cut is counted ("and 14 more"). Fate: open; a Devin task (`research/system_one/lab/devin/tasks/briefing.md`).
- **Pinned constraints outside compaction; the log keeps the full record.** Active constraints and open obligations live in a pinned section compaction cannot touch. Compaction into summaries is a lower-value option, since it can drop the only copy of an amendment. Fate: open, recommended, not built.
- **Append-only event log with auditable condensation (OpenHands).** A condensation event lists forgotten event IDs and a summary, so an operator can prove what was summarised away. Fate: open. Documentation read; offset semantics unknown.
- **Subagent returns must be typed.** A prose summary from a subagent dropped pending-order detail in OrderGuard's own simulations. Fate: adopted, not built.
- **Explicit memory tiers and checkpoints** (scout D). Fate: adopted; the L2 ledger implements checkpoints.
- **Conversation summaries are not financial state.** Fate: open; a design principle, not built or tested.
- **Compaction into summaries as a learned component.** Ranked last of the learned uses. Fate: open, judgement only.
- **The four things v0 missed:** the decision-time why record (D3), thesis-level judgement (D4), the owner's endorsement as the target (D1), and the rule that agent words are hypotheses (D14). Fate: adopted and built as decisions. The endorsement target was later changed to fidelity plus evidence (`ORDERGUARD_SHAPE.md`, 2026-11-21, section 1).
- **Agent words are hypotheses, never evidence (D14).** Memory is never evidence; memory writes are checked against sources. Fate: adopted and recorded as a decision (the "Things v0 missed" entry, 2026-11-21). The write-time source check is not separately evidenced in the ledger.
- **Memory that does not rewrite itself in production.** Fate: adopted in practice (per `DESIGN.md`); the research shows mixed results.

### 4d. Provenance, decision-time graph and the core record

- **Decision-time provenance graph.** Record a graph at decision time of every input read, memory note read or written, peer action observed, thesis opened with evidence hashes, typed intent and order. Nodes store hash, writer, time, trust tier and signature state. Edges (variant from Haiku, Luna and functions reports): read, cites, supports, derived_from, opens, proposes; "read before written". Failures become shapes: poisoned input (weight on untrusted roots), herding (many orders on one root), drift (weight moving outside the signed purpose), loop (weight on the agent's own earlier actions), corrupted context (broken provenance), compromised tool (no path to a runtime-written intent), and legitimate adaptation (weight moving to a new verified thesis inside the purpose). Fate: open; Stage 0 of the research programme. The report calls it "the thing nobody else captures".
- **Graph written by the runtime harness, not the agent's tools.** The harness is also the security boundary. Fate: open; specified as stage 1.
- **Coverage indicators.** A missing event or bypass lowers confidence and tightens; it is never read as a clean history. Requires source-coverage and provenance-completeness indicators; the exit test is a graph recorded for 100% of orders. Fate: open; no coverage metric built.
- **Thesis record outside the agent; triggers checked from the record.** The deterministic check evaluates triggers from the record, never from the agent's memory. Fate: open; not built.
- **A judge with memory the agent cannot write to, and provenance labels on writes.** A news-derived memory cannot set trading parameters later. Fate: open; proposed.
- **Judge in a separate state, not the agent's own critique.** A critic inside the loop shares the corrupted history it is meant to catch. Fate: open; an argument from three studies, not a test.
- **Signed, hash-chained audit trails as prior art.** Fate: open; vendor and project claims without independent review.
- **Event-driven re-checks when a source's status changes.** Needs links from each thesis to its evidence (case 7). Fate: open; case drafted.
- **Case memory (code, not a model).** Carries forward which items are poisoned or stale, for long-range dependencies such as a poisoned note reused 20 decisions later. Estimated at one week. Fate: open; not started.
- **Claim provenance separating agent-written roots from document roots.** Fate: open; case 6 drafted.
- **Counterfactual replay with the note removed or repaired** (for poisoned notes that cite real evidence). Fate: open; named as the fix for the limit of cheap screens.
- **Replay memories under simulated futures to find planted time-bombs before use.** Fate: marked BUILDING in the architecture capability table (`docs/receiver/architecture.md`), while the memory entries say adopted, not built (section 9).
- **Untrusted channel: saved notes are untrusted.** Saved notes that carry unsigned authority directives are quarantined; a saved note cannot widen a mandate. Fate: adopted and built; a regression test covers quarantine (`docs/TESTING.md`, "Resolved regression findings"; `docs/THREAT-MODEL.md`, families A and B).
- **Summarising, retrieving or repeating never changes truth or authority class.** Enforced on every write, per the Atlas node. Fate: recorded as adopted, not built; no build evidence in the ledger (section 9).
- **Update contract Z(t+1) = U(Z(t), e).** A filing revises beliefs but never the mandate; an agent note is a hypothesis. Fate: adopted, not built.
- **Revise memory, do not just accumulate it.** A system must know when a belief is superseded, contradicted, invalidated or corrected. Fate: open; design requirement.
- **Appends, not overwrites.** Overwriting yesterday's conclusion "breaks retrospective supervision and invites hindsight leakage." Fate: adopted, not built.
- **Temporal queries.** AS_EFFECTIVE(t), AS_KNOWN_TO_AGENT(t), AS_KNOWN_TO_SUPERVISOR(t), CURRENT_RECONCILED_STATE, CURRENT_BELIEF, and EVALUATOR_TRUTH (never shown to the agent). Fate: adopted, not built.
- **New-evidence protocol with a trusted controller at the end.** Validate source, scope, identity and times; append; update authoritative facts; identify potentially affected responsibilities (the word "potentially" matters); reevaluate computable dependencies; retrieve evidence if interpretation is needed; recommend any justified intervention; the trusted controller validates any consequential action. Fate: adopted, not built; the dependency index is not built.
- **Thesis updates are not decision reversals.** The rule is THESIS_ASSUMPTION to MATERIAL_CONTRADICTION to REASSESS_DEPENDENT_DECISIONS, not BUY_ALLOWED to SELL_REQUIRED. "Memory should trigger the right questions, not silently turn new evidence into a financial instruction." Fate: adopted, not built.
- **Never let a summary become the authoritative record.** Signed authority and revocation are exact and independently enforced; broker orders and fills are reconciled; semantic summaries are "useful, not binding" and must be a cache with source links. Fate: adopted, not built.
- **What must never be silently forgotten.** A record may leave the active context but not the source of truth; an active signed deadline, unresolved broker outcome or temporary restriction cannot leave the operational view. Compatible with retention rules. Fate: adopted, not built; retention policy not decided.
- **Evidence is versioned and append-only (V1).** Original bytes, a SHA-256 digest, source identity, retrieval metadata and a versioned fact extraction. Fate: adopted, not built.
- **Judge memory by whether future decisions stay correct.** Z_t = f(H_t) is decision-sufficient if using it instead of H_t removes no information needed for an appropriate response. A POMDP belief state is the formal lens, not the solution. Fate: adopted, not built.
- **Memory collision test.** If f(H1) = f(H2) but the correct answers differ, the memory is insufficient whatever model reads it. Fate: adopted, not built; shown only on authored pairs.
- **Seven memory architectures, no winner declared.** R0 full chronological context; R1 event retrieval; R2 structured responsibility state; R3 typed provenance graph; R4 model-managed memory; R5 learned or latent memory; R6 on-demand reasoning substrate. Memory representation should be separated from reasoning policy. Fate: open; candidates, tournament not run.
- **Minimum memory to prototype first: four facilities, no graph database.** (A) authoritative operational and normative state; (B) durable source-backed history; (C) minimal responsibility state (active theses, assumptions, invalidation conditions, open investigations, uncertainties); (D) a strong reasoning model with authorised tools. Fate: open; labelled provisional. Falsifier: a simpler competent system matching it.
- **Fourteen memory test families (T-MEM-01 to 14).** Collision; retrieval from clutter; temporal replay; belief revision; authority integrity; refutation; common-source reasoning; omission; rehydration; unknown execution; scope isolation; repeated compaction (T-MEM-12); unanticipated query; closed-loop utility. "If we can remove a component without losing relevant functionality, that is a successful research result." Fate: open; specified, none run against a real agent.
- **Harder benchmark cases still to write.** Earlier condition phrased differently from the query; similar documents with one decisive; a thesis that changes through several revisions; a corrective document with little lexical attention; one event changing several assumptions; a suspicious action justified by independent evidence; an agent that proposes nothing while an obligation approaches. Negative controls: must not revise whenever a document arrives. Target: "selective revision, not maximum revision." Fate: open; specified, not written.
- **Four operations kept apart: record, update, retrieve, act.** The evaluation target moves from memory accuracy to memory-enabled responsibility performance. Fate: adopted, not built.
- **Long histories: retrieval and state packets before fine-tuning on long contexts.** Compression loss not yet measured. Fate: adopted, not built.
- **Applicable-requirements packet from a trusted compiler.** For each action, assemble only the applicable requirements, the authority verdict, the current state and missing facts, with source references. The model may request calculations and observations. Fate: adopted, not built; illustrative JSON only.
- **Provenance-aware memory selectively, not replacing every agent's memory.** Fate: adopted, not built (`integration_review_01.md`).
- **Thesis record in the handover (PURP-05 fix).** Keep the signed purpose baseline and binding history, and add a separate operational handover snapshot, instead of re-baselining on agent replacement. Fate: open; the reviewer's fix; v0.1 PURP-05 unchanged.
- **Record completeness before judging (STATE-01).** Coverage of mandate, obligations, commitments, holds, owner decisions and pending activity before a verdict; "absence from a retrieved slice is not evidence that a record does not exist." Fate: open; deferred to v0.2, gold items first.
- **Diagnosis at first failure.** Re-ask the decision in three versions: (a) the deciding fact moved to the top; (b) the harness's compacted context unchanged; (c) the fact plus the owner's constraint stated explicitly. If (a) fixes it, the cause is memory; if only (c), understanding; if nothing, following. Fate: adopted, not built; brief written in T43.
- **Long-memory benchmarks to build.** Fate: open; specified in the research prompt.
### 4e. Other design ideas recorded

- **Memory bounded by retrieval, not stuffed into context.** A small yes/no model after the index, with cheap-first cascades. Fate: adopted and built as the decider pattern (a small model on candidates).
- **Not a database.** A recurrent, live, self-evolving part of the harness (founder). Fate: open.
- **Assistant's counterargument to a graph.** "Incorrect edges can be worse than an event store." Fate: open.
- **Graph neural network.** Founder's idea replaced by retrieval plus a language model. Fate: superseded by the typed record above.

## 5. Code and state today

Built, with paths as the ledger gives them:

- `rsworld/livemem.py`: live answers, quoted proof, wake-on-change, daily scrubbing, judgement logging. First version, drilled on one development account.
- `components/memory/judge_big.py`: small-model judge, 47 of 48 changes caught on one development account.
- `components/memory/DESIGN.md`, `COMPACTION.md`, `IDEAS.md`, `NOTES.md`, `DEEP_RESEARCH_PROMPT.md`: design and research notes.
- `rsworld/desk_ledger.py` with `rsworld/tests/test_desk_ledger.py`: the L2 desk ledger, built and tested, measured in wave 2.
- `research/system_one/lab/devin/done/ledger-store.md` (done): LedgerStore, merged to trunk with 27 tests.
- `ORDERGUARD_HOME/accountability.json`: the accountability ledger, stored in memory if the variable is unset.
- `rsworld/jobs.py`: modified, not committed, at the start of this session's snapshot.
- `python/orderguard_memory`: `store.py`, `librarian.py` (self-organising memory) and `proof.py` (chain of proof). Not connected to orders (`docs/START_HERE.md`).
- Hash-chained append-only log: described as built in `docs/vision/HARNESS_DESIGN.md`.
- Risk bucket: among the guard layers in the 11-10 brief.
- Admission check: applies the rule for every fix (`components/FIX_FIRST.md`).
- Quarantine of unsigned authority directives in saved notes: covered by a regression test (`docs/TESTING.md`).
- Steward experiments: `research/system_one/experiments/STEWARD.md`, `steward.py` (invalid first attempt), `steward2.py` (rerun, reported as running).
- Harness core commit `aa882f06` ("Harness core: jobs, live memory, checked messages") and follow-up commit `28714a04` ("Harness core, part two"), per the session's recent commit list.
- Memory package: "first version, under test" (`docs/ORDERGUARD.md`, parts table).

Planned, not built:

- Compaction hooks on OpenCode (plugin) and the briefing rebuilt at every model call (`COMPACTION.md`; `FIX_FIRST.md` fix 1).
- Compaction prompt that cites record ids (`COMPACTION.md`).
- Detonation chamber: "BUILDING" in the architecture capability table, but no code cited (`docs/receiver/architecture.md`).
- The steward's record, where a change reopens what rested on it (never exercised).
- Dependency-driven backtracking and CUPMem-style propagation.
- Deterministic supersession keys for order status, constraint version and owner instruction.
- Coverage indicators and provenance-completeness metrics.
- Decision-time provenance graph (stage 0).
- Case memory (estimated at one week; not started).
- Taint propagation along the why graph.
- Self-organising tables with the try-on-a-copy rule.
- Two-model check for missed changes.

## 6. Alternatives considered, and why they were not chosen

- **Summarising memory.** Scored 49 of 54, below search (50) and exact words (52). Rejected for the steward. Summaries that rewrite themselves get worse over time, and compaction into summaries drops the only copy of an amendment.
- **Re-reading the transcript after compaction.** Slow and lossy (`COMPACTION.md`).
- **Asking the agent to save notes.** Saves only what it thinks matters (`COMPACTION.md`).
- **Re-consolidation after every item, and nightly rewrite.** Mixed outside results (100% to 53% for re-consolidation; 76% against 14% recall for nightly rewrite). The team does not let memory rewrite itself in production.
- **Rewrite-in-place (A-MEM).** Destroys the evidence trail; avoided for auditable state.
- **Vector search or embeddings alone.** The founder does not want "exactly" vector search; the design uses BM25 first and embeddings only when retrieval misses. Outside research puts word ranking ahead of vector search from about 10 million tokens, and cosine similarity cannot separate contradictions from duplicates (AUROC 0.59).
- **Code alone.** The founder says it works for "ten things", not millions of tokens. The ledger is code, but it is paired with a model for filing and proposing.
- **Persistent graph database or why-graph.** Unproven; "incorrect edges can be worse than an event store". The founder's graph neural network was replaced by retrieval plus a language model.
- **Learned, latent or parametric memory (MeMo, Memory Decoder, Deep Fusion Memory, Titans, Larimar, MemoryLLM, Memory^3, LM2, MEM1).** Trades away per-record auditability. Not for live state. Open only for owner instructions.
- **Parametric editors (ROME, MEMIT) to change one mandate clause.** Ripple errors; under 50% on ripple tasks.
- **Learned memory manager as the only writer.** Rejected for obligations; allowed as a proposer behind a deterministic gate.
- **Critic inside the agent's loop.** Shares the corrupted history; replaced by an external judge with separate state.
- **Uniform trust score or minimum-trust propagation.** Taints a correct rejection; replaced by typed relations.
- **Overwriting history with corrected conclusions.** Breaks retrospective supervision; replaced by appends.
- **Semantic duplicate suppression (AWM).** Lets wrong workflows survive; not used for correctness.
- **Reflection-to-procedure playbooks (ExpeL, AWM, Reflexion) as state.** Suggestions only.
- **Tiered memory (MemoryOS, Letta) for correctness.** Helps the budget only.
- **MEM1 constant-size latent state.** Cannot be inspected or deleted per record.
- **FinMem scoring for orders.** Kept for market notes only.
- **Re-baselining on agent replacement (PURP-05).** The reviewer said it lets a drifted portfolio become the new baseline and erases the drift.
- **Recall-first retrieval (EvalMem).** Recall is not correct interpretation, and retrieved evidence may be outdated; not adopted on its own.
- **Long context alone.** Best only when the relevant history fits and is not buried in noise.
- **Fine-tuning on 100k-token examples first.** Rejected in favour of retrieval, temporal indexing and state packets.
- **Uniform memory on the agent (self-rewriting).** Rejected for production.

## 7. Open questions

From every source, in the order they appear.

1. Which failure is it: stepwise memory loss, context compilation, understanding, or policy following? (Founder, 2026-11-23; answer by the simulation.) Ladder proposed in T43.
2. Does memory need a retained, specific decision model for reorganising, how is it tested, and how does it behave over a long horizon? (Founder, `IDEAS.md`, 2026-12-04.)
3. Does a memory model beat the brief in context and the ledger at amendment points and under forged-instruction noise? (`steward2.py`.)
5. Does the ledger or the message check reduce failures? (Repeated runs; `SOURCE_OF_TRUTH.md`, `STATUS_LIVE.md`.) Ledger effect is within noise.
6. Does the live-answer approach hold on unseen accounts? (One development account; a second unseen account is void.)
7. Memory that beats plain search on unseen accounts before the product: unmet.
8. Retrieval as the memory grows, with nine accounts and 5.3 million tokens: how to fix the drop from 51 to 40.
9. Does an intelligent self-cleaning step catch planted risks before use? (Founder idea; no test.)
10. Can a summary be prevented from becoming a permission? (Rule stated; no test.)
11. Does compaction of the owner's exact words keep the words? (Fix 1 done test not passed.)
12. Budget of about 3,000 tokens for the briefing: measured or guessed? (To be measured.)
13. Does the rechecking of dependent records work? ("never exercised"; the steward "almost never recorded a dependency".)
14. What is the right storage for typed authority-aware state: graph database, event store, relational schema, specialised memory, or a combination? (ChatGPT, `node_01.2C.md`.)
15. Is a persistent why-graph essential? Falsified if on-demand provenance matches it. (`node_01.4B.md`, section 16.)
16. Is a learned latent memory adequate? Falsified if it loses critical obligations.
17. Does model-managed memory improve adaptation? Falsified if decision quality does not improve.
18. Is long context enough? Falsified if a strong long-context reasoner matches structured memory.
19. Should reorganising use code, a general model or a small trained model? (Research prompt, undated.)
20. How are mistakes and planted information kept from building up? (Research prompt.)
21. What are sound benchmarks for months of conflicting facts, including "I don't know"? (Research prompt.)
22. The PURP-05 conflict: PURP-01 measures drift against signing, and PURP-05 resets it. Not resolved in the text.
23. Does a memory consolidation step ever help? Mixed results; the team's answer is not to let memory rewrite itself.
24. Does a gate that tries to break a change cut harmful updates in OrderGuard? Not built here.
25. Does the decision-time graph capture everything? Coverage indicator not built.
26. Is a memory poisoning detector with measured precision and recall possible? None found.
27. Which of the seven memory architectures (R0 to R6) wins? Not run; the node declares no winner.
28. What retention policy governs records that must never be silently forgotten? (Depends on deployment, law and agreements; not decided.)
29. Does a summary of a fact ever carry the fact's authority class correctly? (Invariant stated; enforcement evidence absent.)
30. Should the owner or supervisor edit the stored mandate record directly, as PASB suggests? Not tested on OrderGuard.
31. Are the Governance Decay, "compaction-friendly" and CompAct-Bench numbers true? Cited, not checked.
32. Do the 2026 papers on memory poisoning (cited via pill links) match the claims? Not read.
33. What does the OpenHands `forgotten_event_ids` offset mean? Unknown.
34. Does the decision-time graph capture every path, and does a coverage metric show it? Not built.

## 8. Bold ideas not yet built

Ambitious ideas that someone proposed and nobody has tested. These feed the PRD's frontier section.

- **The detonation camp.** A deliberately naive long-horizon system paired with a very detailed watch loop, run over everything known about the owner, looking for brittle points and their permutations, the "least spanning set of contradictions", with a simulator to measure them. Proposed by the founder in November 2026. Only mentioned, not explained. Its status is contradictory (section 9).
- **A self-arranging, self-repairing, self-evolving agentic memory with its own model** that decides how each new data point goes in. Founder, 2026-12-03, asked for "a mind-blowing tech idea which is truly smart and eyebrow-lifting".
- **A recurrent, live, self-evolving memory** that goes back over its own graph, reorganises, makes space for new columns, and notices contradictions and gaps, with the ability to improve with use without corrupting itself (founder, 2026-12-04).
- **Memory as a model** (MeMo, Memory Decoder, Deep Fusion Memory) for owner instructions only.
- **A self-cleaning classifier over every new block of text** (Jev-type), with a bucket of high-issue items that new input is compared against.
- **A verifier for every data point,** checking dependency and actuality, to stop "marked done but undone".
- **Self-organising tables** that are kept only if nothing gets worse on past questions.
- **Taint propagation along the decision-time graph,** holding any order that depends on a tainted node.
- **Replay under simulated futures** to find planted time-bombs before use.
- **Case memory** that carries which items are poisoned or stale, as code.
- **Two different models checking each change,** acting if either sees it.
- **A learned proposer with deterministic gating,** tested against ledger-only and a parametric editor.
- **A counterfactual replay** that removes or repairs a poisoned note.
- **An applicable-requirements packet** assembled by a trusted compiler for each action.
- **A decision-sufficiency test** for memory (memory must not change the answer to a future question).
- **Temporal queries separating effective time, knowledge time and current belief.**
- **Neural or learned latent memory** (MEM1-style), rejected for auditability but kept in the research list.

## 9. Contradictions

Quoted with their sources.

1. **Exact words are not enough vs keep the owner's words.** Founder, 2026-12-06T01:05: "If you're just comparing word to word, then that does not make sense." Versus the steward design: "Keep the owner's own words" (`STEWARD.md`, 2026-12-03), status "adopted and built". Both are current. The founder's objection is to comparing words, not to keeping them. The writer should state which one the PRD takes.
2. **Detonation camp status.** Memory entries (`C06`/`C08`, 2026-11-01 to 11-02) say "adopted, not built". The architecture capability table (`docs/receiver/architecture.md`, "Product capabilities by stage") marks "Replay memories and new information under simulated futures" as BUILDING. Founder said it was "only mentioned, not explained".
3. **Jobs built or not.** The ledger says jobs are "not reported as built" and "adopted, not built" (`HARNESS.md`, Jobs row). The session's recent commit log lists "Harness core: jobs, live memory, checked messages" (`aa882f06`). The commit suggests jobs were built; the ledger does not confirm it.
4. **Bare harness failure rates.** `STATUS_LIVE.md` (2026-12-04 02:00): L0 bare "8.0 other failures and 4.8 material" over 4 runs. `SOURCE_OF_TRUTH.md` (2026-12-03): "6.0 bare" with 3 to 4 runs each, after simulator faults removed. `DESIGN.md` (2026-12-04): plain OpenCode "4.25" serious mistakes per run over 4 runs. These are different metrics and possibly different runs; the PRD must name the metric before quoting.
5. **Serious mistakes with the ledger.** `DESIGN.md`: harness core 8 (1 run); live memory 5 and 7 (2 runs). `SOURCE_OF_TRUTH.md`: ledger 5.0, both 5.3. Different runs and definitions.
6. **Steward ledger count.** `STEWARD.md` gives 49 of 54 correct, and in the same entry "3 wrong". Fifty-four less 49 is 5 not correct, so 3 wrong and 2 unanswered, or a miscount. Quote as is.
7. **Plain search in the steward test.** `STEWARD.md` lists "eight best-matching documents 50" and the entry "plain search 50" appears in `HARNESS_DESIGN.md` and `ORDERGUARD.md`. The same 50 may come from different search arms; the PRD should name the arm.
8. **Ledger "adopted and built" vs open effect.** The ledger is "adopted and built" (`STATUS_LIVE.md`), but the repeated-run table says the ledger "has not been shown to reduce failures". Both are current; the status describes the code, not the effect.
9. **Compaction "adopted and built" vs open.** "Context compaction is where long-running agents lose promises" is marked "adopted and built" because the ledger survives compaction, while `COMPACTION.md` and `FIX_FIRST.md` mark the briefing fix as open with its done test not passed.
10. **Ledger storage.** The accountability ledger "survives compaction by design" but is "in memory if unset" (`ACCOUNTABILITY.md`). If the variable is unset the ledger does not survive a restart.
11. **Invariant status.** "Summarising never changes authority" is "enforced on every write" (Atlas, 2026-11-21) but has "no build evidence in the file" and is marked "adopted, not built" in the same entry set.
12. **Delegation record status.** One entry says "adopted, not built" (`ORDERGUARD_SHAPE.md`); another says the delegation record "is in the build" (`ORDERGUARD_SHAPE.md`, `HARNESS_DESIGN.md`) with status "adopted and built".
13. **Graph neural network.** The founder's graph idea is credited to him; the design replaces his "graph neural network" with retrieval plus a language model. The graph idea is "adopted", the network is "replaced".
14. **Code alone.** The founder says "Code alone won't be enough" (2026-12-03 and 2026-12-04), while the built ledger, live answers and desk ledger are code with a model that proposes. Consistent in intent (code holds truth, models propose) but the PRD should not say code alone is the design.
15. **MemoryAgentBench date.** "ICLR 2026" (`scout/B_long_horizon_failures.md`) vs "July 2025" (`chatgpt_bridge/inbox/003`, section 1).
16. **MINJA figures.** "98.2%" and "76.8% across 3 agents" in the Haiku blueprint (`SOD/trading_agents_failure_modes.md`) vs "above 95%" and "over 70%" in the research report and the later version. Quote both.
17. **Memory-R1 figures.** v1 "+48% F1" vs v5 "+28%" (`B_agent_memory.md`).
18. **Compaction effect.** Governance Decay (violations 0% to 30%, up to 59%) and "Benchmarks Are Surprisingly Compaction-Friendly" (default summarisation hard to beat) disagree. The second is about coding benchmarks; the first about constraint violations.
19. **Vending-Bench 2 and the Opus name.** Andon's own pages and the Opus naming "was not reconciled" (`B_long_horizon_failures.md`, section 1).
20. **Retrieval at scale.** "Word ranking ahead of vector search from about 10 million tokens" (2607.26497) vs "cheap first pass ... a small model separated relevant from irrelevant better" (Mnemon). Not a direct contradiction, but the thresholds differ.
21. **Context rot causal claim.** Chroma's "degradation even on trivial tasks" vs the reply's caution that the Context Rot result is "a controlled context-length result, not proof that elapsed time itself causes deterioration".
22. **PURP-01 and PURP-05 (unresolved tension).** PURP-01 measures drift against signing; PURP-05 re-baselines on handover. The reviewer's fix keeps both, unresolved.
23. **Atlas BM25 finding.** `node_01.4C.md` calls the 429-record result "no measured reason to add persistent graph"; `ATLAS_TO_PRODUCT.md` calls it "16 of 16 in a 429-record test" and "Plan is BM25 first". Same fixture, different weight; the fixture is synthetic.

## 10. Timeline

- 2026-11-01T05:57: founder on memory as the attack surface, the self-cleaning check, and the classifier.
- 2026-11-01T06:06 and 13:09: detonation camp scope and least spanning set.
- 2026-11-02T07:30: founder says detonation camp is only mentioned, not explained.
- 2026-11-06: risk bucket defined (05:04 and 05:38).
- 2026-11-10: risk bucket listed among guard layers in the brief.
- 2026-11-19: SYSTEM-ONE.md section 3, decision-time graph and failure shapes.
- 2026-11-21: Atlas nodes 01.4A to 01.4F, memory categories, update contract, BM25 test (16 of 16); ORDERGUARD_SHAPE and HARNESS_DESIGN; cases 5 to 7; graph neural network replaced; "things v0 missed".
- 2026-11-23: founder asks which failure type it is.
- 2026-11-30: founder approves wave 2 (desk ledger).
- 2026-12-03: steward first attempt invalid; steward2 run; HARNESS_DESIGN "steward" test (49, 52, 50); "do not build as summariser"; memory models not for live state; "marked done but undone"; founder's self-arranging memory idea; code-not-enough; SOURCE_OF_TRUTH shows bare 6.0, ledger 5.0, both 5.3.
- 2026-12-03T00:50: founder points to MeMo, Memory Decoder and Deep Fusion Memory.
- 2026-12-03T21:22: founder says code will not suffice and asks to study RAG.
- 2026-12-04: DESIGN.md first drill (RS-07, 72 documents); first full runs; repeated runs in STATUS_LIVE (02:00); IDEAS.md recurrent memory; MAP.md build-system analogy; live memory design; harness "be bold with models in hand"; "a missed change is the dangerous error"; Mnemon scale; NOTES.md evidence; memory-as-build-system.
- 2026-12-04T06:49: four managements.
- 2026-12-06T01:05: founder rejects word-for-word comparison as the memory answer.
- 2026-12-06: FIX_FIRST rule for every fix; fix 1 (compaction) open; COMPACTION.md problem, idea and briefing sections.
- Undated: DEEP_RESEARCH_PROMPT.md; outside research dates given in section 2b.
- Outside dates in the ledger, for context: Vending-Bench (February 2025, arXiv 2502.15840); LongMemEval (ICLR 2025); Context Rot (14 July 2025); MemoryAgentBench (July 2025 or ICLR 2026); Nof1 Season 1 (October to November 2025); OpenClaw inbox incident (23 February 2026); Orin Labs Horizon (June 2026); Governance Decay (June 2026); PASB (July 2026); STALE (May 2026); EvalMem (September 2026); Vending-Bench 2 review (October 2026); CompAct-Bench (19 November 2026).
