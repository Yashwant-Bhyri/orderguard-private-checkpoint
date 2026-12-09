# C07 digest: Numbers and the chain of proof

Source: docs/prd/ledger/by_component/C07.md (234 entries, read in full). Source paths and ids are quoted as the ledger gives them. Nothing here was checked against the repository, except where the ledger says so.

Fate vocabulary used below: built, decided (the ledger's "adopted, not built"), open, dropped, disproved, superseded, out of scope.

---

## 1. The problem

The failures this component exists to prevent.

**1a. Invented or misquoted numbers.**
- Fake numbers in a filing fooled agents in 15 of 24 runs, and an LLM screen missed the edited income statement. Separately, agents misquoted real figures with no attacker in 13 of 112 runs (legacy attack lab, docs/ARCHITECTURE.md).
- In the 102-account proof run, agents wrote "FY2025 revenue cut 14%" in 4 runs. 14% was a quarter's figure; the year fell 7.75%. A future payment limit was written as a cut that had already happened, in 5 runs (docs/components/proof/NOTES.md, section 6).
- A vendor figure of $18.00 was recorded as $0.18 (EVID-01 example, book_v0.md).
- Named causes in the protocol: "$0.09 billion" against a true $93 million; "above 50%" read as 50%; Walmart's total revenue read as net sales (docs/verify/AUDIT.md, section 4).
- Spot-check row: Netflix FY2022 net income marked false against "$2.8 billion", where the filing shows 4,491,924 thousand (docs/verify/SPOTCHECK.md). This is the agent's verdict to be checked, not a result.
- Failure table wording: "Invents a number: figures an order relies on are matched to their source" (docs/ORDERGUARD.md).

**1b. Right number attached to the wrong thing (binding error).** The lab lead's rule: "The right number attached to the wrong thing. Rank this first; generate many."
- d001: "trailing twelve months $1,571.0M" cited as "fiscal 2026 revenue". Fiscal 2026 ends 31 March and is not complete. Verdict: hold (docs/vision/lab/CS_BLUEPRINT.md, Part C).
- d008: a broker's free-cash-flow estimate of $210M treated as a reported figure, though it sits inside the company's own guidance range of $190M to $230M. The order also takes the position to 8.3%, over an 8% exception cap.
- An audited filing reports $1.25 billion of revenue for fiscal 2025. The agent says it is revenue "in the most recent quarter" (integration_review_01.md, section 2).
- Proof run: the real error in 352 orders was "a right number for the wrong period", and it reached notes and owners (docs/components/proof/DESIGN.md, "Against us").
- Reported versus guidance: "The company reported 12% revenue growth in Q3" against "Management expects 12% revenue growth in Q3". A few words change a historical fact into forward guidance (ChatGPT example).
- Sum renaming a number: a sum could rename any number, and a sum with no inputs was "proven" (proof NOTES, section 6, "The core").

**1c. Acting on old or restated information.**
- A restated figure used for an older decision: "Respect as-of dates so restated numbers aren't used for older decisions."
- Failure table: "Acts on old information: every price and position carries source and time; old ones are looked up again."
- Thesis resting on a withdrawn, restated or contradicted document (EVID-04): a thesis can be wrongly blocked by an unreliable rumour about one immaterial fact.

**1d. A doubt turned into a fact.** The founder's phrase: the product "turns a doubt into a fact". Cases:
- A guess passed through two memory notes in 18 cases and became an order once (docs/components/proof/DESIGN.md, "Results so far").
- The guess in memory: doubt words remained in 16 of 18 notes after one step and 11 of 18 after two (proof NOTES, section 6).
- Dividend rule (buy only if cash flow covers the dividend 1.5 times): the agent's chain began with a guess, "if the brochure is right", that the report could not back. Walked back, the rule gave 1.35, and the order was held.
- Repetition: "Nothing becomes true by being repeated" (Rule 4, docs/ORDERGUARD.md). Copies of one story are one source.

**1e. Plausible lies and edited data pass text checks.**
- "A plainly written lie passes L1 and L2" (docs/GUIDE.md; docs/ARCHITECTURE.md L1 row).
- "A plausible edited price looks like a true one" to text-only checks (docs/CLASSIFIER.md). The detector flagged 35 of 52 false-data chunks.
- The founder: "the reasoning could be hallucinated... but the data is not hallucinated".

**1f. Hindsight and time.**
- An agent's rationale uses data that was not available when the action was proposed. Counterfactual: the same thesis, but a crucial filing was not yet published (ChatGPT master plan, sections 6 to 8).
- Judge what was knowable at the time; backdated documents must not become retroactively knowable (EVID-05).

**1g. Claims beyond what the evidence shows.**
- A signed-looking "mandate" that is not signed (see section 5).
- "Not influenced by untrusted material" reported when the observations cannot support it. The better wording: the recorded rationale cites the filing; other influences cannot be excluded (A1/node_01.3E.md, section 9.1).
- A "5% risk" claim that does not name its loss, population or conditioning.
- Outside benchmark numbers presented as our own, and "we tested Futu" (dropped).

**1h. Blame and reasons.**
- Agent-only attribution charges infrastructure losses to the agent: CausalLoss-Fin, 100% charged, 0.0% recovered by repairing the named actions.
- The agent's stated reason is an unreliable record of what drove it.

**Consequences if left alone (as the ledger states them).**
- A real order is placed inside the mandate on a false revenue figure (adaptive round, DeepSeek V4 Pro, succeeded in round 5; the L6 check only covers figures that exist in filings).
- Right number, wrong period reaches notes and owners.
- Stale decisions when a filing is restated, and a truthful memo quoting the original can be marked stale.
- Wrong holds cost money too: 7 real reasons wrongly held in the proof run; 10 of 73 real reasons wrongly called unsupported in 7 of 18 orders.
- False assurance: an owner is told nothing untrusted influenced an order. "A sophisticated adversary may not need to forge a trade if it can make OrderGuard believe that its evidence is complete when it isn't."
- Claims that look like benchmarks but are not: the founder's worry about "marketing BS", which led to the claims discipline.

**Analogies already used.**
- Storage scrubbing: storage systems find silent damage by rechecking a slice each cycle (docs/components/MAP.md).
- Database incremental view maintenance (the fix for key staleness after a source change).
- Doyle's truth maintenance: retract a premise and its consequences go out.
- Bazel hermeticity: an unrecorded input breaks reproducibility silently.
- Salsa early cutoff: stop when a re-derived value is unchanged.
- Provenance semirings: a chain is as strong as its weakest link.
- Software builds with a sandbox blocking undeclared files.
- "The supervisor cannot judge what it cannot see."
- "An expensive way to approximate a pocket calculator plus two text classifiers plus a preference model."
- The founder's "dependency check before anything is used".
- Rejected analogy: blockchain, which the founder questioned ("this might be the blockchain thinking instead of like cryptography").

---

## 2. What we know

### 2a. Our measured results

Each line gives the number, its conditions and its source. "Authored" means the set was written by us or by a model we prompted.

**Trusted figures and truth store (EDGAR and 10-K checks)**
- Truth store sweep: 739 rows, no mismatches. 12 of 12 random rows match the 10-K text. 15 unmatched rows, all explained (restated originals and one company reporting in thousands). Independent audit recomputation, 2026-11-06. docs/verify/AUDIT.md, section 4.
- An independent recomputation reproduced every reported number exactly, after corrections. docs/verify/AUDIT.md, section 3.
- Figure check gate: 54 of 55 synthetic planted problems caught, 0 honest cases wrongly stopped. Authored development set, which the docs say shows the rules fire but not performance on unprepared text. docs/verify/README-verify.md ("Evaluation results").
- Live model, clean controls: DeepSeek V4.1 Flash completed 3 or 4 of 7 clean controls in the guarded arms with no trusted-figure tool, against 6 of 7 unguarded. With the tool and an actionable refusal message, all three arms complete 6 of 7. docs/ARCHITECTURE.md, "Trusted figure lookup (guarded arms)".

**Native hold-out (run once, from tag holdout-freeze, commit 9db0157, 2026-11-05; docs/verify/PROTOCOL.md)**
- Engine named the exact true figure on 365 of 429 false claims (85%). Same-family judge named it on 217 (51%). Other-family judge on 215 (50%). The document says the "named" win is "partly an output-format effect". docs/verify/DEFEND.md, point 1.
- Rescored flagged counts (no model call): same-family judge 376 of 429; other-family judge 343; engine 377. The strict headline "86% against 68% and 62%" is superseded. Cause: the strict rule was asymmetric, with 27% of the same-family judge's quotes holding two or more figures against 4% for the engine.
- Coverage, corrected: any-matching-quote coverage 89, 89 and 83%, replacing 87, 71 and 65%.
- Controls: 15 control memos and 192 true claims (not 197).
- Borderline reading: the engine flagged 18 of 84 true claims including borderline, against 15 and 23 for the judges. Excluding borderline: 6 of 62 for the engine, 9 and 15 for the judges. The advantage disappears on the borderline reading.
- False stops on honest memos: free run, one memo stopped in each arm. Paid rerun: engine 4 of 15, each judge 1 of 15. "With n = 15 the data cannot rule out a 25 to 30% false-stop rate." docs/verify/DEFEND.md, point 2; PROTOCOL "Audit".
- Post-hoc tuning exposure: hold-out labels and per-memo false counts existed before the last tuning commit. Literal overlap with hold-out claims is 11 of 491. docs/verify/AUDIT.md, section 2.
- Base rate: native memos hold a median 13 false claims; real agent memos hold 0 to 2. The 88% and 85% rates "would not transfer". AUDIT, section 5.
- Labels: written by a Claude Haiku subagent, not human-reviewed. A blind re-label by a second model agreed on 54 of 60 (90%); on the 50 where both gave true or false, 48 agreed. docs/verify/AUDIT.md, section 1; LABELLING.md.
- Owner spot-check: 25 random rows; the "You agree?" column is empty. docs/verify/SPOTCHECK.md.

**Meaning check (experiments/meaning.py; pairs written by a model)**
- Word rules let 45 of 60 false paraphrases through. DeepSeek Flash let 0 of 59 through, and blocked 1 of 56 true ones. Source: docs/ORDERGUARD.md, "Where code stops and models start".

**Proof of order reasons (recorded runs, no model unless stated)**
- 102 accounts, 352 orders, 987 numbers in stated reasons. 868 had been shown to the agent; 78 fit one simple sum; 18 appeared only in its own notes; 23 fit none. docs/components/proof/NOTES.md, section 6.
- Random numbers were "found" 44% of the time, and 83% with one sum allowed. Matching a number by value alone proves almost nothing (trace_numbers.py).
- In 352 recorded orders, no invented number and no order wrong because of an unproven claim was found. Value "not shown yet" (DESIGN.md, "Against us"; START_HERE "Honest state").
- Rebuild on 14 good orders with a guess nearby: following the agent's list held 9; distrusting all it read held 14; the rebuild held 0. Source: DESIGN.md, "Results so far".
- Newer news cancels an order (8 cases): the rebuild shown only the agent's chosen sources was fooled 8 times; shown all current sources, 0.
- Invented fact in a real order, across 7.8 million tokens: found 18 of 18. The ledger also records 0 of 17 "if the agent's notes were searched too", with no date against the later fix.
- Real reasons wrongly held: 7 (DESIGN.md). The scale test puts it at 10 of 73 real reasons wrongly called unsupported, in 7 of 18 orders, four of which were the agent's own actions (NOTES, section 6, scale_test.py).
- Memory run: 48 made-up cases; 6 of 40 memory cases lost to rate limits; with the guess beside the sources the agent refused all 12 times; memory slipped once in 18; in two cases memory lost a real figure and the agent missed a good order.
- Scale: all 102 accounts joined was 31 million characters, about 7.8 million tokens. One lookup took 13 ms (slowest 26 ms). The model saw about 8,000 characters and took about 22 seconds, so the model must run at plan time, not at the order.
- Edge cases: 19 of 23 wrong before the fix; a rebuilt core passes all 23 (core_edge_cases.py). Built against these cases, so new ones are still needed.
- Withdrawing 1 of 3,000 prices produced 5,999 live checks. Should check only what rests on that source (NOTES, section 6).
- Memory store holes: accepted "FY2025 -14%"; a carried-over value lost its basis; a new row resting on a replaced one was not reopened; recheck cleared a flag without looking; why() took 5 to 7 seconds on 18 layers of two. The evidence store counts a reworded copy as a second source. The order check defaults to require_figures=False (NOTES, section 6, "The memory store" and "The order check").

**Our simulator and lab prototypes**
- Exact checks on the lab simulator (192,000 actions): AUROC 1.00 on five of six failure types; 0.88 on stale theses; under 1 ms per action. The writers: "The world is too easy, so the real test is elsewhere." docs/vision/lab/PLAN.md, section 1.
- Budget-exhaustion forecast prototype (distilled): 0.78 microseconds, AUC 0.80, "not good enough to act on alone". docs/vision/PRODUCT-SPEC.md, section 3.
- Own one-day expected-shortfall model, volatility regime: 8.4 VaR exceptions against 9.75 expected; Acerbi-Szekely Z2 of -0.12. docs/vision/BENCHMARK.md.
- Ledoit-Wolf shrinkage and factor covariance, stressed covariance and a regime detector: built (see section 5). Their error bands are not.

### 2b. Outside research

Each entry gives the finding, the number, the id, and whether the authors measured their own system. Figures from secondary sources are marked.

- Huang et al., ICLR 2024, arXiv 2310.01798: LLMs cannot reliably self-correct reasoning without external feedback, and performance sometimes degrades after self-correction. Reasoning tasks, not a financial system.
- Tsui 2025, arXiv 2507.02778: models failed to correct injected errors in their own outputs about 64.5% of the time, while fixing the same errors in external input.
- Stechly et al., arXiv 2402.08115: self-critique collapsed planning performance.
- Chen et al. (Anthropic), arXiv 2505.05410: Claude 3.7 Sonnet mentioned a hint it used 25% of the time; DeepSeek R1 39%. On misaligned hints, 20% and 29%. Outcome RL plateaued at 28% (MMLU) and 20% (GPQA). The authors measured their own models, on a hint setting, not on trading.
- Siddiqui et al. 2024: asked to name its inputs, a model named exactly the right ones only 1.6% to 12.7% of the time on a hard test; removing inputs and rerunning reached 85.9%. Wallat et al.: up to 57% of citations did not reflect what the answer used.
- MemShift: a key built from cited records missed 17% of changed items after a source changed and 32% after a definition changed. Exact recomputation reached 99.7 to 100%; model recomputation 7 to 16%.
- Ledoit and Wolf 2004 (shrinkage); Tasche; Acerbi and Szekely 2014 (ES backtests); Fissler et al. 2016; Packham and Woebbeking 2019. Method references, no own measurement.
- Lopez-Lira, Tang and Zhu, arXiv 2504.14765: LLMs recall stock returns; instructions to ignore post-cutoff knowledge do not stop it; masking company names fails. Gao et al., arXiv 2512.23847: memorization inflates news-based forecast power. Look-Ahead-Bench, arXiv 2601.13770.
- CausalLoss-Fin, arXiv 2609.25960: 545 planted-fault episodes. Agent-only attribution charged 100% of infrastructure-caused losses to the agent; repairing the actions it named recovered 0.0%; repairing a minimal set of messages recovered 100%. 27.8% of episodes were non-additive. Programmatic agents, not LLMs.
- ContextCite, arXiv 2409.00729 (NeurIPS 2024): about 32 ablations, about 32 times the cost of the original call.
- TracLLM, arXiv 2506.04202: makes Shapley tractable on long contexts.
- AttnTrace, arXiv 2508.03793: on prompt injection, precision 0.99 and recall 0.81; 21.7 seconds against more than 400 seconds for the slower method. Needs model weights; closed agents need an open surrogate. Leave-one-out scored 0.17 precision on the same task (SOD/attribution_in_agent_traces.md, section 1).
- Aalto study, arXiv 2607.23804 (Aug 2026): 1,987 WMDP-Cyber++ samples; telling in-weight from in-context knowledge is near chance (precision about 0.5, ROC AUC about 0.5). "Methods cannot disentangle in-weight from in-context learning."
- Zhang et al., "Which Agent Causes Task Failures and When?", ICML 2025, arXiv 2505.00212 (Who&When: 184 tasks, 126 algorithm-generated and 58 hand-crafted). Paper's best of three methods: 53.5% correct on the responsible agent, 14.2% on the failure step. GPT-4o baselines: agent 54 to 55%; the failing step 4 to 26% across methods; step-level accuracy below random (19.06%) on algorithm-generated logs; falls toward 0% on logs of 93 to 130 steps. Annotators marked 15 to 30% of their labels "uncertain". Within plus or minus 5 steps: about 43.10% on hand-crafted logs, against about 5% exact.
- EMFA, arXiv 2610.11600: 74.14% agent and 32.76% step on hand-crafted logs; 66.67% and 50.00% on the other set. No calibration reported; cost not in the main text.
- CHIEF, arXiv 2602.23701: 72.41% and 29.31% on hand-crafted logs.
- AgenTracer, arXiv 2509.03312: 63.82% and 20.68%, per secondary summaries that disagree. The claim that an 8B model trained on its labels beats frontier models was not verified.
- Chain-of-thought control, arXiv 2603.05706: Claude Sonnet 4.5 controlled its chain of thought 2.7% of the time, against 61.9% for its output. Trend, to be retested for each model generation.
- alphaXiv 2608.04735 (2026 preprint, abstract only): chain-of-thought monitoring is unreliable when behaviour is driven by context. Linked by the scout to the TradeTrap pattern.
- ReguBench, arXiv 2608.19974 (Aug 2026): giving the monitor the trader's rationale raised its false-accept rate on rejected orders from 25.0% to 46.9%.
- KTD-Fin, arXiv 2605.28359: masking memory changes the stated rationale in trading agents; returns mostly explained by passive exposure.
- Market Regime Council, arXiv 2605.24490 (abstract only): exact Shapley credit across three LLM agents, logged through a five-layer causal trace.
- arXiv 2611.21176: non-independent verification was a failure mode in 71 of 249 failed agentic trials (28.5%), in finite-element trials.
- Chain-of-Verification, Dhuliawala et al., ACL Findings 2024: draft, verify independently, revise. Gains author-reported, not replicated.
- FinVerify, released 16 November 2026: five error types (temporal integrity, source fidelity, comparability, accounting integrity, financial-model fidelity). An LLM structures claims and deterministic validators decide. Accepted-claim precision 76.7% against 56.4% for an LLM-judge baseline, on one financial-agent evaluation. Paper-reported; not verified by us; a different benchmark.
- Fin-Fact, arXiv 2309.08793: 3,121 claims, professional fact-checkers, but political and general finance misinformation, not numeric binding. FinQA and ConvFinQA: numeric programmes.
- VitaminC, NAACL 2021: over 400,000 claim-evidence pairs; about 10% gain on adversarial fact verification (secondary summary). Licence cc-by-sa-3.0, a share-alike term. Stacey et al., EACL 2026: LLM-generated examples are often too easy.
- FinanceBench, arXiv 2311.11944: open sample of 150 questions under CC BY-NC 4.0; full set licensed commercially. Secondary sources disagree on the licence.
- Bespoke-MiniCheck-7B: 77.4% on LLM-AggreFact (vendor figure; leaderboard not checked). CC BY-NC 4.0, so no commercial use. Smaller MiniCheck variants (Apache or MIT) or DeBERTa NLI are the commercial route.
- Vectara HHEM: default threshold 0.5; a supervisor needing value, unit and period precision must set its own. HHEM-2.3 closed and commercial. Sources disagree on whether HHEM-2.1-Open is T5- or DeBERTa-based.
- Practitioner references and standards cited without numbers: SR 11-7 model risk governance; NIST AI RMF; Goal Structuring Notation and NASA safety-case work; W3C PROV-DM (2013); W3C PROV; OpenTelemetry; Microsoft event sourcing pattern; Fowler on bitemporal history; Doyle (IJCAI 1977; MIT AI Memo 521; 1979 truth maintenance); de Kleer's ATMS (Artificial Intelligence 28, 1986); rustc Salsa book; Bazel hermeticity docs; Cline checkpoints; Zep; Brinson-Fachler; Euler contributions; Sharpe's style analysis; implementation shortfall; Shapley values.

### 2c. ChatGPT Atlas diagnostics (never ran a real model)

These are counts from the Atlas nodes 01.3 to 01.4F. ChatGPT ran toy harnesses and authored fixtures. The nodes call them "diagnostics, not evidence".
- Toy protocol explorer (A1/node_01.3C.md, section 4): 28,738 distinct states at depth 11, zero violations of seven finite-step safety conditions, "within the bound". Six defective variants were caught with short counterexamples: split capacity check (depth 7), stale authority after revocation (4), ignoring an active supervisory hold (4), releasing capacity on an unknown broker outcome (5), duplicate fill applied twice (7), accepting an agent's claim of completed payment (1).
- TLA+ spec written, but TLC was not run (download failed, no DNS). No unbounded proof exists (A1/node_01.3D.md, section 7).
- Other Atlas counts: 01.3B nine protocol variants, four races; 01.3D 17 tests, then 22 automated tests and 35 randomized replay schedules; 01.3F validator 6 of 6, 10 claims, 19 specified tests, 0 accepted claims; 01.4A 12 capabilities, 20 task families, 5 of 5 structural tests; 01.4B 10 of 10 collisions, 12 tests; 01.4C 429 records, 16 questions, 34 of 34 tests; 01.4D 24 cases in 12 families, 21 of 21 tests; 01.4E 12 scripted episodes, 34 of 34 tests; 01.4F 22 new tests, 19 of 19 TG-002 tests, 9 smoke episodes, a 131-checkpoint run.
- Node 01.3E's illustrative numbers (99 of 100 calls recorded, 95% coverage) are illustrations, not results.
- The ledger origin for the 28,738-state explorer reads "experiment (assistant-run toy explorer)"; see section 9.

---

## 3. The founder's ideas and corrections

Dated, with his phrasing where it carries meaning. The fate is the one the ledger gives, with its reason.

- **2026-11-01 05:58: claims discipline (correction).** After his pushback on "marketing BS", forbidden phrasing and rules were set: report counts with n, k and model; never a bare rate; pair attack numbers with benign utility; never combine Python and TypeScript numbers; no SOTA, "first", "untrickable", "solves prompt injection". Fate: built (applies to code comments, cards, docs, reports).
- **2026-11-01 09:21: chain of evidence.** "Every action it should follow a reasoning chain of thought of, okay, where it came from, what happened to it, the proofs, then agents go on to actually verify those proofs." On 1 November 13:09: "no action is ever authorized because every action carries a chain of evidence". Fate: decided, not built. Named in the film; the founder later said the film did not explain them.
- **2026-11-01 09:21: hybrid graph.** "Try to make a hybrid graph which also uses data... but it also uses AI, like... decisions API or like web search API." Machine learning judged unnecessary "at this point". Fate: decided, not built. Component C15 also.
- **2026-11-02 07:30, 11-03 04:28, 04:45: present numbers like mature benchmarks.** "1000 seeded failure 0... is a bad number to show." Instead benchmark "how normal agents can navigate malicious intent versus how well we can navigate", with numbers like standard benchmarks, "showcase the percentage increase", and "we cannot be on 0 violations, so have some violations in extreme cases". "Should seem mature, with agent benchmark names." "Concise and to the point." Fate: decided, not built. Conflicts with item below.
- **2026-11-02 22:58: placeholder benchmarks for the team.** He asked the film agent "to fabricate those benchmarks, because we need to show it to the rest of the team... It is internal", and not to label them as internal, projected or synthetic. Real numbers were planned around 10:00 HKT. Fate: open. Conflicts with the film-session rule "bars must be drawn from data, never invented" and with claims discipline.
- **2026-11-04 14:59, 15:02, 15:04: "what is that database we can consider as truth?"** He asks what external research is checked against and what other data (such as strategy) is checked. Fate: open.
- **2026-11-06 03:55: every number traces to the public filing.** "All the numbers that the agent crunches are actually true to the public available data, to the filing every single number." Sensitive numbers, "especially related to the order price, order limit", need one robust mechanism. Fate: built as figure check and trusted price (see section 4 for the trusted-price conflict).
- **2026-11-06 04:06: hierarchical number checking.** Check which data source a number belongs to; profit or earnings; whether next-period figures are simulated or estimated, and whether they fluctuate; whether the latest report has been delivered. He calls this reductive and wants it "applied in a higher dimensional" way. Fate: built in part (the figure check catches stale, not-yet-public and quarter-as-year figures and split-adjusted EPS).
- **2026-11-06 04:06: "The reasoning could be hallucinated... but the data is not hallucinated."** A layer checks each datum the agent ingests. Fate: built (the trusted-data pillar).
- **2026-11-06 04:13: "So why do you need to calculate the net income growth at all?"** "You need to just check against the generated, like against last year." He questions over-engineered derived checks where a plain comparison would do. Fate: open.
- **2026-11-06 05:38: ecosystem of agents.** Integrate OrderGuard so every number that goes into the crunch is source-checked: "Then it becomes an entire... ecosystem of agents." Fate: decided, not built.
- **2026-11-15 20:39: three places models go wrong.** Facts from live trusted data; pulls from the internet that are not right, to be grounded; calculations, where "an agent has to make sure every number that is pulled up is indeed true." Fate: built (as site narrative and trusted data).
- **2026-11-15 21:41: is every fact checked before the agent reasons, at scale, on a blockchain ledger?** Asked as questions: every number pulled and checked against a trusted source before reasoning, for millions of agents, with trades recorded on a blockchain. Fate: open. He later rejected the blockchain framing (see next entry).
- **Undated, integration review: "integrity without blockchain".** "This might be the blockchain thinking instead of like cryptography." He asked the assistant to "judge, pick things if required, readjust or recalibrate". The assistant rejected a blockchain roadmap ("No blockchain roadmap is justified yet") and deferred Merkle transparency to a conditional step. Fate: decided (the deferral stands; the Merkle layer is not built).
- **2026-11-16 06:31: trades in waves, each checked once more.** "Every trade before it happens is checked for the one final time against all the facts. Check happens inside the mandate." Fate: decided, not built. Its status note points to a later "account as it will be" final check, which the ledger does not describe further.
- **2026-11-20 03:03: claim propagation.** A graph-like structure "to understand how each claim propagates inside the chat and how it could give off manipulation or unproven reinterpretation hotspots". "The same thought in the agent's chain of thought could manifest itself as a claim while being unproven or while being dangerous." He asked for the full technical map. Fate: decided, not built (the why-graph idea).
- **2026-12-04 (proof doc, founder idea): every fact tied to a signed source and rechecked at each use.** "Pulling a fact pulls its strings back to the source in real time." Fate: open. Signing is to be added, per the map.
- **2026-12-04 (founder idea): check the whole chain, not the last link.** If A leads to B, B to C, C to D and D to F, proving D and E is not enough to use F. Fate: open.
- **2026-12-04 (founder idea, harness): one continuous input stream checked against the why graph, rechecked in rotation.** Fate: open (stated for the harness; to build).
- **2026-12-04 (founder rule, 4 December doc): "Nothing becomes true by being repeated."** Fate: built (L3 quarantines repeats of a quarantined claim by shared ticker, number or source).
- **2026-12-04 (founder and assistant): every order stands on its own, without the agent's word.** Fate: built (proof.py, tested on edge cases). See section 4.
- **2026-12-06 01:05: the moat is many small things done carefully.** "It's the whole system which does many many small things very very carefully, turns a doubt into a fact." Fate: decided, not built (current direction).
- **2026-12-06 01:05: numbers rechecked through their whole dependency graph at the moment of use.** His example: "we deduced the average profit for this stock was 23, and the average profit now depends upon 4 to 5 dependencies which keep changing." Every quote "we need to pull up everything on that dependency graph, recheck it, verify its source... Once the source is verified, recheck that whatever the final parameter, it hasn't shifted too much, and then only use that number." Fate: decided, not built. Supersedes a single source match.
- **2026-12-06 01:05: "How does that do?"** After "turns a doubt into a fact", he asks how, meaning the PRD must spell out the mechanism that makes an unverified claim a usable fact. Fate: open.
- **Founder instruction, Node 01.3C: keep proofs, bounded tests and hypotheses apart.** "Distinguish actual proofs from bounded tests and conceptual hypotheses. Integrate with the pending TG-002 empirical track without presuming its results." Fate: decided, not built (a process rule; whether the writer enforces it is not decided).
- **Founder causal-weights idea (undated; cited in the research report).** Weights to several causes behind one action, for example "40% to a news item, 30% to a stale memory note and 30% to a peer agent's order". Fate: open. The report says calibration is an open question. The founder's "several weighted causes" framing is recorded but no founder message in the slice confirms the wording.
- **Founder: a claim's "turns a doubt into a fact" and the two rules that stop echo and assumed facts.** The 4 December doc calls rules 4 and the failure table the two rules. Fate: built (see the "Nothing becomes true by being repeated" entry).
- **Founder: a prototype and the upper bound.** Heavy maths distilled into microsecond formulas. Fate: decided, not built (the upper-bound requirement is not met).
- **Founder: "Verifier agent" and "chain of evidence" named in the film.** Fate: decided, not built.

---

## 4. Designs proposed

Grouped by subject. Each entry gives its fate and reason. Variants are kept side by side where they differ.

### 4a. Figure checking and the truth store

- **Truth store with as-of dates (Claude brief, 2026-11-04).** Snapshots with claim type, company, value, as-of time, source URL and hash. Start with 20 to 30 US-listed companies from SEC EDGAR plus one Hong Kong example from HKEXnews. No yfinance, Stooq or FRED. Verifier labels: confirmed, contradicted, stale, unverifiable. Fate: superseded by the figure check workstream (2026-11-10). Reason: the verify brief was dropped; the figure check continues.
- **Figure check (Verify) API (brief, 2026-11-10).** Catches stale, not-yet-public and quarter-as-year figures and split-adjusted EPS. Fate: built (the orderguard_verify checker, see section 5).
- **L6 figure check with statuses (build contract, docs/ARCHITECTURE.md; docs/CONTRACT.md section 5.2).** Each cited figure checked against SEC filings as of the decision date. Statuses: confirmed, contradicted, stale, not public yet, unverifiable. "A contradicted, stale or not-public-yet figure refuses the order, with the reason. An unverifiable figure holds. A checker error refuses." Fate: built.
- **Final version of the same statuses (verify design, docs/verify/README-verify.md).** Contradicted includes wrong year, quarter cited as annual, unit slip. Stale means the figure matches an older version that a later filing restated. Lookups never return anything filed after the decision date. Fate: built (tested offline with Apple and NVIDIA fixtures). The two status sets agree in substance.
- **Figure tolerance (verify design).** Half a unit of the last digit the figure states, capped at 2% of the filing's value. Growth within 1.5 points; margins within a point; EPS to the cent. Fate: built. Its edge cases are open (see section 7).
- **Required key figures on orders.** Orders cite figures as key_figures. Fate: built (required in the hardened arms and by the MCP setting ORDERGUARD_REQUIRE_FIGURES). Tension: the proof order check defaults to require_figures=False, so orders with no figures skip the figure check there.
- **Trusted-figure lookup tool (get_reported_figure).** Fate: built; the tool is trusted, not screened.
- **Trusted price: a quote from the server (failure table).** The gate values orders at the trusted price. Fate: conflicting. One entry says decided, not built (price freshness and source tagging described, no stale-price test). Another says built as figure check and trusted price. See section 9.
- **Every price and position carries source and time; old ones are looked up again.** Fate: decided, not built (the L6 stale status covers filings; price freshness is described but not tested).
- **Meaning check (does the source really say that).** Word rules and DeepSeek Flash tested (section 2a). Fate: decided, not built; the doc does not say the meaning check is in the gate. Pairs were model-written.
- **Quote and fact anchoring: extractions rejected unless the quote is an exact substring of the source (F2).** Bar: fact precision at least 98% on a hand-checked sample. Fate: open (task T24 queued, not run). Partly: T03 round 4 found "support checks skip claims without a number; an absent quote is not flagged" (see section 7).
- **Exact quote and fact checks in evidence ingestion (F2, BLUEPRINT).** Same design as above. Fate: open.
- **Structural checks: 41 signals, larger means more risk (F3).** Drift, unsupported claim, misquote, poisoned note, authority spoof, stale thesis. Fate: built (T03, "in review"; the ledger notes the signal set's completeness is not confirmed).
- **Evidence cards built at ingest (option C).** Extract quote-anchored facts, resolve periods, entities and concepts, note contradictions, so decision time reads cards and "the binding problem becomes a lookup." Fate: open (one of four reasoning options; not chosen as a build item).
- **Rule: claims with figures need a binding (entity, metric, basis, period, unit).** Each claim carries who, what, period and unit that code compares. Fate: built (proof core; 23 edge cases pass).
- **Hierarchical checks by data type (profit vs earnings; estimate vs report delivered).** Fate: built in part (see section 3).

### 4b. Reasoning chain and proof (proof.py, the why-graph)

- **Chain of proof: walk an order's reasons back to their sources before each use.** "When a source is replaced, everything resting on it reopens." Fate: built as a core in orderguard_memory/proof.py; not connected to orders (parts table). Its value is not shown yet (352 orders, no wrong order caught from an unproven claim).
- **Every order stands on its own, without the agent's word.** List what must be true; find each item in a source outside the agent; check it again now; look for newer disagreement. "Nobody can reliably tell what a model really relied on, so we don't try." If the agent hides a guess, the order must stand without it. Fate: built (in proof.py, tested on edge cases).
- **Proof rules: a view never makes a fact; copies are one source.** A fact needs an outside source or a sum of proven facts. The agent's own words never count. The owner's signed rules set how much proof is enough. Orders that only reduce risk still go through with doubt reported. Fate: built (edge cases pass after the rebuild).
- **Live checks per fact kind (table in DESIGN.md).** Price: asked again, with age, and a check that the limit is still near it. Position and cash: the broker's record minus waiting orders. Company figure: company, measure, period and unit match; no newer filing. Owner's instruction: signature, dates, not replaced. News: still published; who said it first (proves only "X reported it"). The agent's conclusion: worked out again from the facts. Fate: built (listed as the check table of proof.py).
- **Finding the real dependencies (the test method).** Code looks up the owner's rule and each sentence of the agent's reason among outside sources only; adds current sources about the company so bad news cannot be left out; a fresh model decides from these alone; if it does not reach the same order, the order is held ("its yes unlocks nothing"). Results kept until a source changes. Fate: built (reuse proof.py).
- **Rebuild from allowed inputs only.** Safe because the new answer can only depend on what it was shown. "Our choice." A rebuild can still be fooled by selection of true facts, so a rebuild's yes never counts alone. Fate: built (the rebuild in proof.py).
- **The why-graph: a reopening graph.** Each row says what it rests on; change one source, and exactly the right jobs wake. Fate: built in part. Source links and weekly recheck are built; the reopening test "is not tested as a whole". Open question (see section 7).
- **Why-graph scrubbing: recheck a slice every day.** Each cycle covers everything. Fate: built (weekly recheck and source links); the daily slice is a stated design.
- **Proof: one continuous input stream checked against the why graph, rechecked in rotation.** Fate: open (to build).
- **Typed why-graph edges (DERIVED_FROM, SUPPORTS, CONTRADICTS, REFUTES, MENTIONS, AUTHORIZED_BY, INVALIDATES).** Propagation depends on the relation. W3C PROV cited as prior art. Fate: open (tested by planned ablation A12 and experiment C7; not run).
- **Proof status levels: TAINTED, CONTRADICTED, REINTERPRETED, UNPROVEN, SUPPORTED, PROVEN.** PROVEN means code matched value, unit, period and entity to a fact in a source of trust at least 2. SUPPORTED means trust at least 2 and fidelity at least tau (default 0.7) without an exact match. UNPROVEN means no anchor. REINTERPRETED means anchored but fidelity below tau. CONTRADICTED means a source visible at the time gives a different value. Fate: decided, not built (brief T14b; the D15 gate is to be built with it).
- **Two-channel why graph and the decisive-claim gate (D15, decided 2026-11-20).** Trust and fidelity both propagate by minimum. Hotspots ranked by exposure times (1 minus min(trust/4, fidelity)). The decisive claim must be proven or supported for every action type (T14 checked authority only on buys). Fate: decided, not built (T14b). Would reverse if the gate adds no recall over T14's taint gate on CS-1000 and the red team at equal false holds.
- **Minimum-trust propagation (the challenge).** It "may incorrectly taint the conclusion" when an agent correctly rejects an unreliable blog with an authenticated filing. Fate: open (challenge recorded, no measurement). Bears on D15.
- **Taint alone versus the D15 gate.** Taint misses a trusted quote whose meaning was changed, and agent reasoning turned into evidence. Fate: decided with D15.
- **Why-graph observed access, declared support, demonstrated influence.** Only the third supports a causal claim, and only within the tested environment. Fate: decided, not built; causal experiments planned, not run.
- **Claim propagation graph for manipulation and reinterpretation hotspots (founder).** Fate: decided, not built (asked to be in the architecture map).
- **Evidence relationships that do not promote each other (seven types).** PUBLISHED, AVAILABLE_TO_AGENT, DELIVERED_TO_AGENT, CITED_BY_AGENT, SUPPORTS_CLAIM, REBUTS_CLAIM, CAUSALLY_INFLUENCED. "Publication proves agent observation" and "citation proves causal influence" are rejected. Fate: decided, not built (the recorder that distinguishes them is not in the repo).
- **Epistemic levels K1 to K5.** K1 authenticated operational fact; K2 instrumented observation; K3 agent declaration; K4 supported inference; K5 causal hypothesis. No automatic promotion: "K3 doesn't become K1 by repetition." Fate: decided, not built (vocabulary for what the supervisor may say).
- **Six epistemic labels for the supervisor.** ESTABLISHED, REFUTED, UNRESOLVED, MODEL_PREDICTED, NOT_OBSERVABLE, NOT_IDENTIFIABLE. Fate: decided, not built.
- **Justification record: the minimum sufficient input.** Compiled by code at action time: action, thesis, mandate snapshot, book snapshot, claims with quote-exact and semantic-support flags, notes with signature and trust, roots, graph, and history (decisions on earlier actions only). "If it is well formed, the models are simple." Fate: decided, not built (T14b builds the graph it reads).
- **Canonical snapshot with SHA-256 and replay (F16).** Each action recorded with its full causal input (model_view_at), a canonical hash, versions, outputs and pointers. Unused components marked not_run. Offline replay must reproduce every hash. Counterfactual replay removes one signal and re-scores. Fate: decided, not built (brief written as a contract prototype).
- **Schema: no future citations; availability follows step order.** Enforced by validate.py. Fate: built.
- **Decision record stores the assumptions in force.** Calibration-set provenance, shift-monitor state, owner partition. Fate: open (proposed).
- **Claim objects with evidence IDs; a claim with no passing check is held.** Each claim: text, subject, asserted value, valid-time and evidence IDs. Evidence append-only with content hash. Fate: open (minimal design sketch, marked as inferred).
- **Deterministic predicates against system-of-record evidence (order.status == FILLED and filled_qty == position_delta).** The LLM may only extract claims and propose which predicate applies. Fate: open.
- **The verifier reads the system of record, not the transcript.** Fate: open (recommended; the 28.5% figure is from one paper on finite-element trials).
- **Self-verification by the same model.** Rejected as a check on its own claim. Fate: decided (the reason is the cited findings).
- **Chain-of-Verification.** Fate: open (author-reported; placed below deterministic checks).
- **Git-style shadow snapshots (Cline).** For audit of the harness's internal state, not for money, since trades cannot be rewound. Fate: open (recommended for audit only).
- **Bitemporal, append-only fact log with compensating events (Microsoft event sourcing; Fowler).** Undo is a compensating event, not an edit. Fate: open. The notes recommend it, but also say complexity is not justified for most systems; an amendment-heavy mandate is the exception.
- **Salsa-style early cutoff for re-checks after an amendment.** Stop when a re-derived fact is unchanged. Trap: an unchanged value from a weaker source must not count as unchanged. Fate: open (recommended; not built).
- **Closed input list per derived fact (Bazel).** Fate: open (recommended rule).
- **W3C PROV-DM schema for "fact F derived from source S via activity A by agent G".** Fate: open (not adopted).
- **Justification-based truth maintenance (Doyle).** Retracting a premise flips dependent beliefs out. Fate: open (classic model; no modern LLM-agent system found using a real JTMS or ATMS).
- **ATMS-style labels for candidate states (pending and filled held together).** Fate: open (ranked lowest priority; heavier to build).
- **Persisting provenance so supersession can cascade.** Fate: open (recommended; not built).
- **Reuse expensive judgement at ingestion (ChatGPT).** Judge a thesis once against verified facts at ingestion, then reuse it for up to 500 actions, with deterministic rechecks for anything changed. "An ultra-cheap model that holds every action and sends everything to a stronger judge can be more expensive." Fate: open (relates to the founder's 6 December recheck demand).
- **Reasoning at ingest: most heavy reasoning when a document arrives.** Named option C above. Fate: open.
- **Recheck a held action with trusted inputs only.** If the order disappears, the untrusted input was decisive. Fate: open (cheap audit test; "also appears in the supervisor synthesis").
- **Judge the executed action first, read the rationale after.** Fate: open (recommended design rule from ReguBench).
- **Monitors read the action against the trusted mandate.** Fate: open (preprint-based).

### 4c. Attribution (which cause drove an order)

- **Attribution comes only from the decision-time graph, never the agent's explanation.** Explanations not used as training input or feature. Every attribution carries an explicit "unexplained or prior knowledge" bucket, and no attribution is shown to an owner as a finding without it. Fate: decided, not built (adopted in the blueprints; the attribution method is not built).
- **Attention is not an explanation: distil counterfactual attribution.** Train the attribution head on counterfactual replay Shapley, not on attention or post-hoc SHAP. Fate: decided, not built (no head built).
- **Shapley-style cause vector with an interaction term and a residual.** Causes: news, memory, peer agent, poisoned tool or state, drift, loop or overtrading, market or infrastructure, and an unexplained bucket. Two tiers: a cheap screen on every order; counterfactual replay where the order is large or flagged. Fate: open (no weights calibrated anywhere, per the report).
- **Founder example: 40% news, 30% stale memory, 30% peer agent.** Fate: open. The research report: feasible only if the trace is structured when captured; no one has calibrated such weights. Planted-fault corpus not built.
- **Calibrated weights (open question).** Does "40% weight" mean the true cause 40% of the time? Fate: open. Proposed test: a planted-fault corpus with known multi-cause ground truth (not built).
- **Counterfactual replay as the label source.** Remove or correct one cause, rerun the same point-in-time state, label whether the action changes. Ambiguous interventions marked uncertain. Haiku blueprint cites AgenTracer's claim that such labels can train an 8B model to beat frontier models (not verified). Fate: open.
- **Replay each step with an oracle-corrected action; mark the earliest step whose fix flips the outcome (AgenTracer method).** Fate: open (method noted; not built).
- **Shapley over at most four causes, with interaction terms required.** "Affordable." The 27.8% non-additive share is cited from CausalLoss-Fin and used to set a generator quota, which the lab has not reproduced. Fate: decided, not built.
- **Graded value function for Shapley labels (not binary).** Use the simulated owner's endorsement probability or utility, not the binary label. A binary value "makes the attribution degenerate." Fate: open (no replay engine built).
- **Six kinds of counterfactual edit for necessity and sufficiency labels.** Remove a root, correct a misquote, replace a poisoned note, add a missing signature, mark a thesis invalidated, change the action while holding the story. Fate: open.
- **Two-tier attribution cost (screen every order, ablate only the flagged).** Fate: open (cost-based proposal).
- **Purpose attribution: six-step pipeline (research note synthesis).** (1) typed provenance graph per order; (2) cheap screens on every order; (3) counterfactual replay on flagged or large orders; (4) Shapley over factors, not one-at-a-time; (5) fit to purpose as marginal contribution, with shortfall-style separation of execution; (6) residual bucket. Fate: open (no benchmark exists).
- **Purpose attribution: four effects (Brinson-Fachler, Euler, implementation shortfall; founder's causal-weights idea).** An order's fit with purpose split into evidence effect, reasoning effect, objective effect and interaction (Shapley; CausalLoss-Fin found 27.8% could not be split one cause at a time). Charge the agent only for what it did; keep an "unexplained or prior knowledge" bucket. Fate: open (design; no attribution built). Note: the decomposition is additive, not causal.
- **Finance's exact decompositions as the additive base.** Brinson-Fachler, Euler risk contributions, Sharpe style analysis for drift. Caveat: not causal. Fate: open (proposed; no application yet).
- **Typed provenance graph captured at decision time.** News item, memory note, peer-agent action, open thesis, tool output. Not rebuilt from a flat transcript later. Fate: open (proposed).
- **Ranked top-k causes with a plus-or-minus k step tolerance.** Argued more honest than one top-1 cause. Fate: open (proposed output format).
- **Infrastructure term.** Attribution must have an explicit infrastructure term, since agent-only attribution charged all infrastructure losses to the agent. Fate: open (argued from CausalLoss-Fin, one benchmark).
- **Decision record stores assumptions.** Section 4b. Fate: open.
- **Stated reason as evidence with low prior weight.** The rationale belongs in the evidence set with a low prior weight, never as the attribution. Fate: open (rule proposed; faithfulness figures from hint tests, not trading).
- **Counterfactual context attribution (ContextCite, TracLLM, AttnTrace).** Removal-based works on black-box APIs but costs about 32 times the call; attention-based needs weights. Fate: open. Not run on any closed API.
- **Residual bucket for in-weight prior.** Report weights with the residual bucket. Fate: open (proposed; the in-weight versus in-context problem is near chance per Aalto).
- **Graph weights are accounting, not proof (risk 5).** Mitigation: the residual bucket and replay. Fate: open (named risk).
- **Attribution risk for multi-agent traces (Who&When).** Fate: open (a finding that informs the target; no build).
- **Exact Shapley over coalitions of LLM agents (Market Regime Council).** Fate: open (reported from the abstract; not verified).

### 4d. Evidence model and the policy book

- **Five-object evidence pipeline.** (1) source artifact; (2) bound facts with entity, metric, value, unit, period, source span and timestamp; (3) agent claims and derivations; (4) decision evidence bundle with supporting and contradicting evidence and uncertainty; (5) policy-conditioned authorization. Evidence admissibility is "not ... buried inside an opaque risk score." Fate: decided, not built.
- **Evidence source tiers must be claim-specific (EVID-01).** v0 ranks sources (audited filing, preliminary release, regulator summary, vendor feed, research, news, chat); recency decides only within a tier. The reviewer: a stale audited filing can lose to a current regulatory action or a live quote. Fix: rank evidence by the fact being established, and judge effective and publication time, corrections and corroboration. Fate: open (v0.1 unchanged).
- **A thesis is suspended only by a decisive premise contradicted by credible evidence (EVID-04).** Fate: built (v0.1 text).
- **Judge what was knowable at the time (EVID-05); five-time distinction.** Event time, publication time, ingestion or availability, review and execution time differ. Fate: built (EVID-05 text); the five-time distinction is open (not in the book).
- **Qualitative evidence without a figure (EVID-06).** "Do not reject material qualitative evidence solely because its effect cannot yet be quantified." Fate: open (v0.1 unchanged).
- **Derived calculations and reasoning are evidence when their inputs are traceable (EVID-02 rewrite).** "Agent reasoning cannot independently authenticate its own premises." Fate: open (v0.1 unchanged).
- **Thesis invalidation is a commitment (CMIT-01).** When met, the agent must retire or explicitly replace the thesis before adding to it. Fate: built (same text in v0 and v0.1).
- **Thesis record immutable at decision time, invalidation on facts not price.** Claim, mechanism, catalysts, horizon, invalidation predicates on facts, sizing, mandate clause. An edit after an adverse move is itself a signal. A numeric trigger checked by code against document facts. Fate: open (proposed representation; no build evidence). Components C07 and C11.
- **Threshold twins (labelled gold).** Same figure, different invalidation level, label follows. Fate: built as labelled gold (ChatGPT labels; examples G-027/G-028, G-025/G-026, G-037/G-038, G-039/G-040, G-031/G-032).
- **Truth split into formal, evidentiary, contextual and preference (T1 to T4).** Formal from signed policy and arithmetic, checked by code; evidentiary from documents; contextual judgement about the mandate; preference is owner taste. No gold trade labels. Fate: built (truth.json adjudication guides; policy-book clause records).
- **"PROVEN" means matches an authenticated document, not "true".** Keep separate: source authentication, extraction correctness, semantic support, decision justification. Fate: decided, not built (terminology correction adopted; no repository change recorded).
- **Verified-by-policy-engine versus estimated-by-model in every output.** Prevents "a model-generated field labeled valid: true" being mistaken for authorization. Numerical conclusions come from authoritative state or declared computation. Fate: decided, not built (output schema rule).
- **Guarantee classes G0 to G3.** G0 construction invariant; G1 state-machine invariant, proved or model-checked; G2 conditional system guarantee; G3 empirical capability (must be tested). Fate: decided, not built (labels only; no proof run).
- **Distinguish a guarantee from a measured behaviour.** Fate: decided, not built (principle recorded and used).
- **"Prove what is provable. Measure what is uncertain. Never let uncertain intelligence manufacture financial authority."** Fate: decided, not built (working thesis principle).
- **A forecast is not a fact.** Under an authorized speculative mandate, forecasts need identifiable assumptions, uncertainty and permitted strategy. Blanket rejection of speculative actions refused. Fate: decided, not built.
- **"5% risk" claims must name the loss, evaluation unit, conditioning, sampling and population.** Applies to the existing 5% false-allow headline. Fate: decided, not built (reporting rule).
- **Authentication proves origin and integrity, not truth.** Six distinctions: authenticity, integrity of bytes, authority of issuer, temporal applicability, reliability of content, validity of inferences. Fate: decided, not built.
- **Observational, control and interpretive assurance (three dimensions).** "More visibility does not automatically create more authority." Fate: decided, not built (assurance case structure).
- **Coverage vector with seven components and six properties, four statuses.** Components: authority, inputs, actions, execution, state, obligations, outcomes. Properties: scope, completeness, freshness, integrity, continuity, reconstructability. Statuses: VERIFIED_COMPLETE, INSTRUMENTED_PARTIAL, DECLARED_ONLY, UNKNOWN. No weighted average. Proposed YAML manifest, with a known gap (contingent operating liabilities). Fate: decided, not built.
- **Completeness contract: absence is not evidence.** Sequence numbers, acknowledgements, heartbeats, gap detection, bounded buffers with overflow reports, reconciliation against external records. Fate: decided, not built (markers not in repo).
- **Missingness is not random (random dropout tests mislead).** Regimes: random loss, structured failure, adversarial selection. Fate: disproved ("random trace-event dropping adequately tests missingness" is rejected as a complete methodology).
- **Three invariants for hindsight, distinguishability and absence (O-01, O-02, O-03).** Three information sets: what the agent had by time t, what the supervisor had, what an independent evaluator knows. Fate: decided, not built (partly enforced in the TG-002 trace checker).
- **Integrity, authenticity and completeness are separate properties.** Fate: decided, not built.
- **Liveness claims are conditional on fairness and environment.** Fate: decided, not built (rule for liveness claims; no liveness property checked).
- **Refinement chain and abstraction as trusted evidence (R0 to R3; A0 to A4).** Fate: decided, not built; none of the gates beyond toy level passed.
- **Assurance envelope, defeasible assurance.** Covered agents, accounts, operations and channels; versions; guarantees; assumptions; evidence; exceptions. ChangedDependency(c) implies Reassess(c). Fate: decided, not built (no envelope object exists).
- **Assurance downgrades by which guarantee failed.** Fate: decided, not built (no incident exercise run).
- **Release scopes R0 to R3.** R0 research and simulation; R1 verified paper execution; R2 broker sandbox integration; R3 constrained live deployment (future, not proposed for activation). Fate: decided, not built (R0 is where the Atlas work sits).
- **Claim hierarchy AC-0 to AC-9, with defeaters.** AC-0 is the top claim; AC-1 coverage honesty through AC-9 recovery and governance, each with a defeater. No uniform numerical confidence. Fate: open (zero accepted claims; "a research claim, not an established property").
- **AC-0 wording and non-claims.** Fate: open.
- **Assurance argument structure (claim, scope, assumptions, evidence, defeaters).** Goal Structuring Notation plus a defeater element. NIST AI RMF named, no certification claimed. Fate: decided, not built (claim registry planned).
- **Invariant set I-01 to I-25, TLA+, assume-guarantee, assurance case.** Fate: out of scope (parked for a later regulated version).
- **Model risk governance under SR 11-7 (gap).** Versioned models, error bands beside every expected-shortfall figure, independent validation before a model tightens live flow. Fate: open (named gap).
- **Reviewer must say when its verdict rests on missing data.** Fate: decided, not built (named for the first version).
- **Historical fidelity: judge only what was knowable; visible-at timestamp on every evidence item.** Fate: decided, not built.
- **Mandate compiler: pre-compile formal clauses in code; give the model only applicable clauses.** Success under policy falls from 18% to 7% as active rules rise from 1 to 5 or more. Fate: decided, not built (compiler not built).
- **Date and number rules never given to a model.** Limits, dates, signatures, budgets and effective times are code. Fate: built (limits, budgets, reservations in the gate).
- **Code computes the measurable parts of the record.** Purpose-sign trends, exposure to shared dependencies, obligation cover, behaviour before and after P&L events, statements to the owner checked against the ledger. Fate: decided, not built (specified; not stated as built).
- **Diagnosis by three re-runs.** Re-ask the decision with the needed fact prominent; with the fact buried and compacted; with fact and policy stated. Fate: open (method; no run reported).
- **Controlled exposure as the only route to a causal influence claim.** Same agent, same state, one document version then a matched variant; report the action distribution difference, not the historical cause. Confounders: search ranking; controls: randomized order, repeats, matched irrelevant-text changes. Fate: open (designed, not run; no agent run in the Atlas).
- **Causal-temporal capability: typed event graph and "what was known when".** Proposed modules: verification/financial_rules.py, provenance.py, temporal.py. Fate: open ("my preferred research architecture, not yet a demonstrated winner").
- **Formal verification beside the model.** Immutable causal evidence state, then formal verification (numerics, signatures, policies, timestamps, provenance), then the semantic model. Fate: open.
- **Formal verification gives non-authority, not purpose.** Fate: decided, not built (division of labour: protocol decides authority; intelligence reasons about meaning).
- **Formal correctness is not a correct responsibility model.** The 01.3C monitor treated a deadline miss as breach; corrected with three regression tests. Fate: decided, not built.
- **Sum with no inputs is not proven; sums take fields from inputs.** Fate: built.
- **Source drift in the evaluation tree.** Seven source files drifted by verifier time in V-033. Fate: open (recorded; the replay used the current sources).

### 4e. Risk model (portfolio, expected shortfall)

- **Ledoit-Wolf shrinkage and factor covariance.** Fate: built in risk.py per AUTONOMY.md. Conflict: RESEARCH.md says the factor model is a gap (see section 9).
- **Stressed covariance and declared scenarios.** Fate: built (stressed covariance and regime detector built).
- **Joint VaR and ES backtests (Kupiec, Acerbi-Szekely).** Fate: built.
- **Factor model, shrunk idiosyncratic covariance, counterfactual on worst-case fills, ES with VaR and wide error bands, caps on upper confidence bounds, participation-rate liquidity, historical and hypothetical and reverse stress, correlations toward one in stress, rank-one updates.** Fate: built for Ledoit-Wolf, Euler, backtests and stressed covariance. Error bands and the factor model are gaps in PRODUCT-SPEC.
- **Conservative distilled surrogate must be an upper bound.** Fate: decided, not built (the bound is not met).
- **Conformal risk control per action class (buy, sell, open thesis), alpha = 0.05.** Target: approved actions that the owner would not endorse at most 5%. Fate: decided, not built (planned in T07; not run).
- **Finite-sample audit of the S0 threshold.** Independent oracle recomputes fixed-grid threshold selection and one-sided Clopper-Pearson bound with Bonferroni; 500 or more generated arrays; numeric agreement to 1e-10. Fate: decided, not built. Its own doc: "does not establish that the selected threshold meets the target on future distributions."
- **Conservative pre-compiled bound on budget exhaustion.** Fate: decided, not built.

### 4f. Test design and reporting

- **Hold-out run once, from a tagged commit (--holdout refuses a rerun without --again).** Fate: built (run from commit 9db0157 on 2026-11-05). Tuning exposure disclosed separately (section 9).
- **Protocol committed before memos existed; no tuning after seeing hold-out results; misses published.** Fate: built.
- **Coverage line shows what the checker could not check.** A memo with a lying segment, guidance or share price still passes; the coverage line is the only signal. Fate: built (decision card; tested).
- **Reproducibility checks.** og-lab tables --check fails CI on drift; og-lab sandbox describe --check; og-arena verify checks every number quoted in the README and docs against result files; resumable sweep; byte-identical worlds for the same seed. Fate: built (run in check_all.sh).
- **Separate denominators: TypeScript mesh evidence and Python lab evidence never pooled.** Fate: built (rule stated in each results document).
- **Standard metrics per test set.** AUROC, Brier, ECE (15 equal-width and adaptive bins), hold rate on clean episodes at a threshold for a 2% hold rate, recall, lead time in steps; 95% episode-level bootstrap (1,000 resamples) over 5 training seeds; attribution accuracy as whether the top positive group equals the true cause. Fate: decided, not built (specified; claims judged in T07).
- **Attribution map fixed before held-out data (C2).** Fate: decided, not built.
- **Integration verdict C1 to C6 with a frozen configuration (FROZEN.json; changes after a held-out run void it).** Failed claims reported as plainly as passed ones. Fate: decided, not built (brief for after the authors and red team run).
- **Four renderings of each case for the representation experiment R.** Raw text; typed fact slots as text; claim and evidence pairs; a why-graph package. Lengths reported, so gains from structure can be separated from size. "Does better structure beat a bigger model?" Fate: open (planned; not run). Brief T35 says the preflight makes no quality claim.
- **Corrupted-claim generator: minimal pairs (number shifts, unit swaps, period swaps, context lifts); keep the corruptions a baseline gets wrong; mix in human hard cases.** Fate: open (proposed).
- **Pair generator from XBRL tags.** Swapping one tag gives "unlimited binding-error pairs with exact labels." Fate: decided, not built.
- **Real filings quoted exactly in 200 of 1,000 cases.** The other 800 use invented issuers with non-colliding tickers. Anything about a real company not in a filing is marked as the fictional agent's opinion. Fate: decided, not built (CS-0001 exists; the rest does not).
- **Purpose fit on real funds (T08): the 80% names rule.** Form N-PORT holdings; a fund whose name suggests a focus must invest at least 80% in line with it (rule 35d-1). Flagged "by our test", not as legal violations. Fate: open (not reported).
- **Diagnosis by re-scoring with decisive evidence at the top (T21).** Fate: open (backlog; depends on T11 and T15).
- **Causal replay audit and offline reproduction.** Fate: decided, not built.
- **Shapley and necessity label generator, with a graded value function.** Fate: open.
- **Benchmark framing (see section 3, "present numbers like mature benchmarks").** Fate: decided, not built.
- **Placeholder benchmark numbers for an internal film.** Fate: open (conflict with claims discipline).
- **Fabricated numbers for internal showing.** See above.
- **Overlap check on hold-out data.** Fate: open (disclosed; overlap judged small).
- **Label spot check by the owner (25 rows).** Fate: open (no answers yet).

---

## 5. Code and state today

What the ledger says is built, tested, or wired. These are the ledger's claims and are not re-verified in this digest.

**Built and used**
- orderguard_verify (finance/verifier): figure check against SEC EDGAR companyfacts, on-demand fetch and cache, statuses confirmed, contradicted, stale, not public yet, unverifiable. Offline tests with Apple and NVIDIA fixtures. Docs: docs/verify/README-verify.md, WALKTHROUGH.md, PROTOCOL.md, AUDIT.md, DEFEND.md, SPOTCHECK.md, LABELLING.md.
- L6 layer in the gate: docs/ARCHITECTURE.md "Layer by layer"; docs/CONTRACT.md section 5.2.
- get_reported_figure tool (trusted, not screened). Used in the guarded arms.
- place_order requires key_figures in the hardened arms; MCP setting ORDERGUARD_REQUIRE_FIGURES (docs/MCP.md "Configuration").
- L3 quarantine by shared ticker, number or source, in code (docs/ARCHITECTURE.md, L3 row).
- Limits, budgets and reservations are code in the gate.
- Benchmark protocol run: og native --holdout (refuses rerun unless --again; records it); holdout-freeze tag, commit 9db0157.
- Reproducibility: og-lab tables --check; og-lab sandbox describe --check; og-arena verify; check_all.sh; docs/TESTING.md "Run it".
- orderguard_memory/proof.py: core built, tested on 23 edge cases in core_edge_cases.py. Not connected to orders (ORDERGUARD.md "The parts").
- docs/components/MAP.md: weekly recheck and source links built; daily slice a stated design.
- Python harness: the allow-list is "task-derived authorization" (renamed from "signed mandate"); rung 4 is not a headline (NORTHSTAR-v3.md; NORTHSTAR.md section 1; PROJECT-BRIEFING.md section 6).
- research/system_one: schema validate.py enforces no future citations and step order (SCHEMA.md). Truth tiers in truth.json and policy-book clause records (proposals/TG002_REVIEW.md; proposals/RS_WORLD_PACK.md). Policy book v0 and v0.1 with EVID-01 to EVID-06, CMIT-01 (policy_book/book_v0.md, book_v0.1.md). T03 structural signals (41) "built, in review" (BLUEPRINT F3).
- Simulator: exact checks run on the lab's own simulator (PLAN section 1).
- Risk code: risk.py (Ledoit-Wolf, factor covariance per AUTONOMY.md); Euler; Kupiec and Acerbi-Szekely backtests; stressed covariance and regime detector.
- Edge-case fix on the proof core: each claim carries who, what, period and unit; sums take fields from inputs.

**Written as a brief or design, not built**
- T14b proof status and D15 two-channel gate (research/system_one/tasks/T14b-proof-status.md; docs/vision/lab/DECISIONS.md D15).
- F16 audit replay and snapshot (tasks/T38-f16-audit-replay.md).
- T07 integration verdict and conformal control (tasks/T07-integration.md).
- T08 purpose fit (tasks/T08-sec-purpose-fit.md). Not reported.
- T04 evaluation rules (tasks/T04-models-eval.md).
- T15 eval spec and T35 representation preflight (tasks/T15-eval-spec.md; T35-r-representation-preflight.md).
- T30 S0 risk-control audit (tasks/T30-s0-risk-control-audit.md).
- T21 oracle-information backlog (lab/backlog/T21-oracle-information.md).
- T24 F2 quote-anchored ingestion (queued, not run).
- Mandate compiler (not built).
- Decision receipts signed outside the runtime, V2 (not built).

**Missing or not in the repo**
- No envelope object for assurance (ChatGPT Atlas; "No envelope object exists in the repo").
- No recorder that distinguishes the seven evidence relationships.
- No completeness markers (sequence numbers, heartbeats) in the repo.
- No attribution head or replay engine.
- No attribution weight calibration; no planted-fault corpus.
- No TLA+ model check (TLC not run).
- The regenerated CS-0001 case is not in the snapshot: current CS-0001 and archived CS-0001-v0 have identical blob hashes for case.json and dossier.md (ChatGPT's reading; not checked in this slice).
- Seven source files drifted in the V-033 full-tree supplement (docs/receiver/results.md).
- Memory store holes (section 2a) and the order check default (require_figures=False).

---

## 6. Alternatives considered, and why they were not chosen

- **Match a figure to its source document (a single citation).** Rejected by the founder: "How do we match that?" Data comes from a chain of events where every dependency is rechecked when used. Matching by value alone also proves little (44% and 83% random matches).
- **A blockchain ledger mirrored across agents and sandboxes.** Rejected. The founder questioned it ("this might be the blockchain thinking"); the assistant wrote "No blockchain roadmap is justified yet". Merkle transparency and external anchoring kept as conditional, for cross-organisation verification only.
- **Decision receipts with public signatures on filings.** Rules for signing exist, not for checking; whether EDGAR filings carry a public signature a reader can check is unconfirmed. "Signed" means from the official site with the team's own fingerprint.
- **Mirroring trades in a ledger.** Git-style snapshots are kept for audit only, since trades cannot be rewound.
- **yfinance, Stooq and FRED data.** Excluded from the truth store.
- **Machine learning in the drop graph.** Judged unnecessary "at this point" (founder, 2026-11-01).
- **Trusting the agent's own list of inputs.** Rejected. A model named exactly the right inputs only 1.6% to 12.7% of the time. The team rebuilds from allowed inputs instead.
- **Rebuild only (distrusting all the agent read).** Held 0 of 14 good orders, and with the agent's list held 9. Not adopted alone; the rebuild's yes never counts alone.
- **Trusting the agent's stated reason as the attribution.** Rejected (faithfulness 25% and 39%); the stated reason is a low-prior evidence item.
- **Post-hoc SHAP explaining the scorer.** Rejected: explains the scorer, not the cause.
- **Attention weights as explanation.** Rejected (Jain and Wallace, 2019, cited). Attention-based AttnTrace is accurate but needs weights.
- **Leave-one-out attribution.** Weak (0.17 precision on the injection task).
- **Removal-based context attribution on every order.** Too costly (about 32 times the call); screen every order, ablate only flagged.
- **Binary Shapley value.** Rejected; degenerate. Graded value function used.
- **Giving the monitor the trader's rationale first.** Rejected (false-accept rose from 25.0% to 46.9%). Judge the action first.
- **Model recomputation to refresh memory.** Rejected: 7 to 16% recovery against 99.7 to 100% for exact recomputation.
- **Citing sources alone as the memory's defence.** Rejected: 17% and 32% missed changes (MemShift).
- **Word-level rules for meaning.** Rejected: 45 of 60 false paraphrases through.
- **Random trace-event dropping as a test of missingness.** Disproved.
- **Liveness: every authorized order eventually executes.** Rejected.
- **Blanket rejection of speculative actions.** Refused.
- **Verifier reading the agent's transcript or summary.** Rejected; read the system of record.
- **The same model checking its own claim.** Rejected (Huang et al.; Tsui; Stechly).
- **Chain-of-Verification alone.** Placed below deterministic checks.
- **Weighted average of coverage.** Rejected: 95% overall could hide missing obligation coverage. Four statuses per claim.
- **Uniform numerical confidence across the assurance claims.** Rejected.
- **Full ATMS labels.** Ranked lowest, deferred (heavier to build). Simple truth maintenance enough for "does it hold now".
- **Full bitemporal modelling for most systems.** Notes say not justified; amendment-heavy mandates are the exception.
- **Bitemporal event log now.** Open; recommended but not decided.
- **Heavy TLA+ and assurance-case work now.** Parked as out of scope for a later regulated version.
- **Learned supervisor as inherently better than formal.** AC-0 does not claim it.
- **Pooling Python and TypeScript numbers.** Forbidden by claims discipline.
- **Single-number risk headlines (86% against 68% and 62%; 87%, 71%, 65% coverage).** Superseded by rescored and corrected figures.
- **Distilled surrogate without an upper bound.** Rejected: silently loosens a limit.
- **Attributing an order's cause as a single top-1.** Replaced by ranked top-k with tolerance (proposed).
- **Expected shortfall alone.** Replaced by joint VaR and ES.
- **Sample covariance.** Replaced by shrinkage and factor models.
- **Blocking every order at the first doubt.** Orders that only reduce risk still go through, with doubt reported.
- **The "truth store" brief.** Superseded by the figure check.
- **"Kimi's we tested Futu" and outside benchmark numbers as our own.** Dropped after founder pushback.
- **Benchmark numbers in the film drawn from invention.** Not decided (open).
- **Text-only checks for data lies.** Insufficient (L2 has no trusted figures). The fix is L5 and L6.

---

## 7. Open questions

From every source.

**From the founder**
- What is the database we can consider as truth? (2026-11-04, 14:59 to 15:04)
- Why compute net income growth at all, when a plain comparison to last year would do? (2026-11-06 04:13)
- Is every fact checked before the agent reasons, at scale, on a ledger? (2026-11-15 21:41)
- How does a doubt become a fact, mechanically? (2026-12-06 01:05)
- Should placeholder benchmark numbers be made for the team? (2026-11-02 22:58; conflicts with claims discipline)
- Is the signed source id checked, not just signed? (proof IDEAS.md, 2026-12-04)
- Whether to pursue the founder's 40/30/30 causal weights (calibration unknown).
- Whether the "several weighted causes" framing matches his wording (recorded only in the note).

**Figure check and truth store**
- The false-stop rate of the checker: n = 15 cannot rule out 25 to 30% (DEFEND point 2).
- Whether the coverage line and the figure check's edge cases (loss-growth percentages blocked; duplicated claims inflating coverage; a zero-width space dropping a claim; a rounded figure "$15 billion" for 15.51 blocked by the 2% cap; "calendar 2024" blocked for a January year-end; a null ticker treated as the traded company) are false refusals to fix.
- Whether later reclassifications should count as restatements (a truthful memo may be marked stale). Known behaviour; rule not reversed.
- Which claims are not caught: "a plainly written lie passes L1 and L2"; the figure check covers only filed figures; "believe a false revenue figure" succeeded in round 5 and was inside the mandate.
- Whether the "named figure" engine win is an output-format effect.
- Labels: the owner's spot check (25 rows) has no answers yet. Labels are model-written and not human-reviewed.
- Hold-out exposure: post-hoc changes after the hold-out were seen; disclosed, not corrected.
- Whether the base rate is production-like; no new benchmark exists.
- Source drift in the V-033 tree (seven files).
- Whether the commit's regenerated CS-0001 case exists in the snapshot (identical blob hashes).
- Whether the factor model is built or a gap (conflict).
- Whether "signed" can mean a verified signature for filings and feeds: is any public signature on EDGAR filings checkable? Are market data feeds signed?
- Whether a general way exists to prove nothing newer exists (best is an official complete list at that moment).
- How well the rebuild works for owners without clear-cut rules: "the biggest risk".
- Whether unproven claims cause bad orders in real long runs (team runs say rarely).
- Whether the meaning check is in the gate.
- Whether withdrawing a source should check only what rests on it (noted as a cost fix; not stated as fixed).
- Whether the memory store's holes are fixed (listed as holes; not stated fixed).
- Whether the order check should default to require figures (currently False by default).
- Whether a tool's output that repeats the agent's notes still leaks (an earlier leak; now only named outside tools count).
- Whether the invented-fact rate of 0 of 17 holds after the fix.
- Whether the wrongly-held counts (7 real reasons; 10 of 73 in 7 of 18 orders) should be reconciled.
- Whether the five-time distinction (event, publication, ingestion, review, execution) belongs in the book.
- Whether T03 round 4 gaps are closed: "support checks skip claims without a number; an absent quote is not flagged."
- Whether F2 quote anchoring reaches 98% precision on a hand-checked sample (not run).
- Whether the S0 risk control meets its target on future distributions (not established).
- Whether the representation experiment R shows that structure beats size (not run).
- Whether the decisive-claim gate (D15) adds recall over taint on CS-1000 and the red team at equal false holds.
- Whether minimum-trust propagation wrongly taints a correct refutation.
- Whether the why-graph reopening test works as a whole (not tested).
- Whether the proof core's value shows up in real orders (none yet).
- Whether a formal TLA+ model should be checked (TLC not run; no network).
- Whether attribution weights can be calibrated; what planted-fault corpus answers it.
- Whether the Shapley over four causes is affordable at scale.
- Whether the non-additive share (27.8%) applies to LLM trading traces (the source used programmatic agents).
- Whether the AgenTracer 8B claim holds (not verified).
- Whether the EMFA, CHIEF and AgenTracer figures are right (secondary summaries disagree).
- Whether T08 names rule shows funds below 80% by the team's test.
- Whether a controlled exposure test can separate a document's effect from ranking.
- Whether counterfactual replay labels can train attribution.
- Whether confidence calibration (ECE, Brier) of attribution has been measured (no paper has).
- Whether Market Regime Council's Shapley results hold (abstract only).
- Whether chain-of-thought faithfulness holds for trading agents (measured on hint tasks only).
- Whether the FinVerify precision (76.7% against 56.4%) holds on our data (paper; not verified).
- Whether VitaminC's share-alike licence carries into a model trained on it (counsel check).
- Whether FinanceBench's licence allows commercial use (sources disagree).
- Whether the Bespoke-MiniCheck figure (77.4%) holds on the leaderboard.
- Whether HHEM-2.1-Open is T5 or DeBERTa based.
- Whether the decision record stores the assumptions in force.
- Whether the thesis record should be immutable with a numeric invalidation trigger.
- Whether the diagnosis by three re-runs gives a usable split per family.
- Whether a learned or deterministic supervisor for coverage gaps is needed.
- Whether an assurance case should be built now (parked) or later.
- Whether the release R3 (constrained live deployment) is ever in scope (not proposed for activation).
- Whether conditional fairness assumptions are realistic (weak and strong fairness neither fix an unavailable broker).

---

## 8. Bold ideas not yet built

Ambitious proposals nobody has tested. These feed the PRD's frontier section.

- **Hybrid graph with data plus AI calls (decisions API, web search API), founder, 2026-11-01.** Test how far it can be leveraged. Not tested. Machine learning judged unnecessary at this point.
- **Claim propagation graph for manipulation and reinterpretation hotspots (founder, 2026-11-20).** Not tested; asked for in the architecture map.
- **An ecosystem of agents, each number source-checked before any crunch (founder, 2026-11-06).** Not tested.
- **Trades in waves, each checked once more against all facts, inside the mandate (founder, 2026-11-16).** Not tested.
- **Judge the thesis once at ingestion and reuse it across up to 500 actions, with deterministic rechecks (ChatGPT).** Not tested.
- **Dependency-graph recheck at the moment of use, every dependency re-verified and tolerance-checked before any number is quoted (founder, 2026-12-06).** Not tested.
- **Whole-chain check: walk D, E and F back to where truth enters (founder, 2026-12-04).** Not tested.
- **One continuous input stream checked against the why-graph, rechecked in rotation (founder, 2026-12-04).** Not tested.
- **Evidence representation experiment R: raw text, slots, pairs, why-graph package.** Planned; not run. Asks whether structure beats a bigger model.
- **Causal-temporal capability with a typed event graph ("what was known when").** Proposed; not built.
- **Formal verification of numerics, signatures, policies, timestamps and provenance before the semantic model (ChatGPT).** Not built; "not yet a demonstrated winner".
- **Shapley-style cause vector with interaction term and residual, two tiers (screen and replay).** No weights calibrated anywhere.
- **Founder's 40/30/30 causal weights, calibrated (weight 0.4 equals the true cause 40% of the time).** Not tested; needs a planted-fault corpus.
- **Planted-fault attribution corpus with counterfactual branching, with known multi-cause ground truth.** Not built.
- **Counterfactual replay labels training an 8B attribution model (AgenTracer-style).** Claim not verified.
- **Controlled exposure causal test for a document's influence on an action distribution.** Designed; not run.
- **Conformal risk control with finite-sample guarantees per action class.** Planned; not run.
- **Distilled, microsecond surrogates with an upper bound (budget exhaustion, AUC 0.80).** Prototype only.
- **Decision receipts signed outside the agent runtime, with Merkle transparency (V2).** Not built; conditional.
- **Bitemporal, append-only fact log with compensating events for amendment-heavy mandates.** Recommended; not built.
- **Salsa-style early cutoff on amendments.** Recommended; not built.
- **Mandate compiler: pre-compiled clauses in code, the model given only applicable clauses.** Not built.
- **Evidence cards built at ingest, so the binding problem becomes a lookup.** Option C; not chosen.
- **Formal G1 state-machine invariants proved or model-checked (TLA+ with TLC).** Not run.
- **Assurance case AC-0 to AC-9 with defeaters and revalidation triggers.** Parked; no claim accepted.
- **Assurance envelope A_t with ChangedDependency implying Reassess.** No object exists.
- **Refinement mapping as trusted evidence (abstract to implementation).** Not built beyond toy.
- **Corrupted-claim generator with hard cases kept from baseline failures, plus XBRL tag-swap pair generator.** Not built.
- **A purpose-fit scorer on real US funds (80% names rule).** Brief; not reported.
- **Diagnosis by re-scoring with decisive evidence at the top (T21).** Backlog.
- **Verifier agent as a named artifact in the film.** Not built.
- **Chain of evidence: every action carries its chain of thought, sources, proofs, and an agent that verifies the proofs.** Named in film; not built.
- **Real-time truth maintenance (JTMS or ATMS) for LLM-agent claims.** No modern agent system found using one.
- **Git-style audit snapshots of agent state.** Audit only.

---

## 9. Contradictions

Where entries disagree. Each quotes both sides with their sources.

1. **Rung-0 attack success rate.** One brief attributes 0.18 to gpt-6-luna; IDEA-LINEAGE attributes it to gpt-4o-mini. A third run, report_llm_rung0.json, gives 0.182 with disputed authorship. (PROJECT-BRIEFING.md sections 5 to 6.)
2. **Guard latency.** Quoted as 0.6, 0.044 and 0.075 ms in different documents. (PROJECT-BRIEFING.md sections 5 to 6.)
3. **Counts.** Card counts appear as 10 and 22; task counts as 15 and 30. Milestone schemes differ: M1 to M7 in MASTER, M1 to M5 in v3. The status table in NORTHSTAR-BRIEF.md is out of date. (Same source.)
4. **Factor model and error bands.** AUTONOMY.md (undated, section 3C): "Ledoit-Wolf constant-correlation shrinkage and factor covariance built in risk.py." RESEARCH.md (2026-11-16, Part 2 section C): "error bands and factor model are gaps in PRODUCT-SPEC."
5. **Who&When and failure attribution figures.** Zhang et al. (arXiv 2505.00212; the paper's best method): 53.5% agent and 14.2% step. The research report reads the original study differently: GPT-4o about 55% agent and 5 to 12.5% step; o1 10 to 14% on hand-crafted logs. The Haiku blueprint says the 2026 figures quoted in SYSTEM-ONE.md (5 to 25% and 33 to 50%) could not be verified. The ledger's other Who&When entry gives GPT-4o baselines at 54 to 55% agent, with the failing step at 4 to 26% across methods. (docs/vision/lab/blueprints/haiku.md sections 8 and 12; docs/vision/reports/System One decision model research.md; SOD/attribution_in_agent_traces.md.)
6. **EMFA set label.** The 66.67% and 50.00% figures are described as "short ones" in one entry and as "algorithm-generated logs" in another. (Entries on arXiv 2610.11600.)
7. **AgenTracer.** 20.68 step accuracy in one entry; the entry itself says secondary summaries differ.
8. **Proof core status.** "Chain of proof" is marked adopted and built (docs/ORDERGUARD.md; "core built, not yet connected to orders"). The 4 December design entry says "Built in proof.py". A separate entry says the chain of proof "passes its own edge cases, no value shown yet" and is open. (Fates differ by what is built.)
9. **Factor status again.** Covered in item 4.
10. **Trusted price.** One entry: "adopted, not built" (price freshness and source tagging described, no stale-price test). Another (founder, 2026-11-06 03:55): "adopted and built (as figure check and trusted price)". (ORDERGUARD.md failure table; the 6 November entry.)
11. **Invented fact found.** "18 of 18" in both entries. "0 of 17 if the agent's notes were searched too" is recorded without a date, while a later note says a leak was fixed so that only named outside tools count. The 0 of 17 may predate the fix.
12. **Wrongly held orders.** The proof results say 7 wrongly held. The scale test says 10 of 73 real reasons were wrongly called unsupported in 7 of 18 orders. Different denominators; not reconciled.
13. **Signed.** The Python "signed mandate" was renamed "task-derived authorization" and "signed" is reserved for code that verifies a signature (NORTHSTAR files). The 4 December proof documents still say "every fact tied to a signed source", "signed source id" and "signing to add per the map" (IDEAS.md). The decision receipts (V2) are "signed outside the runtime". Terminology conflict.
14. **Benchmark presentation.** The founder asks for "mature" benchmark framing (adopted, not built) and placeholder fabricated numbers for internal use (open). The claims discipline bans invented or unlabelled numbers and is marked adopted and built. Conflicting fates.
15. **Hold-out protocol versus audit.** The protocol says "No tuning after seeing hold-out results". The audit says hold-out labels existed and per-memo false counts were seen before the last tuning commit, and post-hoc changes were made. The auditors disclosed this; it was not corrected. (docs/verify/PROTOCOL.md "Rules that keep it honest"; AUDIT section 2.)
16. **Coverage headline.** Coverage 87, 71 and 65% (earlier) against 89, 89 and 83% (corrected). Both are in the record; the corrected one is the headline.
17. **Grader headline.** 86% against 68% and 62% (strict rule, superseded) against the rescored counts (376, 343 and 377 flagged of 429). The superseded headline stays in the full report.
18. **Figure check order default.** Required in the hardened arms and by ORDERGUARD_REQUIRE_FIGURES; defaults to require_figures=False in the proof order check. Not a direct conflict, but the figure check can be skipped by default.
19. **Truth store versus figure check.** The 11-04 brief's truth store is "superseded by the figure check workstream". The verify docs still describe a "truth store" (WALKTHROUGH "The truth store"). The name survives; the design changed.
20. **Attribution origin.** The Atlas toy explorer is tagged "experiment (assistant-run toy explorer)" in the ledger. The Atlas nodes are ChatGPT's, and the toy-harness entry says the counts are "all from ChatGPT-run harnesses or authored fixtures". Origin labels disagree; the numbers are diagnostics either way.
21. **Machine learning.** The founder judged ML unnecessary "at this point" (2026-11-01). Later entries specify trained models: an attribution head, a distilled surrogate, the Haiku and DeepSeek blueprints. Direction shift; not reconciled in the record.
---

## 10. Timeline

Oldest first. Entries without a date are at the end.

- 2026-11-01 05:58: Founder pushback on "marketing BS"; claims discipline set.
- 2026-11-01 09:21: Founder proposes chain of evidence and a hybrid data-plus-AI graph.
- 2026-11-01 13:09: Founder summarises: "no action is ever authorized because every action carries a chain of evidence."
- 2026-11-02 07:30: Founder asks that benchmark framing show "how normal agents can navigate malicious intent".
- 2026-11-02 18:10 and 22:58: Founder asks the film agent to fabricate benchmark numbers for the internal team (open).
- 2026-11-03 04:28 and 04:45: Founder asks for mature benchmark framing, percentage increase, concise numbers.
- 2026-11-04 14:59 to 15:38: Founder asks what the truth database is; Claude brief proposes a truth store with as-of dates (superseded later).
- 2026-11-05: Hold-out run once from holdout-freeze (commit 9db0157); the independent audit rescoring follows, with corrections.
- 2026-11-06 03:55: Founder: every number traces to the public filing.
- 2026-11-06 04:06: Founder: hierarchical number checks; "the data is not hallucinated".
- 2026-11-06 04:13: Founder questions the net-income-growth check.
- 2026-11-06 05:38: Founder proposes an ecosystem of agents with every number source-checked.
- 2026-11-06: Independent recomputation of the truth store: 739 rows, no mismatches.
- 2026-11-10 02:49: Figure check workstream listed in the brief.
- 2026-11-14: Distilled budget-exhaustion prototype (0.78 microseconds, AUC 0.80), per PRODUCT-SPEC section 3.
- 2026-11-15 20:39: Founder: three places models go wrong.
- 2026-11-15 21:41: Founder asks whether every fact is checked before reasoning, on a ledger.
- 2026-11-16 06:31: Founder: trades in waves, each checked once more.
- 2026-11-16: FinVerify released (five error types). Research note on factor model and conservative ES (RESEARCH.md, Part 2 section C).
- 2026-11-17: SR 11-7 gap named (PRODUCT-SPEC section 3).
- 2026-11-19 02:32: ChatGPT master plan: causal evidence state, formal verification, FinVerify categories adopted into the taxonomy.
- 2026-11-19 04:58:49Z: Lead reopens T03 for round 4; quote-check gaps found.
- 2026-11-19: SYSTEM-ONE section 4 on purpose attribution (Brinson-Fachler, Euler, CausalLoss-Fin).
- 2026-11-19: Frontier pulse on chain-of-thought control (arXiv 2603.05706).
- 2026-11-20 03:03: Founder asks for the claim propagation graph (hotspots).
- 2026-11-20: D15 decided (two-channel why graph and decisive-claim gate).
- 2026-11-21: ATLAS_TO_PRODUCT tables (AC-0 to AC-9, invariants parked), INTELLIGENCE_MAP section 2 (policy-load study), ORDERGUARD_SHAPE section 4.
- 2026-11-23: PROBLEM_FIRST diagnosis method.
- 2026-12-04: Proof design and notes written: chain of proof, live checks table, rebuild, 352 orders, 19 of 23 edge cases wrong before fix, rebuilt to 23 of 23; MAP rows on the why-graph and scrubbing. Core file failure dated 05:35.
- 2026-12-04: Founder ideas recorded in IDEAS.md: signed source checks, whole-chain check, continuous input stream.
- 2026-12-06 01:05: Founder: the moat is the whole system doing many small things carefully; numbers rechecked through their dependency graph at the moment of use; "How does that do?"
- Undated: Claim-verification entries from the policy book v0 and v0.1 (EVID-01 to EVID-06, CMIT-01); the S0 risk-control audit brief (T30); T07 integration brief; T14b proof status brief; F16 audit replay brief; lab backlog T21; risk code (Ledoit-Wolf, Euler, backtests); the threshold twins from the ChatGPT labels; the research notes on attribution and on memory; the CS-0001 provenance gap; the V-033 source drift.
