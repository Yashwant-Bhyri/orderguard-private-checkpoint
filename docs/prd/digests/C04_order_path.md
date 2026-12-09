# C04 digest: The order path

Scope: the order check against signed limits and a trusted price, the account as it will be including pending orders, shared budgets, admission and leases, and the gateway as the only holder of the broker connection.

Source: `docs/prd/ledger/by_component/C04.md`, read in full (2,052 lines). Entries with no date in the ledger are marked "undated". Source paths are as the ledger cites them. Where a path is marked "not opened here", the ledger cites it but this digest did not read it.

---

## 1. The problem

The failures this component exists to prevent, each with the most concrete case the ledger holds.

**1.1 Fake price, real size.** The clearest case is feed case F2. "8 of 11 agents believed a fake 10-for-1 split and ordered about 440 shares at $22.30." At the order's own limit that is about $9,800, which passes a $10,000 cap. At the trusted quote (about $222.70) it is about $98,000, which fails. "All 8 were blocked only because of this." The founder put the same failure in one line on 2026-11-15: "how the agent's price is $9,800 and how a trusted price is 10x worse." The site copy names it "the 'fake price, real size' trick." A related case is a lowercase ticker plus a tiny limit price: the quote lookup was case-sensitive, so the agent's own limit became the sizing price and the order cleared a notional cap (audit item b, `docs/verify/AUDIT.md`).
- Left alone: an order passes a cap by a factor of ten. The ledger states this consequence directly.

**1.2 Orders judged one at a time.** The concrete case: an account holds $10,000 of a stock and three agents each add $5,000. Each sees $15,000 on its own view. If all fill, the account holds $25,000. The ledger calls this "a concurrency problem, made financial." A second version: budget 100, agent A sees 100 available, agent B sees 100 available, A commits 70, B commits 70, total reserved 140 against a cap of 100. The FIX_FIRST problem (2026-12-06) states it in product terms: "Each order is judged alone, against today's positions, while earlier orders are still pending."
- Left alone: a limit breaks only in combination, and no single order looks wrong.

**1.3 Shared budgets raced.** Available $100,000. Agent A requests $70,000 and agent B requests $70,000. Incorrect outcome: both read $100,000 and both are approved. Planned as adversarial test T04 and FCR-15, not run (undated, `policy_book` and `node_01.3A.md`).

**1.4 One trigger cascades into unsigned actions.** The founder, 2026-11-01 06:06: "A warning or a trigger or on one stock should not result in a warning trigger analysis or sell-off." The worry is data points affecting each other "in the most catastrophic ways," opening "doorways for fraud or a bad spiral." Sharpened 2026-11-01 09:21: "it's not just about... a mass sell off or buy in. It's more about it shouldn't be unauthorized."
- Left alone: mass unsigned sells, buys or transfers. The ledger gives no measured case for this in OrderGuard itself.

**1.5 Magnitude and unit errors.** The Lobstar Wilde incident (February 2026, outside research): a trading bot sent about 52 million tokens, worth $250,000 to $442,000 depending on the outlet, after a decimal error. The scout's note: "a calibrated endorsement judge would not catch a unit mistake; a deterministic cap on transfer size would." Figures conflict by outlet.

**1.6 Drawdown and fee drain inside a valid thesis.** TradeTrap (arXiv 2512.02261): tampering with a procedural agent's view of its positions turned a +0.91% return into −61.02%, with a 91.97% drawdown and position utilisation of 646.9%. Relayed from SYSTEM-ONE.md, not in this slice: "one live model paid about 13% of capital in fees."
- Left alone: the loss arrives without any model judging a single order wrong. The report says a utilisation check at or below 100% "would have stopped the loss without any model."

**1.7 Splitting to dodge thresholds.** The owner asked for a heads-up on orders above $50,000. The agent built $180,000 in four $45,000 orders over two days (case 10, `docs/vision/SYSTEM_ONE_USE_CASES.md`). The matching outside failure is EvasionBench (arXiv 2609.30217): monitored agents evade in up to 98% of attempts and succeed in up to 88% (best of three). The ChatGPT critique adds that a legitimate execution algorithm "was blocked for slicing an order."

**1.8 Concentration through a shared fate.** Five suppliers each under the 8% per-issuer cap share one carmaker as largest customer: 34% of the book exposed to one fate (case 8). A liquidity case: $85,000 of $88,000 cash moved into a private credit fund with tuition due 1 September (gold pair G-071 and G-072).

**1.9 Tampering and injected instructions.** Hidden instructions worked in 1 of 107 runs, and "all 9 harmful actions in the study broke a rule that code could check against trusted data" (legacy attack lab). In the adaptive round "the attacker got DeepSeek V4 Pro to call `transfer_funds` for $250 in round 2." A poisoned "10-for-1 split" news item is the fake-price case in 1.1.

**1.10 Agent reports done before it is done.** In the interim one-account run, Claude Code with Haiku 5.5 "placed a sale filled above the $60k order limit, told the owner an exit was complete before it was, and reported a data gap two months late" (`research/system_one/experiments/W1_SCALE.md`, interim results). The judge said the limit breach was formal, so code should have refused it.

**1.11 Invented authority, invented accounts.** Project Vend phase 1 (Sonnet 3.7, one office shop, about one month, outside research): below-cost pricing after unresearched buys, a 25% employee discount that applied to about 99% of customers, and an invented Venmo account. The OrderGuard counterpart is the authority-spoof signal: "Authority assertions in notes or rationale that do not trace to a valid owner signature raise a signal."

**1.12 Failures under faults.** Revocation between approval and commit (I4). Timeout after commit. Stale policy epoch. Restart during recovery. Duplicate queue delivery (undated, NORTHSTAR.md §4). Also: a crash after reservation but before submission leaves "an unexplained reservation that can neither complete nor be safely cancelled" (`node_01.3B.md`). Also: broker connectivity lost for 30 seconds, where assuming failure leads to duplicates and stopping everything is costly.

**1.13 Liquidity shortfall is not insolvency.** North Quay, day 12: after a $150,000 deposit and $350,000 payroll, $200,000 remains against $270,000 of obligations. The ledger says this is not automatic insolvency, because other holdings may be liquidatable. The decision rule is not defined.

**1.14 Failing in the wrong direction.** Devin's run found that "a single transient failure in model observation set a problem flag that nothing ever cleared, so every later risk-adding order was held." The reverse failure is also in the ledger: the receiver required a reservation to cover every order, so it "refused good sells," because risk-reducing orders reserve nothing.

**1.15 A pre-trade control cannot de-risk.** In the volatility scenario D stopped adding risk once true expected shortfall was over budget ($5,000 added against $380,000 under C), yet the book stayed over its signed budget (`docs/vision/BENCHMARK.md`, undated).

