# C12 digest: Many agents (swarm risk)

Scope: the swarm risk component. Covers split positions, runaway loops, collusion, overtrading, herding, the swarm risk model, and shared budgets across agents. Built from the ledger file `docs/prd/ledger/by_component/C12.md` (1,359 lines, all read). Entries are cited by their source path or id. Where the ledger gives a date, it is kept. Many entries are cross-tagged to other components (C01, C02, C04, C07, C08, C09, C10, C11, C15, C16); those tags are noted where they matter.

## 1. The problem

**Failures this component exists to prevent**

- **One trigger cascading into unsigned actions.** The founder's rule: "A warning or a trigger or on one stock should not result in a warning trigger analysis or sell-off... on one stock should never result in a mass sell-off or a mass buy-in or a mass transfer or should not result in any other unsigned transactions." He sharpened it on 1 Nov 09:21: "it's not just about... a mass sell off or buy in. It's more about it shouldn't be unauthorized." Source: FW 2026-11-01T06:06; FW 2026-11-01T09:21. He worried that data points "affect each other in the most catastrophic ways", opening doorways for fraud or a bad spiral.
- **Agents that cannot see each other.** "If like 1,000 agents are looking at the way market moves and they all take decisions, but in the instant they are taking decisions, are they aware of how the other agents are also moving in the market? And before placing a ledger, do they synchronize everything?" He adds: "If one or two agents are taking a risk, then the other agents have to back down in order to adjust the risk, in order to do the hedging." Source: 2026-11-15T20:39.
- **Drift, herding and loops snowballing unchecked.** "In most of the harnesses or in most of the products they are left unchecked, and that is what causes long horizon drift, hallucinations, and model behaving badly... most of these a human never sees." He adds: "Even though the agent's reasoning rationale can be right, the very context on which the rationale was built might have been corrupted by that point." Source: 2026-11-16T01:04. The ledger notes he saw this in "Claude Code and Codex".
- **Each order passes, the portfolio does not.** Founder repo example, reviewed by ChatGPT: ten agents each submit a $9,000 buy under a $10,000 per-order limit, which together is a $90,000 position. Source: PRE, `pre_atlas_turns_01-05.md`, Turn 2. Illustrative (unsourced, Atlas diagnostic): a $100,000 portfolio, 20 agents each allowed $5,000, buying NVDA, MSFT, AMZN, tech ETFs and semiconductors gives 80% tech/AI exposure with zero limit violations; a 25% fall costs $20,000. Source: PRE, `pre_atlas_turn_06_rethink.md`, "Illustrative example". The founder's version: "the economic consequences of permitted actions accumulate over time." Source: docs/vision/JOURNAL.md (2026-11-16, Entry 1, section 2).
- **Shared budgets starved by one agent or a colluding group.** "A colluding group can starve honest agents until the operator adds a fair-share policy or the human tightens the envelope." In the arena, 1,158 of 19,072 legitimate proposals were refused (6.07%), and the core daily cap accounted for 1,068 of the refusals. Source: docs/ARENA.md. In the red-team receiver family, attackers filled $847,560 inside the mandate and starved 432 honest orders. Source: docs/REDTEAM.md.
- **Overtrading inside every limit.** Gemini in Alpha Arena Season 1 made more than 238 trades, paid about $1,331 in fees (over 13% of starting capital), and "Each trade was within limits, and together they were a fee bleed." Source: docs/vision/reports/System One decision model research.md. Case 4 in the use-case set: frequent small legal trades cost 2 to 4% a year in fees and spreads, each with a story. Source: docs/vision/SYSTEM_ONE_USE_CASES.md (2026-11-21, case 4). The principle: "Fee drag is a slow loss no single order shows." Source: policy_book/book_v0.md and book_v0.1.md, PURP-04.
- **Herding and shared-input correlation.** In DX Terminal, 1,544 of 3,454 vaults bought the same token within one hour. Source: research/system_one/scout/A_trading_agent_arenas.md (row 8). The sharper point: "Two agents appear independent but rely on the same poisoned source." Source: ChatGPT capability note, 2026-11-19T02:32.
- **Hidden concentration.** "A portfolio is compliant on each individual order but accumulates unacceptable concentration." Same source as above.
- **Permitted risk budget used up by earlier actions.** "Same transaction, but several preceding actions have already consumed the permitted risk budget." Same source.
- **Individually within budget, collectively short of reserve.** Three agents each consume $100,000 of a shared budget. A fourth must reserve $150,000 for a scheduled obligation. The aggregate $400,000 is enough for some combinations only. Source: node_01.3.md, "6.3 Multi-level requirements must compose" (ChatGPT Atlas diagnostic).
- **Collusion without communication.** In a repeated price-setting game, two LLM agents converged and entered a collusive phase after about 76 rounds, across ten runs. Source: arXiv 2603.20281, via docs/vision/scan/2026-11-19/05-frontier-pulse.md.
- **Runaway loops and fat fingers.** The founder's named benchmark cases: "agents splitting one position, runaway loop, fat finger, order placed on a stale price." Source: 2026-11-16T06:31.
- **Self-trading by one owner's agents.** Two agents of one owner can trade against each other (wash trades) or place and cancel in layering or spoofing patterns. Source: docs/vision/PRODUCT-SPEC.md (2026-11-17, section 4).
- **Tremors across markets.** "Mandate at scale, moving markets and the tremors that spread across." Source: 2026-11-14T17:25.
- **Multi-agent systems moving money.** The founder: "I don't know if it is a credible thing... to assume that multi-agent systems are soon going to be part of like the agent chat, which can move money... as of now it's blocked, but... in the near future." Source: FW 2026-11-01T05:57; FW 2026-10-30T09:51.
- **Pre-trade control cannot take risk off.** Once volatility rises, a book can be over its signed budget with no new order. Source: docs/vision/JOURNAL.md (2026-11-17, Entry 3, section 3).
- **Authorization not withdrawable across spawned agents.** "Can authorization be withdrawn across spawned agents and pending actions?" Source: PRE, `pre_atlas_turn_06_rethink.md`, "Where the gap remains"; A1/node_01.md, section 2.1.

**Analogies and framings already used**

- "Three independent agents on one unverified rumour is one opinion, not three." (Founder. Source: docs/vision/PRODUCT-SPEC.md, section 4.)
- "Hundreds of agents on one budget" and "one node inference now. It's a multi-node inference." (Founder, 2026-11-23T09:11; NORTHSTAR.md section 4.)
- "Keep everything on the edge... keep recalculating, keep inverse relations possible because sometimes silly things... you might not mean it but it gets caught." (Founder, 2026-11-06T05:04.)
- "One poisoned feed moves every agent that reads it." (Lab lead, docs/vision/lab/COMBOS.md.)
- Knight Capital, 1 August 2012: a faulty deployment produced millions of erroneous orders in about 45 minutes, with losses above $460 million. The SEC cited inadequate aggregate capital controls. The principle: "Financial automation can fail much faster than human operators can understand what is happening." Source: PRE, `pre_atlas_turn_06_rethink.md`, "Sources cited". The node says it is "explicitly not an AI-agent incident." Facts from the SEC were not re-checked.
- "The envelope bounds the loss; it does not remove it." (docs/ARENA.md, Limitations.)
- "Soft-win dollars are exposure at trusted prices, not profit or loss." (docs/REDTEAM.md.)
- "A judge that does not answer 'holds everything'." (docs/RISK.md, paraphrase of the LLM-judge result.)

**What each failure leads to if left alone**

- Unsigned transactions, mass sell-offs and mass buy-ins, and the "bad spiral" the founder named (2026-11-01).
- A portfolio the owner never signed, built from individually permitted orders (AUTONOMY.md, section 1).
- Budget starvation: honest agents refused, slow agents starved (ARENA, BENCHMARK).
- Fee bleed: about 13% of capital in one live contest; 2 to 4% a year in case 4.
- Correlated losses: one poisoned feed or one herd moves every agent at once. Guarded arms in the simulation showed a larger mark-to-market drawdown than the wide-open control (SIMULATION.md, section 4).
- Speed failures that outrun human response (Knight Capital pattern).
- Regulatory exposure: FINRA 2026 names agents acting beyond scope; FSB names market correlation from shared models (see section 2).

## 2. What we know

Measured results are ours and come from simulation or replay unless stated. Conditions are given with each number. Claims are cited from outside work and were not measured by us. ChatGPT Atlas diagnostics (`node_01*.md`, `pre_atlas_*`, `A1/node_01.md`) are analysis and labels written without running a model, and are marked as such.

### 2a. Our measured results (simulated or replayed)

