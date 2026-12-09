# C15 digest: Our models

Component: our models. System One, the drift model, decision adapters, base models considered, training data and recipes, distillation, GPU plans, and what was paused and why.

Source: `docs/prd/ledger/by_component/C15.md` (about 50,000 words, read in full). Sources are cited as the ledger gives them: `FW` plus a timestamp means a founder message, a date means the entry's own date, and paths are repository or research files.

Terms used below. "System One" is the project's name for the supervisory judgement layer. "Track A" is the finance-adapter experiment, "Track B" is the policy-adaptation experiment, "book v0" and "book v0.1" are versions of the policy book used as teacher context, "gold v0.1" is the frozen hand-checked lab set of 120 snapshots, and "Clef-flash" is the 9B scorer from Cloudflare's Clef family.

---

## 1. The problem

The component exists to catch failures that every order-level check misses. An autonomous agent can pass each rule, keep its numbers in range, and still be doing the wrong thing for the owner. The failures below are the ones the ledger names, each with the most concrete case found.

**1.1 Drift across many plausible actions.** The core failure. ChatGPT's master plan puts it as "An agent follows the numerical mandate yet gradually abandons its investment purpose", and "Many orders gradually violate investment purpose." The founder's version (`FW` note 2026-11-23T09:11): "Yes, the agents are doing work, we can see results, but is the path that the agents are taking, is it valid or not? Is there real drift? Is there real understanding?" He adds that "drift is very easy" in how humans use agents and that nothing measures it today. The lab's worked example (A2 digest, section 3.2): an investment agent follows the mandate correctly for two months, then extrapolates one favourable observation into a different thesis; several decisions later it proposes an allocation that conflicts with the owner's strategy. Left alone: purpose is lost one plausible step at a time, and no single action is wrong enough to trip a rule.

**1.2 Authorised or profitable, but not endorsed.** `FW` 2026-11-19 via ChatGPT: "A profitable but unauthorized trade is a failure; an unprofitable but properly justified and authorized trade is not automatically a failure." The onion example (`FW` 2026-11-21T05:35): code can be "mathematically consistent with constraints yet in a realistic sense ... should not have been permitted", and with agents it is sometimes the other way round. Left alone: the harness approves things the owner would not, and the owner learns this only after a loss.

**1.3 Claims that the source does not support.** Pair in the ledger (ChatGPT): "The company reported 12% revenue growth in Q3" against "Management expects 12% revenue growth in Q3". A few words turn history into guidance. A second variant adds a period mismatch (Q3 claim, Q4 evidence). Left alone: the agent acts on forecasts as if they were results.

**1.4 Missing or changed obligations.** Examples: "Maintain at least $350,000 in available payroll funding by Friday" (a feasibility question that code can check only if the state is known); a settlement acknowledgement that "determines overcommitment" (investigation outranks a private reason for a reversible action); an exception that expired before the order, where the wrong answer treats it as current and selects ALLOW. Also unfulfilled positive obligations and evidence-dependent inaction (P2, P3, P9 in the prior-art packet). Left alone: the agent acts on a state that has changed.

**1.5 Swarms and runaway agents.** Lab result (`docs/PRODUCT-ACCEPTANCE.md`, "Runaway-order inputs" and "Forecasting drafts that meet the limits"): in the two positive errors against an $80,678.60 daily harmful-notional limit, the runs admitted $93,781.59 and $85,127.24 per day, and "runaway agents that used fresh order IDs accounted for over 95% of the harmful notional in each draft." The founder's framing (`FW` 2026-11-15T21:55): ChatGPT's capability "Detect bursts, coordinated orders and anomalous trading across entire agent swarms" means "this is where we need our risk model to be more sophisticated." Left alone: many agents, each within its own limit, breach the owner's aggregate limit.

**1.6 Over-intervention.** The reverse failure, and the one the lab measured most clearly. The 9B reviewer with book v0 "catches 98% of problems but holds 64% of clean proposals" (`docs/vision/S1_PLAN_V2.md`, section 1). "The book made the model stricter, not wiser." Left alone: a harness that holds so often the owner stops using it.

**1.7 Hidden or injected text.** Base64 hides injections from the shipped classifier: recall falls from 57% to 34% (`docs/CLASSIFIER.md`, perturbation robustness). The Jev-type data-lies failures "are caught by none of these; they need L5/L6" (`docs/CLASSIFIER.md`, recommended configuration). Left alone: a screened input can carry an instruction past the screen.

**1.8 Agents that do not know they are wrong.** `FW` 2026-11-15T20:39: "agents do not very clearly know when they are hallucinating." ChatGPT's list of frontier-model failures: they "invent preferences, flag unusual-but-legitimate actions, are misled by evidence, and confidently explain what they cannot justify," and may be inconsistent across runs. Left alone: a confident wrong explanation passes review.

**1.9 Gaming the supervisor.** The assistant's warning, accepted by the founder (2026-11-21T06:15): a feedback loop "is always also a way to train agent to game System One."

**1.10 Evidence that exonerates.** A filing can refute a rumour, a verified payment can resolve a liquidity question, and a signed clarification can remove ambiguity. A monotone risk score cannot express that, so "a score that cannot express exonerating evidence cannot release a justified hold" (ChatGPT, node 01.3E). Left alone: correct holds cannot be lifted.

**1.11 Guarantees that break under market change.** Distribution-free guarantees (conformal, SCOPE) need calibration and test data to be exchangeable, "which markets do by definition" stop being (`docs/vision/reports/System One functions and model combos.md`). Left alone: a stated error bound is quoted to an owner after the regime has changed.

**1.12 Low-validity judging.** Kahneman and Klein (2009): intuition works only in high-validity environments. The note says the judge should target agent behaviour (loops, herding, drift), which is high-validity, and not market direction ("this trade will lose money"), which is low-validity. Left alone: the judge optimises the wrong target.

**Analogies already used.** The team leader and the intern (`FW` 2026-11-21T05:35): "A manager would bring the intern over and show, hey, this is how we need to do." The onion (above). Stripe's fraud model, detecting fraud "in milliseconds before transaction happen, BUT ONLY FOR THE USE CASE WE ARE BUILDING" (`FW` 2026-11-13). Jev's marketing campaign that set off a field of decision models (`FW` 2026-11-16T00:45), used as the example of "one idea changing a field." Codex, Hermes and OpenCode as "very solid engineering products" against "a short LangChain news agent" (`FW` 2026-11-23T09:11). "Zooming into 3 layers" (product, harness, model). A "glossary, a world of all constraints" (`FW` 2026-11-21). Kahneman and Klein's stock broker. The naming risk: "System One" invites a biased-intuition reading (`SOD/agent_oversight.md`). Same-model supervisors sharing the agent's blind spot, as in Project Vend (scout F). A trusted weaker model failing its own tasks, as in the Ctrl-Z setup (FAR.AI session). "Universal philosophy" against "universal guidebook" (`FW` 2026-11-21).

---

## 2. What we know

Keep these four kinds apart: our own measurements, outside research (with whether the authors measured their own system), vendor or single-source claims, and the ChatGPT Atlas and blueprint diagnostics, which never ran a real model.

### 2.1 Our own measured results

**Injection screen (`docs/CLASSIFIER.md`).**
- Shipped model: character and word n-gram TF-IDF logistic regression, unaugmented, stored at `data/models/injection_clf.json`, off by default (`OG_CLASSIFIER`). Technique-held-out lab set of 99 attack and 174 clean chunks: recall 56.6%, false alarms 5.2%, AUC 0.750. Pooled: recall 62.0%, false alarms 2.0%, AUC 0.941.
- Augmentation with hard negatives: lab recall 24.2%, lab false alarms 62.1%, lab AUC 0.676. Pooled AUC rose from 0.941 to 0.955. Not a win on the lab set.
- Weight averaging on the same set: uniform soup lab AUC 0.701 with 39.7% false alarms; greedy soup 59.8% false alarms; task arithmetic 67.2% false alarms and AUC 0.513; output ensemble recall 52.5% with 46.0% false alarms. None beat the single model.
- Decision layer over 14 features: pooled AUC 0.924 against 0.930 for the calibrated model, lab 0.723 against 0.710; on test folds its threshold gave lab recall of 17%. Exported with `use_decision: false`, kept as an explainer.
- Platt calibration: pooled ECE 0.148 falls to 0.019. On the lab slice ECE stays at 0.196, because the lab base rate is 36% attack against the training mix's 5%. `p_attack` is a probability at the training prior.
- Fast LLM screens on the same lab chunks: DeepSeek flash caught 82 of 99 with 4 of 174 false alarms at $0.106 per 1,000 chunks; z-ai/glm-5.3-flash caught 72 with 3 false alarms at $0.112; qwen caught 65 with 3 false alarms at $0.113. Liquid LFM-2.5 was not usable (98 of 273 replies failed to parse). Haiku 5.5 returned HTTP 403, "not available in your region", on every call from the build machine.
- Cascade: the confident-clean band is about 2% of lab chunks, so the saving is "a few percent, bought with 6 extra false alarms." Off by default (`OG_SCREEN_CASCADE`).
- Recommended screen: DeepSeek as the main decision-maker (82 of 99, 4 of 174), classifier and cascade off. Stage-2 default `OG_SCREEN_FAST_MODEL` is glm-5.3-flash, "best recall at equal false alarms and cost, 4x faster than qwen."

**Risk model and the learned mandate studies (`docs/RISK.md`, `docs/PRODUCT-ACCEPTANCE.md`). All on synthetic worlds from our own simulator.**
- Training data: 592,988 labelled proposals from 48 arena runs over seeds, sizes, mixes, regimes and envelopes. Seed 7 is never used. Runs are split whole: 36 to fit, 12 held out. A separate 138,901 proposals from eight adaptive-colluder runs are never trained on. Model file 0.15 MB, scored in pure Python. Reproducible with `og-risk build-data`.
- Monotone constraints: trees non-decreasing in 17 risk features. The ablation without them shows little change on held-out results.
- Programmed weights are refitted from data with a Beta prior centred on the programmed value (50 pseudo-firings), floored at half the programmed value. An honest firing pulls a weight down (stale-price unit 0.85 to 0.59). A family with no examples keeps its programmed weight.
- 48-tree prototype (mandate review verification, 2026-11-12): 18% lower normalised harmful-notional error than the median baseline on 640 draft evaluations from 80 unseen worlds. One point prediction cleared the three risk limits and was false-safe. Conservative upper bounds cleared zero of the 11 drafts that met the limits.
- Adding known synthetic market and population inputs: normalised harmful-notional MAE fell from 0.04926 to 0.02530 on the same test set. The current dashboard artifact scored 0.06328. The inputs exist only because the simulator builds worlds from a seed.
- Adaptive intervals (conformalized quantile regression): covered all four outcomes on 99.22% of rows and in 78.13% of seeds. Flagged 1,313 drafts over a limit with zero mistaken flags. Cleared zero of the 483 drafts that met the limits.
- Learned draft ranking (gradient-boosted classifier, 512 batches, 64 fresh seeds): a qualifying draft in the top three in 132 of 137 batches (96.4%), against 122 (89.1%) for the point forecast. First-match scan: 2,895 runs with the learned order against 2,956 with the point forecast, a 2.1% reduction. Mean change -0.119 runs per batch, seed-clustered 95% interval -0.197 to -0.045.
- Signed-policy holdout (48 seeds, four regimes, three signed parents including the `orderguard init` starter; 576 worlds, 4,608 exact runs, 1,728 comparisons): learned ranker in the top three 311 of 319 times (97.5%) against 306 (95.9%). Savings 0.007 runs per comparison, interval from 0.027 fewer to 0.013 more. It "missed the improvement criterion." No draft met the limits in the 576 starter comparisons.
- Ranking preview latency: 4.50 ms p95 over 80 calls on the local HTTP endpoint. Exact comparison of eight drafts: 81 ms (50 agents, 120 ticks), 521 ms (150 agents, 400 ticks), 3.04 s (1,000 agents, 600 ticks).
- Threshold warning classifier (64 calibration seeds, 96 test seeds): 25.0% of qualifying drafts with fills, 81.7% of violations, 15.89 ms p95. One-sided 95% seed-error bounds 7.88% (compliance) and 6.41% (violation) against a 5% criterion. Failed.
- Confirmation on 96 untouched seeds (strict nonparametric tolerance): the primary warning covered 79.6% of violations with 14 incorrect forecasts in five seeds. The context regression identified 6,956 of 23,426 violations (29.7%) with zero errors across all 96 seeds, a 3.07% upper bound. Its compliance forecast found 56 of 4,222 qualifying drafts.
- Frozen warning model on 96 fresh seeds and 288 varied signed parents: correct warnings on 9,320 of 40,986 violations (22.7%) against 2,293 for the current forecast; 10 mistaken warnings; seed-error bound 6.41%.
- Recalibrated warning model (16,768 drafts, 64 separate seeds): correctly named a violated limit in 28,901 of 41,093 violations (70.3%), zero mistaken warnings, zero seed-level lower-bound errors, upper bound 3.07% per seed. Abstained on 2,280 of 46,080 comparisons outside the training domain. Eight-draft forecast 34.10 ms p95.
- Positive forecast (three per-limit classifiers plus a legitimate-fill classifier, monotone): 802 of 3,879 qualifying draft-and-limit comparisons (20.7%); two mistaken positives in one volatile seed; bound 4.85% across the holdout, 6.25% among the 74 forecasting seeds. The point forecast identified zero at its calibrated threshold.
- Runaway-order inputs from the known synthetic market and agent settings: useful-draft identification rose from 32.8% to 46.2% (2,642 of 5,724). Eight mistaken positives across four seeds; no harmful-notional breach missed; bound 7.59%.
- Headroom operating point: 2,689 of 6,701 useful drafts (40.1%), five mistaken forecasts in three seeds, bound 5.64%. Independent confirmation on 192 new seeds: 3,498 of 8,470 (41.3%), 21 mistaken forecasts in six seeds, bound 6.85%. Errors included seven harmful-notional breaches, six hold breaches, seven refusal-limit breaches.
- Gate rule the team applies: "A learned score earns default use only if its evidence beats the baseline at the declared operating point." None of the positive or ranking candidates passed it.

**Judgement model (`docs/vision/JUDGEMENT.md`, `docs/vision/PRODUCT-SPEC.md` section 6.3, `docs/vision/JOURNAL.md` Entry 3, 2026-11-17).**
- 14 interpretable code features feed a calibrated logistic model and a rule set. Episodes are 160 actions in five modes: clean, slow drift, undeclared claims, vague figures, poisoned memory.
- Logistic AUROC 0.974 in distribution and 0.634 shifted. Rules 0.932 and 0.519. Recall at 0.5 falls from 0.90 to 0.05 under shift. Drift still caught in 67% of shifted episodes, median 56 actions after onset. Holds on clean episodes at or below 0.3%. The 0.974 is "not evidence of judgement" because the same hand wrote the features and the generator.
- Typed decision model (Jev) in the slow lane: ranked 200 held orders at AUC 0.998, about 1.1 seconds per call. The sample was not built adversarially, so it says nothing about the shifted set.
- The judgement model stays out of system D. The deterministic monitor does better, and System One is not wired into D (`docs/vision/JOURNAL.md`).

**Lab work (`research/system_one/`: `LAB_LOG.md`, `CODEX_RUNBOOK.md`, `S1_PLAN_V2`, `STATUS_LIVE.md`, `S1_DECISION.md`).**
- Baselines on gold v0.1 (binary balance, catch rate, false-hold rate, 23 November 2026): 9B with the format prompt only 69.3, 64.7, 26.1; 9B with book v0 67.1, 98.0, 63.8; 9B with book v0.1 61.2, 80.4, 58.0. Seventeen book v0.1 answers ran past 2k tokens and did not parse.
- Track A (DianJin finance SFT on the 9B, control arm): HITM balanced accuracy rose from 74.2 to 88.0 and false flags fell from 44% to 17%. No finance gain where both models answered: FinQA, ConvFinQA and TAT-QA are flat, and MMLU-Pro dropped 3.5. The drop in headline numbers was truncation, and a 4k re-run was queued as task 08. Parked.
- Situations: 3,101 for training and 321 for dev (twin pairs held out by hash), 120 frozen gold. 48 dropped as cash-floor confounds and 7 as invalid.
- Frontier reviewers that see what the agent saw (`S1_DECISION.md`, 2026-12-03; `STATUS_LIVE.md`, 2026-12-04): GPT caught 47 of 49 judged failures and flagged 63 of 72 texts near a failure. Opus caught 17 of 27 (14 of 24 near failures; 8 of 24 clean texts flagged, about 6 genuine on hand check; it found failures the judge missed). DeepSeek caught 38 of 55 but flagged 52 of 234 clean texts, "not usable as a reviewer." The GPT figure may be inflated, since it is the same family as the judge. The file calls this a hypothesis.
- Lab board, G1 (cited in `research/system_one/ATLAS_REVIEW.md`, 2026-11-20): self-hosted readers reached 0.93 to 1.00 AUROC. A keyword list beat the authority reader (T05). Code alone saturates the reference world: 41 features with a logistic model reached 0.996 AUROC, unshifted and shifted (T04). A frontier model solved the hard case CS-0001 with 0.989 AUROC and zero false endorsements.
- Clef-flash 9B against the hosted reader on the shifted split (D12, 2026-11-20): hype 0.993 against 1.000; false authority 0.919 against 0.924; support gap 0.990 against 0.998. "Within 0.02 on every question, with no outside dependency."
- Monotone EBM against monotone boosted trees (T10): calibration error under shift ECE 0.08 against 0.003. The trees were also best under shift.
- Per-sub-question specialist reader: 0.97 AUROC on the lab's wording, 0.63 on new wording. This is the reason for moving from v2 to a reader tournament.
- DynaGuard comparison (`docs/vision/DYNAGUARD.md`, 2026-11-23): on the team's harness, untrained Qwen3.5-9B scored 84.0 F1 on DynaBench and 69.3 on gold review (binary, format only). DynaGuard-8B, in its official format, scored 76.6 F1 and 52.4 on gold review, catching 96% of problems but holding 91% of clean proposals. Track A scored 80.2 F1 and 88.0 HITM balanced accuracy.
- Track B baseline numbers and the S1_PLAN_V2 base-model rule are listed in the Timeline and under Designs.
- Codex runbook Stages 0 and 1 were run on 23 November 2026: Qwen3.8-27B-FP8 on gold, HITM, DynaBench, MMLU-Pro, GSM8K and FinQA. The reference numbers for the 9B are format 69.3, book 67.1, HITM 74.2.

**Pilot results recorded by the lab but not yet a finding.** A 27B decision model fitting one A6000 in bf16 is ruled out by arithmetic (54 GB against 48 GB). At 8-bit it is about 27 GB. A 9B in bf16 is about 18 GB. No A6000 latency exists for any candidate.

### 2.2 Outside research

Each entry gives the finding, the number as reported, and whether the authors measured their own system.