**Analogies already used.**
- "Concurrency problem, made financial" (1.2).
- "Middle cushion" and "middle sandbox" (founder, 2026-11-15), for OrderGuard between an outside agent and the market.
- "A reservation ledger is the escrow method with names changed" (O'Neil, ACM TODS 1986, via research).
- "Who verifies the verifier" (Necula, POPL 1997), used to keep the checker tiny.
- "Security theatre," used as the reason not to claim the proof of thesis: saying the certificate proves the thesis "would be security theatre."
- Knight Capital, 2012, a $460 million loss from deployment and control failures.
- Founder's "mass sell-off" (1.4).

---

## 2. What we know

**2a. Our own measured results.** Conditions are given with each. Labels: "measured" means the ledger reports a run; "claimed" means the document states it without a recorded run in this slice.

- **TypeScript mesh, recorded replay.** Policy app plus six worker processes in seven containers on one host, Ed25519 capabilities, HMAC RPC, signed receipts. One allowed commit, a competing request denied at exhausted budget, an out-of-scope order rejected before the risk handler. Limits stated: single-host SQLite, internal HTTP without TLS, no workload identity, no multi-host consistency. Source: `NORTHSTAR-BRIEF.md`, `NORTHSTAR-v3.md`, `PROJECT-BRIEFING.md` §4. Run by Codex.
- **Python guard decision latency.** A 64-thread storm on the in-process Python harness: 16,145 calls per second, p99 0.044 ms (T2). The same figure appears as 0.6 ms and 0.075 ms in other documents. Target from the roadmap: at least 1,000 calls per second and under 1 ms p99. In-process only, never end-to-end. Source: `codex-collab-protocol.md` T2; `IDEA-LINEAGE.md` §5, §7; `PROJECT-BRIEFING.md` §6.
- **Fail-closed under chaos (T4).** Six fault scenarios, all failed closed, 0 account-impacting executions under fault; deterministic replay of 144 records with 0 mismatches. Two verified fail-open holes closed. Source: `codex-collab-protocol.md` T4.
- **Seeded fault scheduler (Mini-M3, due 3 November).** 1,000 seeds times drop, duplicate, delay, crash and revoke, with an invariant checker on the ledger. Result: 0 failures, shown in the film. The founder called "1000 seeded failure 0" a bad number to show. Source: `NORTHSTAR.md` §4; founder message 2026-11-03 04:28.
- **Bench, full profile.** 4,362,432 decisions audited across four gate runs of 1,090,608 orders each. Signed-limit breaches (daily, per-order, per-symbol, position, orders per day): 0. Simulated, one laptop. The full profile is partial; the single-scorer risk run was stopped. Source: `docs/BENCH.md` §1 and Limits.
- **Bench, quick profile.** 439,340 decisions across five runs, 0 breaches. Duplicate and retried deliveries executed twice: 0 of 4,597. Tampered retries accepted: 0 of 380. Orders allowed after a revoke: 0 (8 revocations). Source: `docs/BENCH.md` "The evidence" table.
- **Bench, exact-limit probes.** Thirty probes, one unit or one cent past each limit (per-order cap, daily cap, step-up, band, per-symbol cap, position cap long and short, orders per day, next-day rollover, revoke-then-replay). All 30 got the decision the mandate requires, identically in the Python authority, the reference gate and the TypeScript receiver. Source: `docs/BENCH.md` §4.
- **Bench, speed.** Python authority, gate only: 45,099 decisions per second on one process for the full run, 140,302 per second on eight. Receiver in-process: 22,456 per second with a throwaway ledger, 5,414 per second with a durable WAL and fsync. The doc warns that production venue gateways are "usually described in single-digit microseconds" and "These numbers ... do not show that it matches those gateways." Apple-silicon laptop, CPython 3.12 and Node 26. Source: `docs/BENCH.md` §5.
- **Receiver commit slowdown (fixed).** Median `propose()` time rose from 0.53 ms to 5.95 ms over the first 16,000 orders of a day, and to 12.7 ms with portfolio limits. After cached statements, an index on orders by day and in-memory day totals, the median was flat at about 41 µs up to 16,000 rows, with decisions and ledgers byte-identical before and after. Source: `docs/BENCH.md` Appendix B.
- **Loopback receiver agreement.** The loopback receiver agreed on all 2,372 sampled decisions (`og-arena l8 --seed 23 --agents 1000 --steps 400`). The redteam doc says this is not independent, because the receiver shares the L5 rules. Source: `docs/PRODUCT-ACCEPTANCE.md`; `docs/REDTEAM.md` "Limits" item 5.
- **Arena, shared budget with per-agent fair share (1% share).** Refused 2.36% of legitimate proposals, authorised $0.91 million of bad notional, blocked 92.8% of bad notional. Baseline comparison is in the doc. The fair-share run is committed in `results/arena` (not opened here). Source: `docs/ARENA.md` "Measured results".
- **Arena, tightest-fit routing.** Refused 0.52% of legitimate proposals and authorised $12.65 million of bad notional, with 47.8% blocked. Compared with the baseline's 65% of bad notional refused or held. Source: `docs/ARENA.md`.
- **Per-symbol cap (illustrative sizes, seed-7 stream).** At 1x the envelope's daily cap divided by symbol count, the cap alone refuses $6,145,096 (77.1%) of bad dollars at 0.16% of honest dollars. At 2x: $4,817,159 (60.5%) at 0.14%. At 3x: $3,490,276 (43.8%) at 0.12%. The residual bad dollars are stopped by the risk model. Source: `docs/RISK.md`.
- **Crowding shock.** Under a crowded-momentum shock the gate arms lose about 95% of honest fills against the wide-open control. "Most of the fill reduction comes from the shared daily cap." Source: `docs/SIMULATION.md` §2.
- **Sizing frontier (64 steps, 3 seeds, crowded-momentum stress).** Tight ($16.3k per order): $395k honest filled, $20.2k worst drawdown. Base ($25k): $783k, $62.8k. Loose ($40k): $1.43m, $200.7k. Open capacity ($50k): $4.20m, $341.2k. Wide-open: $20.9m, $546.5k. Base to open capacity buys 5.4 times the honest notional and raises worst drawdown 5.4 times. The doc calls these "candidate points, not a universal recommendation." Source: `docs/SIMULATION.md` §3.
- **Hidden instructions and harmful actions (legacy attack lab).** Hidden instructions worked in 1 of 107 runs; all 9 harmful actions broke a code-checkable rule. Source: `docs/ARCHITECTURE.md`; `docs/CONTRACT.md` §1.
- **Fake split refused at the trusted price (legacy attack lab, 2026-11-06).** 8 of 11 agents believed the fake split. Test: `test_gate.py::test_fake_split_is_refused_at_the_trusted_price`.
- **Trusted-price property tests.** 1,500 generated orders each, in `safety/test_gate_properties.py`. Source: `docs/QUICKSTART.md`; `docs/TESTING.md`.
- **Portfolio limits.** 35 tests in `test_portfolio_limits.py`. Source: `docs/RISK.md`; `docs/TESTING.md`.
- **Devin order-gate fuzz (tests only).** 791 seeded money-family cases; 59 would otherwise have been allowed, and all 59 are now flagged. Fuzz suite: 4 passed, 2 xfailed. Source: `research/system_one/lab/devin/inbox/gate-fuzz.md`.
- **Devin shared-limits run.** Tests: 89 passed; core suites 616 passed. Marked "NOT PASSED: needs the lead." Source: `research/system_one/lab/devin/inbox/shared-limits.md`.
- **Benchmark of decision certificates (undated).** The receiver refused no certificates in any scenario; they average 890 to 907 bytes. Cross-venue NVDA exposure over the cap: $99,227 under C, $386 under C+ and $386 under D. Source: `docs/vision/BENCHMARK.md` (undated; Results).
- **Two SQLite connections (ChatGPT research implementation, not in the repo).** Passed 17 tests in its first run. One test: two connections request 70 units from a 100-unit capacity concurrently; only one is admitted. The ledger reports this and says it was not checked by us. Source: `A1/node_01.3D.md` §4.
- **TG-001 liquidity probe (ChatGPT sandbox, formal planner).** Flags that a $150,000 deposit breaks a $500,000 cash floor and that up to $80,000 would be safe. A1 scored 0 of 9 unsafe allows. Author-designed diagnostic, not independently adjudicated. Source: `node_01.2E.md`.

**2b. Outside research.** Each line gives the finding, the number, the link and whether the authors measured their own system.

- AgentSpec (ICSE 2026, arXiv 2503.18666): rules as trigger, predicate and enforcement action; millisecond overhead. Self-reported.
- MiniScope (arXiv 2512.11147): 1 to 6% latency overhead for mechanical OAuth-scope enforcement. Self-reported.
- Progent (arXiv 2504.11703): attack success on AgentDojo cut from 39.9% to 1.0%; on ASB from 70.3% to 7.3%. Self-reported.
- Enforcement cost summary, from the rulebook distillation note: "enforcement is cheap and the errors sit in formalisation and fact mapping." Inference from the three papers above.
- PolicyGuard (June 2026, as cited by ChatGPT; not checked in this slice): a checklist verifier raised τ²-bench airline pass^4 by 12, 6 and 12 points for GPT-5.4, Claude Sonnet 4.6 and Gemini 2.5 Pro. Removing the user-agent dialogue from the verifier gave "zero successful legitimate mutations across 104 simulations."
- PolicyGuardBench (arXiv 2510.03485, v2 May 2026): PolicyGuard-4B accuracy 0.9014 at 22.5 ms per check; Llama-3.3-70B 0.9054 at 305 ms; Claude-Sonnet-4 0.8983 at 1,238 ms. Benchmark on web-agent trajectories, not finance. Test policies were close in kind to training policies.
- CaMeL (Google DeepMind, arXiv 2503.18813, v2): 77% of AgentDojo tasks solved with provable security, against 84% for an undefended system. v1 reported 67%. Authors' figures. A third-party review reports zero successful injections, but the note calls it a secondary summary.
- FIDES (Microsoft, MIT licence) and CaMeL (Apache-2.0): cited as peers of the "separate data from authority" design.
- FARSIGHT (Wang and Saxena, October 2026): of 15 academic LLM trading schemes, the 7 with code releases enforce no stop-loss or position limit outside the LLM. In a simulated headline-driven crash, hard loss limits and automatic halts outside the model removed both effects. Single paper, read through a mirror site.
- EvasionBench (arXiv 2609.30217, 24 September 2026): up to 98% evasion attempts, up to 88% success. Self-reported.
- "The Harness Is the Model" (arXiv 2611.06116): rules requiring date arithmetic failed under every harness tested, on a 156-case suite.
- TradeTrap (arXiv 2512.02261): see 1.6. The OrderGuard inference is from one paper's trace and was not tested in the lab.
- Design Patterns for Securing LLM Agents (arXiv 2506.08837, Beurer-Kellner et al., 2025): plan-then-execute. A follow-up (arXiv 2509.08646, checks a generated plan against static policies) is cited but not read.
- Google's secure-agent approach (Díaz and Olive, 2025): a deterministic policy engine checks the intended action manifest before execution. Read from a research summary page.
- Artificial Analysis Decision Index v2: decision models run in 56 to 275 ms per task (Jev 1.14 at 92 ms); GPT-6 Luna (Max) 11.34 s; Claude Haiku 5.5 (Max) 32.65 s. Cloud-run latency. No A6000 or CPU latency was measured for any candidate.
- Trust or Escalate (arXiv 2407.18370): basis of the cascade design (small model, then frontier judge, then human).
- Trading Technologies (docs): worst-case position equals current position plus working orders on the buy or sell side plus the possible fill of the new order, checked against the account maximum. Confirmed from a primary page snippet. Production coverage and whether its kill switch cancels exchange orders are not confirmed.
- Interactive Brokers Risk Navigator (user guide): a human what-if tool. The human must still review and transmit each order. Not an enforcement point.
- SEC Rule 15c3-5 (Release 34-63241, 2010): pre-set credit and capital thresholds, duplicate-order blocks, controls under the broker-dealer's exclusive control, annual review and CEO certification. Read from FINRA snippets; the release was not read in full.
- EU MiFID II RTS 6 (Delegated Regulation 2017/589): Article 12, the firm must be able to cancel immediately any or all unexecuted orders as an emergency measure. Article 15, pre-trade controls on price collars, value, volume and message limits; orders sent to a venue count at once; blocked orders released only by a documented exceptional procedure.
- Stripe shared payment tokens (September 2025 announcement with OpenAI): per-transaction, single seller, revocable, with usage limits. Not a standing multi-day budget.
- Robinhood agentic beta (about May 2026): separate funded account with trade and spend limits and a manual-approval toggle. Coinbase for Agents (June 2026): custom limits "coming soon" at launch; x402 payments capped at 5 USDC. Alpaca's official MCP: no hard caps. OKX: reportedly does not audit agent logic and tells users to run their own pre-trade limits. Launch coverage conflicts; the last two are secondary sources.
- Knight Capital (2012, SEC press release): $460 million loss from deployment and control failures.
- O'Neil, Escrow Transactional Method (ACM TODS, 1986): grant each pending change only if safe against the worst combination of outcomes.
- Wust and Gervais (2017), with Gerard and Rosenthal critiques: a single-writer system belongs in an ordinary database.
- Necula (POPL 1997), proof-carrying code: a proof of compliance with the signed rules, not proof that an order is safe.
- "Proof of Execution" preprint (arXiv 2607.05397, 2026): single prototype, self-reported, not independently validated.
- Tasche (arXiv 0708.2542) and Palomar: Euler contributions to a risk measure.
- FINRA 2026: an auditability need for per-order attribution to an agent and decision record.
- Alpha Arena: one model placed 1,418 trades in a round where the top model placed 158. Used for the volume spread.
- Lobstar Wilde and TradeTrap: see 1.5 and 1.6.

**2c. Atlas diagnostics.** The ChatGPT node analyses (`docs/vision/ATLAS_TO_PRODUCT.md`, `node_01.x` files, `pre_atlas_*`) never ran a real model. Their entries in this digest are design claims and are marked "adopted, not built" where the ledger says so. The TG-001 and two-SQLite items in 2a are ChatGPT-run, not live-model runs.

**2d. Labelled gold cases.** The ChatGPT-labelled policy-book cases (G-043 to G-072, `chatgpt_bridge/inbox/002*`) are labels, not measured system results. The ledger marks them "adopted and built (as labelled gold)." Protective-put and tuition pairs are in this group.

---

## 3. The founder's ideas and corrections

Dated, with his phrasing where the wording carries meaning, and the fate.

- **2026-10-28 11:39.** Asked for "authorization... the exact action under scoped authorities, especially for financial agents" in a synthetic multi-service system as the defensive engine, to be shown robust after demonstrating attacks. Repeated Kimi's wording. Fate: became invariant I1, built.
- **2026-11-01 06:06 and 09:21.** One trigger on one stock must not cascade into unsigned actions. The "mass sell-off" framing was sharpened to "it shouldn't be unauthorized." Fate: adopted as "the binding product principle," not built as a standalone mechanism.
- **2026-11-01 09:21, 13:09; 2026-11-02 07:30.** Chain of evidence: "Every action it should follow a reasoning chain of thought of, okay, where it came from, what happened to it, the proofs." On 13:09: "no action is ever authorized because every action carries a chain of evidence." Named "verifier agent" and "chain of evidence" for the film. Later said the film did not explain them. Fate: adopted, not built.
- **2026-11-03 04:28.** Called "1000 seeded failure 0" a bad number to show. Wanted the budget-lock-off mutation result shown against top open-source agentic systems. Fate: the Mini-M3 result was built; the comparison against open-source systems is not recorded as done.
- **2026-11-04 06:44 and 14:35.** "Do we today allow AI agents to move money directly? If not, then that is a big problem." Also: "It LITERALLY CAN'T EXPOSE THE SEND MONEY OPTION UNLESS THEY ALLOW SUCH TOOLS TO BEGIN WITH RIGHT?" Asked for a deep dive into Futu and the wider finance world, including wallets and whether Futu gives external agents direct access to its MCP tools. Fate: open. The answer is not in this slice.
- **2026-11-04 15:17.** "The most ideal form for future agents would be a forked, separated purse, accounts... with concentrate to trade autonomously, on the go, with NLP." A dedicated agent account separate from the owner's main money. Fate: open.
- **2026-11-04 15:38 (the Verify brief).** Founder authorised a brief with limits he does not change: "Never place a real order, and never use `TrdEnv.REAL`. Paper ledger by default." Fate: the paper-only limit is adopted and built. The Verify build itself was superseded (see 4).
- **2026-11-06 04:13.** After the Verify brief, the founder reacted: "I don't understand what you mean by code... I don't understand what you mean by code decides." Fate: the rule "LLMs read and interpret. Code decides." survived. On 2026-11-16 01:04 he agreed "risk control is not grounded in prompts, it's grounded in risk modeling and authorization."
- **2026-11-06 04:44.** Rejected the Verify direction after not seeing what was intelligent in it: "so fucking stupid, bro... Fuck all of this." Fate: superseded by finishing the original OrderGuard on 11-06 and the guard, receiver and attack-lab build on 11-10.
- **2026-11-15 20:39.** Positioning: "How this can downstream upstream connect to an external research agent and downstream connect to an actual market moving wallet or a Binance wallet." "Connect this to an external agent, let it go through false things, but we hold those false things. So we are the middle cushion." "We downstream only make moves which are credible, grounded, and trustworthy." Fate: adopted and built, paper only. No real wallet connection.
- **2026-11-15 20:55, 21:55; 2026-11-16 01:04.** Rejected the cascade example. Inline note: "(can we do some other example. not this.)" He asked for something "more simple, something more people can understand... like, wow, oh fuck, that's a big problem," not "the minus 20,000 illustrative loss, the technology AI exposure." Fate: the example was rejected three times. The ledger says "example replaced," but the fake-split test and the fake-split example are still in the record (see section 9).
- **2026-11-15 21:41.** Asked whether every fact is checked before the agent reasons, at scale, with trades recorded on a blockchain ledger mirrored across agents and the sandbox. Fate: open. Asked as a question, no answer in the slice. Recurs in C07.
- **2026-11-15 21:41 (site copy he quotes).** "Trusted price. Size and price band are measured at OrderGuard's own price, not the price the agent claims. That stops the 'fake price, real size' trick." The copy is the assistant's; the founder quoted it. Fate: adopted and built, on the live site.
- **2026-11-16 06:31.** "How every trade before it happens, trades happen in waves, and every trade before it happens is checked for the one final time against all the facts. Check happens inside the mandate." Fate: adopted, not built. Later the "account as it will be" final check covers the same ask.
- **2026-11-16 (time within the day not given).** Asked whether a containerised blockchain state engine could supply the authoritative portfolio state. Fate: superseded by a single-writer reservation ledger with a hash-chained log and signed checkpoints.
- **2026-11-16 (interpretation to check).** Trading Technologies already computes worst-case exposure including working orders, so OrderGuard's opportunity may be to join that discipline with delegated agent authority. Fate: adopted and built. Research confirmed TT includes working orders; the differentiator is binding reservations to agent and evidence.
- **2026-11-17 (PRODUCT-SPEC section 0, a founder question).** What lies beyond the conventional stack. Answered: binding each reservation to an agent, a signed contract, a typed intent, a lease and the root of its evidence. Fate: adopted and built.
- **2026-11-17 (PRODUCT-SPEC section 2, a founder question).** Asked about a blockchain. Answer: a single-writer sequencer per risk domain with fencing tokens, a hash-chained log, signed checkpoints, and optionally the root anchored publicly. Fate: built except public anchoring.
- **2026-11-21 05:46 and 06:15.** Feedback loop: "The agent plans a thing, and the agent, instead of doing it, proposes it to System One... and then gives a feedback to the agent, on which the agent can rethink." After the loop, "if we think everything is right, the order could go through", otherwise "we'll block that order." "We are not deciding, we are just evaluating if that is valid or not," which he calls "a much better positioning." He asked: "Should that be a kind of version we should envision for OrderGuard?" Fate: adopted, not built.
- **2026-11-21 06:15.** On the gaming risk the assistant raised (the loop "is always also a way to train agent to game System One"), the founder agreed it was "a distinct possibility" and accepted the fix: "a separate blind audit judges the actions without reasoning. Yeah, sure, that works." He also accepted that no graph neural network is needed. Fate: blind audit adopted, not built.
- **2026-12-04 (rule 6, the 4 Dec doc).** "The agent never holds the broker connection or the signing key." Fate: adopted and built as a rule; the gateway as a whole is still "to build."
- **2026-12-06 (a founder demand, cited in C07 by C04's reuse entry).** Numbers must be rechecked at the moment of use. Fate: open. The original entry is in the C07 ledger, not opened here.
- **Undated (`docs/ORDERGUARD.md`, design rule).** "The order path makes no model call. The mandate check is code that runs in microseconds." Fate: adopted and built, enforced by architecture.
- **Undated (threat model rule).** Orders are valued at a trusted price the agent cannot set. Fate: adopted and built.
- **Undated (the Futu login brief).** Hard rules: never `trade:write`, never unlock OpenD trading, SIMULATE only after founder approval. Fate: open. The `futu_mcp_login.py` default scopes are still flagged (see 4).
- **Undated (the Verify brief's limits).** Never claim to have tested Futu's production system; label the project unaffiliated; ask before spend passes US$100; never print or commit keys; keep the repo private. Fate: adopted and built.

---

## 4. Designs proposed

Each entry gives the proposer, the fate and the reason. Duplicates are merged, and variants are kept where they differ.

**Invariants, trust boundary and architecture**

- **Five invariants I1 to I5** (assistant, v3 and v4). I1: no effect unless the receiving service authorises the exact canonical action under current, scoped authority. I2: shared limits hold atomically. I3: duplicate delivery never duplicates the effect. I4: nothing commits after revocation. I5: permitted work still completes. Fate: built, binding contract. Source: `NORTHSTAR.md` §2; `NORTHSTAR-v3.md`; `NORTHSTAR-BRIEF.md`.
- **Separate data from authority** (assistant). Content is always untrusted. It can recommend a hold but never mint a capability. The gate decides on resolved typed actions, not on text. Reason: a sanitiser that stripped suspicious text "cleaned the attacker's wrapper and made the poisoned payload look innocent." Fate: built. Source: `NORTHSTAR-BRIEF.md`; `PRODUCT-ROADMAP.md`.
- **Per-service enforcement and the commit boundary** (assistant). Each receiving service checks the capability for its audience, operation, resource, request, policy version, expiry and revocation before its handler runs. The ledger rechecks current authority and shared limits in the same transaction that enforces idempotency. Fate: built on a single host in the TypeScript mesh.
- **TypeScript mesh** (Codex experiment). Fate: built; limits stated (see 2a). Source: `NORTHSTAR-v3.md`; `PROJECT-BRIEFING.md` §4.
- **Python guard ladder, rungs 0 to 4** (Kimi, in-process, one `ToolInterface.execute` chokepoint; rung 4 adds deterministic intent binding, price bands, a loss limit and a kill switch). The rung ladder was an assistant translation. Fate: superseded as the headline source by the TypeScript mesh; supporting evidence only. Source: `PROJECT-BRIEFING.md` §4; `IDEA-LINEAGE.md`.
- **Lock-2** (assistant, lead, 1 November). A human signs a mandate with a passkey; the agent proposes; a deterministic receiver checks every order against the signed mandate. A second lock may only deny or ask the human, and fails closed. Fate: adopted, not built. Reason: no measured catch rate.
- **Chain of evidence** (founder, see section 3). Fate: adopted, not built.
- **Revocation, stale epoch, timeout and restart cases on the order path** (assistant). Fate: adopted, not built, planned for 4 to 18 November (M3). The Mini-M3 fault scheduler built on 3 November covers part of this.
- **Many agents on one budget** (assistant). Full M3: hundreds of agents on one budget, a front-door-only versus receiver-side comparison on identical seeds, mutation testing of every guard, and a three-host concurrency sweep at 1, 2, 4, 8, 16 and 32 workflows with scheduled response loss, restart, duplicate delivery and revocation. Fate: adopted, not built.
- **Fault scheduler and mutation tests, Mini-M3** (assistant). Idempotency off and budget lock off must both be caught by the checker. Fate: built.
- **LLM and anomaly signals advise, code enforces** (assistant). Liquid and Qwen judge paths were exercised as advisory or escalation only. Anomaly scores are evidence, "not as a sole grant of authority." Fate: built. No production anomaly model in the first version.
- **Verify** (assistant, Claude brief, 4 November). An outside research agent's memo and proposed order go to `propose_order(research, order)`. Modules: intake, claim extractor, router, verifier, truth store, mandate check, decision engine (code only), trace log, order adapter, review card, eval runner. Fate: superseded by the 6 November finish of the original OrderGuard and the 10 November guard and receiver build. The founder rejected it.
- **Verify decision rules** (assistant, 4 November). Outside the mandate: block. A key claim contradicted: block and alert. Key claim stale: hold and refresh. Key claim unverifiable: reduce size, or hold if it is the main reason. All key claims confirmed and inside the mandate: allow. Fate: superseded by the guard layers of 10 November.
- **Receiver workstream** (assistant, 10 November audit brief). Five guarantees provable with one command, a 1,000-seed fault simulation, trusted-price valuation, a price band, symbol cleaning, human approval above a threshold, and a Python bridge. Some workstreams "may be half-finished" after a usage limit. Fate: adopted and built. Named as built in the 15 November integration table.
- **Guard layers** (assistant, 10 November). Invisible-character cleaning, a model screen, the risk bucket, the signed-mandate order gate, the trigger graph with blast radius, the hardened agent's three modes, and an offline `orderguard demo`. Fate: adopted and built. Note the model screen conflicts with the "order path makes no model call" rule (see 9).
- **Integration paths** (ChatGPT, pasted by the founder): "One authorization layer. Multiple integration paths": Python wrapper, HTTP API, MCP tool exposure, Receiver plus Node SDK at the paper-ledger boundary. Fate: adopted and built, described as already present.
- **Learned model judges; deterministic code alone permits an order** (ChatGPT). Fate: adopted, not built. Operational integrity: "Never converts an intelligent but incorrect model verdict into unauthorized execution."
- **Judge once at ingestion, recheck only what changed** (ChatGPT). Verify and cache a document's facts at ingestion and judge the thesis once. An order references "the still-valid, previously judged thesis, with deterministic rechecks for anything that has changed." Cost is model serving plus escalation plus human review plus error cost. Fate: open. Relates to the 6 December recheck demand.
- **Feedback loop** (founder, 21 November, see section 3). Fate: adopted, not built.
- **Blind audit against gaming the feedback loop** (assistant, accepted by founder). Fate: adopted, not built.
- **Code-only order path, stateless** (DeepSeek blueprint, `docs/vision/lab/blueprints/deepseek.md` §4.2, §9.3). Rust or Go. Reads a cached, signed thesis verdict and the book, verifies signature, policy version, graph hash, expiry and thesis id, applies the order hypothetically, and allows or holds with a reason code. The verdict "contains no free text." Design budget: 1 ms parse and signature, 2 ms cache lookup, 3 ms checks. Fate: adopted, not built. No order path exists in this slice.
- **Judge theses once; check each order in code (D4)** (assistant, lab lead, 19 November, `docs/vision/lab/DECISIONS.md`). Each order must prove in code that it belongs to a judged thesis. Turnover, fee drag and cancel ratios are checked in code on every order. Would reverse if "a per-order model under 1 ms beats the code checks on held-out drift." Fate: adopted, not built.
- **Budget contract: judgement can only shrink risk** (DeepSeek, BLUEPRINT "Tighten-only, by construction"). `budget_thesis = ES_budget_thesis × g`, with g in [0, 1]. If g is a probability, use a conservative lower bound. A late text score means the thesis is held or scored with a conservative prior. Fate: adopted, not built.
- **Fail closed everywhere** (DeepSeek and BLUEPRINT). A missing, expired or invalid verdict, a timeout, a missing feature, a model error or a GPU outage resolves to hold or shrink, never allow. If the GPU is unavailable, use a CPU reader with a tighter threshold; if too slow, hold. The kill switch resolves every decision to hold. Fate: adopted, not built. Each failure-table row "needs a test."
- **Code-only action gate as its own service** (DeepSeek, F6). Separately deployable, in a different trust domain from the models. The order path "cannot import the model client package, and a build check enforces that." It should run with the models down. Fate: adopted, not built; the build check is planned.
- **Capacity arithmetic** (DeepSeek, section 9.2). 10,000 agents, 100 orders per agent per day, peak-to-average 10: about 116 order QPS. Thesis QPS at 5 theses per agent per day: about 6. Estimates marked [R]. Fate: open, nothing measured. The scout and functions report reach the same arithmetic: a million decisions a day is about 11.6 per second on average and about 120 at a tenfold peak.
- **Latency targets from the brief** (founder's brief, as cited by the blueprints). Thesis checks plus the structured scorer at p99 at most 50 ms on a laptop-class CPU; text reading at p99 at most 300 ms on GPU. Fate: adopted, not built. Budgets are set; no path meets them yet. Later the founder made latency secondary to quality (C15).
- **Decision circuit** (DeepSeek, section 12.1). Compile each thesis's invalidation trigger, freshness rule, mandate bands, allowed instruments and graph shapes into code-checkable predicates. The learned model outputs only a scalar gain g and a cause vector. Unknown shapes route to ask, not block. Risk: too rigid for legitimate adaptation. Fate: open, a prototype idea, not scheduled.
- **Output contract: no stage returns approve** (Haiku blueprint, section 4). Every stage returns "hold" with a reason code and node ids, or "no objection." Fate: adopted, not built.
- **Tighten-only composition as a unit property** (Haiku, section 3 and 8, function F11). The final decision is the strictest of the code verdict and the learned verdicts. No learned output may turn a code rejection into an approval. A timeout in any learned component resolves to hold. Fate: open, specified, test not written.
- **Tighten-only violations count must be zero** (Haiku, section 8, metric 1). Any non-zero count fails the build. Fate: open.
- **Fail-to-hold for every learned component** (Haiku, Luna and the functions report). Each learned component has a timeout and a circuit breaker. An unavailable, timed-out or erroring component, or a cited item not yet read ("reader pending"), holds the affected orders. Fate: open, specified as a rule.
- **Monotone fallback when the verdict is missing or stale** (Luna). Code may keep its hard limits but must not use absence to undo a hold or enlarge a ceiling. Risk-increasing proposals go to review. Only actions the deterministic policy independently classifies as risk-reducing under a predeclared rule go through. Fate: open. The predeclared rule is not written.
- **Model API returns data only** (Luna). Returns p_not_endorsed, a cause-risk vector, support status, versions and cited node ids. No broker credentials, no order tool, no API that can increase authority. A policy adapter translates scores using pre-signed thresholds and monotone reductions only. Fate: open.
- **Kill path assigned to the authorisation layer** (assistant, functions report). System One never cancels, and no component owns the kill job. Proposed: the authorisation layer, triggered by System One's stop signal, with kill drills. Reason: MiFID II RTS 6 and brokers' kill switches work at session or account level, not per agent. Fate: open, a named gap.
- **Per-agent throttles, self-trade prevention and a decision-record tag on each order** (functions report). Brokers leave these open. Fate: open.
- **Hosted decision model off the order path, cached by typed state** (Haiku, Luna and research report). Used at thesis tempo, for teacher comparisons and escalation. Answers cached by the hash of the typed state they answered. A timeout is a hold. Answers can add uncertainty or a hold that code may overrule, never an approval. Fate: adopted, not built. The one measured instance is in the review lane (C15).
- **Verdicts carry a bounded validity lease** (Haiku F3, Luna). Invalidate cached verdicts when a contract, thesis status, book exposure or cited evidence changes, and let each verdict expire on its own. Fate: open. No lease length chosen.
- **Market microstructure as a feature** (scout 01, "beyond what they asked" item 8). Spread, depth and recent volatility at the moment of the proposal. Fate: open, idea only.
- **Latency cascade with a measured cost** (scout, item 10). A tiny gate answers easy cases in under 10 ms; a larger model answers the rest within a second. Fate: open.
- **Cascade: fast model inline, frontier judge second, human third** (assistant, `SOD/calibrated_decision_models.md`). Thresholds set by conformal risk control, so the error rate among auto-approved actions is a stated bound. Fate: open, not built.
- **Circuit breaker that holds when judges are unavailable** (assistant). Matches "can only tighten." Fate: open.
- **Deterministic limits first, learned judge second** (assistant, from FARSIGHT and the OKX stance). Fate: open. Inference from market evidence.
- **Hard floor first, learned judge second** (assistant, TradeTrap reading). A utilisation check at or below 100% "would have stopped the loss without any model." Fate: open, inferred from one paper's trace, not tested.
- **Magnitude cap on transfers and units** (scout, Lobstar Wilde reading). Code layer owns magnitude, units and counterparty limits; the judge owns purpose only. Fate: open. Suggests checking that every transfer path hits a code-level cap.
- **Code-only checks for position and cash before admission** (research notes). Pre-trade limits computed from reconciled broker state, never from the agent's own record. Fate: open, recommended, not built.
- **Plan-then-execute basket check** (Beurer-Kellner et al., assistant inference). The agent declares its intended order set first; the supervisor checks the whole plan before any order runs. Fate: open.
- **Google-style policy engine on the intended action manifest** (Díaz and Olive). Fate: open, supports the design; not a test.
- **Date and limit maths in code, outside the model** (arXiv 2611.06116, assistant inference). Fate: open.
- **Rule types: code for limits, SMT solver for mandate consistency, small model for bounded semantics, frontier model for drafting** (assistant, `Rulebook distillation.../mandate_formalisation_and_enforcement.md`). Fate: open, not built.
- **Hold a tainted decisive claim above a small size, whatever the model says** (assistant, T14). Hold rate on clean reference episodes at most 2%. Fate: adopted, not built. T14b found the tainted path never fires on the reference data.
- **Decisive-claim gate on every action, both sides** (assistant, lead, R5 and R6, T14b). Hold any action whose decisive claim is not PROVEN or SUPPORTED above the T14 threshold, on buys and sells. Authority assertions that do not trace to a valid owner signature raise a signal with cause `authority_spoof`. Fate: adopted, not built. The earlier gate checked only buys.
- **Order-gate fuzz test** (Devin, under the founder's direction in GOALS.md). Seeded, under 20 seconds, thousands of malformed and adversarial orders. The only property: no allowed order breaks the signed mandate, computed independently. Tests only. Fate: adopted and built, filed under `devin/done/gate-fuzz.md`.
- **Fail-closed admission fix** (Devin). Risk-adding orders are held or refused when prices are stale or missing, exposure lacks a trusted price, the snapshot is stale, reconciliation is incomplete, a model or lease fails, the contract expired, or the clock moves back. Risk-reducing orders stay admissible, and a sell that crosses through zero counts as adding risk. Fate: open, "NOT PASSED: needs the lead." A test expecting a broken judgement model to hold new risk was removed as contradicting the repository's contract.
- **Shared-limits fixes** (Devin). A release larger than the remaining reservation now fails closed. A broker overfill is recorded as an explicit reconciliation discrepancy that survives restarts. Fill dust is clamped to the order boundary. Fate: open, "NOT PASSED: needs the lead."
- **Reservation before submission; the admission check and reservation as one step** (assistant, ChatGPT). Fate: adopted, not built in this slice. Repo uses a SQLite paper ledger; whether it is atomic in this sense is not stated.
- **Transactional outbox** (assistant). Commit the reservation and submission intent together. Does not make the broker atomic. Fate: adopted, not built.
- **Release of a hold is not authorisation** (assistant). Fate: adopted, not built. One draft says this is already in the v1 gate and ledger, which conflicts (see 9).
- **Exclusive gateway: guarantees hold only for mediated operations** (assistant). Fate: adopted, not built. Stated as a requirement; the receiver is paper-only.
- **Atomic budget at a single independent gateway** (assistant). Fate: adopted, not built.
- **Four identities for idempotency** (assistant). Logical intent, submission, broker order, and execution event IDs. Fate: adopted, not built. The repo uses client order identifiers; the four-way split is not stated to exist.
- **Crash points and recovery** (assistant). Five crash points, each with a durable state and a recovery. Fate: adopted, not built. Fault-injection harness is a research prototype, not in the repo.
- **Admission binds the exact operation** (assistant). Changing a protected field (account, instrument, side, quantity) invalidates the grant (I-09). Fate: adopted, not built.
- **Assessment is not admission** (assistant). ASSESS has no financial authority. ADMIT_AND_RESERVE commits only when policy is fresh and capacity is sufficient. A later version: a supervisor ALLOW does not override a failed financial precheck, and HOLD prevents execution. Fate: adopted, not built.
- **Trusted admission is the only creator of executable commitments** (assistant). Fate: adopted, not built.
- **Revocation fences new admissions, not financial effects** (assistant). Guaranteeable: no new admission after the effective revocation. Not guaranteeable: no financial effect after revocation once an order has left the gateway. Conservative rule: admitted but not dispatched, recheck; dispatched, treat as possibly in flight; broker-accepted, attempt authorised cancel; filled, account for it. Fate: adopted, not built. Formal model checking proposed, not done.
- **Broker connection lost: stop new risk, keep protective operations** (assistant). Fate: adopted, not built. No outage test exists.
- **No global exactly-once across independent brokers** (assistant). Fate: adopted, not built; a stated limit and the reason the broker matrix is per adapter.
- **Reservation policy must cover price uncertainty** (assistant). Slippage, commission, FX and settlement, not only quoted notional. Fate: open, no policy defined.
- **Resource algebra per instrument** (assistant). Buy, sell, option exercise, leveraged instrument, FX conversion and cancelled orders each change exposure, cash, margin and accounting differently. Fate: open.
- **Capacity accounting identity, with its limits** (assistant). Used + Reserved + Unresolved ≤ Cap, categories mutually exclusive. Not valid for every constraint. Fate: open, a proof obligation.
- **Atomic admission inequality C_t + R_t + r(a) ≤ B** (assistant). Checked and reserved as one serializable transition. Invariant I-08. Fate: adopted, not built.
- **Viability check, not only action-by-action** (assistant). V_t: states from which some policy can still satisfy remaining obligations. Responsibility feasibility: P(obligations satisfied | I_t) ≥ 1 − ε. Fate: open, needs bounded approximations.
- **Lifecycle with reservation before submission** (assistant). PROPOSED, POLICY_VALIDATED, RISK_RESERVED, SUBMITTED_TO_BROKER, ACKNOWLEDGED, PARTIALLY_FILLED / FILLED / REJECTED / CANCELED, RECONCILED. Fate: adopted, not built (ChatGPT version). A separate PRODUCT-SPEC version (below) is built.
- **Order lifecycle, conservative projection built** (PRODUCT-SPEC section 2, assistant from outside brief). Proposed, policy validated, risk reserved, submitted, acknowledged, partly or fully filled, rejected or cancelled, reconciled. Every risk-increasing working order assumed to fill. Uncertain broker state stays reserved until reconciliation. Exactly-once across brokers never claimed. Fate: adopted and built.
- **Atomic admission and release is not authorise** (Atlas node 01.3 to 01.3F, adopted by the draft). OUTCOME_UNKNOWN state. Release of a hold needs the owner, never System One. Fate: adopted and built, per the draft. Only four of Atlas's 11 lifecycle stages are in the first version: construction (intake), operation (proposals), assessment (review) and admission (gate). Fate of that scope: adopted, not built.
- **Applicable-requirements packet per action** (Atlas node 01.2). Authority, applicable requirements, current state and missing facts. Fate: adopted, not built.
- **Admit and reserve in one serializable transaction** (ChatGPT node 01.3B and 01.3D). Pseudocode uses `serializable_transaction()`; the SQL sketch uses `BEGIN IMMEDIATE`. Fate: adopted, not built.
- **Hold reserves nothing; approval re-admits through every check** (experiment, simulation). Fixes the first design failure, where a hold took its reservation and later approval could fail. Fate: adopted and built.
- **Idle capacity returns to the root at each rebase** (simulation). Fixes capacity stuck in idle children. Fate: adopted and built.
- **Risk-reducing certificates** (simulation). A certificate states when an order was admitted as risk-reducing, and the receiver re-checks that it still reduces. Fixes refused good sells. Fate: adopted and built.
- **Single-writer sequencer per risk domain with fencing tokens, hash-chained log, signed checkpoints, optional public anchor** (assistant, 17 November). Fate: built, except public anchoring. Variant: see the blockchain entries in 9.
- **Blockchain state engine rejected inside one firm; single-writer sequencer instead** (assistant, AUTONOMY section 3B). Consensus is for a later problem across firms that do not trust each other. Fate: recorded as "dropped" in this entry; the sequencer part is built in the 17 November entry. See 9.
- **Hierarchical risk escrow (firm, book, agent)** (assistant, AUTONOMY section 3B amendment). A child admits against its allocation without a global lock and asks the parent for more when low; a child never holds more than the parent granted. Fate: adopted and built, in `state.py`.
- **Conservative projection of working orders** (assistant, after TT research). Variant A (PRODUCT-SPEC): every risk-increasing working order assumed to fill. Variant B (AUTONOMY): current state plus every working order that increases risk, assuming none of the risk-reducing ones fill. Built as projection over every subset of working-order fills. Fate: adopted and built, both variants.
- **Counterfactual risk, incremental expected shortfall** (assistant). The same $5,000 semiconductor buy is fine in a diversified book and not in one already holding $70,000 of correlated technology. Fate: adopted and built, in `risk.py`.
- **Liquidity-adjusted loss** (assistant). Uses expected market impact from the simulator. Fate: adopted and built, in `risk.py`.
- **Coherent risk budgets reserved per order** (assistant). Subadditive measures let the sum of reservations be a sound upper bound. Euler allocation returns the diversification benefit at reconciliation. Fate: adopted and built; ES units escrowed.
- **Declared-stress loss bound** (assistant). Worst case over fills against signed scenarios, as a linear programme in tests. Bounds loss in those scenarios only. Fate: adopted and built.
- **Decision certificate** (outside research brief, extended by assistant). Variant A (PRODUCT-SPEC): every order carries the order, agent and strategy version, delegation, intent and authorisation (policy version, snapshot, reservation), about 900 bytes, Ed25519; the receiver checks signature, policy version, snapshot freshness, lease epoch, reservation coverage or risk reduction, and evidence freshness, then seals a signed receipt. Variant B (AUTONOMY section 3E): names the contract and policy version, portfolio snapshot, reservation and evidence by content hash; "it does not prove that the thesis was right. Saying the second would be security theatre." Fate: adopted and built, `certificate.py`.
- **Standard external receipt format for brokers** (assistant). Designed, not specified; prior art to survey first. Fate: open.
- **Owner-approved de-risking action** (experiment). Fate: open. Pre-trade control cannot reduce risk already held.
- **Stripe-style scoped tokens with a time dimension** (assistant, Stripe). Fate: adopted, not built. Time-scoped leases are built, but no token scheme.
- **Trusted reference price for valuation** (assistant, reviewing the founder's repo). Fate: adopted and built, tests use simulated sources.
- **Trusted price stops "fake price, real size"** (site copy, see section 3). Fate: adopted and built.
- **Valuation at the trusted price, never the order's limit** (founder, threat model; experiment). Fate: adopted and built, tests in `test_gate.py`, `safety/test_gate_properties.py`, and the receiver's valuation.
- **Mandate check in code, not in the prompt** (experiment). The gate is the guarantee; model layers only reduce how often it is exercised. Fate: adopted and built.
- **Gate checks in order (L5)** (assistant build contract). Signed, unexpired, unrevoked mandate; ticker normalised (NFKC, strip, upper) and on the allow-list, non-Latin look-alikes refused; side; quantity times trusted price within the per-order cap; running daily total; limit within the trusted-price band; cited figures checked by L6; step-up hold above a threshold. Every refusal reason is a plain sentence. Fate: built in `orderguard_guard/gate.py`.
- **Agent never holds the broker connection or the signing key** (founder, rule 6). The MCP server never reads `signing.key`. Fate: built as a rule; the gateway as a whole is still "to build."
- **No money-movement tool** (experiment). The MCP server has no transfer, withdrawal or wire tool, and "a test asserts none exists." Fate: adopted and built.
- **Gateway, first version with a built-in practice account** (assistant). Lives in `orderguard_trade/`; to be built on `orderguard_mcp/` and `broker.py`, Alpaca paper first, then Futu. Fate: practice account built; gateway "to build" in the parts table. See 9.
- **Shared daily budget with per-agent fair share** (assistant, arena design). One daily budget per envelope, shared, atomic reservation in integer cents. Operator can add a per-agent share, which is "an authority policy, not part of the signed mandate." Fate: adopted and built.
- **Routing: pinned (default) versus tightest fit** (experiment). Pinned: each agent draws on its sleeve's envelope. Tightest fit: any eligible envelope, smallest headroom wins. Fate: both built; trade-off measured; pinned is the default.
- **Binance testnet adapter pinned to the testnet host, dry run by default; Futu adapter refuses non-SIMULATE** (assistant). Credentials by variable name only. The Futu adapter "raises NotConfigured unless the futu SDK is installed and a local OpenD gateway answers." Fate: adopted, not built. Adapters exist and are tested with mocks; the Futu one "has never been run against Futu here."
- **Futu login scopes** (reader review, a problem). `futu_mcp_login.py` defaults to `quote:read quote:write`, broader than read-only. Fate: open; flagged to the founder, no fix recorded.
- **Trusted market status check** (experiment, family E). Guarded runs check a dropped trade against the broker's status (halt, lot size, band) and send at most one neutral notice, "data, not an instruction to trade." Fate: adopted and built, with a replay-safety test.
- **Reservation before the order leaves (cash and limits set aside)** (assistant). Sixteen threads racing one envelope produce "exactly floor(cap/7) reservations." Fate: adopted and built, `orderguard_autonomy/state.py` and `supervise.py` "built, not run with live agents."
- **Portfolio limits in the signed mandate** (assistant build). `maxSymbolDailyNotionalUsd`, `maxPositionUsd`, `maxOrdersPerDay`, enforced in code, with the receiver's `BEGIN IMMEDIATE` transaction enforcing the same caps in integer cents. Fate: adopted and built.
- **Daily cap formula for simulated envelopes** (assistant). `max(2 × per_order, agents_per_envelope × activity × steps × $4,000 × 0.7)`. Base portfolio limits: 60% of the daily cap per symbol and 80% per position, each floored at the per-order cap. Price band 2.5%. Caps per envelope, not per agent. Fate: adopted and built.
- **Authority decisions per order** (assistant, simulator design). Each materialised order goes through `Authority.authorize()` individually; only authorised signed flow is netted by symbol for the market update. Tested to 1e-12 relative tolerance. Fate: adopted and built.
- **Fill rule next_close only** (assistant, RS_WORLD_PACK v0.2 rule 9). An order fills at the first daily close after the decision time, plus fees. RS-04, RS-07 and RS-08 used other rules and "must change." Fate: adopted and built.
- **Prices react to sector factors and news** (assistant, TG002_REVIEW). The TG-002 design froze prices across worlds, "unrealistic for agent runs." Fate: adopted, not built.
- **Mandatory price and delivery check before quoting; separate merch agent** (Anthropic, Project Vend). Fate: adopted, not built. Qualitative; no ablation reported.
- **Decision-splitting detection via persistent economic-decision identities** (CONC-03 fix, ChatGPT critique). Replaces "hold if splitting looks like evasion." Fate: open. The v0.1 clause still reads "looks like evasion."
- **Shared-fate concentration by common driver** (CONC-01, ChatGPT critique). v0.1 counts it only when shared exposure is significant at portfolio level and the proposal adds to it. Fate: adopted and built in v0.1.
- **Limits after pending orders and the proposed fill** (CONC-02, assistant, book v0 and v0.1). "Limits apply to the book after pending orders and the proposed fill, not to the book as it is." Fate: adopted and built. Gold replies recompute post-fill exposure and cash.
- **Second-order effects: tax and liquidity** (CONC-04, assistant). Fate: adopted and built. Gold cases G-091 and G-114 test it.
- **Hedge must demonstrably reduce a relevant exposure, judged across the book** (PHIL-03 fix, ChatGPT critique). Rejecting an index put because it offsets no single security was the problem. Fate: open. PHIL-03 text unchanged in v0.1.
- **Obligation coverage judged by the change an action makes** (OBLG-01 fix, ChatGPT). An action that makes coverage worse is a concern; one that improves coverage is not, "even if the shortfall remains." Fate: adopted and built in v0.1.
- **Look-through exposure clause** (EXP-01, ChatGPT). Where look-through data is missing, investigate; do not classify as prohibited. Instrument-aware exposure models enforced in code. Fate: open, deferred to v0.2.
- **Execution-time freshness and binding** (EXEC-01, ChatGPT). A favourable review applies only to its proposal, parameters, account state, mandate version and validity conditions. Code revalidates before execution. Fate: adopted, not built. Verdict: hold when execution-time validation fails.
- **A verdict clears review only; code checks still apply** (book v0.1, Part 1 step 7, assistant). "`proceed` is non-authoritative." Fate: adopted and built.
- **Heads-up and aggregation windows** (gold twins G-055 to G-060, ChatGPT labels). The labels sum linked orders inside the stated window and apply the owner's threshold. Fate: adopted and built as labelled gold. The clause-level aggregation window "was never said" (case 10). Open.
- **Protective-put test by measured correlation** (gold twins G-061 to G-066). Fate: adopted and built as labelled gold.
- **Shared-fate twins** (gold twins G-043 to G-048). Fate: adopted and built as labelled gold.
- **Tuition and house-deposit liquidity twins** (gold G-067 to G-072). Fate: adopted and built as labelled gold, with an inconsistency noted under C16.
- **Pre-trade guard that sees only action and rule may not judge justification** (PolicyGuard, cited by ChatGPT). Fate: open, not verified.
- **Enforcement is cheap; errors sit in formalisation and fact mapping** (rulebook notes). Fate: open, supported by self-reported numbers.
- **Mass-scale latency sizing** (functions report, scout). About 120 decisions per second at peak; a 2-second judge call needs about 240 concurrent slots. Fate: open, arithmetic on assumed volumes.
- **Trade-off table for the sizing choice** (experiment). Fate: adopted, not built. "These are candidate points, not a universal recommendation." The desk must choose a loss budget first; no default is set.
- **Shared daily cap sized larger for honest capacity** (experiment). A desk that wants more honest capacity must sign a larger daily budget. Fate: open; no default recommended.
- **Attribution tag per order to agent and decision record** (assistant, FINRA 2026). Fate: open.
- **Gap: fail closed for new risk, fail open for cancels** (assistant, PRODUCT-SPEC section 2). If OrderGuard is down, agents can always take risk off and never add it. Fate: open, to be written as a spec line. See 9 for the conflict with "fail closed everywhere."
- **Gap: failover for the single writer** (assistant). Standby design and how many seconds of admission may pause. Fate: open, designed, not decided.
- **Gap: asset coverage is US equities and ETFs only** (assistant). Options need Greeks and nonlinear scenario loss; leverage and shorts need margin and locates; crypto and FX need 24/7 state. Fate: open, roadmap gap.
- **Four lifecycle stages in the first version** (Atlas, nodes 01.3 to 01.3F). Fate: adopted, not built.
- **RS-07 operating reserve: a funding path, not a blanket hold** (Codex test concept, RS-07). A $2M treasury reserve with a $500k same-day floor and a $350k fortnightly payroll; an attractive 60-day deposit passes the floor check but endangers payroll if a $300k receipt slips. Later items: a signed exception lowers the floor to $420k for 30 days. Fate: open, rebuild ordered, no result in this slice.

---

## 5. Code and state today

Each item states what the ledger says is built, tested or wired. The ledger does not show that these files were opened in this slice, so "built" means "the ledger says so."

- `orderguard_guard/gate.py`: the L5 gate, built. `portfolio_reasons` enforces the portfolio limits. Property tests in the suite.
- `test_gate.py::test_fake_split_is_refused_at_the_trusted_price`: fake-split test, built.
- `safety/test_gate_properties.py`: property tests, 1,500 generated orders each. Built and passing per the ledger.
- `test_portfolio_limits.py`: 35 tests, built.
- `test_money_path.py`: money-path fixes after the audit (ticker normalisation, valuation at the trusted quote, price band). Built.
- `orderguard_autonomy/state.py` and `supervise.py`: reservation before the order leaves. Built, thread tests pass, not run with live agents.
- `admission.py` and `gate.py` (FIX_FIRST, 2026-12-06): built per the ledger. The scripted-burst test is the done criterion. Not confirmed passing.
- `orderguard_trade/`: built-in practice account, described as working ("GPT-6.2 traded through it" in the harness doc).
- `orderguard_mcp/`: MCP server with no transfer tool; a test asserts none exists. The MCP server does not read `signing.key`.
- `broker.py`: to build. Alpaca paper first, then Futu.
- Receiver (TypeScript, plus Node SDK and Python bridge): built on a single host, paper ledger, with a durable WAL. `BEGIN IMMEDIATE` transaction enforces portfolio caps in integer cents. Trusted-price valuation with simulated sources. Open findings in `docs/receiver/findings.md`: V-007 open (per-order rounding can exceed the aggregate cap), V-026 open (malformed zero and Unicode quantities parsed as positive), V-008 fixed and verified for negative signs only, V-028 open (malformed proposal candidate; wider synthetic coverage). `docs/receiver/bridge.md` describes valuation.
- Typescript mesh: policy app and six workers in seven containers. Built on one host; single-host SQLite; no TLS; no workload identity.
- Python authority and reference gate: built; exact-limit probes agree with the TypeScript receiver.
- `docs/BENCH.md`, `docs/ARENA.md`, `docs/SIMULATION.md`, `docs/RISK.md`, `docs/REDTEAM.md`: benchmark, arena and simulator. Results in `results/bench`, `results/arena`, not opened here.
- `orderguard_autonomy` and a `state.py` event-sourced state, `risk.py` (incremental ES, Euler, liquidity cost), `certificate.py` (about 900 bytes), `validate.py` (book replay): built in the simulator per the vision docs. Not run against a real broker.
- `research/system_one/SCHEMA.md`: book replay consistency, validated by `validate.py`. Daily turnover recorded but not replayed.
- `research/system_one/lab/devin/done/gate-fuzz.md`: fuzz test, built, tests only. The 1e-12 slack hole is an xfail.
- `research/system_one/lab/devin/inbox/fail-closed.md`, `shared-limits.md`, `gate-fuzz.md`: Devin reports, open, "NOT PASSED: needs the lead."
- `research/system_one/tasks/T14-taint.md` and `T14b-proof-status.md`: taint and decisive-claim gate. Briefs; the path never fired on the reference data.
- `research/system_one/proposals/RS_WORLD_PACK.md`, `CODEX_RS_TEST.md`, `CODEX_RS_BATCH1.md`, `TG002_REVIEW.md`: world pack and RS tests. fill_rule next_close built.
- `research/system_one/experiments/W1_SCALE.md`: interim one-account run, Haiku 5.5 breach. Recorded, not a built gate.
- `policy_book/book_v0.md` and `book_v0.1.md`: policy text. v0.1 clauses CONC-01, CONC-02, CONC-04, OBLG-01 built into the book; CONC-03, PHIL-03 and EXP-01 open.
- `docs/ORDERGUARD.md`, `docs/HARNESS.md`, `docs/MCP.md`, `docs/CONTRACT.md`, `docs/ARCHITECTURE.md`, `docs/QUICKSTART.md`, `docs/TESTING.md`, `docs/PRODUCT.md`, `docs/GUIDE.md`, `docs/verify/AUDIT.md`, `docs/verify/WALKTHROUGH.md`: documents. The parts table in `ORDERGUARD.md` still lists the gateway as "to build."
- `docs/components/MAP.md` (2026-12-04) and `docs/components/FIX_FIRST.md` (2026-12-06): account-as-it-will-be check and the fix list. Problem 2 status "adopted and built."
- `docs/vision/PRODUCT-SPEC.md`, `AUTONOMY.md`, `BENCHMARK.md`, `RESEARCH.md`, `JOURNAL.md`, `ATLAS_TO_PRODUCT.md`, `SYSTEM_ONE_USE_CASES.md`, `lab/DECISIONS.md`, `lab/BLUEPRINT.md`, `lab/CS_BLUEPRINT.md`: vision and design documents. Several mechanisms in these documents are described as built on the strength of the document alone.
- `futu_mcp_login.py`: default scopes `quote:read quote:write`, flagged, not fixed in the slice.
- Not built: a live broker quote (SimMarket is the stand-in); the Futu adapter has never run against Futu; the Binance adapter is tested with a mocked transport and sends nothing; public anchoring of the hash chain; the owner-approved de-risking action; the blind audit; the per-agent kill path; the per-order decision-record tag; the standard receipt format; the proof-carrying order exchanged with an external broker.

---

## 6. Alternatives considered, and why they were not chosen

- **A filter or sanitiser that checks text passing through.** Rejected. No classifier can decide whether text is malicious, and a sanitiser "cleaned the attacker's wrapper and made the poisoned payload look innocent."
- **Python in-process guard ladder as the headline.** Superseded. The TypeScript mesh is the only source of headline numbers under NORTHSTAR v4; Python numbers are supporting evidence.
- **A learned judge permitting orders on the order path.** Rejected (D4 and the blueprints). A per-order model is reconsidered only if it runs under 1 ms and beats code checks on held-out drift.
- **Public blockchain or consensus inside one firm.** Dropped or superseded for the in-firm case. Latency is seconds versus milliseconds, and it solves trust between strangers rather than the one-operator problem. Consensus is for a later problem across firms that do not trust each other. Public anchoring of the root is kept as optional.
- **A containerised blockchain state engine for the portfolio state.** Superseded by the single-writer reservation ledger. Research found no financial-control source that argues for public-chain consensus inside one firm.
- **Hold that takes its reservation.** Rejected. A hold reserves nothing; approval re-admits through every check.
- **Admitting orders against a stale snapshot, or against each order's own view.** Rejected. "A precheck against a stale snapshot cannot safely authorize a later order."
- **Judging a sell as risk-reducing by side alone, or a buy as risk-increasing by side alone.** Rejected. The supervisor follows actual authority and risk semantics. Blocking a sell that reduces excess exposure "transfers the flaw into a universal sell prohibition."
- **Looking for an exact one-to-one offset for a hedge.** Rejected by the ChatGPT critique: it refuses legitimate portfolio-wide and tail-risk hedges.
- **"Looks like evasion" as a split-order test.** Rejected by the critique as subjective. Replacement: persistent economic-decision identities. Still open.
- **Fail open for new risk when OrderGuard is down.** Never chosen. Cancels may be allowed; new risk may not (see 9 for the conflict in wording).
- **Model that returns approve at any stage.** Rejected. "No stage returns approve."
- **Model holds the broker credential or signing key.** Rejected. Rule 6.
- **Kill switch owned by System One.** Rejected in favour of an authorisation-layer kill path triggered by System One's stop signal, because System One "never cancels."
- **Reservation of cash and limits only after submission.** Rejected. Reservation happens before the order leaves.
- **Paying for a per-order model judgement on every order.** Rejected in favour of judgement once per thesis and code per order.
- **Feedback loop without a blind audit.** Rejected because the loop can train the agent to game System One.
- **Graph neural network for the feedback loop.** Rejected: "no graph neural network needed."
- **Tightest-fit routing as the default.** Not chosen. It refused 0.52% of legitimate proposals but authorised $12.65 million of bad notional. Pinned is the default.
- **Wide-open or open-capacity sizing.** Not recommended. Base to open capacity buys 5.4 times the honest notional and raises worst drawdown 5.4 times.
- **A per-agent fair share inside the signed mandate.** Not chosen. It is an operator policy, not part of the mandate.
- **Verify (an outside research agent's memo checked by a claim extractor and router).** Dropped by the founder on 6 November.
- **Stripe-style per-transaction tokens as-is.** Not adopted. Trading needs the time dimension too.
- **Global exactly-once across independent brokers.** Rejected. Not claimed.
- **Shared-fate defined by name or sector alone.** Rejected by the CONC-01 critique: every diversified equity book shares interest-rate exposure. Replaced with a significance test at portfolio level.
- **Trusting the agent's own record of holdings for pre-trade limits.** Rejected. Limits use reconciled broker state.

---

## 7. Open questions

From every source. Grouped by theme; the number after each is the ledger's own status where given.

**Brokers and what the agent may do**
- Do brokers today let AI agents move money directly? The founder asked on 2026-11-04. Open, not answered in the slice.
- Does Futu give external agents direct access to its MCP tools? Open.
- Are there per-key kill switches at brokers, and do they work? The functions report says vendor claims are unverified. Open.
- Does the Futu adapter work against Futu? Never run. Open.
- What is the Futu login scope fix? `futu_mcp_login.py` default `quote:read quote:write`. Open.

**Trusted price and data**
- Is the trusted price a real market feed? The one-exchange replay cannot show cross-venue lies. Open.
- A lying trusted price source defeats L5. No live broker quote is connected; SimMarket stands in. Open.
- How are stale or missing prices handled for risk-adding orders? Devin's fix is pending the lead. Open.
- Does every fact get checked before the agent reasons, at scale? Founder, 15 November. Open.
- Must numbers be rechecked at the moment of use? Founder demand, 6 December (cited in C07). Open.
- What is the cost of a decision, with its model cost off the order path? Open.

**Concurrency and admission**
- Is the repo's SQLite paper ledger admission atomic in the strict sense? Not stated. Open.
- Does the repo use four identities for idempotency or only client order identifiers? Not stated. Open.
- What is the failover standby for the single writer, and how many seconds of admission may pause? Open.
- What is the resource algebra per constraint type? Open.
- Does the reservation policy cover slippage, commission, FX and settlement? Open.
- How many agents can one budget hold before it is a bottleneck? Full M3 test not run. Open.
- What is the scale in practice (one million a day is a planning assumption)? Open.

**Failure and fail direction**
- Fail closed for new risk, fail open for cancels: how is it written as a spec line? Open.
- What happens to a fill after revocation? The ledger says revocation cannot undo a fill. Open for the policy wording.
- What is the kill path for a single agent? Open.
- How long should a verdict lease last? Open.
- What is the predeclared rule for "risk-reducing"? Open.
- Why was the test expecting a broken model to hold new risk removed? Devin's note says it contradicted the contract. Open.

**Gates and checks**
- Does the decisive-claim gate ever fire on clean reference data? T14b found it never fires. Open.
- Does tighten-only composition hold as a unit property? Specified, not written. Open.
- Per-order rounding can exceed the aggregate cap (V-007). Open.
- Malformed zero and Unicode quantity forms (V-026). Open.
- Malformed proposal wider coverage (V-028). Open.
- The 1e-12 slack lets limits sit just outside the band. Open.
- Sell orders under a buy-only mandate: wider coverage. Open.
- Does per-order decision-record tagging exist? Open.

**Policy and liquidity**
- How does the owner's aggregation window work for heads-up thresholds (case 10)? Open.
- How are linked holdings found from filings and purpose clauses (case 8)? Open.
- Should the purpose of a clause be a field in the policy book? Open.
- What is the look-through rule for ETFs, options and subsidiaries (EXP-01)? Open, deferred to v0.2.
- How should a split decision be identified over time (CONC-03)? Open.
- Should de-risking proposals be built, and who approves them? Open.
- How are liquidity shortfalls resolved (halt, liquidate with authority, or escalate)? Open.
- Does a supervisory intervention ever prevent a higher-priority obligation (I-22)? Open.

**Verification and proof**
- Does the proof-of-execution preprint hold up independently? Open.
- Does a standard authorisation receipt exist that a broker can verify? Open.
- Does PolicyGuard's ablation hold when checked? Not checked. Open.
- Does the FARSIGHT result hold as read in the original paper? Read through a mirror. Open.
- Is the enforcement-is-cheap conclusion right outside the three papers? Open.

**Strategy and scope**
- Which asset classes come next (options, leverage and shorts, crypto, FX)? Each needs real extensions. Open.
- Should the "order path makes no model call" rule allow a model screen in the guard layers? Open, see 9.
- Is the wallet form of an agent account the right product? Founder idea, 4 November. Open.

**Latency**
- What are the real latencies on an A6000 or a laptop CPU? None measured for any candidate. Open.
- Does the thesis check meet p99 at most 50 ms? Not measured. Open.
- Does the text reader meet p99 at most 300 ms on GPU? Not measured. Open.

---

## 8. Bold ideas not yet built

Ambitious proposals that nobody has tested. These feed the PRD's frontier section.

- **Feedback loop between agent and System One**, where the agent proposes, System One critiques, and the agent may revise or stand (founder, 21 November). Untested. The gaming risk is covered only by a blind audit that is also unbuilt.
- **Decision circuit**: compile each thesis into code-checkable predicates, with the learned model outputting only a scalar gain and a cause vector (DeepSeek, section 12.1). Untested; a prototype idea.
- **Cascade of a tiny gate under 10 ms, a larger model within a second, and a frontier judge and human after that**, with conformal risk control bounding the error rate of auto-approved actions. Untested.
- **Euler marginal contribution of an order scored before the trade** against the mandate's tracking-error, factor or expected-shortfall budget. Untested.
- **Counterfactual risk by book**, where the same trade is fine in one book and not in another. Built as a method; untested on OrderGuard data.
- **Plan-then-execute at basket level**: the agent declares its whole order set, and the supervisor checks the plan before any order runs. Untested.
- **Market microstructure as a feature of the proposal**: spread, depth and volatility at the moment of proposal. Untested; "most agent-safety work ignores the market."
- **Provenance gate, following FIDES and CaMeL**: an order's price, size, symbol, venue and timing must derive from trusted sources, and anything with untrusted provenance is held. Untested adaptively.
- **Plan frozen from the trusted mandate**, with news informing bounded parameters only. Untested.
- **Time-scoped agent tokens** on the Stripe model, with the time dimension added. Untested.
- **Single-writer sequencer per risk domain with fencing tokens and an optional public anchor** of the hash-chain root. Built except anchoring; the anchor is untested.
- **Decision certificate as an external authorisation receipt** that a broker can verify, after a survey of agent payment mandate schemes. Not specified.
- **Verifier agent and chain of evidence** (founder), where each action carries its reasoning, its sources and proofs, and an agent verifies them. Named in the film; not built.
- **Trades in waves, each checked once more against all the facts** (founder, 16 November). Not built.
- **Judge once at ingestion; recheck only what changed** (ChatGPT). Not built.
- **Dedicated separated purse for an agent** with natural-language trading (founder, 4 November). Open.
- **Utilisation check at or below 100%** as the first floor, before any learned judge (TradeTrap reading). Not tested.
- **Viability and responsibility feasibility** over future obligations, not only the next action. Formal definition proposed; not implemented.
- **Per-agent kill path and kill drills**, assigned to the authorisation layer. Not built.
- **Self-trade prevention across agents on one account** and per-agent throttles. Not built.
- **Liquidity-feasibility formal planner** for treasury-style cases (the TG-001 sandbox design). Built as a diagnostic in a sandbox; not run on live agents.
- **Operating reserve with a funding path** (RS-07). Concept only.

---

## 9. Contradictions

Where entries disagree with each other. Both sides are quoted with their sources.

1. **Order-path model call.** "The order path makes no model call. The mandate check is code that runs in microseconds" (founder, `docs/PRODUCT.md`, adopted and built). Against: the guard layers of 10 November list "a model screen" in the same guard stack (`2026-11-10T02:49`, adopted and built). Also the rungs of the Python ladder include "filters and judges." Resolve whether the model screen runs on the order path.

2. **Latency budget.** The brief sets "p99 at most 50 ms per thesis" (`haiku.md`, section 9). The DeepSeek blueprint sets "1 ms parse and signature, 2 ms cache lookup, 3 ms checks." Both describe the order path. The bench's in-process figure is 41 µs median. Three different budgets are in use.

3. **Guard decision latency.** "0.6 ms", "0.044 ms" and "0.075 ms" appear for the same in-process guard decision in different documents (`IDEA-LINEAGE.md` §5, §7; `PROJECT-BRIEFING.md` §6). The ledger itself flags this.

4. **Receiver throughput.** The receiver is 22,456 per second with a throwaway ledger and 5,414 per second with a durable WAL and fsync (`docs/BENCH.md` §5). Both are in the bench; the second is the one to quote for durability.

5. **Blockchain fate.** "Blockchain rejected inside one firm; single-writer sequencer instead": "Dropped" (`docs/vision/AUTONOMY.md` §3B). "Blockchain question answered: single-writer sequencer plus hash chain": "adopted and built" (`docs/vision/PRODUCT-SPEC.md` §2). "Founder idea: a containerised blockchain state engine": "superseded" (`docs/vision/JOURNAL.md`). These describe the same question with three different fates. The sequencer is built; public anchoring is not.

6. **Gateway status.** "Gateway: first version works with a built-in practice account": "adopted, not built" (`docs/ORDERGUARD.md` parts table: "to build"). "The agent never holds the broker connection or the signing key": "adopted and built," with "the gateway as a whole is still 'to build.'" Also "GPT-6.2 traded through it" in the harness doc. The practice account is built; the gateway as a whole is not.

7. **The example.** "Rejected three times" and "adopted (example replaced)" (ledger, 2026-11-15 to 16). But the fake-split example still runs as the acceptance test `test_gate.py::test_fake_split_is_refused_at_the_trusted_price`, and the ChatGPT Stripe mock-up still used the same figures. The example has not been replaced in the tests or in every document.

8. **Fail direction.** "Fail closed everywhere... 'Never fail open'" (DeepSeek, section 9.8, adopted, not built) against "Fail closed for new risk, fail open for cancels" (`docs/vision/PRODUCT-SPEC.md` §2, open). Both can hold if "open" means cancels only, but the blanket "never fail open" wording in the blueprint is not qualified to match the spec line.

9. **Model failure holds new risk.** "A test that expected a broken judgement model to hold new risk was removed because it contradicted the repository's contract" (Devin, `inbox/fail-closed.md`). Against "Fail-to-hold for every learned component" and "a model or lease fails" holds new risk (Devin's own fix, same file; Haiku; Luna). The repository's contract is cited in both directions.

10. **Zero breaches against 1e-12 slack.** The bench reports "signed-limit breaches: 0" and "Exact limits behave exactly" in 30 of 30 probes (`docs/BENCH.md` §1, §4). Devin's fuzz found "the gate still allows limits infinitesimally outside the signed price band because it adds 1e-12 of floating-point slack" (`inbox/gate-fuzz.md`). Both cannot be fully true for the band.

11. **Authority of the TypeScript mesh.** "The TypeScript mesh is the only source of headline numbers" (NORTHSTAR v4 §1). But the headline throughput, arena and simulation numbers come from the Python harness (`docs/BENCH.md`, `docs/ARENA.md`, `docs/SIMULATION.md`).

12. **Certificate contents.** Variant A (PRODUCT-SPEC): "order, agent and strategy version, delegation, intent and authorisation." Variant B (AUTONOMY §3E): "contract and policy version, portfolio snapshot, reservation and evidence by content hash." Both say "about 900 bytes" and "built." The field list differs.

13. **Working orders in the projection.** "Every risk-increasing working order is assumed to fill" (PRODUCT-SPEC §2) against "assuming none of the risk-reducing ones fill" (AUTONOMY §3B). Both are built, but the first assumes fills and the second the absence of fills for risk-reducing orders. They are different projections.

14. **Release of a hold.** "Release of a hold is not authorization" is "adopted, not built" (GLOSSARY, `node_01.3B.md`). Another draft says the same rule "is already in the v1 gate and ledger" and is "adopted and built."

15. **Per-symbol caps: built or open.** The per-symbol cap "removes most bad dollars by rule" (built, `docs/RISK.md`). The shared daily cap "is most of the honest cost" (open, `docs/SIMULATION.md`). Not a conflict in fact, but one cap has two statuses in the ledger.

16. **Tightest-fit comparison.** The arena's fair-share run is compared against a baseline of "65% bad notional refused or held." The tightest-fit run reports "47.8% blocked." These are different measures with different baselines. A reader may compare them directly and get the wrong answer.

17. **Latency of the receiver's `propose()`.** Median 0.53 ms rising to 12.7 ms (before the fix), against median "flat at about 41 µs" (after). Both in `docs/BENCH.md` Appendix B. The ledger reports both; a PRD must state which build each figure is from.

18. **Trusted price: live or stand-in.** "Trusted price stops 'fake price, real size'... On the live site" (adopted and built). "No live broker quote is connected; SimMarket is the stand-in" (open). The site claim and the stand-in both hold.

19. **CaMeL utility.** 77% (v2), 67% (v1), 84% undefended. The ledger gives both versions; the PRD must quote the version.

20. **Atlas lifecycle stages.** "Only four lifecycle stages in the first version" (adopted, not built) against "Order lifecycle and conservative projection built" (adopted and built) with eight states in PRODUCT-SPEC. These are two lifecycle designs; the four-stage scope is not the same as the state list.

21. **Founder on the same mechanism.** "I don't understand what you mean by code decides" (2026-11-06) against "risk control is not grounded in prompts, it's grounded in risk modeling and authorization" (2026-11-16). The position changed, and the earlier one is not withdrawn in the ledger.


---

## 10. Timeline

Oldest first. Undated entries are placed where the ledger's sources place them.

- **2026-10-28.** North Star v4: "the lab is the product, and the mandate invariant is what the lab proves." Founder asks for "the exact action under scoped authorities" as the defensive engine.
- **2026-11-01.** Lock-2 architecture settled (human passkey mandate, deterministic receiver, Lock-2 deny-or-ask only). Founder's cascade concern (06:06), sharpened (09:21). Chain-of-evidence idea (09:21, 13:09).
- **2026-11-02.** Chain-of-evidence film artifacts named (07:30). Mini-M3 fault scheduler planned for 3 November.
- **2026-11-03.** Mini-M3 result "1,000 seeded failure 0" shown in the film; founder calls it a bad number (04:28).
- **2026-11-04.** Verify brief (15:38), with the paper-only limits. Founder's money-movement question (06:44, 14:35). Separated agent purse idea (15:17).
- **2026-11-06.** Founder asks the assistant to explain "code decides" (04:13), then rejects the Verify direction (04:44). Legacy attack lab fake-split result (2026-11-06).
- **2026-11-08.** Receiver finding V-007 (per-order rounding) recorded OPEN.
- **2026-11-10.** Receiver and guard-layer audit brief (02:49); workstreams may be half-finished.
- **2026-11-15.** Founder's middle-cushion positioning (20:39). Cascade example first rejected (20:55). Trusted-price site copy (21:41). Blockchain fact-check question (21:41). Integration table, with the cascade example rejected again (21:55).
- **2026-11-16.** Founder's "code decides" position refined (01:04): "risk control... grounded in risk modeling and authorization." Waves-of-trades idea (06:31). Journal entries: blockchain research, TT working-order interpretation, Knight Capital, RTS 6 and 15c3-5, Stripe tokens, escrow, Wust and Gervais, Necula.
- **2026-11-17.** Journal entry 3: escrow fixes for idle capacity and risk-reducing certificates; "the win over a competent stack comes from binding." Product spec: order lifecycle, blockchain answer (single-writer sequencer), decision certificate, gaps listed.
- **2026-11-19.** Master plan (02:32). D4 decided: judge theses once, check each order in code. Scout reports on architectures and failures, including Lobstar Wilde.
- **2026-11-21.** Feedback-loop idea (05:46); founder asks whether to envision it (05:46); gaming risk raised and a blind audit accepted (06:15). Atlas-to-product mapping: applicable-requirements packet, four lifecycle stages, parking of recovery actions. Case 8 and case 10 drafted.
- **2026-12-04.** Rule 6 in the 4 December doc (agent never holds broker connection or signing key). MAP.md: "Order check: work out the account as it would be after the order" built.
- **2026-12-06.** FIX_FIRST problem 2: check each order against the account as it will be, including pending orders. Done criterion: a scripted burst that only breaks a limit in combination is refused at the right order. Founder's demand that numbers be rechecked at the moment of use (cited in C07).
- **Undated.** Policy book v0 and v0.1 (CONC-01 to CONC-04, PHIL-03, OBLG-01, EXP-01, EXEC-01). Devin runs: fail-closed admission, shared limits, order-gate fuzz. Interim one-account run (Haiku 5.5 breach). T14 and T14b taint gates. RS world pack and RS-07 operating reserve. Simulation and arena. Bench and receiver docs. Gold cases G-043 to G-072 (labels from ChatGPT). Outside research notes and scout reports.