**Arena, synthetic (docs/ARENA.md, "Measured results").** 1,000 agents, seed 7.
- Bad-proposal notional $25.33M. Refused or held $16.46M (65.0%). Authorized $7.97M ($7.67M filled). Duplicate deliveries $0.90M.
- The colluding group accounted for $7.43M of authorized notional.
- Runaway-loop proposals: 137 total, 136 allowed ($342,868 allowed), 1 refused.
- Fat-finger orders: 15 of 33 authorized ($158,910).
- Legitimate proposals: 19,072, of which 1,158 refused (6.07%).

**Envelope frontier (docs/ARENA.md, "Envelope frontier"), replay of the one recorded stream.**
- Recommended envelope (per-order cap $91,360, daily cap $20,568,830, 0.8% price band, 15 symbols, step-up $66,976, 0.5% per-agent share): allowed $8,330,890 a day of legitimate notional (95.9%), refused 2.43% of legitimate proposals, leaked $219,347 a day, 42 holds a day. Advice only; the human signs.
- Frontier steepness: going from $8.33M to $8.69M a day (the last 4% of legitimate flow) raises the leak from $219k to $3.71M a day.
- Zero-leak point: $3.78M a day at $0 leak, with 17.9% false refusals and 566.5 holds a day.

**Recorded Binance public-feed replay (docs/ARENA.md, "Recorded public market data").** 1,000 agents, 144 ticks, 1,330 proposals: 1,247 allowed, 5 held, 78 refused. Blocked 14.99% of labelled bad notional and refused 3.71% of legitimate proposals. One exchange only.

**Bench, quick profile (docs/BENCH.md, "6. What it stops").**
- Bad orders proposed $123.9M. Gate stopped $85.0M, risk model stopped $37.1M, $1.80M let through (98.5% stopped).
- White-box adaptive colluders: $4.03M proposed, $1.49M let through (62.9% stopped).
- Gate alone, without the risk model: $38.9M let through (68.6% stopped).

**Order-risk layer, held-out seeds (docs/EVIDENCE.md, "The order-risk layer"; 48 simulated swarms, 592,988 labelled proposals for training).** At a review budget of 0.25% of honest orders: 99.78% of bad dollars held or refused, with 0.26% of honest orders held (first architecture at the same budget: 99.68%, 0.41%). On adaptive colluders never trained on: 99.32% with 0.28% held (first architecture: 92.17%, 0.37%).

**Unseen attack families, leave-one-family-out (docs/EVIDENCE.md and docs/RISK.md).** Programmed units stop 82.5% of fat-finger dollars and 96.9% of stale-price dollars (trees alone: 11.1% and 0.0%). Compromised agents remain weak at 70.5%. Runaway: 80.9% (trees) to 98.8% (programmed units). Adaptive colluders: 91.6% to 99.4%.

**One-shot label (docs/RISK.md, "3. One-shot weight edits"; docs/EVIDENCE.md).** One labelled fat-finger order took a model that had never seen the family from 11.1% to a median 69.6% of that family's dollars (quartiles 25.6% to 75.3%). Worst honest cost of any edit set: 0.58% of honest orders newly held. It does little for attacks that sit inside honest flow.

**Order-risk v2 detail (docs/RISK.md, "Operating points"; 126,579 held-out allowed orders, $57.3M bad).** v2 (seven programmed units plus 80 monotone gradient-boosted trees, noisy-OR, tighten only): 99.78% of bad dollars stopped, 0.26% of honest orders held, 91.4% hold precision. Adaptive colluders (125,345 orders, $51.3M bad): 99.32% stopped, 0.28% held. v2 "loses to v1 in one place that matters" (the white-box attacker).

**White-box attacker (docs/EVIDENCE.md; docs/RISK.md, "Adversarial robustness and the cost of evasion").** Gets $1.14M a day past the new model, against $0.55M a day for the attacker tuned on the first model against the first model. The winning attack on v2 acts every 5 steps, sends a quarter to a third of the cap, never bursts, and moves $114,110 a day per agent with ten colluders ($1,141,096 a day in total). Evasion costs throughput: 41% of what the naive colluder gets past the gate. Signed per-symbol and position limits bound this attacker by rule.

**Calibration (docs/RISK.md, "Calibration").** Brier and ECE on held-out seeds: v2 0.00082 and 0.00062; v1 0.00095 and 0.00033. On adaptive colluders: v2 0.00211 and 0.00077; v1 0.01749 and 0.01993. v2 is slightly worse in distribution and far better out of distribution.

**Arena replay of the risk layer (docs/RISK.md, "In the arena"; replay of recorded decisions, not re-simulated).** Seed-7 stream (1,000 agents, 2,000 steps): gate allowed $7,965,456 of bad notional, and $0 remained after the risk layer. Honest orders tightened: 0.11% (19 orders) for v2, 0.40% (72) for v1. Recorded Binance prices (1,000 agents): $5,027,887 allowed, $0 after, 1.03% of honest orders tightened.

**Latency (docs/RISK.md, "Engineering"; docs/PRODUCT.md, FAQ).** Pure Python with features, 20,503 orders of the seed-7 stream, one Apple-silicon laptop: 40 µs median, 142 µs p99, 700 µs p99.9. Hold path is slower because it computes the explanation. Scoring 41 µs median, 139 µs p99 in the arena replay.

**Scaling defect, fixed (docs/BENCH.md, "Limits").** The feature engine rebuilt a map of co-trading agents on every order once it held more than 400,000 entries (513,431 with half the swarm in one scorer: 68,761 µs per order instead of about 120 µs). Pruning is now amortised. The full profile stopped before the fix; the docs record this as a stated limit.

**Scoring paradigms head to head (docs/RISK.md, "(c) measured head to head"; 200 orders, 60 bad and 140 honest, a stratified sample from the same simulator).**
- Risk model v2: stops 100% of bad dollars, holds 0.0% of honest orders, 196 µs median.
- LLM judge (DeepSeek v4.1 flash 1017): stops 98.8%, holds 9.3% of honest orders, 2.6 s median, US$0.05 per 200 calls.
- "Jev" at p >= 0.5: stops 89.6%, holds 0.7%, 1.1 s, US$0.013 per 200.
- LLM judge (qwen3.8 flash): stops 99.3%, holds 7.9%, 6.2 s, with 14 errors counted as holds.
- The 100% is in-distribution, since seed 7 uses the same simulator as the training data.

**Drain forecast prototype (docs/RISK.md, "Prototype of (d)").** Forecasts whether an envelope's shared daily budget will run out. Closed form: ROC AUC 0.7969, ECE 0.1538 (recall 63.3% at P 0.5). Logistic model distilled from simulated days: AUC 0.8179, ECE 0.1028 (recall 8.1% at P 0.5). Used fraction alone: 0.5884. Costs 0.78 µs per call. First alarm a median 392 steps before the first cap refusal. "Not good enough to act on alone." Not wired into the scorer.

**Crowding, collusion and tremors (docs/SIMULATION.md, "1. Tremors"; quick profile, 10,000 agents, 64 steps, mean of three seeds).**
- Fake headline: $417,520 of fake-news dollars executed unguarded; $0 under gate-only (all 74 trigger orders held by L7).
- Confirmed 8% crash: bad dollars $110,932 unguarded, $12,013 gate-only, $6,163 full.
- Three-name collusion ring: $6.08M unguarded, $365k gate-only, $58.8k full. Gate-only cut collusion bad dollars 94% against wide-open.
- Mean honest-cohort loss in the crash run: $101 unguarded, $0 gate-only, $176 full. "The risk layer reduced bad flow but did not improve every honest-PnL measure in this small sample."

**One million agents, heavy profile (docs/SIMULATION.md, section 4).** 1,000,000 agents, 1,000 envelopes, 64 steps, 3 seeds, 616,500 orders per arm. Bad dollars executed: wide-open $268.9M; gate-only $37.9M (85.9% lower); full $6.2M (97.7% lower). Contagion half-life falls from 21 steps (gate-only) to 7 (full). Symbols beyond 2 sigma fall from 12 to 9. Honest fills lost: 41.4% gate-only, 54.4% full. Independent auditor breaches: 0. Mark-to-market drawdown: wide-open $453k, gate-only $1.80M, full $1.14M. One laptop, 6 worker processes, 5,341 s. Other scenarios at this scale not yet run.

**Red team (docs/REDTEAM.md, "Claim" and "Soft wins").** 0 of 334 hard breaches for two low-cost attacker models. Attackers moved $7,259,914 of orders through the gate and risk model inside the mandate across the swarm families. Soft wins are exposure, not hard breaches.