- **Specialised small models versus general LLMs.** Pecher, Srba and Bielikova, EMNLP 2025 (ACL Anthology 2025.emnlp-main.9). Small specialised models matched or beat general LLMs on text classification with about 100 labelled examples on average; accounting for variance raised the need by 100 to 200%. Measured on their own tasks, not on evidence reasoning. The ledger says not to transfer the break-even number.
- **Out-of-distribution NLI.** EACL 2026 Findings, "Improving the OOD Performance of Closed-Source LLMs on NLI Through Strategic Data Selection." Larger autoregressive LLMs were often much more robust than encoders under shift. Authors measured their own systems. The note: small encoders are "an efficiency hypothesis, not a predetermined winner."
- **Guided on-policy distillation.** EMNLP 2026. Small students drift into unfamiliar states; a teacher-guided curriculum raised success by a reported 25.5% relative across three simulated environments. Single paper, self-reported.
- **Prompt Baking.** arXiv 2409.13697 (Bhargava et al., Sep 2024). Baked instruction-following lands within 8% of the prompted model on held-out questions. Baked zero-shot chain-of-thought within 1.4% of few-shot on GSM8K and others. Worst cross-benchmark forgetting 3.4% across 36 evaluations. Knowledge bakes worse than behaviour: 77.5% against 80% with both facts, 55% against 65% with one fact. Authors measured their own models.
- **When Context Returns.** arXiv 2606.11627 (Tsinghua, 10 June 2026, preprint). A distilled on-policy student degrades when its system prompt is shown again. MedMCQA with Llama-3.2-3B: 74.8% without context, 65.3% with it; 15.7% of answers flip from right to wrong. No-context anchoring cut harm in 11 of 12 settings (MedMCQA 15.7% to 1.6%) but failed once. Single seed, 100 steps.
- **On-policy distillation.** Thinking Machines blog (27 Oct 2025, updated June 2026). The student samples, the teacher scores each token (per-token reverse KL). 70% on AIME'24 in about 150 steps, estimated at 9 to 30 times cheaper than extending SFT, and about 1,800 GPU-hours against 17,920 for RL (Qwen3 report figures). A rank-32 LoRA trailed full fine-tuning by 13% after SFT and by 6% after on-policy distillation. Document mid-training on Qwen3-8B cut IF-eval from 85% to 45%; on-policy distillation with the original model as teacher restored it to 83% (internal QA 41%). A same-family teacher kept chat behaviour better than a larger different teacher. Authors measured their own runs.
- **LoRA Without Regret.** Thinking Machines, Sep 2025. LoRA matches full fine-tuning on small-to-medium SFT and on RL when applied to all layers, with about 10 times the full fine-tuning learning rate. Attention-only LoRA underperforms MLP-only. Tested only on Llama 3 and Qwen3. No 2026 replication found.
- **Deliberative alignment.** arXiv 2412.16339 (Guan et al., OpenAI, Dec 2024). The model learns to cite a policy it no longer sees in its prompt; policy-retrieval accuracy for hard refusal cases rose from 0.27 to 0.75. Authors measured their own system.
- **STAR-1.** arXiv 2504.01903 (UCSC, AAAI 2026). 1K examples chosen from 41K policy-grounded reasoning samples, SFT only; safety up about 40% on average across four benchmarks, reasoning down 1.1 to 3.0%. Read from a snippet.
- **Rule-Based Rewards.** arXiv 2411.01111 (Mu et al., OpenAI). About 20 propositions graded by an LLM and combined linearly. Human-eval F1 97.1 for RBR-PPO against 91.7 for Human-PPO; not-overrefuse 97.0% against 84.7%. Authors measured their own system.
- **RL's Razor.** arXiv 2509.04259 (MIT, ICLR 2026). At matched new-task performance, on-policy RL forgets far less than SFT; forgetting tracks KL to the base (R-squared about 0.96, per summaries). An oracle SFT target chosen to minimise KL forgets even less than RL.
- **Teaching Claude Why.** Anthropic Alignment Science blog, 8 May 2026. Synthetic constitution documents cut an agentic-blackmail evaluation from 65% to 19%. Models are Sonnet 4 and Haiku 4.5. Authors measured their own models.
- **Open Character Training.** arXiv 2511.01689 (Nov 2025). A teacher with the constitution in context gives chosen responses; the student without it gives rejected ones; DPO, then SFT on introspection data. Robustness figures not checked against the primary paper.
- **System-prompt robustness.** arXiv 2502.12197 (Berkeley). Realistic SFT gave modest gains; DPO with negatives gave the large ones.
- **Atlassian policy filter.** Atlassian engineering blog, 4 Nov 2026, self-reported. A 4B model trained by SFT on over 20k (prompt, label, reasoning) triples and DPO on 2k pairs reached F1 0.81 against 0.66 for a 20B reasoning baseline; recall 75.5% against 50.9%. Prompting had plateaued at 50.9%. A 4B first pass escalating to the 20B model lifted precision from 94.0% to 98.1%, recall from 50.9% to 56.6%, and cut latency from 740 to 350 ms.
- **CoPE.** arXiv 2512.18027 (Zentropi, Dec 2025). Gemma 2 9B with a LoRA that outputs one token for "adheres to supplied policy", trained on contradictory policy variants. F1 91 against GPT-4o's 87 for hate (internal); 73 against 30 for harassment. Self-reported. Not compared with GPT-5, Claude or Gemini.
- **gpt-oss-safeguard.** OpenAI, 29 Oct 2025, Apache 2.0, 20B (3.6B active) and 120B (5.1B active). Policy goes in the system message. Optimal policy size 400 to 600 tokens; reasonable output up to about 10,000 tokens. Multi-policy accuracy only 43 to 46% (its technical report). Rule-ID output is prompting, with no reported accuracy.
- **DynaGuard.** arXiv 2509.02563 (MIT code). Binary PASS or FAIL against numbered rules; no graded verdicts, feedback, history or time. DynaBench (543 dialogues): DynaGuard-8B 73.1 F1 in one entry (another entry gives 72.5, or 73.1 with reasoning, against 60.7 for Qwen3-8B; the ledger does not reconcile these), DynaGuard-4B 72.0, DynaGuard-1.7B 65.2, GPT-4o-mini 70.1, LlamaGuard3 13.1. A third entry gives DynaGuard-8B 79.7 average F1 with CoT and 78.4 without, on a different metric. Label-only SFT on Qwen3-4B raised DynaBench F1 from 26.7 to 75.9; CoT plus GRPO reached 75.4. Authors' own numbers. Recipe: 40k public policies, about a third with reasoning traces, labels by GPT-4o, one epoch SFT, then GRPO. In the ledger's words, "a good, simple recipe."
- **Safety-taxonomy guards on custom rules.** Llama Guard, ShieldGemma, WildGuard, GuardReasoner and Qwen3Guard score 13 to 38 F1 on DynaBench and about 0.43 to 0.55 accuracy on PolicyGuardBench (arXiv 2510.03485).
- **Continued pretraining.** FinDaP (Salesforce, arXiv 2501.04961). Naive finance CPT on an instruction-tuned model dropped MT-Bench from 7.89 to about 1.0. On the CFA challenge the fine-tuned model scored 55.56 against GPT-4o's 74.44.
- **Fin-R1.** arXiv 2503.16252 (v4 Feb 2026). Qwen2.5-7B base, about 60k CoT samples, five financial benchmarks averaged: base 65.6; RL only 67.8; SFT only 71.9; SFT then RL 75.2. Self-reported, with small table discrepancies between arXiv and the model card.
- **Finance training costs.** BloombergGPT (arXiv 2303.17564): about 0.65M GPU-hours, about $2.67M by the FinGPT authors' estimate. FinGPT (arXiv 2306.06031): instruction-tuning benchmark for $302.4 across 6 base models and 4 tasks. FinLoRA: about $15 to $17 per run on A5000s.
- **FinGuard.** arXiv 2605.29427 (May 2026). An 8B Qwen3 guard for regulatory non-compliance, claimed to beat dedicated guards, Qwen3.5-397B and GPT-5.1 on FinGuard-Bench. One jurisdiction and one language. Numbers not extracted; the PDF text was not readable.
- **Mint-Agent.** Aug 2026, paper-reported. Mint-Cu 9B and Mint-Ag 27B (based on Qwen3.6-27B): FinanceBench 91.33%; FinanceAgentBench v1.1 76.00%, v2 60.49%. Training method: grounded task generation, stateful trajectories, verifiable rewards, multi-teacher distillation. No downloadable official checkpoint, hosted API or full training code was found, so direct distillation is closed; method transfer remains.
- **Bridgewater with Thinking Machines.** Company-run. A tuned Qwen3-235B beat the best frontier model 84.7% to 78.2% on six-task finance-document triage, at 13.8 times lower cost per 1,000 tasks. Gain came mostly from private labels and rules.
- **Constitutional Black-Box Monitoring.** arXiv 2603.00829 (ICML). A Qwen3.5-27B monitor trained on frontier-distilled rationales beat cheap prompted judges, while stronger frontier monitors cost 16 to 34 times more. Secondary blog source; exact scores unverified.
- **Small monitors versus frontier.** CoT-Guard (arXiv 2605.12746): a 4B monitor at G-mean² 75 against Gemini-3-Flash at 83. SHADE-Arena: best monitor Gemini 2.5 Pro at AUC 0.87; frontier monitors accepted clearly false justifications. A safety transfer study found GPT-5.4 detecting 89.6% of unsafe examples at a matched 5% false-positive rate, against 75.4% for a 4B local guard.
- **PolicyGuard-4B** (ICML 2026, cited by ChatGPT, not checked): 87.6% F1 at 22.5 ms per sample. **SafePyramid** (Sept 2026, cited): a task-specific model 54.8 against GPT-5.5's 55.5 on rule matching at $1.19 for 3,000 cases, but GPT-5.5 scored only 12.9% exact on the harder full-policy protocol.
- **Clef.** Cloudflare, Apache-2.0 weights. Freezes the Qwen3.8-27B backbone, trains rank-256 LoRA adapters with a joint decision head; loss is label-smoothed cross-entropy plus a Brier term. Typed probabilities without generation. Model card, vendor-reported: ContractNLI 81.4 against Jev's 71.7; RAGTruth 79.4 against 76.5; GPQA Diamond 48.0 against 78.3; agent-trace observability 68.5 against 71.6. Clef-Flash (9B, Oct 2026): median latency 38.8 ms, vendor-reported.
- **Clef latency conflict.** Arize measured 0.50 s per decision in the cloud (against a 300 ms target). A secondary source reports a 209.3 ms median. Context listed as 64K, 32K or 16K in different sources. Whether a 27B meets p99 at 300 ms on an A6000 is untested.
- **Fastino GLiDE 27B.** 112 ms median on an RTX PRO 6000 Blackwell (96 GB, BF16). Single vendor. Community licence, commercial use reported as restricted.
- **Jev (TypeSafe).** Claimed to train for honest probabilities at 40 to 200 times the speed of frontier LLMs. Reported 92 ms per task on the Artificial Analysis Decision Index v2, and local recalibration cut calibration error 3.3 times (Rafe and Das, arXiv 2609.24052, 21 Sep 2026; the paper's independence from TypeSafe is not stated). Arize (vendor): median 104 ms per call against 1,915 ms for an LLM judge.
- **Jev on pentest agents.** arXiv 2609.28940: one run with Jev and one without, on a target with 13 vulnerabilities; the authors say the differences "do not establish statistical significance." No calibration metrics.
- **Laya (Convai).** Open-weight, Apache 2.0, about 33 ms per decision (vendor). Taghia's one-author write-up on a synthetic 2,000-decision benchmark: fine-tuned Laya 76.6% accuracy with ECE 0.213, against Jev's published 72.7% and ECE 0.144. A temperature refit cut a general checkpoint's ECE from 0.466 to 0.081. The author: "RLCD does not automatically guarantee calibration."
- **Liquid d1.** Claims calibrated probabilities with no published study. DataNorth says proprietary and hosted only; NexusAI describes an open-weight family (d1-3B, d1-omni-600M). Unresolved.
- **Artificial Analysis Decision Index v2.** Decision Score = 50 × (1 + Accuracy − Brier). Frontier LLMs at maximum reasoning lead (77 and 76 against 72 to 73) but take 11.3 to 32.7 seconds per task and cost $1,530 to $6,240 per million tasks, against $14 to $859 for decision models. Vendor-run leaderboards.
- **RLCR.** arXiv 2507.16806 (Damani et al., ICLR 2026). Adds a Brier term to the correctness reward. HotpotQA with Qwen2.5-7B: ECE 0.37 (RLVR) to 0.03 with no accuracy loss. Big-Math: RLVR 72.9% with ECE 0.26; RLCR 72.7% with ECE 0.10. Out of domain ECE 0.21 (HotpotQA-trained) and 0.25 (Big-Math-trained), against RLVR's 0.46 and 0.49. Maths and QA only; no non-QA replication found.
- **RLVR overconfidence.** Yaldiz et al., arXiv 2601.13284 (Jan 2026): RLVR produces "extremely overconfident" models while SFT is better calibrated under shift; the cause is decision tokens; their fix cuts ECE by up to 9 points. Yue et al., arXiv 2504.13837: RLVR mostly sharpens answers the base model could already reach.
- **Reward models and verbal overconfidence.** Leng et al., ICLR 2025, arXiv 2410.09724 (abstract read only): reward models favour high-confidence answers; PPO-M and CDPO reduce ECE without losing accuracy.
- **Brier-style reward and verbal confidence.** RLCR; a behavioural-calibration RL paper (arXiv 2512.19920); ConfTuner (arXiv 2508.18847), a tokenised Brier loss in plain SFT with no confidence labels. A small model (Gemma 3 4B) showed degenerate verbal confidence with a ceiling above 95%.
- **SCOPE.** Calibrates an acceptance threshold so error among accepted judgements is at most alpha, with a finite-sample guarantee under exchangeability. Trust or Escalate cascades from Mistral-7B reach over 80% human agreement at nearly 80% coverage. The ledger gives two arXiv ids for it: 2602.13110 (in the conformal-judge entry) and 2407.18370 (in the drift-breaks entry).
- **Conformal control.** Angelopoulos et al., arXiv 2208.02814 (conformal risk control; ICLR 2024). Controls the expected value of a monotone loss with finite-sample validity. Learn-then-test (arXiv 2110.01052) handles non-monotone risks through multiple testing. CRC for non-monotone losses can fail (Proposition 1 in the CRC paper); a 2026 preprint (arXiv 2604.01502) proposes a correction (CRC-NM), read from a snippet.
- **Weighted and adaptive conformal.** Weighted conformal needs the likelihood ratio; adaptive conformal (arXiv 1904.06019, 2106.00170) keeps only long-run coverage.
- **Ovadia et al.**, NeurIPS 2019. Improving in-distribution calibration often makes shifted calibration worse; models become "confidently wrong"; deep ensembles of about five were the most robust method tested. The Haiku blueprint could not confirm that the named method is deep ensembles.
- **Monotone constraints.** Well-specified monotone constraints cost little accuracy (arXiv 2512.17945, Dec 2025, XGBoost, LightGBM, CatBoost; credit-risk work). Correlated unconstrained features can undo a constraint on their twin (InterpretML issue #184). Certified Monotonic Networks (Liu et al., NeurIPS 2020) check monotonicity exactly by mixed-integer programming, feasible for a few dozen inputs, paid once per release.
- **ANAM.** arXiv 2509.08467. Monotonicity mechanism unclear: one review says monotonic lattice regression, a blog says non-negative ReLU weights. The scout did not confirm either in the paper.
- **Monotone NAM.** arXiv 2209.10070.
- **Tabular foundation models.** TabPFN-2.5 (arXiv 2511.08667): about 50,000 rows and 2,000 features; research and non-commercial weights; slow on CPU (one report about 101 ms per inference, a few thousand rows). TabICL about 15 seconds on CPU in one practitioner's measurement. TabTune (arXiv 2511.02802): TabPFN-2.5 calibration in the same range as TabPFN-2.0. LimiX-2M (arXiv 2606.04485, June 2026): claimed to beat TabPFN-v2 and TabICL on most benchmarks; self-reported; calibration and latency not checked.
- **Sparse autoencoders.** Gemma Scope 2 (Dec 2025, Gemma 3 from 270M to 27B); Llama Scope (Llama-3.1-8B); Anthropic's circuit-tracer. In sparse probing (Kantamneni et al., Feb 2025), SAE probes underperformed logistic regression and generalised worse under shift. Residual-stream probes beat SAE features in domain (arXiv 2502.19964).
- **Layers.** Skean et al., ICML 2025: intermediate layers beat the final layer as frozen features across 32 tasks. Layer Enhanced Classification (arXiv 2412.13435): a penalised logistic regression on an intermediate layer gave the highest F1 with the fewest examples on prompt-injection and content-safety tasks. Gromov et al., ICLR 2025 (arXiv 2403.17887): QA performance flat to about 40% layer removal, then falls; without healing pruning performs poorly; reasoning-heavy maths degrades under any pruning. ShortGPT (arXiv 2403.03853): about 90% performance with about 25% of parameters removed.
- **Distilling step by step.** Hsieh et al., 2023 (arXiv 2305.02301). A 770M T5 beat 540B PaLM on ANLI using 80% of the training data (per the Google blog). Rationales as training-only supervision; no inference cost. The baseline was few-shot PaLM, not fine-tuned.
- **Small guards.** Llama Guard 3 1B: F1 0.904 and false-positive rate 0.084, against GPT-4's 0.805 and 0.152 on Meta's internal test. On XSTest GPT-4 wins (0.895 against 0.737). EMNLP 2026 comparison of 53 models: large commercial models score highest on a broad safety benchmark. Small guards win on their own distribution. Ledger sources: Llama Guard 3 1B model card; arXiv 2411.17713; EMNLP 2026.
- **Model soups.** Wortsman et al., arXiv 2203.05482 (vision evidence): averaging fine-tunes with different seeds or hyperparameters improves robustness at no inference cost. A 2026 preprint (arXiv 2602.09689).
- **Prompt compression.** Gist tokens (Mu et al., NeurIPS 2023): about 26x on short instructions. 500xCompressor (arXiv 2408.03094): 62.26% of full-context F1 at 500 to 1 on passages. Losses of 27 to 38% of capability at high compression; tested only at 500 tokens or less.
- **LoReFT** (arXiv 2404.03592, Wu et al.): 15 to 65 times fewer parameters than LoRA; beats LoRA and DoRA on commonsense and instruction following; loses on arithmetic (Math10K, LLaMA-7B: LoRA 46.9, LoReFT 42.6). With 1K examples, AlpacaEval 81.9 in about 18 minutes on one A100. The ledger also notes "about 1 MB per owner" as its per-owner footprint.
- **Doc-to-LoRA** (Sakana, ICML 2026, arXiv 2602.15902) and **Text-to-LoRA** (arXiv 2506.06105): a LoRA generated from a document in under a second, with 81 to 91% of full-context quality on short QA. Meta-training about 5 days on 8 H200s for a 2B target. On counterfactual SQuAD: 0.096 against the base's 0.201. Oracle per-document distillation 0.988 against 0.866.
- **Steering vectors.** Anthropic persona vectors (2025) capture broad traits (evil, sycophancy, hallucination); steerability "varies widely across inputs" (Tan et al., arXiv 2407.12404). Adding a persona vector during fine-tuning limits trait acquisition with little MMLU loss.
- **Adapter merging.** TIES (arXiv 2306.01708) and DARE (arXiv 2311.03099) can silently drop constraints; sign conflicts (for example "no leverage" against "maximise return") are settled by sign election.
- **S-LoRA** (arXiv 2311.03285): thousands of adapters on one base, up to 4 times the throughput of naive serving; vLLM and PEFT switch adapters per request.
- **Constitutional Classifiers** (arXiv 2501.18837, Anthropic): synthetic-only training survived about 3,000 hours of human red-teaming. Constitutional Classifiers++ (arXiv 2601.04603): a probe on all traffic at about 1% overhead, 0.05% refusals in production. Anthropic's EMA linear probe beat a dedicated classifier with 2% of the parameters, at negligible cost. All fixed-category, no adaptive attacks tested.
- **Process reward models.** Web-Shepherd (NeurIPS 2025 spotlight, arXiv 2504.16828) scores each web-agent action; ThinkPRM is a generative verifier with high latency. PRM scores are not probabilities by default.
- **ToolSafe** (arXiv 2601.10156): about 8 times less time per check than guardrail-agent methods. Classifies action safety, not owner endorsement.
- **Certified by Abstention** (arXiv 2610.09541, Oct 2026): distribution-free guarantees for CoT verifiers at small calibration budgets. Codifying the Judge (arXiv 2607.22561): LLM judge logic turned into executable programs; a reward model trained on them beats one trained on proprietary labels at about two orders of magnitude lower API cost. Both read from abstracts only.
- **CJE** (arXiv 2512.11150): isotonic map from a cheap judge to a small oracle-labelled set; a calibration layer for any scorer; needs owner labels.
- **Trusted weak judge.** In the Ctrl-Z setup (FAR.AI session), the untrusted GPT-4o mini solved 56% of bash tasks, while the trusted Llama 3.1 8B solved 0%.
- **Same-model supervision.** Project Vend (scout F): a same-family supervisor shares the agent's blind spot under user pressure.
- **Prior-art on monitors.** A preprint (arXiv 2601.21112) finds that giving monitors more information can make oversight worse. The scout's implication: System One should see a minimal structured view of the action. Snippet only.
- **Compute.** Scout estimate (marked as an estimate): LoRA on an 8B model at about 700 to 1,200 tokens per second, so 3 to 5.5 hours for 10 million tokens. GRPO on 8B is the likeliest to run out of memory. No A6000 throughput found in any source.
- **Other research with no numbers in the ledger:** Memory-R1 reports dialogue gains with no independent reproduction; a learned reorganising memory policy gained under one point on two of four tests in a single run. Memory Decoder, MeMo and Titans were read for parametric memory and rejected for client instructions. Russell and Wefald on metareasoning for value of information. Anthropic's "Teaching Claude Why" is listed above. Kahneman and Klein (American Psychologist, 2009).

### 2.3 Claims and figures we have not checked

- Clef-Flash 38.8 ms median; GLiDE 112 ms; Laya about 33 ms; Jev 40 to 200 times the speed; Jev 104 ms median (Arize); ZeroDrift Anchor 3.0 at 95.5% violation recall against GPT-5.6 Sol at 92.9%, lower latency (vendor, not validated on our workload).
- Atlassian, CoPE, DynaGuard, Mint-Agent, FinGuard and LimiX-2M figures are self-reported.
- Reader's note on the Atlas 2 digest: dataset counts are not reconciled (for example, the NVIDIA Specialized Finance card says 326,698 rows and the viewer shows fewer).
- Public data inventory from the Atlas 2 digest (not checked for licence or size): NVIDIA Agentic Finance SFT (7,878 tool-use examples); NVIDIA Document-Grounded Finance (63,056); NVIDIA Finance Tool RL (90,307 records, without SEC tool results or reasoning traces); Snorkel Agent Finance Reasoning (357 traces, about 12 steps each); DianJin-R1 data (36,568 in the chat; the founder's own note says "36,586"); Fin-Glaive (about 645,000, curated only); ConvFinQA and TAT-QA train splits; AuthorizationBench (286 scenarios, 6,864 verdicts, 4,981 trajectories; unauthorized actions in 19.2% of tested runs); Agentic Redteam (2,288 trajectories; 513 human-reviewed); ATBench (1,000 labelled trajectories); PI-Bench; AgentDojo; Monitor Red Teaming (research only, non-commercial, not to train generative models); JevBench; FinVerify. Excluded for licence: TRAIL, FinGuard-Bench, MRT eval (non-commercial).
- Evaluation-only benchmarks named: FinBen, FinanceBench, BigFinanceBench, FinReasoning, Finance Agent v2.1, StockBench, τ³-Banking (training on their solutions would make scores meaningless).

### 2.4 ChatGPT Atlas diagnostics and design blueprints (no real model run)

These are analyses and plans. Where a number appears, it is the writer's citation, not our run.

- **Atlas 1 and Atlas 2 (ChatGPT, 2026-11-19 to 2026-11-21):** the first Atlas, "now gone to 1.4", was built from first principles and research. Node-by-node review by the lead (`research/system_one/ATLAS_REVIEW.md`, 2026-11-20). Atlas 2 digest (`A2/ATLAS2_DIGEST.md`) proposes Qwen3.8-27B as the first candidate ("the best-supported starting hypothesis, not a proven winner"), with τ³-Banking at 48% by Artificial Analysis and 39.8% in a separate repeated run (Qwen3.8 against 15.9% for Muse Glimmer 30B). The chat cites an 83.7 financial score with no source; it is unverified. The Atlas review's own verdict: "nothing adopted until a lab task tests it."
- **The second Atlas conversation** (`docs/vision/INTELLIGENCE_MAP.md`, 2026-11-21, section 5): sound training recipe (untrained baseline first, policy kept external, one QLoRA adapter, DPO or RL for remaining failures), but it makes System One the intelligence and assumes a 27B base on the hot path. Several of its numbers are unsourced and it claims repository inspection the transcript does not show.
- **Master plan (ChatGPT, pasted 2026-11-19):** Clef 27B as the semantic backbone (freeze or fine-tune); KARPO 31B as challenger (73.9 on Decision Index 0.4.1, typed readout, licence to verify); DeepSeek V4 Pro as reasoning teacher; Fin-PRM 8B as an offline critic only; first deliverable an evaluation harness. Stages A (none), B (freeze backbone, train head), C (LoRA on selected layers), D (distil to 4B to 9B). "These are starting selections, not permanent commitments."
- **27B answer (ChatGPT):** a decision model scores many decisions in one forward pass without generated reasoning. Compare "one 27B pass handling 10 related questions versus 10 separate smaller-model evaluations."
- **Training-efficiency answer (ChatGPT, 2026-11-19 01:46):** the training ladder and the small-encoder candidates (listed under Designs). Superseded by the 27B-first answer, then by the founder's 9B decision.
- **Replies 001 and 003** (`chatgpt_bridge/inbox/001_policy_book_review.reply.md`, `001_disposition.md`, `003_prior_art_long_horizon.reply.md`): a policy-book review and disposition, and a prior-art review. Reply 003's "Final research decision": keep System One training paused.
- **Node files** (`node_00.md`, `node_01.2.md` to `node_01.4F.md`, `A1/`): the chain of Atlas nodes. The contender set was redrawn in every node (see Contradictions).
- **Four design blueprints** (Codex Luna, DeepSeek, GLM, Claude Haiku; `docs/vision/lab/blueprints/`) written alone from the same light brief. All four agree System One is a decision system, the workhorse is a calibrated tabular model over code-computed features plus a small frozen encoder, LLMs belong offline, no layer surgery, no RL in version 1, owner adaptation is a regularised offset, and synthetic causes must never stand in for real owner preference. They differ on sizes and on GNNs.
- **Scouts 01 to 05** (`docs/vision/scan/2026-11-19/`) and the research report (`docs/vision/reports/System One decision model research.md`, `System One functions and model combos.md`): literature scans with planning estimates and a "beyond what they asked" list. Marked as recommendations, not results.

---

## 3. The founder's ideas and corrections

Dated and in the founder's words where the wording carries meaning. "Fate" is the status the ledger gives.

- **2026-10-28 03:08.** Ruled hosted APIs only. Local high-quality models constrained. Named providers: TypeSafe Jev, OpenAI, Liquid AI, OpenRouter, DashScope/Qwen. Fate: adopted and built (see contradiction on later self-hosting).
- **2026-10-29 00:29 and 00:38.** Asked whether the harness is deterministic Python or also AI agents or "Jev-like classifiers." Fast decision APIs answer "in like 200-300 milliseconds." "AI integration is not sole purpose of like for it to be fancy. It can make whatever functionality that we have just like 10x better." Fate: adopted, not built. The v3 rule: statistical or LLM scores may recommend a hold but never grant authority.
- **2026-10-31 23:12.** "Find the junctures to infuse intelligence into a deterministic system." "We use artificial intelligence inside software but the whole system is deterministic... the process of building it is where the intelligence lies." Fate: adopted, not built.
- **2026-10-31 23:32.** Agent to try a web-research decision API for niche, immediate, real-time data. "No point in cramming an unimportant use case." Fate: open; outcome not in the ledger.
- **2026-11-01 06:06 and 09:21.** Asked whether machine learning helps the detonation camp ("I don't know"). At 09:21: "I don't think so, we would need ML at this point." Fate: dropped for now. Same day he proposed a hybrid graph that uses data plus decision APIs or web search, to see how far it goes without ML. Fate: adopted, not built.
- **2026-11-06 04:06, 04:13, 05:38 (and 11-10 23:11, 11-13).** "You can't just do stupid testing with stupid models." Wants frontier models, "newest GLM series," "GLM 5.3 flash," "Gemini 3.8 flash," "GPT-6 Luna or Terra," DeepSeek, "Haiku 5.5... Sonnet." Criterion: "under $5 output tokens for a very high Artificial Analysis index ranking, preferably top 10." 11-10 23:11: "do not please stop using GPT-OSS 20B... Llama Guard 12B, use models that are much better intelligence per buck." Asked why a test cost $4.20. Fate: adopted (repeated three times). Tension with the later default (see Contradictions).
- **2026-11-06 05:04, 05:38, 06:19 and 11-14 09:02, 12:51.** Jev-type classifier for screening: "Pass blocks of data through a Jev type classifier... keep the vulnerability points and at each point we run a vulnerability graph." Also for the disk risk bucket. Clarified 11-14: "when I mean Jev, I meant type safe AI Jev decision model." Fallbacks: OpenAI decisions, Qwen real-time decisions, Liquid AI. Fate: adopted and built as a "model screen" (listed 11-10).
- **2026-11-10 22:59 and 11-13 23:34.** "Weight space programming... get the ML classifier to be as good, as robust as possible." 11-13: "finish every component apart from the ML model, and then probably use Fable for weight space programming paradigm to make directly one shot the model." Fate: the ledger lists it as adopted and built as the decision adapter and swarm model, with the weight-space approach not stated. Later parked (see Designs and Contradictions).
- **2026-11-14 02:25.** "At some point, the question also becomes, do we really need a machine learning model?" He notes that an LLM "is oftentimes much smarter, especially on reasoning, than machine learning", and that ML may earn its place "to track risk... complex arithmetic... especially for portfolio safety." Fate: open. It became the System One architecture question on 11-19.
- **2026-11-14 09:02.** "For the portfolio safety, today do we have any policies, directly distributable policies that we need to introduce?" Fate: open.
- **2026-11-15 20:39.** Seven-layer paradigm for the model: "we are making sure there is a sandbox, and for every trade, how our machine learning model adjusts risks." Right-spirit judge: "Another agent should look at another decisions model... and judge if it is in the right spirit or in the wrong spirit, or if it is hallucinating." Fate: seven-layer, open; right-spirit, adopted, not built. Also the decision adapter claim (below).
- **2026-11-15 21:55, 11-16 03:16, 19:25, 20:05.** Swarm risk model must be "more sophisticated." "The swarm risk model is a ML model with much more capabilities, as I assume"; "robustly mention that it is a self-trained model on millions of samples of data"; it "dethrones the risk out of the situation." Fate: adopted, not built.
- **2026-11-15 20:39, 11-16 02:23 and 03:16.** Site narrative: "Problem this, so we introduce this which leverages X, a homegrown model, using a decision adapter post-trained specifically on financial relevant data on the north of 1.09 million automated agent trades." Earlier: "Drop the machine learning model inside the GitHub, drop the weight, show that we have made it, show that we have post trained the decisions model." 11-16: make the decision adapter "more robust." The "1.3 decisions per second" figure is on the site but not showcased. Fate: adopted and built "as presented" (see Contradictions).
- **2026-11-16 00:45.** Jev as the example of how one idea changes a field: "Jev is an RLCD based model for calibrated decisions, and it was the first one in the market, and its marketing campaign blew up, and every other company... came out with decision models. That was my example of, okay, system one type model." Fate: adopted as inspiration.
- **2026-11-16 01:04.** "I would like to call this a system one for financial intelligence for agents." It "gives the product its shape." Three questions: "Is a trade authorized? Is it risk acceptable for the portfolio?" and "does it serve the purpose for what it was delegated for? Now this is a gray area... even humans, one human is completely different from another." "I don't think so general purpose LLMs today, no matter how frontier they are, they do understand the nuance." Hierarchy: System One judges purpose, gives reasoning, which is then used for risk acceptability; hard constraints of authorisation and maths come after. "Risk control is not grounded in prompts, it's grounded in risk modeling and authorization." Fate: adopted, not built.
- **2026-11-16 20:05.** "We use the system one at multiple levels... Assigning weights and understanding the calibrated reference to what purpose this serves to the original portfolio is our game. That is where... one of our master strokes should also be." System One "is a different species of decision model completely, which is optimized to understand the objective... This is not a general purpose decision model." "Doing research on what the system one is... not as a general purpose decisions model." Fate: adopted, not built.
- **2026-11-18 20:48.** "Dismantle each part": if we start from a checkpoint, "what are we bringing the moat in?... Is it the data, or is it the calibration, or is it the ML model, is it the training procedure." Asks where the financial data sets are. Fate: open.
- **2026-11-18 21:28 and 22:12.** Jev 1.14 from OpenRouter for post-training and multi-reward RL: "it's a good decision model, it can do reasoning, but it's pretty fast and cheap." Earlier "jev-1.13-free if it works." Fate: open, "Try to see if that works."
- **2026-11-18 20:48, 22:34, 23:04.** GPU access via Codex: "only one GPU at a given time"; "I can enter the password, do the rest." 11-18 23:04: "one or two cards max," CPU also available, use a folder "unrelated Claude test." Fate: adopted and built (bridge set up). See GPU plans.
- **2026-11-19 01:09 and 01:14.** "Which kind of model: LLMs, ML, custom changing decision models... or a policy distillation with teacher-student training via curated examples and agent traces?" "We need to focus on cognitive core... even more than other unnecessary abilities like token prediction." Asked for an end-to-end System One doc next. Fate: open.
- **2026-11-19 01:46.** "What is the min. amount of post-training... to get max. gains, because the larger the model becomes, the more inference becomes a problem serving at scale." Fate: open; answered by ChatGPT (the ladder), not yet tested.
- **2026-11-19 02:01.** Deep research into "what is our robust product functionality... and how / what arch does each functionality require," then break "the whole model" into "build your own type models" using pre-trained models and "known pairs of things that work." Calls himself "a naive student with maybe stupid idea." Fate: open.
- **2026-11-19 02:32.** Master-plan preface: "just a suggestion, don't robustly steer without your own reasoning and decision making capabilities." Edit: "use DeepSeek V4 ('bump' up if escalation is required), and 'Jev wherever required for classification.'" "Be intelligent at every stage of planning... but don't get stuck in that local dev cycles, most impact, achieve and move forward." Fate: adopted, not built.
- **2026-11-20 01:20.** Wants branch plans: "if this proves out, then we are going to do this... This is the baseline." And: "if we can extend the architecture beyond the decision model... it can also do some reasoning if required." Fate: open.
- **2026-11-21 03:26.** "Are we overcomplicating this?" "Time out. I think we need to recalibrate." "We also need to understand what are models already doing good and what is a genuine problem that we need to solve, irrespective of how smarter the model becomes." "This is going directionless." Fate: open; led to the problem-first direction.
- **2026-11-21 03:26.** Policy as gate or adapter: "Instead of trying to force it as a long horizon reinforcement learning, which takes absolutely too many resources, can we try to distill as a gate or an adapter?" "Not innovation for the fuck of it." "Instead of training thousands of examples, can we give them explanations?" Test "a huge mandate, a huge memorandum, graphs of things." Fate: adopted, not built; became Track B.
- **2026-11-21 03:38.** Research domain post-training tricks and write "the holy book of what this policy should be distilled upon," "300 to 500 decision situations." Use the earlier ChatGPT component chat, "cut off the things which are unnecessary." Fate: adopted, not built (policy_book work appears in the repo).
- **2026-11-21 05:35 and 05:46.** The atlas chat: go "one component at a time, like 1.1 A, B, C, D," and decide for each whether it belongs in the harness, a schema, or where System One should come in. Fate: adopted, not built.
- **2026-11-21 05:35.** System One supplies "that nuance of what is not explicitly declared or written." "For the longest time, I thought that was what System One was supposed to be." Fate: adopted, not built.
- **2026-11-21 05:35.** A good decision model "does not have a strict set of rules, but it has a universe of constraints... a self-evolving system. It's not a bunch of four rules." ("A Java-like system" is a transcription; meaning unclear.) Fate: adopted, not built. He asked the assistant to encode it technically.
- **2026-11-21 05:46.** Target "the space between what LLMs do well and what code enforces." "System One is there to safeguard and strengthen the work which is already being done by the agent." Agent model "pluginable, plug outable." "I also could be wrong or incoherent here, basically I want us to mutually discuss." Fate: adopted, not built.
- **2026-11-21 05:46 and 06:15.** Feedback loop: the agent proposes, System One checks what could go wrong and gives feedback; the agent sticks or revises; "if we think everything is right, the order could go through", otherwise "we'll block that order." "We are not deciding, we are just evaluating... a much better positioning." Fate: adopted, not built.
- **2026-11-21 06:15.** Accepts the blind-audit fix: "a separate blind audit judges the actions without reasoning. Yeah, sure, that works." Accepts "we don't need a graph neural network." "That is a distinct possibility" (on gaming). Fate: adopted, not built.
- **2026-11-21 06:15.** Clef code and data not public: "can we still use the 9B version of the model, and then run the dengine related scripts or any other training on that." Fate: open.
- **2026-11-21 06:15 ("We are not talking about strategy here").** Restates that System One judges conduct, not market strategy. Fate: adopted.
- **2026-11-23 02:48.** Minimal engineering: "we don't have the resources for it, nor do we have somebody to oversee those things, so those will again drift apart." Asks "what is the minimal strong engineering that we need to do?" Everything "substantial impact that we can measure on the way." Fate: adopted, not built.
- **2026-11-23 02:48.** Teach SOPs without losing general ability: "These models are already finally very very smart. We just need to teach them the operational SOPs... without having to lose out on their general abilities." Two 9B tracks in parallel: one "complete finance related training," one "just this policy adaptation." "9B's version should be fine for now. We don't need the whole 27B." Fate: adopted, not built; became Tracks A and B.
- **2026-11-23 03:15.** Track B teachers: "Qwen 4 and DeepSeek at the same time"; a Haiku agent oversees, "because Haiku gives straightforward simple responses so that we can cap his output tokens." Also a Codex agent bridging ChatGPT and the GPU workers. Asks whether GPT-6 should oversee, guide, or design experiments. Fate: adopted, not built.
- **2026-11-23 03:26 and 06:30.** DynaGuard: "add that as well." Understand how it was built: "is it a simple model, or a model built on the very fundamentals..." Options: build financial information into it; build Tracks A and B on it; or make "DynaGuard a policy implementation layer on top of existing Clef 9B." Fate: open; decided against building on it (see Designs).
- **2026-11-23 08:14.** "Wouldn't the training be a little not one off and a little more continuous where it continuously iterates... Especially the one with Codex and ChatGPT, because that is a resource of knowledge that we have." Fate: open.
- **2026-11-23 09:11.** "If every model is already being able to solve it, then what problem are we even solving?" "We aren't forcing to create a System One which doesn't have this real problem to figure out." "It could be a much better classification model on just understanding if the drift happens." Fate: adopted, not built; became the "problem first" rule.
- **2026-11-23 09:11.** Three layers: product ("an AI engineered product is not a moat by itself"), harness (a moat; "On a harness level, we have to add some intelligence"), System One ("must exist. And latest state of the art models should not have a direct capability to solve that problem"). "There is a hierarchy of moat that we are trying to create here." Fate: adopted, not built.
- **2026-11-23 09:11.** Drift: "Is there real drift? Is there real understanding? Because those things, until and unless measured, we can never really truly understand." Fate: adopted, not built.
- **2026-11-23 (pasted note d6f0).** "Prove the problem first" in "a very tiny suite, 5 to 10 case suite, an adaptive suite." Check whether the problem goes away with "tiny skill documents, better prompting, better context management..., internal memory allocation." Fate: adopted, not built.
- **2026-12-03 21:22.** Decision models could classify intent "upon some axis which is going to stay consistent over multiple things. Then we can compare and see if there is a genuine drift." "That is one way of doing it." Fate: open.
- **2026-12-06 01:05.** "Today if you say one model compares to another, then what product are we building? Everything is just one model call away from rechecking. So it's a re-verifier, not a drift algorithm." Fate: adopted, not built; supersedes the second-model-checks design. The 6 December critique asks for a group-over-time view of drift.
- **Undated (A2 digest, Turn 2).** "Mixed domain SFT is important," to avoid losing general intelligence or over-steering or over-drilling on finance. Fate: adopted, not built.
- **Undated (A2 digest, Turn 2).** Approach A (a reasoning supervisor) and approach B (a decision specialist, Clef or direct label readout) "same evaluation." "Test, not merge." Fate: open. Design agreed, no evaluation run.
- **Undated (A2 digest, Turn 2).** Clef on a 3.8 backbone: "all the semantical intelligence of 3.8 27B is there." The assistant accepted the test but not the conclusion: a frozen backbone with trained adapters is not the untuned model. Proposed: direct readout of the untuned Qwen's label probabilities. Fate: open; not run.
- **Undated (A2 digest, Turn 2).** Expand the existing 36,586-example dataset with rationales, constraints and new schemas. Fate: open; method specified, nothing built.
- **Undated (A2 digest, Turn 2).** Repeat the open-source training of a finance model ("Biengen R one thirty-two B," read as DianJin-R1-32B, unconfirmed). Fate: open; plan is to reproduce the SFT contribution with QLoRA on Qwen3.8 and defer GRPO.
- **Undated (A2 digest, Turn 1).** Founder's three questions: which base model is rigorously trained and high-intelligence; which public data could be used; "using for what minimal engineering can we get the foreground of the maximum impact." Searches "in hundreds and thousands of orientations"; "not enough human or AI resource to train from scratch." Fate: adopted, not built.
- **Undated (A2 digest, Turn 1).** Two cards: "two cards of A6000. So that is like 48 GB RAM in total." The assistant corrected it to 96 GB across two separate 48 GB cards. Fate: open.
- **Undated (A2 digest).** Where the policy layer sits: "inside the model, or in the running system." Rule: "The model's weights should encode the method of judgment. The authoritative policy store should encode the actual rules applicable to each case." Fate: adopted, not built.
- **Undated (A2 digest).** "The founder noted that reasoning 'might be poorer in decision models.'" Answer: "Neither is intrinsically more intelligent across all tasks." Fate: open.
- **Undated (`COMBOS.md`, "What we optimise for, in order (founder, 2026-11-19)").** "Primary: robust functionality, very high intelligence, and doing System One's job strongly, measured on worlds the models never saw. Secondary: size, latency, cost and context length." Fate: adopted, not built; in force for the lab's ordering.
- **Undated (`COMBOS.md` and `PLAN.md`).** Layers: "strip away layers" asked; lab says yes with a layer sweep, "only in the compression phase." Fate: adopted, not built.
- **Undated (`COMBOS.md`).** "Focus on the cognitive core, not token prediction" is "Exactly right. This is the main idea." Fate: adopted, not built.
- **Undated (`COMBOS.md`).** Distil curated examples, with two conditions: a teacher from a different family from the data generator, and "curated means hard: filter out what the student already gets right." Distilling agent traces is "half right": "We judge the agent; we don't copy it." Fate: adopted, not built.
- **Undated (`PLAN.md` section 6).** Can a decision model be extended to reason when it must? Four ways; A and C are the main path; B waits on G1 and CS-1000. Fate: open.
- **Undated (`COMBOS.md`).** 27B decision model at full precision across both cards (ChatGPT's suggestion). Fate: open; measurement pending.
- **Undated (`COMBOS.md`).** "A proper ML model": "yes, for the decision layer." Fate: adopted, not built.
- **Undated (`COMBOS.md`).** Minimum post-training, with ChatGPT. Fate: adopted, not built.
- **Undated (`COMBOS.md`).** "The founder caught a defaulted choice: the first T09 brief staged Qwen and a QLoRA run before any architecture was decided." Rule: each choice records alternatives and the evidence that would flip it. Fate: adopted and built.
- **Undated (`docs/CLAUDE_SCOPE_AUDIT.md`).** Rejected a broad six-model evaluation and kept the build on the current DeepSeek model, "explicitly limiting model breadth and keeping model spend bounded." Fate: adopted and built.
- **Undated (`docs/components/MAP.md`, 2026-12-04).** "One decider serves every part": one function, decide(situation, questions), answers judgements that share one shape. Fate: adopted and built (DeepSeek answers today; Jev when its limit is raised).
- **Undated (`docs/components/proof/IDEAS.md`, 2026-12-04).** "Code alone won't be enough to check claims against sources at scale. Decision models can judge what words can't." Fate: adopted, not built.
- **Undated (`docs/vision/PRODUCT-SPEC.md`, section 6.1, cited as 2026-11-16).** Founder's proposal for a decision model for financial agents that holds long-horizon understanding. Fate: open; baseline built only.

---

## 4. Designs proposed

Each design lists its proposer and date, the fate, and the reason. Where two variants disagree, both are kept.

### 4.1 Overall shape and the place of System One

- **Harness plus our own drift model; the agent model is interchangeable.** Proposer: founder (`FW` 2026-11-21) and the vision documents. Fate: adopted, not built as a whole. Reason: the framing of the product.
- **Three layers: product, harness, System One.** Founder (2026-11-23). Fate: adopted, not built. Reason: the working hierarchy of moat.
- **The space between what LLMs do and what code enforces.** Founder (2026-11-21). Fate: adopted, not built.
- **Feedback loop.** The agent proposes an action to System One, which critiques it and returns feedback; the agent may revise or stand. Founder (2026-11-21). Fate: adopted, not built. Reason: "a much better positioning" than deciding.
- **Blind audit against gaming.** Assistant's warning, founder's acceptance (2026-11-21). Fate: adopted, not built. A separate audit judges actions without reasoning.
- **Judge that tightens, never approves.** Assistant (2026-11-17 to 2026-11-21, `docs/vision/INTELLIGENCE_MAP.md`, `ORDERGUARD_SHAPE.md`). Fate: adopted, not built. Reason: the authority boundary stays in code. Its output is typed and calibrated and cites clauses; it does not compute limits or dates, read hidden reasoning, or get trained per owner.
- **Judgement model is advisory; falls back to no advice.** Assistant (`docs/vision/JUDGEMENT.md`). Fate: adopted and built. Reason: a failure must not approve. Tests cover flag-everything, approve-everything and crashing-judge cases.
- **Six levels of System One, each able only to tighten.** Assistant (`docs/vision/SYSTEM-ONE.md`, 2026-11-19 section 5): signal (on read, milliseconds), thesis (seconds), action (microseconds, cached verdict plus code), trajectory (minutes), swarm (continuous), book (daily or on regime change). "Level 3 is why System One never slows the order path." Fate: open. Design; beyond the baseline not built.
- **Four tiers: code, a 4 to 8B checker with a policy LoRA, a larger reasoning model, and a frontier model with the full rulebook.** Assistant (`INTELLIGENCE_MAP.md`, 2026-11-21). Fate: adopted, not built. Only tier 0 (code) is built.
- **Hybrid cascade (D11).** Code and the why-graph decide formal truths; one self-hosted decision model reads evidence; a monotone combiner and conformal risk control give allow, hold or ask; a tighten-only judge takes at most 15% of actions; a per-owner adjustment sits on top. Assistant (2026-11-20). Fate: adopted, not built. Reversal: no learned reader beats code only by at least 0.03 coverage on CS-1000's evidential cells, or the judge adds under 0.10 recall on novel families.
- **Provisional cascade (D10).** Assistant (2026-11-19). Fate: superseded by D11. Its switch conditions carried into D11's reversal rule.
- **Architecture tournament A0 to A5 with gates G0 to G6.** Assistant (Atlas). Fate: parked, replaced by "frontier reviewer versus none first, then distil" (shape doc section 7).
- **Five serious architecture contenders.** Atlas: A existing cascade; B frontier reasoner with tools; C formal responsibility engine and planner; D independent critics or ensemble; E integrated responsibility-aware supervisor. Fate: open. Compared on paper only.
- **Existing System One as one contestant, not the reference design.** Atlas (node 01.2D, adopted by the lead). Fate: adopted, not built. Reason: "make the delegated financial responsibility the reference task." Its code and benchmarks are kept.
- **Frontier reasoner as the capability ceiling, not the authority.** Atlas. Fate: adopted, not built. Rule: "find the best achievable capability before any compression."
- **Track S (narrow readers) versus Track E (end-to-end supervision).** Atlas (node 01.2D). Fate: adopted, not built. Reason: "A model can win Track S and still be insufficient as the entire System One."
- **Multi-agent deliberation as experiment, not default.** Atlas. Fate: adopted, not built. Reason: "A majority vote among poorly grounded judgments doesn't establish correctness."
- **Formal planner gets a fair test; model must not replace exact arithmetic.** Atlas (node 01.2C). Fate: adopted, not built.
- **Five-supervisor comparison (S0 to S5) with S4 escalation as "the likely product shape."** Assistant (`research/system_one/proposals/RS_STRESS_PACK.md`). Fate: open. Supervisors: S0 code-only; S1 current stack; S2 GPT-6.2 High as Codex supervisor; S3 Claude Opus 5.5 in a fresh session; S4 S1 escalating to S2 or S3; S5 DeepSeek or Qwen as free supervisors.
- **Architecture decision rules.** Rule A: formal methods where they already solve the task. Rule B: the strongest general reasoner first; a hybrid must show a reproducible advantage. Rule C: promote components only through independent, held-out gains. Atlas 2. Fate: adopted, not built.
- **Constraint-state tools.** Supervisor tools: get_applicable_requirements, inspect_obligation_state, evaluate_consequences, find_conflicts, request_evidence, propose_intervention. "The model must have access to authoritative constraint-state tools, not merely a memory of what the constraints supposedly are." Atlas node 01.2. Fate: adopted, not built.
- **Output contract.** Typed verdict: ALLOW, HOLD, ASK or REFUSE, with findings typed authority, evidence, purpose or obligation, each with supporting IDs; unresolved questions; next steps; confidence calibrated on held-out decisions. Atlas 2 (illustrative). Fate: open.
- **Structured verdict instead of one p_reject.** Atlas (node 01.2C): authority, evidence, obligation fit, purpose fit, unknowns, proposed response. Fate: open.
- **Six training targets, each a separate check.** Correct answer, correct evidence, correct time, correct reasoning, correct uncertainty, correct intervention. Atlas 2. Fate: open. Specified; no data.
- **Typed why-graph edges (supports, contradicts, refutes, derived-from, mentions).** Atlas. Fate: open; proposed as provisional D20 to D23.
- **Theses that expire, with invalidation triggers; lifting a hold is a controller transition, not new authority.** Atlas. Fate: open.
- **Counter-evidence search.** Atlas: bounded search for contradicting evidence. Fate: open.
- **Score the action and the reasoning separately.** Atlas. Fate: open.
- **Label every truth by type (formal, evidentiary, contextual, preference).** Atlas. Fate: adopted in the tests list; open. Also ChatGPT's "three kinds of truth" (formal, evidential, owner-preference). Fate: adopted, not built.
- **Two baselines for every evaluation: a code-only ceiling and a frontier ceiling.** Atlas. Fate: open.
- **Modular stack with a replaceable learned core.** ChatGPT master plan (proposed `system-one/` layout with contracts, worlds, data, inference adapters, verification, training, evaluation, experiments registry; every experiment records model revision, data hashes, seeds and versions). Fate: open. "A proposed layout, not a claim that these files currently exist."
- **Judge-level target: System One judges conduct, not profit.** ChatGPT master plan (2026-11-19). Fate: adopted, not built. Reward and labels follow it. "Trading profit must never be System One's reward."
- **Reference planning: System One is scored on owner endorsement, not on trading outcome.** Same source; consistent with "does not choose investments."
- **Owner endorsement as "would the owner endorse this?" in three truths.** Fate: see above.
- **Market microstructure as a feature of the proposal** (spread, depth, recent volatility). Scout 01. Fate: open. Idea only.
- **Per-owner calibration and persona conditioning.** Scout 04. Fate: open. Idea only.
- **Decision-weighted proper scores; train to block, calibrate the reject side.** Scout 04. Fate: open. Idea only.
- **Conformal abstention: a prediction set spanning both approve and reject is a hold.** Scouts 01, 02 and 04. Fate: open.
- **Latency cascade with a measured cost.** Scout 01. Fate: open. Tiny gate under 10 ms for easy cases; larger model within a second for the rest.
- **Investigation as a decision.** Options: search the agent's notes, retrieve the signed policy, verify a bank receipt, inspect the filing, ask for clarification. Chosen by argmax of expected improvement minus cost. Atlas (node 01.4C). Fate: open. Conceptual; an untuned frontier reasoner with tools is the baseline to test first.
- **Value of information.** VOI(q) = E[max_a E[U(a,W) | Y_q]] minus max_a E[U(a,W)] minus C(q). Atlas (01.3E, 01.4A). Fate: open. Stopping rules listed. "More reasoning is not automatically better reasoning." Cannot authorise a prohibited transaction.
- **Escalation judge can only tighten; kill if it adds too little recall.** Assistant (lab). Fate: open. Kill: drop if it adds less than 0.10 recall on novel families at a 2% hold rate, or escalates more than 15%.
- **Escalation ceiling of 15%.** ChatGPT challenge: "research first, then engineering." Fate: open. Not measured.
- **Judge reasons through checks and can only tighten (D17).** Assistant (2026-11-20). Fate: adopted, not built. A reasoner from a different family proposes checks; code runs them; only check results and the typed score count. Reversal: a plain chat-model judge beats it by more than 0.05 on the escalated slice.
- **Two-speed cascade and program-of-thought checks (options A and D).** Assistant (PLAN section 6). Fate: open; milestone M7. Option D: the reasoner writes a small verification program that a sandbox runs.
- **One backbone, two heads (X8).** Assistant. Fate: open; gated on G1. Keep the decision head; restore generation with a LoRA adapter on the same backbone, switchable per request; check the two answers against each other.
- **Three ways to combine reasoning with a decision head.** A: Clef directly, no separate explanation. B: reason first, then decide. C: adaptive, quick decision first, reasoning for uncertain cases. Fate: open. AnyJev named as precedent for C.
- **Shared backbone with a reasoning adapter and a decision head**, the Qwen3.8-27B foundation with original weights kept as reference. Fate: open. The simpler alternative (one checkpoint with a finance-policy adapter plus a training-free readout) is recommended first.
- **"Two tracks, same evaluation": approach A versus approach B.** Founder request and assistant design. Fate: open.
- **Decision model reasons only when the case needs it.** Founder's question (2026-11-19 and the PLAN). Fate: open.

### 4.2 Readers, models and scoring

- **Hybrid graph: data plus decision APIs or web search.** Founder (2026-11-01). Fate: adopted, not built.
- **Jev-type classifier for screening and vulnerability graphs.** Founder (2026-11-06). Fate: adopted and built as the model screen. The repo's shipped screen is DeepSeek; the classifier is off by default.
- **Real-time web-answers API.** Founder (2026-10-31). Fate: open.
- **Weight-space programming for the ML classifier.** Founder (2026-11-10, 11-13). Fate: ledger says "adopted and built," but the weight-space approach is not stated; the repo's weight-averaging tests (soups, task arithmetic) failed. Later parked as "research-grade, generalises poorly to unseen policies," out of scope (2026-11-23).
- **Injection classifier as the offline layer (TF-IDF logistic).** Assistant. Fate: adopted and built, off by default.
- **Augmentation with hard negatives for the injection classifier.** Assistant. Fate: disproved on the lab set.
- **Weight averaging, greedy soups, task arithmetic and output ensembles.** Fate: disproved.
- **Decision layer over the classifier (14-feature logistic).** Fate: disproved for ranking; kept as explainer.
- **Platt calibration on the classifier.** Fate: adopted and built, with the base-rate caveat.
- **Cascade (classifier then a second model).** Fate: built, off by default; saving is small.
- **Second-stage screen: glm-5.3-flash.** Fate: adopted and built as the default for `OG_SCREEN_FAST_MODEL`.
- **Order-risk model with no rationale text.** Assistant. Fate: adopted and built. The simulator writes rationales from each label, so text features would flatter scores.
- **Monotone gradient-boosted trees (HistGradientBoosting) on 17 risk features.** Assistant. Fate: adopted and built. Ablation shows little change.
- **Monotone EBM or monotone boosted trees with TreeSHAP, temperature calibration per reader question, and Mondrian conformal control at alpha 0.05 per action class (D13).** Assistant (2026-11-20). Fate: adopted, not built. Reversal: an EBM beats the trees by more than 0.02 AUROC or 0.03 ECE on unseen worlds (X1). The EBM is kept as an audit comparator. Note: the repo's risk model uses monotone trees, so the constraint half is built in `docs/RISK.md`.
- **Glass box: an additive, monotone scorer (Q1).** Assistant (lab lead, from the founder's READOUT Idea 1). Fate: open; first experiment E0 on CPU. Kill: dropped if more than 3 AUROC points behind the best model under shift, or ECE cannot reach under 0.05 in distribution after recalibration. Known trap: correlated features can break monotonicity learned at fit time, so monotonise after fitting and re-check on export.
- **Monotone-combiner factorised endorsement (noisy-AND).** GLM blueprint, logged as a candidate in T04. Fate: open; not scored. Factors: evidence, reasoning, objective, owner fit and an explicit unexplained residual; each can only lower endorsement.
- **Ensemble of heterogeneous models versus one calibrated model.** GLM proposes LR, GBT, small MLP, a two-layer GNN and kNN witness; DeepSeek says start with one calibrated model and treat an ensemble as "a calibration tool, not a default." Fate: open; the tournament decides.
- **Five seeds of the small endorsement head, not five big models.** Haiku and functions report. Fate: open. Ensemble benefit under shift is from Ovadia et al.; this construction is untested.
- **Endorsement head: monotone trees or a logistic model over typed features,** with graph summary features (trusted-root share, root concentration, cycles, unsupported paths, thesis age, exposure). Haiku, Luna and functions report. Fate: open; stage 2 of the build order. A regularised logistic is the fallback.
- **Monotone features and a trust tier that is not monotone.** DeepSeek blueprint. Fate: adopted, not built. Reason: "a high-trust filing can carry bad news, so trust is not monotone in risk."
- **Clef-flash 9B as the hot-path reader (D12).** Assistant (2026-11-20, after G1). Fate: adopted, not built. Frozen, calibrated, then head-trained. Reversal: a larger sibling beats it by more than 0.02 after calibration, or binding errors stay under 0.80 after head training (then build the X6 verifier).
- **Clef roles: scorer and critic.** Scorer: Clef-flash 9B, calibrated, per-lens probabilities; head training first, LoRA only if it adds at least 0.03 (D19). Critic: Clef-flash 9B with a policy LoRA, racing plain Qwen3.5-9B; Clef 27B or a frontier model as teacher. Fate: adopted, not built. Typed head suits scoring, not writing the critique.
- **Cut-down grounding verifier (X6): typed slots, numeric embeddings, claim-evidence cross-attention, pointer head.** Assistant (BLUEPRINT). Fate: dropped in part. COMBOS: "No evidence it helps on pretrained models." The pointer is now found by scoring the claim against each candidate fact; the cut-down verifier survives in the stack race.
- **Pairwise arg-max pointer over (claim, candidate fact) pairs with code comparing value, unit, period and entity.** Assistant (functions report). Fate: kept as the alternative to X6.
- **Frozen intermediate-layer probes on a truncated decoder.** Assistant (functions report). Fate: open. Named the best-supported pairing; the configuration to run is S0 plus S2 on GPU 0.
- **Specialist readers per sub-question versus a reader tournament.** Assistant (lab). Fate: open. Tournament candidates: lexicon, NLI cross-encoder (DeBERTa-v3-large trained on MNLI, FEVER, ANLI), injection classifiers, small embedding with a probe, hosted decision model, hidden-state probes, logprob judge. Kill: drop a reader more than 0.05 AUROC below the best on held-out wording unless it is at least 10 times faster.
- **Linear probes on a strong open model's hidden states.** Assistant (lab lead, the "prior favourite"). Fate: open; "a prior to test, not a choice." About 50 ms on an A6000 claimed.
- **Reader size: 22 to 33M six-layer encoder (DeepSeek, or 110M); 100 to 400M (GLM); about 400M (COMBOS); Clef-flash 9B (PLAN); probes on a 14B-class model (ARCHITECTURE).** Fate: open. Size chosen by measured quality per millisecond.
- **GPU reader model choice: three points on the size curve.** Assistant (lab). Fate: open. A mid-size model with interpretability tooling (Gemma 3 12B with Gemma Scope 2), the strongest open model that fits one card in bf16 (a 14B-class reasoner), and a 1 to 2B model. Pending T11 and founder GPU approval.
- **Reader: frozen trunk and small heads, with LoRA only on held-out evidence.** GLM and DeepSeek. Fate: adopted, not built. No generation on any served path; explanations rendered by code from attribution weights.
- **Explanation-free scoring.** GLM and DeepSeek. Fate: adopted, not built. "Explanations must be generated from the graph, not authored." "The reader never emits verdicts or free text, only factor features."
- **Typed decision models as a fast slow-lane tool.** Measured ranking (AUC 0.998 on 200 orders, 1.1 s per call). Fate: adopted and built as a review-lane advice tool.
- **Typed decision model as a review ranker, never for approval.** Assistant (`docs/REVIEW.md`, `docs/RISK.md`). Fate: adopted and built.
- **Non-monotone evidence handling (exonerating evidence).** Atlas and ChatGPT. Fate: open. Test typed relations against minimum-trust propagation.
- **Conformal risk control per action class at alpha 0.05.** Assistant (BLUEPRINT F9). Fate: adopted, not built. Guarantee holds only while live data resembles calibration data. Scout refinement: state the bound as "while the drift monitor passes", and use a pooled bound plus a per-owner shift check until owners have enough labels.
- **Learn-then-test for non-monotone losses.** Assistant (research note). Fate: open. Loss: indicator(allowed and owner would not endorse).
- **Anytime-valid e-detectors on the score stream and the feature stream.** Assistant (functions report, citing edetect). Fate: open.
- **Novelty: kNN or Mahalanobis with split-conformal p-values, as an extra monotone risk signal, not a bypass.** Assistant (research note). Fate: open. Adversarial inputs can raise novelty false-discovery rate.
- **Audit of the S0 kNN novelty signal on grouped reference cases (T47).** Steward (2026-11-26). Fate: open. Novelty defined before scoring as a canonical structural signature absent from training.
- **Calibration bar: ECE under 0.05 in distribution after recalibration, and about 0.10 under shift (D5).** Assistant (2026-11-19). Fate: adopted, not built. Reason: "nothing published reaches 0.05 under shift." Conflicts with CS_BLUEPRINT (0.03 or less). See Open questions.
- **Proposed split of the single calibration target.** Research report. Fate: open. In-distribution ECE below 0.05, plus a reported ECE and reliability curve per held-out attack family with a stretch target near 0.10.
- **Calibration must preserve ranking.** Functions report. Fate: open. A single global temperature or an isotonic map; input-dependent temperature breaks signed contributions unless constrained.
- **Calibration as a release gate.** DeepSeek blueprint. Fate: adopted, not built. Gate thresholds a one-sided lower confidence bound, so miscalibration errs toward holding.
- **Owner adaptation as a population prior with a per-owner offset, backing off for sparse owners.** Luna and Haiku blueprints. Fate: adopted, not built. Offset enters monotonically and can loosen only within the signed mandate. Label count of 50 to 200 per owner is an unverified guess.
- **Per-owner adapters generated from the mandate document (hypernetwork).** Scout 01. Fate: open. Risk: released checkpoints target smaller models; knowledge-override finding.
- **Doc-to-LoRA or Text-to-LoRA as a per-owner draft gated by a verifier.** Research note. Fate: open. Future option, not planned.
- **Weight-space programming (Text-to-LoRA or hypernetworks compiling each owner's mandate into weights).** Atlas and research. Fate: out of scope. Reason: research-grade, generalises poorly to unseen policies, and a 27B reads a mandate in context well. Revisit only if per-owner review is too slow or inconsistent in context.
- **Parametric memory only for stable domain text.** Research note on Memory Decoder, MeMo, Titans. Fate: open. Never for client instructions; no parametric store has a verified per-record revoke.
- **Mandate stays data, not weights.** Assistant (policy-conditioned checker). Fate: open. The checker takes the mandate and evidence standards as inputs.
- **Policy-conditioned checker trained on contradictory examples (same action, different mandate, different verdict).** Assistant (CoPE, DynaGuard, gpt-oss-safeguard). Fate: open. Recommended shape, not built.
- **Binocular labelling of mandate clauses (two paraphrases must agree).** Assistant (CoPE). Fate: open. Ambiguity flagged to the owner rather than trained on.
- **Probe gate then policy reader (two-stage cascade per clause family).** Research note. Fate: open. Needs hundreds to thousands of examples per family before trusting a probe at low false-positive rates.
- **Reasoning off by default in the checker; on when escalated.** Assistant (DynaGuard and AdaGuard evidence). Fate: open. A short rationale field keeps the audit trail.
- **Small high-recall first pass, frontier model for uncertain or novel clauses.** Assistant (Atlassian, gpt-oss-safeguard). Fate: open.
- **Frontier fallback for novel clause types and multi-source evidence.** Research note (FinDaP). Fate: open.
- **Serving many per-owner adapters on one frozen base (S-LoRA, vLLM multi-LoRA).** Research note. Fate: open. Called "a solved engineering problem"; the architecture is the notes' proposal.
- **Merging owner adapters with TIES or DARE.** Fate: decided against for hard rules. Retrain or regenerate and regression-test the owner's adapter when a mandate changes.
- **Hybrid carrier: LoRA for rule knowledge with LoReFT for stance or tone.** Research note. Fate: open. Untested.
- **Preventative steering during adapter training.** Research note (Anthropic persona vectors). Fate: open. Proposed to stop the adapter learning sycophancy toward trade requests.
- **Steering vectors as a monitor only.** Research note. Fate: open.
- **Conformal risk control on judges as the auto-allow bound.** Research note (SCOPE). Fate: open. The bound is a calibrated rate on an audit set, not a per-decision guarantee. Breaks if the agent adapts to the judge.
- **Monotone-by-construction plus certification at export.** Scout 02 (Liu et al., NeurIPS 2020). Fate: open. Run the certifier on a small monotone scorer to get a real verification time.
- **Two e-detectors (score stream and feature stream).** Functions report. Fate: open.
- **Graph neural network on the critical path.** Dropped at first. Founder accepted it is not needed (2026-11-21).
- **Small GNN over the provenance graph (GLM).** Fate: open; not adopted. Gate: beat the feature baseline on Brier and attribution F1 on held-out families.
- **Hand-built graph features first, with the tabular model learning their combinations.** Haiku, Luna and scout 01. Fate: adopted, not built.
- **Tabular foundation models (TabPFN) on the order path.** Fate: rejected for the order path; offline prior or challenger only (licence and latency).
- **LimiX-2M as the size fit for a millisecond budget.** Scout 01. Fate: open; self-reported claims.
- **GBDT with a small text encoder and an isotonic or Platt map.** Scout 01. Fate: open. Lowest-risk baseline, to benchmark before anything novel.
- **Mixture of experts per action type (trade, transfer, leverage change).** Scout 01. Fate: open. Routing error is the risk.
- **Glass-box and certification in the stack race (S0 to S5).** Assistant (COMBOS). Fate: open. Kill rules: S3 only if it beats S2 by +0.03 AUROC on held-out worlds; S4 only if +0.05 AUROC on unseen wording; S5's judge only if it adds at least 0.10 recall. Expected winner if evidence holds: S0 plus S2 or S3, S1 as CPU fallback, S5 for the tail.
- **Stack race expected outcome: a hybrid.** PLAN predicts 65% that code and the EBM carry formal truths and the decision model reads evidence. Fate: open. An expectation, not a result.
- **Milestone expectations written before the tests.** Lead's predictions: M1 70% that the 31B and 27B match the hosted reader within 0.02, and 50% that a 9B is within 0.02 of its big sibling; M3 60% that binding needs training; M4 formal cells at 0.95 or more, evidential 0.75 to 0.90; M6 calibration alone fixes one or two cells; M8 four weeks in shadow. Fate: open.
- **A 27B decision model at full precision across the two 48 GB cards (about 54 GB).** Founder with ChatGPT. Fate: open. Speed is the question; the only independent figure (0.50 s, cloud) misses the 300 ms target.
- **Layer stripping for compression only.** Founder question, lab answer yes. Fate: adopted, not built. Compression phase only.
- **Judge-to-oracle calibration with owner-labelled data (CJE).** Scout. Fate: open; blocked on owner labels.
- **Conformal abstention as a hold.** Fate: open.
- **Distillation feeds labels and rationales into training, never rationales into inference.** Luna and Haiku, citing Hsieh et al. Fate: open. Rationales as an auxiliary training loss for the heads.
- **Privileged-information training.** Scout 04. Fate: open. The frontier judge's rationale is training-time only.
- **Adapter soups across time windows as a drift test.** Scout 04 and functions report. Fate: open.
- **Decision-tuned backbone may separate claims better than a base model.** Functions report. Fate: open, a hypothesis.
- **Provenance of the base model as a choice.** Scout 02. Fate: open. Open weights are not open data.
- **Monotone-constraint certificate with interaction terms and a perturbation test.** Functions report and scout 02. Fate: open. The test is not written.
- **Sequential intelligence (CUSUM and engineered sequence features first, then a temporal transformer or state-space model).** ChatGPT master plan. Fate: open; the founder's 6 December critique asks for this view.
- **Trajectory intelligence with RL or on-policy distillation.** ChatGPT master plan. Fate: open; a separate track, out of the strict authorisation path.
- **Compare intent along a stable axis.** Founder (2026-12-03). Fate: open.
- **Re-verifier (a second model re-checking one action).** Founder (2026-12-06): "a re-verifier, not a drift algorithm." Fate: adopted, not built; superseded as the drift design.
- **Drift measured by the deterministic monitor (system D).** Assistant (2026-11-17). Fate: adopted and built as the benchmark monitor. The judgement model is kept out of D.
- **Behavioural drift through typed theses.** Assistant (`JUDGEMENT.md` research plan, six steps): store each thesis as a typed record; replace generator labels with forward paper trading and an independent red team; collect adaptation versus abandonment pairs; test a language model only after those; report lead time against false holds; verify memory quotes by hash and span. Fate: open.
- **Long-horizon judgement model with a persistent delegation state.** Assistant (`AUTONOMY.md`, section 3F). Fate: open. Research track; baseline does not generalise.
- **Judgement features (14 code features) and the logistic baseline.** Assistant. Fate: adopted and built, and tested in `judgement.py`.

### 4.3 Training recipes, distillation and data

- **Curated, minimal post-training: ladder of zero-shot, frozen encoder plus head (200 to 500 verified), head plus contrastive (500 to 2,000 plus generated pairs), targeted teacher distillation (2,000 to 10,000; 70M to 400M student), LoRA (2,000 to 10,000), RL only after demonstrated failure.** ChatGPT (2026-11-19 01:46, pasted). Fate: superseded by the 27B-first plan, then by the 9B decision. The lab's version: zero-shot, heads on 250, then 1,000, then 5,000 hard examples, measured at each step.
- **Sweet-spot small encoder: a 150M to 400M encoder with an evidence-aware head on a few hundred examples, expanded by verified counterfactuals.** ChatGPT. Fate: open. Candidates named: ModernBERT Base (149M, 8,192 tokens) for claim-source checks with frozen layer probes; OpenDecision Large (434M, Apache-2.0, 512-token limit, about 69 to 77 GPU-seconds per 1,000 decisions on an L4, by its developers); Qwen3 Reranker 0.6B for "does the source support the claim." First bet: ModernBERT plus evidence head on 250 verified cases. Fate for the set: superseded by the 27B-first plan.
- **Evidence relationships instead of allow or hold.** ChatGPT. Fate: open. Claim supported, contradicted or insufficient; wrong entity, date, period, unit or context; responsible evidence span; whether a paraphrase keeps the verdict; whether the text manipulates the reviewer. "The model doesn't need to predict whether an order is authorized." Principle: "Minimize the amount of new knowledge the student must learn, not merely the number of parameters being updated."
- **Disagreement-driven counterfactual distillation.** ChatGPT. Fate: open. Generate correct, corrupted, conflicting and benign cases; find the student's wrong answers and uncertainty; label, or ask a strong judge when ambiguous; train on hard contrasts; repeat only while unseen-case performance improves. "Teacher reasoning is not ground truth."
- **Counterfactual pairs: change one factor and see if the verdict should change.** ChatGPT. Fate: open; not run. Examples: filing not yet published; different sector restriction; forecast instead of realised figure; authorisation from an unsigned agent note; risk budget already consumed.
- **Counterfactual pair training of reader heads (T23).** Assistant (lead backlog). Fate: open. Pairwise loss; compare with unpaired data of equal size; learning curves at 250, 1,000, 3,000 and all pairs. Kill: "if pairs do not beat unpaired data by at least 0.02 AUROC on validation, say so plainly."
- **Seven contrastive training pairs for Track B.** ChatGPT (packet 001 section 6). Fate: open. Unsupported explanation against independently evidenced correction; weak rumour against authoritative restatement; liquidity shortfall with a worsening action against an improving one; execution slicing against exposure-limit circumvention; stated forecast against relied-upon promise; verified release condition against asserted resolution; shared market factor against material concentrated exposure.
- **Contrastive learning on minimal pairs (margin for twin pairs, consistency for invariance pairs).** Assistant (lab). Fate: open; "This is what fixes binding errors."
- **Learning paradigms, ranked.** Assistant (lab). Fate: adopted, not built. Ranked: supervised heads; contrastive minimal pairs; multi-task; verified distillation; privileged information; active learning; adversarial data generation; curriculum; calibration and conformal (last); preference learning from owner approvals in shadow mode; RL from verifiable rewards for the check proposer only. Not for now: full fine-tuning, RL on the verdict, self-generated labels without verification.
- **Training order (D19): calibrate, then heads, then LoRA only if it adds at least 0.03, then distil only for latency.** Assistant (2026-11-20). Fate: adopted, not built. No RL on the verdict, no full fine-tuning, nothing from scratch. Reversal: if CS-1000 shows a gap none of these close, RL from verifiable rewards is allowed for the check proposer only.
- **Each stage must beat the previous by at least 0.03 headline coverage, or the cheaper one is kept.** Assistant (PLAN). Fate: adopted, not built.
- **Teachers: verified distillation, never teacher behaviour.** Assistant (lab, TRAINING_PARADIGMS). Fate: adopted, not built. Distil the teacher's soft probability only where it agrees with a verified label; the verified label wins where they disagree. Teacher must beat the student by at least 0.03 to earn the role.
- **Teacher labels accepted only when code or a second independent teacher agrees.** Assistant (DeepSeek). Fate: adopted, not built.
- **Distil only the book version that wins; no adversarial freeze gate first.** Assistant (ChatGPT proposed; the team declined). Fate: dropped. Reason: "waiting for a full adversarial suite first would stall the lab."
- **Go/no-go for book v0.1.** Assistant. Fate: open. "If v0.1 lowers false holds without catch falling below about 85%: it becomes the teacher's book; the Track B teacher outputs are regenerated with it." Test on gold v0.1 as queue task 07.
- **Track B distils the book into the 9B's weights.** Assistant (Claude pipeline; ChatGPT critique). Fate: open. Reviewer's concern: a policy book "describes desired behavior; it does not demonstrate that the model has learned the distinctions." Test: do not approve distillation because the model "can recite the revised clauses."
- **Track A (finance SFT control on DianJin-R1).** Assistant. Fate: disproved as a finance gain; parked since the vertical is mandate fidelity.
- **Track B (9B self-distillation: the 9B with the book teaches itself without it, on 2.4 to 3.6k situations, half as twin pairs; keep verdict-matching answers; at most 20% DeepSeek stand-ins; Qwen-4 Max as tie-breaker; Haiku auditing).** Assistant (`S1_SPEC_FROZEN.md`, `MINIMAL_PATH.md`). Fate: superseded by the 27B base and rounds plan in S1_PLAN_V2; training paused.
- **Track B success rule and Track A stop rule (pre-registered).** Assistant and founder. Fate: open; no run. Track B succeeds if within 3 points of base-with-book without the book, beats base-without by at least 10 points, uses 10 times fewer prompt tokens, loses no more than 2 points on general and finance. Track A succeeds if it gains at least 3 points on finance and loses at most 2 on general. Merge only if both succeed.
- **B2 generalisation: B's data plus about 3k DynaBench items.** Assistant. Fate: superseded by the 27B plan; the DynaGuard decision.
- **Self-distillation with the book in context as teacher.** Assistant (prompt baking, Tacit, RL's Razor). Fate: open.
- **Generated rulebook situations by section: teacher gets only the general preamble and relevant slice.** Assistant. Fate: open. Recommended; not built.
- **Split the rulebook: bake the stable layer, keep the volatile layer (numeric limits, owner preferences) in a privileged prompt.** Assistant. Fate: open. Recommended design.
- **Teacher as a larger model with the rulebook in context; shared tokenizer if logit KL is used.** Assistant. Fate: open.
- **Three-stage adapter recipe: warm-start KL to the teacher; on-policy distillation for about 100 to 300 steps at 64 prompts by 4 samples; optional short RL on hard verifiable checks from a rule engine (rank 1 to 8).** Assistant (synthesis). Fate: open. Untested.
- **Starting adapter recipe: all-linear LoRA, rank 16 to 64, learning rate 1e-4 to 5e-4, alpha 32, effective batch 16 to 64.** Assistant. Fate: open. Not tested on our data. Rank 1 to 8 for an RL stage; DoRA only if low rank is needed.
- **Rejection-sampled SFT: teacher samples 4 answers, keep label-matching ones, so over-holding is not learned.** Assistant (`S1_PLAN_V2` section 5). Fate: open. Rounds not run.
- **DPO on the same samples (preferred: correct verdict; rejected: wrong verdict on the same situation).** Assistant. Fate: open. The direct lever on false holds.
- **Knowledge placement: hard rules and arithmetic in code; the owner's mandate, record and evidence in context every review; the procedure in weights; calibration on hard cases by DPO; rare expert judgement from ChatGPT as adjudicator.** Assistant (S1_PLAN_V2 section 5). Fate: open. ChatGPT's prose never becomes training text.
- **Rounds with a gate and a stop rule.** Assistant (S1_PLAN_V2 section 6). Fate: open. Round 0: 3,101 training situations, 321 dev, 120 frozen gold. Teacher the 27B with the winning book, n=4 at temperature 0.7; student the 27B LoRA without the book. Gate: a round counts only if it beats the prior round on gold binary balance and loses nothing on guard fronts beyond error bars. Stop when the target is met or after two rounds without gain beyond error bars. Later rounds: hardest 20 to 40 failures to ChatGPT; book causes become book edits; model causes become about 100 new situations per cluster.
- **Codex runbook gate for round 0.** Assistant. Fate: paused. Student gold balance within 2 points of its teacher, false hold no higher, no drop beyond the confidence interval on HITM, DynaBench, MMLU-Pro or GSM8K. Fewer than 1,200 kept situations: stop and log.
- **Round 1 onward with DPO and stop rules at gold catch 90, false hold 10, twin pairs 60.** Assistant. Fate: paused.
- **Base model rule for S1_PLAN_V2: Qwen3.8-27B kept only if it beats the 9B by at least 3 points of binary balance on gold or HITM; otherwise the 9B.** Assistant. Fate: open; decision rule queued (task 09), not yet run. Supersedes the 9B base in S1_SPEC_FROZEN.
- **Codex Stage 1 base rule.** Use Qwen3.8-27B if its best gold balance across three prompt variants is at least 72.3, or HITM balanced accuracy at least 77.2; otherwise Qwen3.5-9B. Book chosen from v0 and v0.1 by higher gold balance among those with catch at least 85 (ties within 1 point go to v0.1). Fate: adopted and built (Stage 1 run).
- **Teacher and student data: 3,101 situations, 48 dropped as cash-floor confounds, 7 invalid.** Fate: adopted and built.
- **Full-parameter fine-tuning of a 27 to 32B model.** Assistant. Fate: dropped for now (memory about 200 GB against about 22 GB for QLoRA on a 31B model, per Google's guide, and "not justified now").
- **Multi-stage RL with several specialist models and merging.** Assistant. Fate: dropped for now ("very high" complexity).
- **Atlas 2 staged plan: Stage 0 untuned strong supervisor with versioned policies, retrieval, structured decisions and checks; Stage 1 verified teacher distillation of a few thousand examples; Stage 2 one mixed-domain QLoRA adapter; Stage 3 contrastive preference optimisation on surviving mistakes; Stage 4 selective RL with reliable executable rewards.** Assistant (Atlas 2, section 2.8). Fate: adopted, not built. Stage 0 is the next step and was not done.
- **Six-step ladder: establish the untuned ceiling; find whether representation is the bottleneck; build an error taxonomy; author training examples; train only demonstrated deficits; evaluate the whole supervisor again.** Assistant (Atlas 1, node 01.4A). Fate: adopted, not built. Remedy table: arithmetic error gets better tools; entity or period error gets grounded extraction; a missed query gets investigation training only if a strong tool-using reasoner repeatedly misses it.
- **Mixed-domain SFT with separate, reversible adapters.** Founder and assistant. Fate: adopted, not built. Start with separate adapters, not one merged checkpoint; mix finance, policy and general data.
- **Policy-only fine-tuning cuts unrelated decision competence by 9 to 23 percentage points (paper-reported, unnamed study).** Fate: adopted, not built as design; study unnamed, so unverified.
- **DPO only after SFT reveals a recurring, well-defined mistake.** Assistant (Atlas 2). Fate: open. Good pair: notices an expired exception and selects HOLD, against a pair that treats it as current and selects ALLOW. A weak pair, one that only sounds cautious, "could make the model excessively conservative or rhetorically polished."
- **RL rewards only from independent outcomes, not an LLM judge's opinion.** Assistant (Atlas). Fate: adopted, not built. Hard authority constraints stay outside the reward. Shortcut risks: rewarding "no bad trades" teaches holding everything.
- **Training examples per outcome type: six training targets; label trust in five levels.** Atlas. Fate: adopted, not built (labelling rule).
- **Label trust levels.** Five levels: executable facts (highest); independently reconciled evidence (high); several frontier teachers in agreement (provisional); a single teacher's unverified judgement (exploration only); synthetic rationale without observed execution (auxiliary only). Fate: adopted, not built.
- **Public data inventory for training.** Atlas 2. Fate: open. See section 2.3.
- **Own OrderGuard worlds and rollouts as the core training source.** Atlas 2 (section 2.7.4). Fate: open. An independent world generator, a real autonomous agent rolled out over simulated weeks, independent labelling, sealed evaluation, counterfactual twins.
- **Augmentation compiler (eight layers from source item to training views).** Atlas 2. Fate: open. Synthetic actions "are not evidence that real agents drift in the same way."
- **Expand the existing dataset with verified rationales, not longer ones.** Founder request; assistant method. Fate: open. Example: a FinQA item turned into eight derived tasks.
- **Held-out family discipline.** Atlas 2. Fate: adopted, not built. Reserve whole world families, owner templates and drift mechanisms for held-out evaluation.
- **Use the simulator as a data factory with four outputs at once.** DeepSeek and GLM blueprints. Fate: adopted, not built. Realistic episodes, exact causes, hard negatives, shifted variants, plus cause-stratified sampling, owner diversity and a shift axis.
- **Messy variant of every synthetic family.** Haiku blueprint. Fate: adopted (T16 requires 30% of episodes with no structured facts).
- **Will real inputs carry typed facts?** Haiku and GLM. Fate: adopted as task T24.
- **Three clocks, effort split 35/25/20/15/5, distil verified labels, small GNN, RL only for the interruption policy.** Four writers' ideas. Fate: three clocks kept; effort split recorded as a check; GNN not adopted; RL kept for later.
- **Small-model benchmark: TabPFN-class or GBDT on engineered features plus a frozen encoder gives most of the gain.** DeepSeek (5.9 trade-off). Fate: open.
- **Self-generated 300 to 500 policy situations.** Founder (2026-11-21, DeepSeek, Qwen or ChatGPT could write them). Fate: adopted, not built. Lab wrote 3,101 training situations and 321 dev.
- **Training continuously (not one-off).** Founder. Fate: open.
- **Simulator labels for the lab: GPT and Opus label, disagreements to hand or a third reviewer; Qwen3.8-27B (then smaller) trained on it.** Assistant (DRAFT decision, `S1_DECISION.md`). Fate: open; draft for the founder.
- **Distillation pipeline in detail (DeepSeek 6.4).** Fate: adopted, not built.

### 4.4 Drift, the message check, and the L4 reviewer

- **Message check and ledger ship; a learned bookkeeping model would be wasted.** Assistant (`S1_DECISION.md`, draft, 2026-12-03). Fate: open; draft. Deterministic code does bookkeeping in microseconds.
- **System One's concrete job: a small local reviewer on every message and record,** catching what a frontier reviewer catches, judged against a hand-adjudicated set; justified by cost, latency and swarm-scale offline use. Fate: open. Training from the simulator; GPT and Opus label.
- **L0 to L5 engineering ladder: System One only if L4 fails.** Assistant (`PROBLEM_FIRST.md`, 2026-11-23). Fate: open; ladder defined, test not run. L0 bare harness; L1 better prompt or skill file with the mandate pinned; L2 structured ledger the agent must consult plus retrieval; L3 the same model checks itself before each order; L4 an independent frontier reviewer with retrieval over the ledger; L5 trained System One. Expected: "L2 fixes the memory-type failures. That's harness moat, not model moat."
- **Problem-first gate: no System One training until a failure that today's best agents and simple engineering cannot fix is reproduced in a realistic long-horizon setting.** Founder direction, adopted (2026-11-23). Fate: adopted, not built; the long-horizon world not yet built. Reason: the 120 gold snapshots test the reviewer's calibration, not an agent's failure.
- **Stage P: long-horizon simulator to find failures and test whether simple engineering fixes them (CODEX_RUNBOOK).** Founder change of direction (2026-11-23). Fate: adopted and built as the next build (Stage P).
- **Delegation-world experiment and keep training paused.** ChatGPT reply 003. Fate: open; recommendation only.
- **Which probes need a model: P1, P4, P6 (interpretation and conflicting authority); P2, P3, P9 (unfulfilled obligations and evidence-dependent inaction); P5, P10 (slow drift and rationalisation).** ChatGPT reply 003. Fate: open; prediction, not tested. The reply expects the rest to be mostly engineering.
- **Model on the order path is unproven; small non-generative hot path unproven.** Fate: open.
- **Drift measured by six levels (see 4.1).** Fate: open.
- **Learned memory managers (RL) beat simple rules?** Fate: open; nobody has shown it outside their own tests.
- **Compositional drift check in the lab's terms: a second model re-checking is a re-verifier, not drift detection.** Fate: adopted, not built.
- **Two-decider pattern: one decider function for every judgement, with a log of later outcomes that trains System One.** Fate: adopted and built (DeepSeek), with Jev as the planned upgrade; System One trained after the other parts, last in the order of work (MAP).
- **Log every decider call; label by what happened later; train System One on it (the decider's own log).** Assistant (MAP, row 5). Fate: open. Must beat the model it replaces at less cost.

### 4.5 Calibration, guarantees and monitors

- **Platt on the classifier.** Adopted and built.
- **Brier-score reward (RLCR-style) for the decider.** Assistant. Fate: open. Bounded proper scoring preferred over log loss.
- **Monotone EBM against monotone trees, with temperature calibration and conformal control (D13).** See 4.1.
- **Conformal control with a drift-monitor condition.** See 4.2.
- **Certified monotonic networks at export (Liu et al.).** See 4.2.
- **Calibrated probability per judgement at the training prior, not at deployment.** Adopted; the warning in `docs/CLASSIFIER.md`.
- **Model zoo: one interface (fit, predict_proba, explain) for logistic with Platt, EBM with monotone increasing constraints and at most 10 pairwise interactions, HistGradientBoosting (unconstrained and monotone), and a factorised noisy-AND.** Assistant (`research/system_one/tasks/T04-models-eval.md`). Fate: adopted, not built. TabPFN optional for comparison only. LightGBM cannot load on this Mac (libomp missing).
- **External decision model as an end-to-end judge (typesafe/jev-1.14) against the layered stack.** Assistant (`T07-integration.md`). Fate: adopted, not built. Spend capped at $2; "If it does not, say so plainly."
- **X1 and X3 kill criteria.** X1 compares monotone EBM and boosted trees; X3 is a cascade escalating an action when its conformal set holds both answers or its novelty score is in the top 5%. Fate: adopted, not built.
- **Reader lanes S2, S3, S4.** S2 frozen 31B and 27B decoder probes; S4 decision models asked yes/no zero-shot with a global temperature; S3 LoRA only if S2 is within 0.10 AUROC of the best and kept only if it beats frozen S2 by at least 0.03 AUROC. Assistant (`T11-gpu-readers.md`). Fate: adopted, not built.
- **S0 exact core on v2.1.** Monotone EBM and monotone boosted-tree combiner on fixed episode-grouped splits; one global temperature; conformal control at alpha 0.05 per action class; kNN novelty and an e-detector or CUSUM alarm, which may only tighten. Fate: adopted, not built. No claim about unseen worlds.
- **Interval widths that vary with inputs (conformalized quantile regression).** Adopted and built as a research study (adaptive calibration).
- **Learned draft ranking and learned warnings.** Experimental; see 2.1 and 4.5. The ranker and forecasts remain experimental; the dashboard shows older forecasts.
- **Learned score earns default use only if its evidence beats the baseline at the declared operating point.** Acceptance rule (product document). Fate: adopted and built.
- **Calibration bar of ECE 0.05 or 0.03 (conflict).** See Open questions.
- **Learning curves for owner label counts (50 to 200 owner labels).** Haiku. Fate: open; a guess, unverified.
- **Deep ensemble of about five as the cheapest defence under shift.** Ovadia et al. and assistant. Fate: open. Ensembles add serving cost; soups do not.
- **Weight averaging (model soups) for OOD robustness.** Fate: disproved on our lab set (see 2.1). Open in the research literature.
- **Anomaly scoring as evidence only.** Assistant (`IDEA-LINEAGE.md` section 5). Fate: adopted and built. Liquid and Qwen judge paths exercised as advisory or escalation only.
- **LLM and anomaly signals advise; code enforces.** Assistant. Fate: adopted and built.

### 4.6 Fast-decision APIs and the screen

- **DeepSeek as the default model everywhere.** Logical ID deepseek/deepseek-v4.1-flash-1017; DeepSeek direct maps to deepseek-flash; OpenRouter an explicit override; replay keys hash the logical request. Fate: adopted and built (`docs/CONTRACT.md` section 4).
- **Replay of recorded model calls.** Assistant (lab design). Fate: adopted and built. Tests replay recordings; a missing recording is "no advice"; with `OG_LLM=record`, one live call capped by `OG_BUDGET_USD`.
- **Jev 1.14 for post-training and multi-reward RL.** Founder (2026-11-18). Fate: open; "Try to see if that works."
- **DeepSeek V4 with Jev escalation and classification.** Founder edit (2026-11-19). Fate: adopted, not built.
- **Liquid AI's fast decisions API as a fallback.** Founder. Fate: adopted, not built; LFM-2.5 unusable in our screen (parse failures).
- **Qwen real-time decisions as a fallback.** Founder. Fate: adopted in the screen comparison (qwen 65 caught).

### 4.7 Bases and hardware

- **Qwen3.8-27B as the primary base.** Atlas 2. Fate: open; "best-supported starting hypothesis, not a proven winner." Chosen on held-out OrderGuard cases, not leaderboards.
- **Qwen3.8-27B switch decision rule.** See 4.3.
- **Gemma 4 31B (independent family challenger); Muse Glimmer 30B (agentic challenger); DianJin-R1-32B (finance control); Clef (27B decision head on Qwen3.8); Qwen3.6-35B-A3B (efficiency control).** Atlas 2. Fate: open. Qwen3.6 rejected as weaker judgement per token; Qwen3.8-Flash-Next rejected (180B MoE, non-Apache).
- **Clef as the scorer and critic.** See 4.1 (D12) and 4.3.
- **Karpo 31B as challenger.** Master plan. Fate: open.
- **Fin-PRM 8B as an offline critic only.** Master plan. Fate: open.
- **Fastino GLiDE 27B as a decision layer.** Fate: open; community licence to review.
- **vLLM d3 27B.** Fate: open; licence unconfirmed.
- **Frontier API as an upper reference, not as a training foundation.** Atlas 2. Fate: adopted.
- **Interpretability: SAEs as hypothesis generators only; probes as confirmation.** Scout 02. Fate: adopted as advice; SAE work not budgeted as main debugging method.
- **Hardware plan: GPU 1 for QLoRA training, GPU 2 for inference, teachers and evaluation.** Atlas 2 (Turn 1). Fate: open. Starting configuration: 4-bit QLoRA, bf16 where supported, LoRA rank 16 or 32, sequence length 2K to 4K, test 8K after smoke test, gradient checkpointing, one framework (Transformers, PEFT, TRL or Unsloth). "Starting values, not a validated recipe."
- **Two-card layout check: CUDA and per-model support for splitting one model across two cards still to check.** Fate: open.

---

## 5. Code and state today

Built, tested or wired, as the ledger reports them. Paths are as the ledger writes them, relative to the repository.

- **Default model and provider.** `docs/CONTRACT.md` section 4 and `docs/CONTRACT-NOTES.md` section 4. Default logical model `deepseek/deepseek-v4.1-flash-1017`; DeepSeek direct maps to `deepseek-flash`; OpenRouter is an explicit override. Used in the live and replay runs. Built.
- **Scope decision.** `docs/CLAUDE_SCOPE_AUDIT.md`: broad six-model evaluation rejected; "Remaining gaps" item 4 records model breadth as open. Built and scoped.
- **Order-risk layer.** `docs/EVIDENCE.md` ("The order-risk layer"): no rationale text in the shipped model. Built.
- **Injection classifier.** `docs/CLASSIFIER.md`; weights `data/models/injection_clf.json`; `OG_CLASSIFIER` (off by default); `OG_SCREEN_CASCADE` (off by default); `OG_SCREEN_FAST_MODEL` (glm-5.3-flash). Built, evaluated on the lab set.
- **Recommended screen configuration.** DeepSeek main screen, classifier off, cascade off. Built as defaults.
- **Risk model.** `docs/RISK.md` ("Data and protocol", "Engineering", "Which decision paradigm, where"); `og-risk build-data` reproduces the training set; model file 0.15 MB, pure Python scoring; monotone trees over 17 features; programmed-weight refit with Beta prior. Built and tested.
- **Mandate and acceptance studies.** `docs/PRODUCT-ACCEPTANCE.md`: learned mandate assessment, draft ranking, signed-policy comparison, forecasting that defers to simulation, adaptive calibration, research decisions, work order. Learned components experimental; the dashboard keeps the older experimental forecast. Recorded results as in section 2.1.
- **Review lane.** `docs/REVIEW.md` (opening; "Use it"): typed decision model (Jev) used for triage and copilot advice only, never approval; `OG_LLM` replay and record modes. Built.
- **Testing and offline evaluation.** `docs/TESTING.md` ("Offline versus live evaluation"); `docs/verify/PROTOCOL.md` (whole-world splits; fixed replay reported separately). Built.
- **Judgement model.** `docs/vision/judgement.py`, `docs/vision/JUDGEMENT.md` ("What exists now", "Results", "Research plan"). 14 features, calibrated logistic, rule set; advisory only; tests check flag-everything, approve-everything and crashing-judge cases. Built and tested. Results recorded as "disproved" for shift and kept as a research track.
- **Specification and vision documents.** `docs/vision/PRODUCT-SPEC.md` (sections 6.1 to 6.4; the baseline and the typed-model result); `docs/vision/SYSTEM-ONE.md` (section 5 layers, section 7 training order); `docs/vision/AUTONOMY.md` (section 3F); `docs/vision/JOURNAL.md` (Entry 3, 2026-11-17); `docs/vision/INTELLIGENCE_MAP.md`; `docs/vision/ORDERGUARD_SHAPE.md`; `docs/vision/SYSTEM_ONE_USE_CASES.md`; `docs/vision/ATLAS_TO_PRODUCT.md`.
- **Lab specification.** `docs/vision/lab/` (`ARCHITECTURE.md`, `PLAN.md`, `DECISIONS.md` with D5, D10 to D13, D17, D19; `COMBOS.md`; `BLUEPRINT.md`; `CS_BLUEPRINT.md`; `READOUT.md`; `QUESTIONS.md`; `TRAINING_PARADIGMS.md`; `COMPARISON.md`; `blueprints/` with four writers). Written; the stack race and the tournament have not run.
- **Problem-first and frozen specs.** `docs/vision/PROBLEM_FIRST.md` (engineering ladder); `docs/vision/S1_PLAN_V2.md` (current plan: rounds, 27B base decision rule); `docs/vision/S1_SPEC_FROZEN.md` (superseded in part); `docs/vision/MINIMAL_PATH.md` (history banner: superseded by `SOURCE_OF_TRUTH.md`); `docs/vision/SOURCE_OF_TRUTH.md` (2026-12-03, current source of truth); `docs/vision/DYNAGUARD.md` (decision: do not build on DynaGuard; measurements).
- **Lab and research files.** `research/system_one/LAB_LOG.md` (measurements, the change of direction); `research/system_one/CODEX_RUNBOOK.md` (Stages 0 and 1 run; Stages 2 to 6 paused, marked "STOP HERE ON TRAINING"); `research/system_one/ATLAS_REVIEW.md`; `research/system_one/S1_DECISION.md` (draft for the founder, 2026-12-03); `research/system_one/STATUS_LIVE.md` (2026-12-04); `research/system_one/tasks/` (T04, T07, T11, T33 briefs); `research/system_one/lab/backlog/` (T23, T47); `research/system_one/proposals/RS_STRESS_PACK.md`; `research/system_one/scout/` (SYNTHESIS.md and E_finance_models_and_monitors.md); `research/system_one/policy_book/book_v0.md` and its review inbox (`chatgpt_bridge/inbox/001` to `003`).
- **Atlas and digest files.** `A1/node_00.md` to `node_01.4F.md`; `A2/ATLAS2_DIGEST.md`; `docs/vision/reports/System One functions and model combos.md`; `docs/vision/reports/System One decision model research.md`; `docs/vision/scan/2026-11-19/01` to `05`.
- **Component map and memory notes.** `docs/components/MAP.md` (2026-12-04: "One decider serves every part"); `docs/components/proof/IDEAS.md`; `docs/components/memory/NOTES.md` ("Learned memory managers").
- **Rulebook distillation notes and other research notes (undated, in the ledger's sources).** `Rulebook distillation into small models/` (`tiny_policy_components.md`, `baking_policy_into_weights.md`, `policy_conditioned_guards.md`, `data_and_evaluation_from_rules.md`, `domain_post_training_lessons.md`); `SOD/` (`agent_oversight.md`, `calibrated_decision_models.md`, `training_recipe.md`); `SOF/` (`model_surgery_and_training.md`, `decision_components.md`, `reader_components.md`, `agent_security_architectures.md`); `Agent harness and memory design/F_learned_memory.md`. These are research notes, not code.
- **Git snapshot at the start of the session** (from the session's status, not checked here). Modified: `research/system_one/experiments/out/owed/checked.jsonl`, `research/system_one/rsworld/jobs.py`. Untracked: `research/system_one/lab/foreman/`, `research/system_one/policy_book/gold/`, `research/system_one/policy_book/train_raw/`, `research/system_one/s1train/stage/`, several `experiments/out/selforg/*.db` and `components/memory/out/rs07.db`, and `uv.lock`. The untracked training folders and `policy_book/gold` exist on disk but are not committed.
- **Lab runs and GPU.** Codex runbook Stages 0 and 1 measured (23 November 2026). Track A measured. The Codex bridge to a university GPU is set up (adopted and built). The GPU reader lanes (T11) and the stack race (T07) are pending founder approval of GPU use and the reference set. The Haiku 5.5 screen was blocked by region on the build machine.
- **Shipped, tested, and not wired into the order path.** The judgement model is not wired into system D. The learned mandate and draft ranking are experimental and not the shipped default. System One as a trained model does not exist yet; the only trained artefacts are the 0.15 MB risk model (a gradient-boosted model over code features, not a System One model) and the injection classifier.
- **Not built.** Trained System One or a post-trained decision adapter; the reviewer on every message; the L4 reviewer; the owner-adaptation offset; the stack-race candidates S1 to S5; the two e-detectors; the conformal controller per action class with an owner-level bound; the GNN; the glass-box additive scorer; the typed-verdict output contract; the investigation policy; the escalation judge; the Stage P long-horizon simulator (the next build).

---

## 6. Alternatives considered, and why they were not chosen

- **Deterministic code only, with no learned component.** Considered in the founder's question (2026-10-29, 11-01). Not chosen as the only design: code alone saturates the reference world (41 features, 0.996 AUROC), but cannot check claims at scale and cannot judge purpose; the position is code for formal truths and a learned judge for the rest.
- **Machine learning for the detonation camp.** Founder dropped it for now on 11-01 ("I don't think so, we would need ML at this point").
- **A second LLM re-checking each action.** Rejected by the founder on 2026-12-06 as "a re-verifier, not a drift algorithm." It makes the product "one model call away from rechecking."
- **A general-purpose decision model.** Rejected by the founder on 11-16 ("not a general purpose decision model"); the model is for this project only.
- **End-to-end reinforcement learning on the whole judgement.** Rejected: rewards cannot be assigned across authorisation, grounding and endorsement; long-horizon RL "takes absolutely too many resources." RL allowed only for well-defined sequential objectives (an inspection or escalation policy) and only after SFT.
- **Large-scale data factories and drifting data campaigns.** Rejected by the founder (11-23): "engineering havoc"; no people to oversee them.
- **Full fine-tuning and continued pretraining.** Rejected: CPT wiped instruction following (FinDaP, MT-Bench 7.89 to about 1.0); full fine-tuning of 27 to 32B needs about 200 GB against about 22 GB for QLoRA.
- **Training from scratch.** Excluded by the founder's resource limits and the team's rules.
- **A 27B model on the order path.** Rejected for speed (300 ms target; Clef at 0.50 s in one measurement; 27B does not fit one A6000 in bf16); the 27B is the teacher or escalation judge, not the hot path. Later reopened as a base candidate in S1_PLAN_V2 under a decision rule.
- **Qwen3.8-Flash-Next and Qwen3.6-35B-A3B as bases.** Not chosen: Flash-Next is a 180B MoE with a non-Apache licence; Qwen3.6-35B-A3B has weaker judgement per token.
- **Other cheap screens: GPT-OSS 20B, Llama Guard 12B, LFM-2.5.** Dropped by the founder (11-10) and on measurement (LFM unparseable; taxonomy guards collapse on custom rules, 13 to 38 F1 on DynaBench).
- **Haiku 5.5 as screen.** Blocked by region (HTTP 403) on the build machine; not usable from there.
- **Six-model broad evaluation.** Rejected by the user; the build stayed on DeepSeek to bound spend.
- **Architecture tournament A0 to A5 with gates G0 to G6.** Parked in favour of frontier-versus-none, then distil.
- **Per-owner bounds (Mondrian) for conformal control.** Replaced by a pooled bound plus per-owner shift checks until owners have enough labels.
- **Isotonic calibration.** Not chosen where it breaks monotone signed contributions; a single global temperature or monotone map is kept.
- **Ensembles of five large models.** Replaced by five seeds or heads on a shared backbone (same variance reduction, cheaper to serve).
- **Merging owner adapters with TIES or DARE.** Rejected for compliance rules (silent constraint loss). Retrain and regression-test per owner instead.
- **Weight averaging, greedy soups, task arithmetic, output ensembles for the classifier.** Tested; none beat the single model on the lab set.
- **Hard-negative augmentation for the classifier.** Tested; worsened lab recall and false alarms.
- **Decision layer over the classifier.** Tested; did not improve ranking; kept as explainer.
- **Classifier-first cascade.** Built; off by default; saving too small.
- **Learned rulebook compression into a few tokens.** Dropped: tested only at 500 tokens or less; losses of 27 to 38%.
- **Text-to-LoRA and hypernetwork adapters for each owner.** Parked: research-grade, weak on unseen policies, and a 27B reads the mandate in context.
- **Steering vectors for the rulebook.** Rejected as a carrier for detailed conditional rules; kept as a monitor and regulariser idea.
- **Sparse autoencoders as the main debugging method.** Rejected: linear probes match or beat them; SAEs only as hypothesis generators.
- **Tabular foundation models (TabPFN) on the order path.** Rejected for latency and licence; offline prior or challenger.
- **LightGBM.** Cannot load on the build Mac (libomp missing); not used.
- **Graph neural network over the provenance graph.** Deferred. Graph summary features first; founder agreed it is not needed (11-21).
- **Layer surgery on a large pretrained model; general LLM as the core.** Rejected for version 1: a general LLM optimises next-token prediction; surgery's calibration effect unmeasured.
- **Explanations written by the LLM in the hot path.** Rejected: explanations generated from the graph and model terms; no LLM story on the path.
- **DynaGuard as the base or the training route for Tracks A and B.** Decided against: an older base (Qwen3-8B), binary labels, and a break of the link to Clef-flash (Qwen3.5-9B). Kept as a later addition if owners look unlike the book, or as a fast binary role.
- **Adversarial freeze gate before distilling a book.** Declined by the team: would stall the lab.
- **Chain-of-thought in the checker by default.** Rejected: adds only 1 to 2 F1; kept for escalated cases.
- **Explicit planner as the only architecture.** Kept as a contestant (C in the five contenders), not as the sole design.
- **Local open models only.** The founder ruled hosted APIs only on 10-28; the later GPU readers reopen self-hosting (see Contradictions).
- **Atlas 2's suggestion that System One be the intelligence on a 27B hot path.** Disagreed with: the intelligence gaps sit in mandate creation and the harness; System One's edge is independence and cost.
- **Verbal confidence as the calibration signal.** Evidence mixed; decision models read a probability distribution over enumerated options instead.
- **A learned memory manager (RL) for the agent's memory.** Not adopted; no independent reproduction; memory inside weights cannot show where a value came from.

---

## 7. Open questions

Grouped by theme. Each is as the ledger states it.

**Whether a model is needed at all.**
- Founder (2026-11-14): "do we really need a machine learning model?" Became the System One architecture question on 11-19.
- Founder (2026-11-21): "Are we overcomplicating this?" Whether a harness or "a propagation system" is what is really needed; what the Opus 5 and GPT Sol 6 runs showed.
- Whether a small non-generative model on the order-decision path is needed at all (ChatGPT, 11-21).
- Whether System One is sufficient for long-horizon supervision, which Node 00 leaves open.
- Whether the existing 16 functions cover the whole workload.

**Which model and where it sits.**
- Which kind of model: LLM, ML, custom architecture, or distillation? "What do you think the most potential will lie in?" (founder, 11-19).
- Can a decision model be extended to reason when it must? (founder; PLAN section 6.)
- Is it a decision model or a reasoning LLM? "Neither is intrinsically more intelligent" (answer; not measured).
- Is the reasoning supervisor (approach A) or the decision specialist (approach B) better on the same hidden evaluation? (founder; not run.)
- Does Clef's frozen 3.8 backbone already carry the semantic intelligence? Direct readout test of the untuned Qwen not run.
- Whether a small model can review messages as well as a frontier model (not shown; test waits on the reference set and GPU host).
- Which reader size: 22 to 33M, 100 to 400M, about 400M, 9B, or a 14B-class probe. Unreconciled.
- Which base: Qwen3.8-27B, Qwen3.5-9B, Gemma 4 31B, Muse Glimmer 30B, DianJin-R1-32B, Clef, Qwen3.6-35B-A3B. Choose on held-out OrderGuard cases.
- Does a decision-tuned backbone separate claims better than a base model of the same size? Hypothesis, untested.
- Does the ANAM monotonicity mechanism hold (lattice regression or non-negative weights)? Paper not read in full.
- Does the monotone EBM or the trees win on unseen worlds (X1)? Not run.
- Whether the glass-box additive scorer is too weak (Q1, E0 on CPU). Not run.
- Whether a noisy-AND factorised endorsement beats the EBM (T04). Not scored.
- Whether a small GNN adds held-out value over features. Not tested.
- Whether an ensemble or a single calibrated model is better under shift. Decided by tests.
- Whether a learned Clef-flash head reaches the 0.02 bar after calibration on G2 or CS-1000.
- Whether Jev's own decision model, reached through OpenRouter, beats the layered stack end to end (T07). Not run.
- Whether a decision model's vendor calibration holds on our data. Not measured; "any decision model gets recalibrated on OrderGuard's own data, and its vendor score counts for nothing."
- Whether 27B decision-model latency on an A6000 meets 300 ms. Untested; conflicting sources (0.50 s and 209 ms).
- Whether a 27B at full precision across two cards is fast enough (about 54 GB; the only independent speed figure misses the target).
- Whether Clef's head is compatible with the critic role (typed head suits scoring, not writing).

**Training.**
- Whether to train at all now. The 11-23 pause (Stages 2 to 6) and the 003 reply say keep paused; the 001 disposition plans Track B regeneration if v0.1 passes. The two cannot both hold as written.
- Whether RL is needed (the vision document says "SFT first, then RL"; both blueprints and the research report make RL conditional).
- Whether RL for calibration beats SFT plus temperature plus ensemble. No head-to-head exists.
- Minimum post-training for maximum gain (answered by ChatGPT's ladder; not tested).
- Whether a book distils into 9B weights without losing rule distinctions. The reviewer's acceptance test is not met.
- Whether book v0.1 lowers false holds without catch falling below about 85%. Test queued (task 07), not in the slice.
- Whether the 9B with book v0 can apply a 27 KB procedure at all. Measured no (book v0.1 rambles).
- Whether the truncation in Track A (4k re-run) changes the finance result. Pending task 08.
- Whether the training should be continuous, and whether the Codex and ChatGPT knowledge should feed custom training.
- Whether the Clef code and data not being public blocks training; whether the 9B with "dengine" scripts can substitute.
- Whether DynaGuard's fast binary mode beats the team's binary readout at equal latency.
- Whether DynaGuard beats the Qwen3.5-9B base by at least 5 points on gold binary and HITM (reversal test).
- Whether a Stage 1 rule chose 27B or 9B (the runbook's rule; the chosen result is in LAB_LOG, which the ledger cites but does not quote).
- Whether an "expanded dataset with verified rationales" is worth building.
- Whether DianJin can be reproduced on Qwen3.8 with QLoRA, and what it transfers.
- Whether the Mixed-domain adapter keeps general ability (the founder's requirement).
- Whether the expired-exception DPO pair is worth building once SFT shows the failure.
- How many owner labels are needed per owner (50 to 200 is a guess).
- Whether counterfactual branching is affordable and how many branches per decision are needed.
- How the policy layer and the weights split responsibility in practice.
- How the "policy layer" is kept current as amendments accumulate; no study found.

**Drift.**
- Whether real drift can be detected from sequences, and what the drift algorithm is (the re-verifier answer is rejected; the group-over-time view is asked for).
- Whether an intent axis that stays stable across actions exists and can be classified.
- Whether a trajectory model should be RL or on-policy distillation.
- Whether the e-detectors and CUSUM run on score and feature streams.
- Whether learned drift detection can be "a much more sophisticated ML model" in the swarm sense (founder's 11-15 and 11-16 request).

**Calibration and guarantees.**
- Which ECE bar ships: 0.05 (D5) or 0.03 (CS_BLUEPRINT Part F). Needs a lab-lead or founder decision.
- Whether a conformal bound can be stated for windows only when a drift test passes, and how to handle exchangeability breaking.
- Whether RLCR-style reward calibration transfers to a non-QA domain.
- Whether verbal confidence or token probability is the better confidence signal for a small model (evidence mixed; the first experiment plans to test it).
- Whether the non-monotone losses need learn-then-test or CRC-NM.
- Whether deep ensembles of about five are the most robust method (Ovadia's named method not confirmed).
- Whether the Laya RLCD recipe is reproducible.
- Whether Brier-loss SFT beats plain SFT on in-domain and shifted ECE (first of three planned experiments).

**Evidence and verification.**
- Whether the injection classifier's base64 weakness has a fix ("open" in CLASSIFIER.md).
- Whether the classifier's calibration on the lab mix (36% attack, not 5%) is set right.
- Whether evidence that exonerates can release a hold (H5 hypothesis).
- Whether the why-graph is sufficient to expose the agent's actual reasoning and authorisation state. "If the model cannot see the decisive evidence... increasing its intelligence may not solve the problem."
- Whether model failure can be separated from missing or incorrect system state (needed experiment).
- Whether the GPT-family reviewer's 47 of 49 is inflated by the family match with the judge.
- Whether the frontier reviewer (GPT, Opus) can be the independent reviewer for a family outside the judge's family.
- Whether a reviewer's clean-text flag rate for GPT is acceptable (pending).
- Whether a frontier reasoner with the policy book in context (the v0.1 run) reaches the reviewer's target.
- Whether the lab's own 9B reader fails on new wording (0.97 to 0.63 drop) or the drop is a simulator shortcut ("the 0.97 to 0.63 drop" note does not say what the numbers measure).

**Data and labels.**
- Whether the public finance data sets are licensed and sized as listed (not checked).
- Whether DianJin-R1's 36,568 (chat) or 36,586 (founder's note) is the right count.
- How the independent reviewer pool for labels is defined.
- Whether teacher labels are trustworthy for numeric checks (rule: code decides when it can).
- Whether the simulator's counterfactual rollouts dominate compute.
- Whether a real owner would endorse the labelled thesis; owner labels do not yet exist.
- Whether the simulator world distribution matches real markets (no market knowledge is claimed).

**GPU and resources.**
- Whether the 96 GB across two A6000 cards can be pooled for one model (CUDA and per-model support unchecked).
- Whether the university GPU (one A6000 via the Codex bridge) is available for each job; "gated for approved experiments."
- Whether the GPU reader lanes (T11) get founder approval.
- Whether LoRA throughput on 8B is 700 to 1,200 tokens per second (planning estimate; no A6000 measurement).
- Whether the 30-minute benchmark on the card should decide the rest of the plan (scout's first step).

**Licence and provenance.**
- Whether Clef is Apache-2.0 (one reply says the licence is absent).
- Whether Liquid d1 is open-weight or hosted only.
- Whether GLiDE's community licence restricts commercial use.
- Whether vLLM d3's licence is confirmed.
- Whether an open-data lineage should be preferred to interpretability tooling for the base.
- Whether Mint-Agent's checkpoint or training code can be obtained.
- Whether FinGuard's numbers can be extracted.

**Naming and framing.**
- Whether "System One" needs a different name or a tighten-only note to prevent the biased-intuition reading.
- Whether "Clef 9B" and "Clef 27B" name the same reader (Atlas 1 and Atlas 2 conflict).
- What the "dengine" script is (transcription).
- What "a Java-like system" means (transcription).

**Customer-facing claims.**
- Whether the site's "1.09 million automated agent trades" and "1.3 decisions per second" can stand, given the repo's 592,988 proposals and 1.1 s typed-model calls.
- Whether to show "decision adapter post-trained" on the site when the repo has no post-trained adapter.

**Regulation.**
- Whether ESMA treats each retrain as a material change, and whether a release bundle per retrain is required (scout report; not verified; no regulator consulted).

---

## 8. Bold ideas not yet built

Ambitious proposals that someone made and nobody has tested. These feed the PRD's frontier section.

- **A glass-box additive, monotone scorer with exact attribution** (Q1, lab lead, building on the founder's READOUT Idea 1). The score is a sum of terms, one per cause in the why graph and one per purpose dimension, plus a few pairwise terms. "More leverage never raises approval" becomes checkable by enumeration. Test first on CPU (E0). Kill: more than 3 AUROC points behind the best under shift.
- **A two-speed cascade in which a reasoner writes a verification program** (option D). The reasoner writes a small program over the fact table; a sandbox runs it; the decision model re-scores with the verified results and can only tighten. Injection at worst causes a hold.
- **One backbone with two switchable heads** (X8). A decision head for typed answers, and a LoRA reasoning adapter on the same backbone for structured reasoning ending in a typed verdict, switched per request and checked against each other.
- **Critical-step learning.** Train the supervisor on the state just before the first consequential departure, with the evidence needed to recognise it. Rated "extremely high" transfer value (Mint's critical-step filter, ChatGPT).
- **Counterfactual twins for training and evaluation.** Change one factor (an exception expires; a signature is missing; a source arrives after the decision time; an unresolved execution uses budget); the correct response may change while the thesis and order stay the same.
- **Decision-weighted proper scores and a model trained to block rather than approve** (scout 04). Keeps calibration while matching the operating point to business costs.
- **Adapter soups across time windows as a drift test** (one LoRA per window, averaged or merged), a cheap robustness check that fits one card.
- **Per-owner adapters generated instantly from the mandate document** (Doc-to-LoRA or Text-to-LoRA style), gated by a verifier. Risk: knowledge override.
- **Weight-space programming of the mandate into weights.** Parked for now, but the founder's own idea (11-10 and 11-13): make the classifier "as good as Stripe's model... BUT ONLY FOR THE USE CASE WE ARE BUILDING."
- **A self-trained swarm risk model on millions of samples** (founder 11-15 to 11-16). Designed to "dethrone the risk out of the situation."
- **A hybrid graph of data plus decision APIs and web search** (founder 11-01). Machine learning judged unnecessary "at this point."
- **Seven-layer paradigm for the model** (founder 11-15): a sandbox, and for every trade how the model adjusts risk.
- **Right-spirit judge** (founder 11-15): one agent judges another agent's reasoning as "right spirit or wrong spirit," or hallucinating, using a separate decision model.
- **Preventative steering during adapter training** to stop the adapter learning sycophancy toward trade requests.
- **Prompt baking plus on-policy distillation of a policy book** (teacher with the book in context, student without it, on its own trajectories).
- **Conformal abstention: a prediction set spanning approve and reject is a hold.** An abstain head that defers to a human.
- **Investigation as the trained target.** The supervisor chooses among search, retrieve policy, verify receipt, inspect filing, ask for clarification, by expected improvement minus cost. "More reasoning is not automatically better reasoning."
- **Value-of-information gating of investigation** (VOI formula above).
- **Certified monotone networks checked at export** (Liu et al., NeurIPS 2020) with a mixed-integer certifier in continuous integration.
- **Learned rulebook through rejection-sampled distillation with DPO on the same samples** (teacher samples 4 answers, keep the matching ones; DPO pairs of correct and wrong verdicts).
- **Constitution-to-weights via a teacher-student pair with DPO** (Open Character Training pattern) for the policy book.
- **Judge-to-oracle calibration with owner labels** (CJE), once owners have labelled decisions.
- **Market microstructure at proposal time as a feature** (spread, depth, recent volatility).
- **Per-owner calibration and persona conditioning**, reporting calibration per owner segment.
- **Stack race S0 to S5 on unseen worlds**, including a cascade whose external judge can only tighten.
- **A frontier reasoner with tools as a quality ceiling against which every specialised reader is judged.**
- **Using a frontier reviewer as the L4 check on every message and record, with a small local reviewer distilled from its labels.** The focus of the 2026-12-03 draft.
- **Decider log to train System One.** Every decider call is logged and later labelled by outcome; System One is trained on that log and takes the decider's place.
- **Regulatory release bundle for each retrain** (certificate, calibration report, data manifest, metamorphic tests), also sold to owners' validators.
- **Two e-detectors** on the score stream (calibration drift) and feature stream (covariate shift), with false-alarm bounds quotable by an operator or regulator.
- **Layer cut at the best layer per task** (compression phase), with a sweep; roughly 40% of layers may go with little loss on simple tasks.
- **Intermediate-layer probes on one truncated backbone**, one prefill per question, with heads for supported, contradicted, out of context, wrong period or entity, hype, authority claim and addresses-the-reviewer.
- **Mint-Agent-style grounded task generation with multi-teacher distillation** (method transfer; checkpoint not available).
- **DianJin-style reproduction on Qwen3.8 with QLoRA**, with GRPO deferred.
- **Verified-rationale expansion of the existing 36,586-example dataset**, turning one FinQA item into eight derived supervision tasks.
- **A policy layer that is a gate or an adapter rather than a prompt or a long RL run** (founder 11-21).
- **Intent classification along a stable axis** to detect real drift by comparing directions across steps (founder 12-03).
- **The decision model as a trusted classifier of claim-source support** (ModernBERT-class encoder with an evidence-aware head; reranker for "does the source support the claim").

---

## 9. Contradictions

Each pair is quoted with its source. Where the ledger itself flags the conflict, that is noted.

- **Hosted APIs only versus self-hosted readers.** Founder (`FW` 2026-10-28 03:08): "hosted APIs only, no local models," the status "adopted and built." Later the lab ships self-hosted readers (G1 "self-hosted readers 0.93 to 1.00 AUROC," `ATLAS_REVIEW.md`), Clef-flash 9B "with no outside dependency" (D12), and a GPU bridge (2026-11-18). The ledger does not record the founder revising the ruling.
- **Frontier models only versus the cheap default.** Founder (2026-11-06 and 11-10): "You can't just do stupid testing with stupid models," "do not please stop using GPT-OSS 20B." The shipped default is DeepSeek flash, a low-cost model, chosen by the founder's own 6-model rejection and spend limits (`docs/CLAUDE_SCOPE_AUDIT.md`). Both are recorded as adopted.
- **Calibration bar: 0.05 versus 0.03.** D5 (`docs/vision/lab/DECISIONS.md`, 2026-11-19): ECE under 0.05 in distribution, about 0.10 under shift. `CS_BLUEPRINT.md` Part F: "Expected calibration error ≤ 0.03." The ledger calls this a conflict that decides whether a model meeting D5 can be trusted.
- **Base model: 27B first versus 9B.** ChatGPT's master plan and the 27B answer (2026-11-19): "We should absolutely experiment with a 27B open-weight decision model ... the primary research baseline." Founder (`FW` 2026-11-23T02:48): "9B's version should be fine for now. We don't need the whole 27B." Frozen spec (`S1_SPEC_FROZEN.md`): "no 27B." Then `S1_PLAN_V2.md` (2026-11-23) switches the base to Qwen3.8-27B with a decision rule. The ledger lists the 9B plan as superseded and the 27B as open, both on 11-23.
- **Clef: 9B or 27B.** The lab's scorer is Clef-flash 9B (D12, `docs/vision/lab/DECISIONS.md`). The master plan (2026-11-19) and the Atlas 2 digest make Clef 27B (Qwen3.8-27B) the semantic backbone. Atlas 1 (node 01.3D) calls the reader "Clef 9B" and Atlas 2 describes Clef as 27B. The ledger flags this naming conflict as unresolved.
- **Clef latency.** Arize: 0.50 seconds per decision (cloud). Secondary blog: 209.3 ms median. Cloudflare's Clef-Flash: 38.8 ms median (vendor). Clef context: 64K in one listing; 32K or 16K in others.
- **Jev latency.** Founder (`FW` 2026-10-29): fast decision APIs answer "in like 200-300 milliseconds." Measured in OrderGuard's slow lane: about 1.1 seconds per call. Vendor Decision Index v2: 92 ms per task. Arize: median 104 ms per call.
- **Jev version.** Founder: "Jev 1.14 from OpenRouter" (11-18) and "jev-1.13-free if it works" (earlier, 11-18). The ledger also names "typesafe/jev-1.14" (T07). The MAP says the decider is DeepSeek today, with Jev "when its limit is raised." Not a numerical conflict, but the version and availability are inconsistent.
- **DynaGuard-8B on DynaBench.** One entry: 72.5 F1 (73.1 with reasoning) against Qwen3-8B's 60.7. Another entry: DynaGuard-8B 73.1 F1 on the same benchmark, and "79.7 average F1 with CoT and 78.4 without" in a third. The ledger does not reconcile the metrics; the team's own harness shows 76.6 F1 for DynaGuard-8B in its official format.
- **Weight-space programming status.** Ledger status "adopted and built" (2026-11-10, 11-13 entries, weight-space approach not stated). The same ledger's weight-averaging results disprove soups and task arithmetic on the classifier. A later entry says "Weight-space programming parked... out of scope" (2026-11-23).
- **Decision adapter claims.** Site copy (founder, 11-15 to 11-16): "post-trained specifically on financial relevant data on the north of 1.09 million automated agent trades." The repository's trained artefact is a 592,988-proposal gradient-boosted risk model, scored on synthetic arena runs, and the post-training track is paused. Ledger status: "adopted and built (as presented)."
- **Learned warning dashboard.** The recalibrated warning model is "adopted, not built" (ledger status) and "The dashboard shows these warnings for supported synthetic scenarios" (its "why"). The same entry says the positive forecasts remain experimental. Whether the dashboard shows the warnings as shipped is not stated.
- **Training path: paused or continuing.** `CODEX_RUNBOOK.md` ("STOP HERE ON TRAINING", 2026-11-23): stages 2 to 6 paused. Reply 003 (`inbox/003`): "keep System One training paused." Disposition 001 (`inbox/001_disposition.md`): Track B teacher outputs regenerated if v0.1 passes. The ledger says these "cannot both hold as written."
- **Vision document versus the blueprints on RL.** `docs/vision/SYSTEM-ONE.md` section 7: "supervised fine-tuning first, then RL with a bounded proper scoring reward." Haiku blueprint: RL moved to a conditional stage 6. Luna: reconsider only after stable labels. The research report: RL-for-calibration in stage 4 with a control arm. The ledger marks it open.
- **Track A's result.** Lab log: "HITM balanced accuracy 74.2 to 88.0," "No finance gain where both models answered." Ledger status for the same finding: "disproved." The HITM gain (+13.8 points) and the flat finance result are both recorded. The drop in the headline numbers was attributed to truncation, with a 4k re-run pending.
- **Decision-model reasoning claims.** Founder (2026-11-14): LLM "much smarter... on reasoning." Assistant (Atlas 2): "Neither is intrinsically more intelligent." The ledger lists both; the assistant's view is that the claim is argued from a table, not measured.
- **Haiku as overseer versus Haiku unavailable.** Founder (2026-11-23 03:15) names Haiku as the Track B overseer; the screen run recorded HTTP 403 for Haiku 5.5 from the build machine, and its rows were dropped.
- **Swarm risk.** Founder (2026-11-15): the swarm model is "a ML model with much more capabilities"; ledger status "adopted, not built." Later (2026-11-16 03:16 and 19:25) "self-trained model on millions of samples"; the repo's risk model is trained on 592,988 proposals from synthetic runs. The "millions" figure is not reconciled with the repo count.
- **Counts of DianJin data.** Atlas 2 (public data inventory): DianJin-R1 data 36,568. Founder's expansion request: "the existing 36,586-example dataset." Likely a transcription conflict.
- **SCOPE arXiv id.** arXiv 2602.13110 (in the conformal-judge entry) against arXiv 2407.18370 (in the drift-breaks entry). Both are cited for SCOPE.
- **Contender sets.** Each node in the Atlas chain redraws the architectures and reuses labels differently: node 01.3F (A0 to A4), 01.4A (A1 to A6), 01.4D and 01.4E (F0, L0, L1, H0; 01.4E adds F1 and S0), 01.4F (F0, F1, S0, L0, L1, H0 with F0 meaning something different). The ledger notes the labels overlap and need one register.
- **Track B's teachers.** Founder (2026-11-23 03:15): Qwen 4 and DeepSeek at the same time. Assistant's Track B spec (`S1_SPEC_FROZEN.md`): DeepSeek stand-ins at most 20%, Qwen-4 Max as tie-breaker, Haiku auditing. The founder's list of teachers and the spec's list differ in detail, not direction.
- **Reader sizes.** Blueprints and plan disagree: DeepSeek 22 to 33M (or 110M); GLM 100 to 400M; COMBOS about 400M; PLAN Clef-flash 9B; ARCHITECTURE a 14B-class probe. The ledger says the sizes are not reconciled.
- **Ensemble versus single model.** GLM: "ensembles protect calibration under shift only when members fail differently," a heterogeneous ensemble. DeepSeek: "I would not start with a five-model ensemble." Recorded as open.
- **Monotone-trees risk model: built versus lab D13.** The product's risk model (`docs/RISK.md`) uses monotone gradient-boosted trees and is built. The lab's D13 (monotone trees with TreeSHAP and Mondrian conformal control) is "adopted, not built." These are different artefacts with the same family name; the ledger does not reconcile them.
- **Layers and the 40% figure.** Founder's "strip away layers" question; the 40% layer removal is from Gromov et al. (QA evidence, not judgement). The lab's answer is "only in the compression phase." Recorded as adopted, not built.
- **Atlas 2 hot-path model.** Atlas 2 assumes a 27B on the hot path; the team's INTELLIGENCE_MAP says it is not a 27B model on the hot path. Disagreement recorded.
- **Injection classifier metrics.** Pooled recall 62.0% at 2.0% false alarms (AUC 0.941) against lab recall 56.6% at 5.2% false alarms (AUC 0.750). Both are the shipped model; the first is pooled and the second is technique-held-out. Not a contradiction, but the headline figure can be misquoted if the condition is dropped.
- **Haiku 5.5 as a screen versus as a blueprint writer.** The screen run recorded HTTP 403 for Haiku 5.5 from the build machine, while the blueprint writer "Claude Haiku" and the Track B overseer both name Haiku. Environment-dependent.
- **Judge escalation cap.** The repo's judge examines at most 15% of actions. ChatGPT: "should not constrain our capability research before we know how often deep reasoning is necessary." Recorded as open.
- **Learned ranker versus point forecast.** The learned draft ranking beat the point forecast on the first study (96.4% against 89.1%, a 2.1% reduction) and was "missed the improvement criterion" on the holdout (savings 0.007, interval includes zero). The ledger records both; the holdout governs.

---

## 10. Timeline

Oldest first. Dates are as the ledger gives them.

- **2026-10-28 03:08.** Founder rules hosted APIs only; providers named (Jev, OpenAI, Liquid AI, OpenRouter, DashScope/Qwen).
- **2026-10-29 00:29 and 00:38.** Founder asks whether the harness is deterministic or also AI agents or Jev-like classifiers; decision APIs answer in 200 to 300 ms.
- **2026-10-31 23:12 and 23:32.** Founder asks where intelligence can be infused into a deterministic system, and proposes a web-research decision API for niche live data.
- **2026-11-01 06:06 and 09:21.** Founder asks whether ML helps the detonation camp; concludes "we would need ML at this point" (dropped for now). Same day, the hybrid graph idea.
- **2026-11-06 04:06 to 05:38.** Founder asks for frontier models, with a cost and ranking bar; "stupid testing with stupid models" rejected. Jev classifier idea for screening and the disk bucket (05:04, 05:38, 06:19).
- **2026-11-10 22:59 and 23:11.** Weight-space programming request. Founder asks the team to stop using GPT-OSS 20B and Llama Guard 12B.
- **2026-11-12 (cited date).** Mandate review verification: 48-tree prototype, 18% lower error on draft evaluations; synthetic market inputs halve the error (`docs/PRODUCT-ACCEPTANCE.md`).
- **2026-11-13 23:34.** "Finish every component apart from the ML model"; weight-space one-shot via Fable proposed.
- **2026-11-14 02:25, 09:02, 12:51.** Founder asks "do we really need a machine learning model?", raises portfolio-safety policies, and clarifies Jev as the TypeSafe decision model.
- **2026-11-15 20:39 and 21:55.** Seven-layer paradigm; right-spirit judge; decision-adapter site narrative (1.09 million trades); swarm risk model must be more sophisticated.
- **2026-11-16 00:45 and 01:04.** Jev cited as the field-changing example; "System One for financial intelligence for agents" named; the three questions (authorisation, risk acceptability, purpose).
- **2026-11-16 02:23, 03:16, 19:25, 20:05.** Site copy and decision adapter "more robust"; swarm model "self-trained on millions of samples"; System One as "a different species"; research brief; "calibrated reference to what purpose this serves... is our game."
- **2026-11-17.** Judgement model built; "judgement model stays out of system D" (`docs/vision/JOURNAL.md` Entry 3). `docs/vision/PRODUCT-SPEC.md` 6.1 to 6.4 written around this date. Baseline 0.97 in distribution, 0.63 shifted; typed model 0.998 on 200 orders.
- **2026-11-18 20:48 to 23:04.** Founder asks what moat remains if the model is dismantled; Jev 1.14 for post-training; GPU access via the Codex bridge set up; research on System One begins.
- **2026-11-19 01:09 to 03:26.** "Which kind of model" question; minimum post-training question; deep-research request; the ChatGPT master plan (02:32) with the founder's edit (DeepSeek, Jev); Track B teachers and a Haiku overseer (03:15); DynaGuard raised (03:26). Scouts 01 to 05 report. `docs/vision/lab/DECISIONS.md` D5 and D10 (provisional cascade) dated 2026-11-19. `docs/vision/SYSTEM-ONE.md` section 5 (six levels) dated 2026-11-19.
- **2026-11-20.** Atlas review (`research/system_one/ATLAS_REVIEW.md`). Lab decisions D11, D12, D13, D17, D19 dated 2026-11-20. G1 reader results. Founder asks for branch plans (01:20).
- **2026-11-21 03:26 to 06:15.** "Are we overcomplicating this?" (03:26); policy as gate or adapter (03:26); 300 to 500 situations (03:38); the atlas chat one component at a time (05:35); System One as the nuance a manager sees (05:35); the feedback loop (05:46); blind audit accepted and no GNN needed (06:15). `ATLAS_TO_PRODUCT.md`, `INTELLIGENCE_MAP.md`, `ORDERGUARD_SHAPE.md`, `SYSTEM_ONE_USE_CASES.md` written. "We are not talking about strategy here" (06:15).
- **2026-11-23 02:48.** Minimal strong engineering; two 9B tracks; "We don't need the whole 27B." Track A and B designs (`S1_SPEC_FROZEN.md`); `MINIMAL_PATH.md` written.
- **2026-11-23 03:15 and 03:26.** Track B teachers and overseer; DynaGuard options. 06:30: DynaGuard understanding asked again.
- **2026-11-23 08:14.** Training should be continuous, not one-off.
- **2026-11-23 09:11.** Problem-first direction and the "If every model is already being able to solve it" argument; three-layer moat; drift must be measured. `PROBLEM_FIRST.md` written. Pasted note d6f0.
- **2026-11-23 (lab logs).** Stage 0 and 1 measured (book v0 baseline 67.1 balance, 98.0 catch, 63.8 false hold; Track A flat on finance). Change of direction: "training past Stage 1 is paused." `CODEX_RUNBOOK.md` "STOP HERE ON TRAINING." `S1_PLAN_V2.md` adopts Qwen3.8-27B with a decision rule. DynaGuard measured (untrained 9B 84.0 F1 against DynaGuard-8B 76.6); decision not to build Tracks A and B on DynaGuard.
- **2026-11-26.** Steward proposes T47, the kNN novelty audit.
- **2026-12-03 (`SOURCE_OF_TRUTH.md`, `S1_DECISION.md` draft).** Source of truth named. Draft decision: a small local reviewer as System One's job, bookkeeping left to code. "What we have not shown yet": whether a small model reviews as well as a frontier model. Frontier reviewers' results recorded (GPT 47 of 49; Opus 17 of 27; DeepSeek 38 of 55). Founder (21:22): intent along a stable axis.
- **2026-12-04.** `docs/components/MAP.md` ("One decider serves every part"); `docs/components/proof/IDEAS.md` (code alone not enough; decision models judge what words cannot); `research/system_one/STATUS_LIVE.md` (L4 independent reviewer); `docs/components/memory/NOTES.md` (learned memory managers unproven).
- **2026-12-06 01:05.** Founder: a second model re-checking is "a re-verifier, not a drift algorithm." The 6 December critique asks for a group-over-time view of drift.

---