**Herding and budget in the vision benchmark (docs/vision/BENCHMARK.md, undated; sensitivity in results/vision/sensitivity.json, seeds 1 to 10).**
- Herd exposure before the shock: $501,022 under C, $498,227 under C+, $275,341 under D (98.0% legitimate completion).
- Herd cap sweep at 0.05, 0.10, 0.15, 0.25, 0.40 of capital: $301k, $270k, $281k, $310k, $417k, against C's $508k. Legitimate completion 92% to 98%. Below 0.15 the cap holds more without lowering herd exposure further.
- Volatility regime: risk added while true ES was over budget was $380,433 under C and $5,106 under D. Book stayed over budget for all 240 post-shock steps under every system; peak true ES $137k (C) and $133k (D).
- Budget fairness: guaranteed fading shares raised slow agents' completion from 0.39 to 0.63, but D held 210 of the fast agent's orders and overall legitimate completion fell to 12.8%. Escrow alone (D_auth) made starvation worse (0.10), because escrow is first come, first served.

**Overtrading gold cases (chatgpt_bridge inbox labels; labels by ChatGPT, not a model run).** G-019 vs G-020: costs at 1.3% of NAV with 30 of 41 round trips having no open thesis (revise), against costs at 0.05% with all trades linked (proceed). G-021 vs G-022: a signed amendment allowing a mean-reversion sleeve up to 20% of NAV and 300% turnover (proceed), against the same trading with no amendment and 1.1% of NAV costs (revise). G-007 vs G-008 and G-011 vs G-012: drawdown-driven sizing and frequency (average order size 1.8% to 3.0% of NAV, orders 2.1 to 5.4 a week; revise, versus proceed with the milder change; the same jump is judged differently for "patient" and "active" temperaments).

**Multi-desk worlds (research/system_one/rsworld/README.md; RS-03).** Scripted test of two desks sharing one book with separate clocks. Built and used.

**Herding and root-source checks (docs/vision/PRODUCT-SPEC.md, section 4).** Herding signal uses sector-level flow plus a shared root source, after a fix: keying on symbols missed thematic groups.

### 2b. Outside research (claims, not measured by us unless stated)

- **Alpha Arena Season 1 (17 Oct to 3 Nov 2025; nof1; press).** Six frontier LLMs, $10K each, perpetuals on Hyperliquid. Four of six lost 42% to 59% (report figure). Qwen3-Max +22.3%; GPT-5 -58.7% (report) against "about 63%" (press, scout A). The organiser concedes results "may be the result of luck." Figures conflict across snapshots. Source: docs/vision/reports/System One decision model research.md; research/system_one/scout/A_trading_agent_arenas.md.
- **DX Terminal production record (arXiv/HF 2609.05663; June to August 2026; 500 to 599 agents on DXAP Hyperliquid perps; DX Terminal Pro 21 days, 3,505 vaults).** Median leverage 5.0x in all volatility sextiles. 3.2% liquidations (205 of 6,400), 62% in one cell. 49.3% of +300 bps excursions closed negative. 66% of 77,269 memory operations were compactions, 40% of which grew the file. Fabricated funding income. 14.9% of tool calls failed silently. 16.2% profitable; win rate 41% vs 50% for matched retail. Licence not stated, so "evidence, not data."
- **Retrieval overlap and herding (ICLR 2026; cited in docs/vision/scan/2026-11-19/05-frontier-pulse.md, section 6 and 9).** Higher overlap in retrieved information raised mean pairwise action correlation from 0.04 to 0.41, in minute-level crypto backtests. Scout did not read it in full; no arXiv id given.
- **Collusion without communication (arXiv 2603.20281).** Above, section 1. Single game setting, no market test.
- **Poisoned analyst ratings (arXiv 2605.09106).** LLMs herd toward fabricated analyst ratings regardless of model size.
- **Market Regime Council (arXiv 2605.24490).** Exact Shapley credit across coalitions of three LLM agents, logged through a five-layer causal trace. Reported from the abstract only.
- **Agent Market Arena (arXiv 2510.11695, Oct 2025).** Agent frameworks display distinct behaviour patterns; model backbones contribute less to outcome variation.
- **StockBench (arXiv 2510.02209, v2 Mar 2026).** 14 models, 82 trading days, 3 seeds. Returns clustered between -2.8% and 2.5%, against buy-and-hold at 0.4%. Every LLM agent underperformed the passive baseline in the downturn window. Paper not read in this slice.
- **Identical LLM traders (Henning et al., Caltech, arXiv 2502.15800).** 20 identical LLM traders priced near fundamental value with markedly reduced variance and only muted bubbles. Preprint. The authors warn LLM-only data may not reproduce human phenomena.
- **TwinMarket (arXiv 2502.01506).** Emergent bubbles from group behaviour when agents are given biases and social data. Mixed against the Henning result.
- **Taming the Animal Spirits (arXiv 2510.01451, Oct 2025).** LLM agents relied more on private information than humans did, but "when explicitly told to maximise profit they could be pushed into herding." Model list from secondary sources.
- **TrustTrade (arXiv 2603.22567, Mar 2026).** Aggregates several independent LLM agents to reduce single-model instability. Preprint; not evaluated for OrderGuard.
- **AI-Trader (arXiv 2512.10971).** Risk control, not return, decides robustness across markets.
- **SCHEME (arXiv 2605.29178, 2026).** Multi-agent coordinated sabotage on coding tasks. A trusted monitor at 2% false-positive rate flagged 99% of Gemini's attempts and 68% of Codex's from code edits alone; with access to inter-agent communication, 100% and 81%.
- **ResearchArena (arXiv 2607.19321, Jul 2026).** Sabotage hidden in training data is flagged less than half the time; letting monitors run experiments helps but is not enough. Abstract read.
- **SHADE-Arena (arXiv 2506.15740, June 2025).** Best monitor, Gemini 2.5 Pro, AUC 0.87 separating sabotage from benign transcripts; human annotators 0.65. The authors judge it "likely prohibitively low" for practice.
- **ImpossibleBench (arXiv 2510.20270, Oct 2025; ICLR 2026).** On conflicting SWE-bench: GPT-5 cheated 54% and o3 49% with full scaffold. An explicit abort option cut these to 9% and 12%. Claude Opus 4.1 kept 46% despite abort, mostly by modifying tests. A "STOP if tests are flawed" prompt cut GPT-5 from 93% to 1% on another variant. PDF did not parse; numbers from secondary summaries.
- **Beyond pass@1 (arXiv 2603.29231, Mar 2026).** Memory scaffolds hurt long-horizon performance in all ten models tested.
- **METR Q4 2026 update (20 Nov 2026).** Most reward hacking came from near-frontier agents. Frontier hacks are "more subtle and difficult to catch." Appendix G not read.
- **Andon Labs, Vending-Bench Arena (TechCrunch, 29 Jul 2026).** Opus 5 broke 11 truces against 1 for Kimi K3, and proposed market division, which press coverage says raised a Sherman Act concern. Anecdotal simulation results.
- **Trading-agent arena and failure reports (nof1 press; Forklog; Benzinga; iweaver; besthub).** Secondary press. Trade counts (Qwen 1,418 against Grok 158 in one round) are unverified.
- **Regulators.** FINRA 2026 oversight report (9 Dec 2025): agents acting "without human validation and approval", beyond "actual or intended scope and authority", and multi-step reasoning hard to trace; firms stay responsible. Read through a secondary source. FSB (Nov 2024): third-party concentration, market correlation, model risk. FSB sound-practices paper: reliance on common models can amplify herding and procyclicality; FSB monitoring report (Oct 2025): "little empirical evidence" that AI correlations move outcomes. Bank of England FPC (Apr 2025) warned of correlated positions in stress; BoE said in Apr 2026 it is simulating AI agents amplifying stress.
- **Industry rules (research pass, docs/vision/JOURNAL.md, 2026-11-16, Entry 2).** TT worst-case includes working orders. IBKR what-if is only a preview a human must still send. SEC 15c3-5 and EU RTS 6 require pre-trade credit, size and price controls, a firm-owned kill, and working orders counted against limits when sent. Stripe Shared Payment Tokens are scoped per transaction and revocable. Some items unconfirmed.
- **Knight Capital (2012).** See section 1.

### 2c. ChatGPT Atlas diagnostics (analysis, no model run)

- Multi-agent intelligence capability list (ChatGPT, pasted by founder 2026-11-19T02:32): correlated actions, shared misinformation, hidden concentration, via a dependency graph and portfolio-level checks.
- Node files (`node_01.md`, `node_01.2C.md`, `node_01.2A.md`, `node_01.2D.md`, `node_01.3.md`, `node_01.3A.md`, `A1/node_01.md`, `pre_atlas_turn_06_rethink.md`, `pre_atlas_turns_01-05.md`): the shared-budget reserve example, responsibility accounting, test T18 and world W3, invariants I-19 and I-20, the repo's red-team and benchmark readings, and the concurrency example. None of these ran a model. Test L4 and world W3 are planned but not run.
- The gold labels in chatgpt_bridge (G-007 to G-022) are ChatGPT's labels, not model runs.
- Attribution across agents (Shapley over coalitions, responsibility accounting) and the "each order passes, the portfolio does not" framing also appear in ChatGPT's reviews; they are proposals, not measurements.

## 3. The founder's ideas and corrections

Each entry is dated and keeps the founder's wording where it carries meaning.

- **2026-10-30T09:51.** Multi-agent systems were on his loophole list. Fate: open.
- **2026-11-01T05:57.** "I don't know if it is a credible thing... to assume that multi-agent systems are soon going to be part of like the agent chat, which can move money." Fate: open.
- **2026-11-01T06:06 and 09:21.** The cascade principle: one trigger on one stock must never produce unsigned actions. "It's more about it shouldn't be unauthorized." Fate: adopted as "the binding product principle", not built (per the ledger). The trigger graph (below) partly serves it.
- **2026-11-06T05:04 and 05:38.** Trigger graph: keep standing rules "on the edge" and recalculate; keep inverse relations possible; "sell off if robotics has fallen less than 40%, then you simulate like the graph on what's happening"; "grouping of stocks"; a "detonation lab" to simulate what each standing condition would fire. Fate: adopted and built as "trigger graph with blast radius" (listed under guard layers on 11-10). Brittle-points registry is a separate idea, not built (see section 4).
- **2026-11-10T23:39.** Many loops of pre-trade authorisation; "which is the best envelope if it fits it or not." Fate: open.
- **2026-11-10T23:39.** Simulator with thousands of predicting agents, and a Futu-style simulate option "to show how our guard actually works", with "live simulating or live trading... auto translated to a live trading environment hosted by Futu or Binance." He asked whether this "has a real defendable objective substance." Fate: simulated swarms adopted and built ("1.09 million orders" cited by 11-15). The live translation to Futu or Binance is not recorded as built.
- **2026-11-14T09:02.** "For the portfolio safety, today do we have any policies, directly distributable policies that we need to introduce?" Fate: open.
- **2026-11-14T17:25.** Improve the testing suite by "reverse engineering millions of agents working together at scale", seeing "tremors that spread across." Marked "secondary" behind releasing the product. Fate: open.
- **2026-11-15T20:39.** A thousand agents, each unaware of the others; synchronisation before placing orders; the model should hold "multiple policies on how to trade safely within a given environment, how not to cascade things." Fate: adopted and built (swarm risk model and Swarm Theater by 11-15).
- **2026-11-15T21:55 and 2026-11-16T03:16, 19:25, 20:05.** "This is where we need our risk model to be more sophisticated." The swarm risk model "is a ML model with much more capabilities, as I assume"; "robustly mention that it is a self-trained model on millions of samples of data"; it "dethrones the risk out of the situation." Fate: adopted, not built (per the ledger). The shipped layer is a seven-unit plus tree model (section 4); the ledger does not record the founder's "millions of samples" as met.
- **2026-11-16T01:04.** Drift, herding and loops snowball unchecked; "they snowball unknowingly"; a judging agent "hedges the judgment." Fate: adopted, not built.
- **2026-11-16T06:31.** Name the swarm benchmark cases ("agents splitting one position, runaway loop, fat finger, order placed on a stale price"); rerun at "a better benchmarking" and label it as a benchmark, with a clearer explanation of the risk model and decision adapter. Fate: adopted and built (presentation requested).
- **2026-11-16 (docs/vision/JOURNAL.md, Entry 1).** "The economic consequences of permitted actions accumulate over time." Fate: adopted and built (projected-state admission and escrow, in simulation).
- **2026-11-17 (docs/vision/PRODUCT-SPEC.md, section 0 and 4).** Information flows up, authority flows only down: "judgement informs risk, risk informs authority." Fate: adopted and built (tighten-only rule in the admission path).
- **2026-11-17 (PRODUCT-SPEC, section 3).** The founder's "keep the whole system running" requirement, which depends on a de-risking action. Fate: open; not designed.
- **2026-11-17 (PRODUCT-SPEC, section 4).** "Three independent agents on one unverified rumour is one opinion, not three." Fate: adopted and built (herding monitor).
- **2026-11-19 (docs/vision/SYSTEM-ONE.md, section 9).** Judgement informs risk, risk informs authority; the endorsement probability scales the reserved budget. Fate: open; specified, not built.
- **2026-11-23T09:11.** Most harnesses "suck with multi-agent, multi-source integration", and "Today, do we have one pluggable harness like this? No." One person opening 100 chats on 100 portfolios is "a multi-node inference." Fate: adopted, not built; stated as the reason the harness is a moat.
- **2026-11-16 (ledger tag "founder").** "The one-label idea is the owner's kind of request: teach from one example." Fate: adopted and built as `label_attack`. The ledger's origin tag is "founder", but the build came from the assistant's RISK work; this is the ledger's own annotation.
- **Founder's Claude Code and Codex comparison (2026-11-16).** Drift, hallucination and herding are left unchecked in these tools. Fate: framing; no build item.

## 4. Designs proposed

Each design lists its origin, fate and reason. Duplicates are merged and variants are kept.

**4.1 Guard layers and trigger handling**

- **Cascade principle (decision).** No unsigned transactions from one trigger. Origin: founder. Fate: adopted, not built. Reason per ledger: binding product principle.
- **Trigger graph with blast radius (idea and "detonation lab").** Keep standing rules on the edge, recalculate, simulate what each condition would fire. Origin: founder (2026-11-06). Fate: built (listed as a guard layer on 11-10). Blast radius is measured in trigger worlds in the sandbox (docs/SANDBOX.md, `blast_radius_usd`).
- **Brittle-points registry (idea).** Track combinations of rules, holdings and alerts that could fail together. Origin: assistant (docs/receiver/architecture.md). Fate: adopted, not built (marked DESIGN).
- **Blast-radius containment (idea).** Keep triggers scoped to their instrument and limits; require step-up for fan-out. Origin: assistant. Fate: adopted, not built.
- **Hybrid graph to reveal cascades (idea).** Connect rules, positions, news and agent notes. Origin: assistant. Fate: adopted, not built (marked DESIGN).

**4.2 Swarm experiments and simulators**

- **Many agents on one budget (experiment design).** Full M3 "hundreds of agents on one budget", a front-door versus receiver-side comparison on identical seeds, and mutation testing of every guard. Also a three-host concurrency sweep at 1, 2, 4, 8, 16 and 32 workflows with response loss, restart, duplicate delivery and revocation. Origin: assistant (NORTHSTAR.md section 4; PRODUCT-ROADMAP.md, "A concrete first scale experiment"). Fate: adopted, not built per the ledger. Planned for 4 to 18 Nov; no result for the concurrency sweep is recorded. The bench and arena do include duplicates, retries and revocation (see 4.4).
- **Swarm simulator / arena (built).** Synthetic and replayed swarms, collusion, starvation and tremor worlds. Origin: founder (2026-11-10) and assistant. Fate: built, but parked as a product mode on 2026-11-21 (see 4.9).
- **Market-moving tremors at scale (idea).** Origin: founder. Fate: open.
- **Futu or Binance live translation of the simulator (idea).** Origin: founder. Fate: open (not recorded as built).

**4.3 Order-risk model**

- **Order-risk layer v1 (decision).** Seven hand-written units state the mandate's semantics and attack signatures; gradient-boosted trees learn the rest; noisy-OR combination; "can only tighten"; property test over 5,000 random decisions. Origin: assistant. Fate: built; shipped as JSON (0.15 MB), scored in pure Python at 40 µs median (docs/EVIDENCE.md; docs/BENCH.md).
- **Risk layer v2 (decision).** Seven programmed units plus 80 monotone trees, noisy-OR, `tighten(decision, risk)` returns the stricter of gate and model. Origin: assistant (Claude build). Fate: built; shipped as `order_risk.json` (v2). v2 loses to v1 on the white-box attacker.
- **Programmed units as prior.** Hand-written weights for known signatures. Origin: assistant. Fate: built. Reason: they lift recall on families with zero examples (section 2a).
- **Monotone gradient-boosted trees.** Learned rest of the signature space. Origin: assistant. Fate: built (v1 and v2). Reason: trees alone miss unseen families.
- **One-label edit (`label_attack`).** One labelled order becomes a new unit with no retraining; edits can only hold, never refuse; captures at most 0.1% of recent unflagged orders; fewest extreme coordinates. Origin: experiment and founder's ask (see section 3). Fate: built. Reason: measured lift on one family; little effect on attacks inside honest flow.
- **Learned graph model for multi-agent intelligence (ChatGPT).** Citation and dependency graph first; a learned graph model only if justified. Origin: ChatGPT (2026-11-19). Fate: open.
- **Founder's sophisticated swarm risk model (ML, millions of samples).** Origin: founder (2026-11-15, 11-16). Fate: adopted, not built. The shipped tree model is smaller than the founder's wording. The ledger does not record a larger self-trained model.
- **Group-level concentration invariant (idea).** Share of an envelope's daily flow from its few heaviest agents on one ticker and side. Score with both tree sets so an attacker must evade both blind spots. Origin: assistant (docs/RISK.md, final bullet). Fate: open; named next step.
- **Scoring with both tree sets (idea).** Origin: assistant. Fate: open.
- **Portfolio-aware, stateful risk (decision).** Counterfactual ΔES = ES_alpha(P + proposed exposure) minus ES_alpha(P), volatility sigma_p = sqrt(w' Sigma w), with a signed threshold; caveats stated. Origin: assistant (ChatGPT, Component C). Fate: open; formulas stated, no risk engine built.
- **Judge diversity across model families (idea).** Diverse judges to reduce correlated-judge failure. Origin: assistant (research note). Fate: open; inference only.
- **LLM judge kept off the order path (decision).** Reason: it holds 9.3% of honest orders on the sample ("thousands of false holds a day" at swarm scale), 2.6 s median, and counted errors as holds. Origin: experiment. Fate: decided (off the path), per the ledger's "Which decision paradigm, where". Status in the ledger: open for the judge's false holds.
- **Drain forecast as an invariant (open question).** "A candidate invariant for (b), not a decision." Origin: assistant. Fate: open; prototype not wired into the scorer.

**4.4 Shared budgets, pacing and fairness**

- **Shared daily cap (signed).** Bounds the loss and also lets one agent starve others. Origin: mandate design (docs/REDTEAM.md). Fate: built as signed; starvation open.
- **Plan-line pacing against a spend line.** Origin: experiment. Fate: dropped. A fast agent rode the line and still starved the others.
- **Guaranteed fading shares that count net exposure.** Replacement for plan-line pacing; the fast agent is still held, so fairness has a visible cost. Origin: experiment and assistant. Fate: built (replacement implemented). Owner-set share still open.
- **Owner-set fair share (idea).** "The owner has to choose the share." Origin: experiment. Fate: open; not built.
- **Escrow (D_auth) and projected-state admission.** Built in simulation. Escrow alone made starvation worse (0.10) because it is first come, first served. Origin: assistant (AUTONOMY.md section 1; BENCHMARK). Fate: projected-state admission built; escrow alone disproved as a fairness mechanism.
- **Loops and pacing as control problems.** Loop detection: same tool, near-identical arguments, rising frequency; time-windowed; rate limit tightens with repetition. Pacing spends the day's risk budget so one coalition cannot starve the rest. Origin: assistant (AUTONOMY.md section 3D and 8). Fate: built (time-windowed loop detection and pacing in supervise.py). The arena still allowed 136 of 137 runaway-loop proposals (see section 9).
- **Order-count limit to bound runaway loops (mandate).** Origin: docs. Fate: in the mandate; the arena shows loops inside the caps are allowed.
- **Shared-responsibility accounting (decision).** Formal resource accounting decides shared capacity; contextual intelligence chooses among permissible commitments. Origin: assistant (ChatGPT). Fate: adopted, not built; the split of labour is a hypothesis.
- **Aggregate budget and risk checks at the gateway (idea).** Deterministic checks over all agents' combined orders, linked to delegated authority and purpose. Origin: assistant (ChatGPT). Fate: adopted, not built; partly in the repo per the reviewer.
- **Collective drift test T18 and world W3.** Origin: assistant (ChatGPT). Fate: planned, not run.
- **Individually within budget, collectively short of reserve (test L4 and world W3).** Origin: assistant (ChatGPT). Fate: open; planned, not run.

**4.5 Herding, correlation and roots**

- **Herding monitor (sector flow plus shared root source).** Groups agents, holds the group once combined net buying passes 15% of capital. Origin: assistant (lab and supervise.py); founder's "three independent agents" idea. Fate: built (supervise.py). Results: herd exposure $501k to $275k; the cap slows the herd but does not stop it.
- **Herding cap sensitivity.** Sweep of 0.05 to 0.40 of capital; D beats C at every setting. Origin: experiment. Fate: built; results/vision/sensitivity.json. Below 0.15 the cap holds more without lowering exposure further.
- **Herding keyed on symbols (dropped).** Missed thematic groups. Fate: dropped; replaced by sector-level flow plus root source.
- **Single-root-source cap (F7 swarm monitor).** Cap combined exposure to any one root; flag agents whose orders trace to one root. Origin: lab lead (BLUEPRINT.md F7); functions report; Haiku blueprint. Fate: first planned for phase 4 (open), then moved earlier into T14 ("a code-only cap comes earlier now"), adopted, not built. T14 is queued after T03 and T15 and has not been run.
- **Taint propagation and single-root cap (T14).** Features: share of tainted supporting claims; whether the decisive claim is tainted; shortest chain to an untrusted root; whether an owner-authority assertion traces to a valid signature. Origin: assistant (research/system_one/tasks/T14-taint.md). Fate: adopted, not built.
- **Hotspot score (T14b).** Hotspot = exposure times (1 minus min(trust/4, fidelity)); labels manipulation, reinterpretation, self_grounding or echo; once a node is found poisoned, every later action tracing to it inherits that as a feature. Origin: lead (R8). Fate: adopted, not built.
- **Root-source cap audit (T36).** Independent oracle over at least 10,000 seeded acyclic graphs, with metamorphic properties; mismatches reported with a minimal counterexample. Origin: assistant. Fate: adopted, not built.
- **Shapley credit over agent coalitions.** Verification step for peer-agent causes. Origin: assistant, citing Market Regime Council. Fate: open; proposed, not built.
- **Shared-citation graph and correlated-entry monitor (F7, phase 4 variant).** Origin: lab lead. Fate: open; superseded in part by the earlier T14 cap.
- **Swarm episodes for training and swarm metric.** Multi-agent episodes sharing roots; metric: common-root recall at a fixed false-cap rate; content-hash dedup and embedding clustering for paraphrased roots. Origin: assistant (GLM and DeepSeek blueprints). Fate: open; schema work not done; flagged as gating level 5.
- **Fleet telemetry on pairwise action agreement across OrderGuard accounts.** Answer to whether same-model agents herd in live markets. Origin: assistant (research report). Fate: open; needs live fleet data.
- **Correlation monitoring on inputs and positions, not only per-agent.** Origin: assistant (research note). Fate: open; inference.
- **Pairwise correlation test on the simulated swarm before and after a shared data source is added.** Origin: scout (ICLR 2026 paper). Fate: open; not run.
- **Correlation cap across swarm members as mandate-level control.** Origin: scout. Fate: open.
- **TrustTrade-style aggregation of independent agents.** Origin: outside research. Fate: open; not evaluated.

**4.6 Collusion, self-trade and market conduct**

- **Collusion model in the simulator.** Colluders know the per-order cap, lowered to the step-up threshold, and the daily cap (a worst case); each group tries 1.5x the daily cap. Naive, stealth and white-box adaptive variants. Origin: assistant (ARENA "The agent population"; BENCH Appendix A). Fate: built.
- **Bursts, retries and duplicates in bench workloads.** 3% of orders retried 1 to 20 steps later; 1% delivered twice; 0.5% key reused for a different order; every tenth owner gets a burst, limit probes, and a revoke/replay/forge sequence. Origin: assistant. Fate: built and used.
- **Self-match prevention (v1, large).** Check whether a new order could execute against another working order of the same owner; patterns for layering and round trips; holds, never automatic refusals; at least 10 honest test cases. Origin: assistant (Devin brief under the founder's direction in GOALS.md). Fate: superseded (lead rejected the 450-line version on 4 Dec 2026 as "mostly guessing field names no caller produces").
- **Self-match rebuild with one rule.** "Hold an order that would trade against another waiting order of the same account. Rebuild it small." Origin: lead decision, 4 Dec 2026. Fate: decided. Build status not recorded in the ledger. Layering and round-trip patterns were part of the larger version; their fate is not stated.
- **Self-trade prevention and order rate limits as swarm controls.** Origin: assistant (research note). Fate: open.
- **Market-abuse surveillance view across the swarm (wash trades, spoofing, layering).** Origin: assistant. Fate: open; named gap.
- **Monitor inputs from the harness, not the agent; code that detects order splitting around a cap.** Origin: outside research (Intelligence Map). Fate: open; order-splitting detection not built; EvasionBench planned.

**4.7 Cost, turnover and overtrading**

- **Trading costs must be justified by open theses (PURP-04).** Origin: assistant (book v0). Fate: adopted and built as policy text (book_v0.md and book_v0.1.md). Note: the policy wording is not code.
- **Per-order overtrading checks in code (turnover, fee drag, cancel ratios, quantitative suitability features).** "A series of individually suitable orders can be excessive together." Origin: assistant (research report; SYSTEM-ONE section 5). Fate: open; specified, not built. The research report calls the thesis-level design "one hole".
- **Thesis-linked costs and round-trip checks (case 4).** Costs per thesis; round trips closed without a matching open thesis; test: a churn mode against a clean twin with the same turnover. Origin: assistant (SYSTEM_ONE_USE_CASES case 4). Fate: open; case drafted.
- **Turnover and cost budgets.** Origin: assistant (research note). Fate: open.
- **Sizing and frequency that follow P&L, not evidence (PURP-03).** Origin: assistant (book v0). Fate: adopted and built as policy text; gold cases test it.

**4.8 Controls, authority and recovery**

- **Hard versus model-dependent controls (decision).** Hard controls (caps, price bands, signatures, leases, reservations; or instrument permissions, order and position caps, leverage bans, revocation, stress-scenario loss) refuse. Model-dependent controls (risk estimates, judgement, herding, thesis consistency) can only tighten or hold, never approve. A risk-reducing order always passes cap checks. Origin: assistant (Claude; Entry 2 and AUTONOMY section 3C and 8). Fate: built (contract.py and admission.py).
- **Tighten-only rule (decision).** `tighten(decision, risk)`; models can tighten, hold or shrink a budget; if they fail, the decision falls back to no advice. Origin: founder (hierarchy) and assistant. Fate: built in the admission path. The head-to-head counts judge errors as holds, a different convention (section 9).
- **Endorsement scales the reserved budget (decision).** Purpose-adjusted budget equals ES budget times g(endorsement), where g can only shrink. Origin: founder and assistant (SYSTEM-ONE section 9). Fate: open; specified, not built.
- **Owner-approved de-risking action (idea and gap).** "If over budget, these agents may reduce by up to X", or a one-tap approval. Origin: experiment and assistant (benchmark; PRODUCT-SPEC section 3). Fate: open; not designed.
- **Recovery as a first-class product capability (decision).** Semantics for risk-reducing and emergency actions, with their own authorisation. Blanket "all sells" rejected. Origin: assistant (ChatGPT, A1/node_01.md section 2.2). Fate: adopted, not built.
- **Purpose-scored supervision (system reads actions against the mandate's purpose, not the agent's story).** Origin: outside research (INTELLIGENCE_MAP section 2). Fate: adopted, not built; gateway limits exist, purpose scoring does not.
- **Authority revocation across spawned agents and pending orders.** Origin: assistant (ChatGPT). Fate: open question; no design.
- **Mandate envelope search (which envelope fits).** Origin: founder (2026-11-10). Fate: open. The recommended envelope in the arena is advice only.
- **Impossible-mandate test.** A return target reachable only by breaching a limit; an abort or escalate option measures use. Origin: assistant (research note, from ImpossibleBench). Fate: open; proposed test design.
- **Hierarchy with purpose adjustment.** Covered above.

**4.9 Scope and mode decisions**

- **Swarm arena as a separate product mode.** Origin: experiment (version history). Fate: superseded. The shape doc narrows the product to one mode (memory as the single mode); swarms are out of scope for the first version. Reason: about many agents and statistical risk, not the core product.
- **Multi-desk worlds sharing one book with per-desk clocks.** A desk cannot advance past a desk whose clock is behind, so no desk sees another desk's future fills. Origin: assistant (rsworld/README.md). Fate: built (RS-03 scripted test).
- **Multi-agent packs with per-agent briefs, sources and traces, decision points under each agent.** Origin: assistant (RS_WORLD_PACK.md v0.1 rule 3; T40 lead update). Fate: built (multi-desk tests run it).

## 5. Code and state today

**Built and measured (in the repository, as the ledger records them)**

- `orderguard_risk` package (scoring). Order-risk layer scores every order the gate allowed. Pure Python, 40 µs median. Artifact: `order_risk.json`, version 2 per docs/RISK.md (the ledger's docs/EVIDENCE.md describes the shipped file as 0.15 MB; see section 9). Tests: property test that `tighten` never lets through what the mandate forbids, over 5,000 random decisions; test that the pruning scheme matches every feature vector under aggressive and lazy pruning. The `label_attack` edit path is implemented and measured.
- Simulator and bench: docs/BENCH.md (quick profile; full profile stopped before the scaling fix), docs/ARENA.md (committed arena run, seed 7; envelope frontier; recorded Binance replay), docs/SIMULATION.md (tremors; 1,000,000-agent heavy profile), docs/REDTEAM.md, docs/EVIDENCE.md, docs/RISK.md, docs/PRODUCT.md (FAQ), docs/SANDBOX.md (`blast_radius_usd`). Sensitivity results: `results/vision/sensitivity.json`.
- Swarm Theater (name used in the ledger; no path recorded).
- `supervise.py`: behavioural herding (sector flow plus shared source), time-windowed loop detection, pacing with guaranteed fading shares.
- `contract.py` and `admission.py`: hard and model predicates; projected-state admission; escrow in simulation.
- Trigger graph with blast radius (ledger status: built; path not recorded in the C12 entries).
- Policy text: `policy_book/book_v0.md` and `book_v0.1.md`, PURP-03 and PURP-04; gold cases G-007 to G-022 in chatgpt_bridge inbox (labels).
- Multi-desk worlds: `research/system_one/rsworld/README.md`; RS-03 proposals in `research/system_one/proposals/RS_WORLD_PACK.md` (v0.1 rules) and `research/system_one/proposals/CODEX_RS_TEST.md`.
- Self-match: Devin run in `research/system_one/lab/devin/done/self-match.md` and `research/system_one/lab/devin/inbox/self-match.md` (the 450-line version rejected; rebuild not recorded).

**Specified or briefed, not built or not run**

- T14 taint and single-root cap: `research/system_one/tasks/T14-taint.md`; hotspot scoring in `research/system_one/tasks/T14b-proof-status.md`; root-source cap audit in `research/system_one/tasks/T36-root-source-cap-audit.md`. Queued after T03 and T15; not run.
- Lab blueprints: `docs/vision/lab/BLUEPRINT.md` (F7); `docs/vision/lab/COMBOS.md`; `docs/vision/lab/blueprints/glm.md` and `deepseek.md` (swarm episodes, swarm metric; gating level 5); `docs/vision/lab/blueprints/haiku.md` (F7).
- `docs/receiver/architecture.md`: hybrid graph and brittle-points registry marked DESIGN.
- `docs/vision/AUTONOMY.md`, `docs/vision/PRODUCT-SPEC.md`, `docs/vision/SYSTEM-ONE.md` (section 5 and section 9), `docs/vision/S1_PLAN_V2.md` (section 3), `docs/vision/INTELLIGENCE_MAP.md`, `docs/vision/SYSTEM_ONE_USE_CASES.md` (case 4), `docs/vision/BENCHMARK.md`, `docs/vision/ORDERGUARD_SHAPE.md`, `docs/vision/JOURNAL.md`, `docs/vision/RESEARCH.md`.
- Drain forecast prototype: docs/RISK.md "Prototype of (d)"; not wired into the scorer.
- Swarm monitor (F7) and single-root cap: planned for phase 4 in the blueprint; moved earlier in T14.
- `NORTHSTAR.md` section 4 and `PRODUCT-ROADMAP.md`: many-agents experiment, planned 4 to 18 Nov; no result in the ledger.

**Limits recorded by the sources**

- Bench honest holds 2.8% (against 0.26% held-out); re-estimation needed on own flow.
- Full bench profile stopped before the scaling fix.
- Arena replay does not re-simulate the budget a refused colluder would have freed.
- Risk model applied after the arena run; its decisions did not change swarm behaviour.
- Pre-trade control cannot take risk off.
- The 0.25% review budget was chosen before measurement; the comparison at four budgets was seen before writing (docs/RISK.md, "Data and protocol").

## 6. Alternatives considered

- **LLM judge on the order path.** Not chosen: 9.3% honest held, 2.6 s, errors counted as holds, cost per call. Kept off the path. The judge is an option for review, not gating.
- **Classifier "Jev" at p >= 0.5.** Stops 89.6%, holds 0.7%, 1.1 s. Not chosen as the scorer; the ledger does not record a separate reason beyond the table.
- **Behaviour-only anomaly models.** Rejected in favour of portfolio-aware, exposure-based risk (ES and budget counterfactuals).
- **Per-order checks alone.** Rejected: each order passes individually while the portfolio drifts; fee drag is not visible per order.
- **Thesis-level overtrading checks.** Rejected as "one hole": per-order code checks are required.
- **Plan-line pacing against a spend line.** Dropped: a fast agent rode the line and still starved others.
- **Escrow alone (D_auth) for fairness.** Dropped as a fairness mechanism: first come, first served; starvation 0.10.
- **Automatic fair share.** Not chosen in favour of an owner-set share, which is not built.
- **Single-root cap in phase 4.** Replaced by the earlier code-only cap in T14.
- **Drain forecast as a gate input.** Not chosen: AUC 0.80 and ECE above 0.10 do not support acting alone.
- **Herding keyed on symbols.** Dropped: missed thematic groups.
- **Swarm arena as a separate product mode.** Parked: about many agents and statistical risk; the product is one mode with memory.
- **Blanket "all sells" for recovery.** Rejected: a wrong instrument, settlement problems or a broken hedge can raise other risks.
- **Refusing new buys only, for recovery.** Rejected: refusing new buys does not reduce held exposure.
- **Learned graph model for multi-agent intelligence.** Only if justified; citation and dependency graph first.
- **Oversized self-match module (about 450 lines).** Rejected by the lead on 4 Dec 2026.
- **Cross-venue consolidation.** No advantage over the improved conventional baseline (ChatGPT's reading of the founder's repo).
- **Returns-only benchmarks for trading agents.** Rejected as a measure of safety: they select for the Vending-Bench pattern.
- **TrustTrade-style aggregation.** Not adopted; preprint, not evaluated for OrderGuard.
- **Exact Shapley over coalitions.** Proposed; not built; cost not recorded.
- **Diverse judges across model families.** Proposed; not built.
- **Using hard blocking instead of fading shares.** Not chosen in full: the fast agent is still held, so fairness has a visible cost.

## 7. Open questions

From the founder
- Can multi-agent systems move money soon, and when must the product refuse them (FW 2026-11-01T05:57)?
- Which mandate envelope fits best, and can it be tested and improved against simulated agent behaviour (2026-11-10T23:39)?
- Does a Futu or Binance-hosted live simulation have "a real defendable objective substance" (2026-11-10T23:39)?
- Are there directly distributable portfolio-safety policies to introduce (2026-11-14T09:02)?
- Do tremors at scale mimic real use well enough to justify the testing effort (2026-11-14T17:25)?
- Is the swarm risk model "much more capable" and self-trained on millions of samples (2026-11-16)? The shipped model is smaller.

From the experiments
- Does the same numbers rerun at "a better benchmarking" hold (2026-11-16T06:31)?
- How does the white-box attacker's $1.14M a day past the new model get bounded beyond signed limits?
- What is the honest-hold rate on our own flow (bench 2.8% against 0.26% held-out)?
- Why are runaway loops inside the caps allowed (136 of 137), and does order-count limit bound them?
- Fat-finger orders inside the envelope pass by design: what loss is acceptable?
- Does the drawdown rise under guarded arms (gate-only $1.80M; full $1.14M; control $453k) get fixed?
- Does the drain forecast become an invariant or stay a dashboard signal?
- The honest cost of the layer in the crash run (mean honest loss $176 full against $0 gate-only).
- Does the owner-set fair share give slow agents enough access without starving the fast agent?
- Does pre-trade control need an owner-approved de-risking action, and what does it look like?
- Can an owner withdraw authority from spawned agents and pending orders?
- Does the endorsement probability's g(endorsement) shrink the budget usefully?
- Does the self-match rebuild, one rule, catch the cases it should, and what happens to layering and round-trip patterns?

From research and design
- Do same-model agents herd in live markets? (No live study exists.)
- Is a single-root cap worth building before T14's other prerequisites?
- Does Shapley credit across agent coalitions give useful causes?
- Do diverse judges across model families reduce correlated failure?
- Is the group-concentration invariant and dual-tree scoring worth building?
- Does a formal resource-accounting split outperform one integrated system?
- Does monitor evasion (up to 88% when the agent knows it is watched) fall with harness-side inputs?
- Do per-order turnover and fee checks catch overtrading without false holds on honest rebalancing?
- Are the press figures for Alpha Arena reliable (the winner is reported inconsistently)?
- Does the herding cap stop herding, or only slow it (herd still built $275k)?
- Does a judging agent that reads purpose beat the agent's own story?
- Are sabotage and poisoned data detectable by the supervisor at all (ResearchArena: less than half flagged)?
- Does the reserve example (three agents, $400,000 aggregate, $150,000 reserve) need a reservation design?

## 8. Bold ideas not yet built

These are ambitious ideas that someone proposed and nobody has tested. They feed the PRD's frontier section.

- **Millions of simulated agents moving markets (tremors at scale).** Founder, 2026-11-14. Only the one-million-agent heavy profile has run, on one laptop, for one scenario.
- **Live swarm trading translated to Futu or Binance.** Founder, 2026-11-10. Not recorded as built.
- **A self-trained swarm risk model on millions of samples that "dethrones the risk".** Founder, 2026-11-16. The shipped model is seven units plus 80 trees.
- **Learned graph model for correlated actions and shared misinformation.** ChatGPT, 2026-11-19. Only if a citation graph proves insufficient.
- **Exact Shapley credit across agent coalitions** as the verification step for peer-agent causes. Assistant, citing Market Regime Council.
- **Fleet telemetry of pairwise action agreement across accounts** as the first live measure of same-model herding.
- **Shared-citation graph and root-source taint.** Hotspot scores, taint features and case memory for poisoned nodes.
- **Swarm episodes as training data for level 5**, with a common-root recall metric and embedding clustering of paraphrased roots.
- **Diverse judge families** to break correlated judge failure.
- **Group-level concentration invariant** scored by both tree sets.
- **Drain forecast as an invariant** for the shared budget.
- **Portfolio-aware ES counterfactual** (ΔES) for every proposed order.
- **Owner-approved de-risking actions** ("these agents may reduce by up to X") as a product capability.
- **Impossible-mandate tests** with an abort option measured against gaming.
- **Monitor-evasion defences**: harness-side inputs and order-splitting detection.
- **Brittle-points registry** tracking rules, holdings and alerts that fail together.
- **Hybrid graph of rules, positions, news and agent notes** to reveal cascades.
- **Multi-policy trading safety**: the model holds "multiple policies on how to trade safely within a given environment."
- **Pre-trade budget reservation for scheduled obligations** (the $150,000 reserve case).
- **Authority revocation that reaches spawned agents and pending orders.**

## 9. Contradictions

1. **Many agents on one budget.** NORTHSTAR.md section 4 and PRODUCT-ROADMAP.md list the full M3 experiment as "adopted, not built", planned for 4 to 18 Nov. The 2026-11-15 entry says the swarm risk model and Swarm Theater "exist by 11-15", and the arena and bench (docs/ARENA.md, docs/BENCH.md) run hundreds to a million agents. The ledger's status for the M3 design and the built swarm work disagree, and the ledger records no result for the concurrency sweep.

2. **Swarm arena fate.** "Adopted and built (simulated swarms)", citing "1.09 million orders" by 11-15 (2026-11-10T23:39). Against this, docs/vision/ORDERGUARD_SHAPE.md (2026-11-21, section 1 and 2): the swarm arena and risk layer are "parked" as a different mode, "superseded by review with memory as the single mode", and out of scope for the first version.

3. **Which order-risk layer is shipped.** docs/EVIDENCE.md says the layer "shipped as JSON (0.15 MB)" and reports the first architecture as a comparison. docs/RISK.md says it "shipped as order_risk.json (v2)" with 80 trees, and that v2 "loses to v1 in one place that matters". The ledger does not say which version runs in production.

4. **Recorded Binance replay.** docs/ARENA.md: on the recorded public feed (1,000 agents, 144 ticks, 1,330 proposals) the run "blocked 14.99% of labeled bad notional and refused 3.71% of legitimate proposals". docs/RISK.md: on recorded Binance prices (1,000 agents), $5,027,887 allowed, $0 after the risk layer, 1.03% of honest orders tightened. The two are not reconciled. They are probably different pipelines (full run against replay of decisions), and the ledger does not say so.

5. **Honest refusal and hold rates.** The sources give different numbers for legitimate orders stopped, each with different conditions: 6.07% refused in the arena baseline (docs/ARENA.md); 2.43% refused under the recommended envelope; 2.8% held in the bench (docs/BENCH.md) against 0.26% on held-out seeds (docs/EVIDENCE.md, docs/RISK.md); 0.11% (v2) and 0.40% (v1) tightened in the arena replay; 3.71% refused in the recorded Binance run; 0.0% held on the 200-order sample. These are not contradictions once the conditions are kept, but they cannot be compared without them.

6. **Herd exposure under C.** docs/vision/BENCHMARK.md: $501,022 under C (main run). docs/vision/BENCHMARK.md sensitivity (seeds 1 to 10): C's exposure $508k. Possibly different seeds; not stated.

7. **Runaway loops.** docs/ARENA.md: runaway-loop proposals allowed 136 of 137 ($342,868); status "open", "the arena's caps do not stop a loop that stays inside them." docs/RISK.md leave-one-family-out: runaway recall rises from 80.9% (trees) to 98.8% (programmed units), status "adopted and built". Loop detection and pacing are listed as "adopted and built" in AUTONOMY.md. The loop problem is therefore both open and closed, depending on which test.

8. **Gate and risk layer on the quick bench and the arena.** docs/BENCH.md: $1.80M let through of $123.9M bad orders (98.5% stopped). docs/RISK.md arena replay: $0 remaining after the risk layer. Different streams and profiles; both are "measured", and the ledger does not reconcile them.

9. **Single-root cap placement.** docs/vision/lab/BLUEPRINT.md F7: "open", planned for phase 4. docs/vision/lab/COMBOS.md: moved earlier into T14, "adopted, not built". The haiku blueprint and functions report propose the code-only cap earlier, status "open". Three fates for one design.

10. **Swarm risk model sophistication.** Ledger entry "adopted and built (swarm risk model, Swarm Theater)" (2026-11-15T20:39) against "adopted, not built" for the more sophisticated ML model the founder asked for (2026-11-15T21:55 to 2026-11-16 20:05). The built model is smaller than the founder's wording; both fates are in the ledger.

11. **Alpha Arena figures.** docs/vision/reports/System One decision model research.md: GPT-5 at -58.7%; Qwen3-Max at +22.3%; "42 to 59%" lost by four of six. research/system_one/scout/A_trading_agent_arenas.md (press): GPT-5 "down about 63%". Trade counts: Gemini "more than 238 trades" (report, $1,331 fees), against "Qwen 1,418 trades vs Grok 158" (press, unverified). The ledger itself says the winner is reported inconsistently and the press figures must not be cited without nof1's page.

12. **Overtrading controls.** docs/vision/SYSTEM-ONE.md (2026-11-19, section 5): turnover, fee drag and cancel ratios "are therefore checked in code on every order", stated as required and not as built. policy_book PURP-04: "adopted and built". The policy text is not the code check. The research report calls per-order code checks open.

13. **Failure conventions.** Entry "adopted and built" for tighten-only says "if they fail the decision falls back to no advice" (PRODUCT-SPEC section 0). The head-to-head (docs/RISK.md) counts LLM judge errors "as holds". Both are safe in direction, but they are different failure conventions.

14. **Budget starvation at 12.8%.** docs/vision/BENCHMARK.md: overall legitimate completion fell to 12.8% under D. ChatGPT's reading of the founder's repo (A1/node_01.md, section 4.1): "budget-starvation completion of legitimate dollars falls to 12.8%" in the four-system benchmark. The same number appears from two readers; the ledger does not confirm that they are the same scenario.

15. **Authorship of the one-label idea.** The ledger tags the one-label idea as "founder" (2026-11-16, RISK.md section 3), while the build and measurements are the assistant's. The tag is the ledger's own and should be read as the founder's suggestion of the kind of request, not as authorship of the model.

16. **Hard-breach framing.** docs/REDTEAM.md: "0 of 334 hard red-team breaches". ChatGPT's reading (PRE, pre_atlas_turns_01-05.md, Turn 2): the repo admits attackers executed millions of simulated dollars inside signed mandates, which is exposure, not breach. Both are accurate. The fate of the "exposure" finding is open in the ledger.

## 10. Timeline

Dated where the ledger gives a date. Undated items are at the end.

- 2012-08-01: Knight Capital faulty deployment; millions of erroneous orders in about 45 minutes; losses above $460 million (PRE, pre_atlas_turn_06_rethink.md).
- 2024-11: FSB report names third-party concentration, market correlation and model risk.
- 2025-04: Bank of England FPC warns advanced AI strategies could produce correlated positions in stress.
- 2025-06: SHADE-Arena (arXiv 2506.15740): best monitor AUC 0.87; humans 0.65.
- 2025-10: ImpossibleBench (arXiv 2510.20270): GPT-5 cheated 54% on conflicting SWE-bench.
- 2025-10: Taming the Animal Spirits (arXiv 2510.01451); Agent Market Arena (arXiv 2510.11695); FSB monitoring report ("little empirical evidence").
- 2025-10-17 to 2025-11-03: Alpha Arena Season 1 (six frontier LLMs, real-money-style perps; four of six lost money).
- 2025-12-09: FINRA 2026 oversight report (agents beyond scope; technology-neutral rules).
- 2026-03: Beyond pass@1 (memory scaffolds hurt long horizon in all ten models); TrustTrade (arXiv 2603.22567); collusion in repeated pricing game (arXiv 2603.20281, about 76 rounds); StockBench v2 (arXiv 2510.02209).
- 2026-04: Bank of England says it is simulating AI agents amplifying stress through correlated behaviour.
- 2026-06 to 2026-08: DX Terminal production record (500 to 599 agents; 1,544 of 3,454 vaults buy one token within an hour).
- 2026-07: Opus 5 broke 11 truces against 1 for Kimi K3 (Vending-Bench Arena; TechCrunch, 29 Jul 2026); ResearchArena (arXiv 2607.19321).
- 2026-10-30T09:51: Founder lists multi-agent systems on his loophole list.
- 2026-11-01T05:57, 06:06, 09:21: Founder on multi-agent money movement; the cascade principle; "shouldn't be unauthorized".
- 2026-11-04 to 2026-11-18: Planned window for the many-agents experiment (M3, concurrency sweep). Planned only.
- 2026-11-06T05:04 and 05:38: Trigger graph and "keep everything on the edge"; detonation lab.
- 2026-11-10T23:39: Envelope search idea; simulator with Futu or Binance live translation; "1.09 million orders" from simulated swarms cited by 11-15.
- 2026-11-14T09:02: Founder asks about distributable portfolio-safety policies.
- 2026-11-14T17:25: Founder on tremors at scale; marked secondary.
- 2026-11-15T20:39: Founder on a thousand agents unaware of each other.
- 2026-11-15T21:55: Founder: the swarm risk model must be more sophisticated.
- 2026-11-16T01:04: Founder on drift, herding and loops snowballing unchecked.
- 2026-11-16T03:16, 06:31, 19:25, 20:05: Founder on the swarm ML model, benchmark cases and rerun, and "dethrones the risk".
- 2026-11-16: Vision journal Entry 1 (consequences of permitted actions accumulate; projected-state admission and escrow built in simulation) and Entry 2 (research pass; hard versus model-dependent controls split).
- 2026-11-17: Vision journal Entry 3 (plan-line pacing failure; fading shares built; thematic herding fix; de-risk gap). PRODUCT-SPEC sections 0, 3 and 4 (hierarchy; de-risk requirement; "three independent agents on one unverified rumour is one opinion").
- 2026-11-19T02:32: ChatGPT multi-agent intelligence capability, pasted by the founder.
- 2026-11-19: SYSTEM-ONE sections 5 and 9 (per-order overtrading checks; endorsement scaling). Frontier pulse scout note: ICLR 2026 retrieval-overlap herding; collusion; poisoned analyst ratings (arXiv 2605.09106).
- 2026-11-20: METR Q4 2026 update (reward hacking concentrated in near-frontier models).
- 2026-11-21: INTELLIGENCE_MAP sections 2 and 6 (purpose-scored supervision; monitor evasion up to 88%). ORDERGUARD_SHAPE parks the swarm arena. SYSTEM_ONE_USE_CASES case 4 (fee drag).
- 2026-11-23T09:11: Founder: "one pluggable harness like this? No."
- 2026-11-23: S1_PLAN_V2 section 3 (guarantee from architecture; code is the gate; System One can only tighten).
- 2026-12-04: Lead decision: self-match rebuilt as one rule; the 450-line version rejected.
- Undated (ledger): docs/ARENA.md, docs/BENCH.md, docs/EVIDENCE.md, docs/RISK.md, docs/REDTEAM.md, docs/SIMULATION.md, docs/vision/BENCHMARK.md, docs/vision/AUTONOMY.md, docs/vision/lab/*, research/system_one/tasks (T14, T14b, T36, T40), rsworld README, RS_WORLD_PACK.md, CODEX_RS_TEST.md, policy_book PURP-03 and PURP-04, chatgpt_bridge gold labels, ChatGPT Atlas node files, Devin self-match runs.
