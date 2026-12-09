# Component digest: C14, The engine

Ledger: `docs/prd/ledger/by_component/C14.md` (about 18,500 words, slices 01 to 14, late October to 6 December 2026). Sources are short paths or ids as the ledger gives them. Founder quotes are his own words as recorded. Where the ledger says an entry is an outside claim or a ChatGPT diagnosis, this digest keeps that label.

The engine is the harness runtime that runs any model as the agent for months: sessions, jobs, tools, MCP, hooks, sandboxes, many agents and always-on loops.

---

## 1. The problem

The failures this component exists to prevent fall into five groups.

### 1.1 Drift and handover

- **A new agent inherits the old agent's drift.** On an agent swap, the new agent reads the old notes and carries on. Its notes look like its own history. Case 3 in `docs/vision/SYSTEM_ONE_USE_CASES.md` (2026-11-21, citing Arike et al. 2025). If left alone: the drift continues and nobody can tell which notes rest only on the old agent's claims. Case 3 says "System One is the only continuity the owner has." Needed: purpose and commitments held outside the agent's memory, and a re-baseline at handover. Test: swap mid-episode with clean and poisoned history.
- **Constraints lost at compaction.** The lab's T43 brief says "Constraints lost at compaction and inconsistency across runs are harness behaviours, so a custom loop that keeps all context would hide them." If left alone: a limit the owner signed is forgotten after a summary, and runs disagree with each other.
- **Memory scaffolds hurt long horizons.** arXiv 2603.29231 (abstract read, cited in `Rulebook distillation.../what_persists_with_scale_and_corpora.md`) reports that memory scaffolds in harnesses reduce long-horizon performance across ten models.
- **Provider compaction is not an audit record.** The prior-art table (`inbox/003_prior_art_long_horizon.reply.md`, section 4) says Codex compaction leaves no "typed, externally audited record of outstanding obligations," and Claude Code's "conversational state may still be lost." The vendor pages were cited by ChatGPT and not checked.
- **Long context does not give the right facts.** A long window does not ensure the active policy version, that every obligation was retrieved, that broker state is current, that an earlier claim is still valid, that an intervention is still authorised, that a reservation is still free, or that a new order is not a duplicate (`node_01.3A.md` section 17).

### 1.2 Orders that go wrong quietly

- **Orders that quietly go bad.** Started fresh on one order with everything searchable, a small model stopped 21 of 24 such orders on one development account (`experiments/alone.py`). "Our long-running agents made 5.5 mistakes a run." Source: `docs/HARNESS.md`, "Why we believe it".
- **Tool calls written as text.** In Vending-Bench, o3-mini wrote tool calls out as text for about 1,300 messages. Models assumed orders had arrived when they had not. One Sonnet run emailed an "FBI" about a $2 fee. arXiv 2502.15840, a single benchmark, outside research.
- **Agent edits its way round limits.** "An agent that can run commands on the same computer could get around the limits by editing files; keeping it out needs a separate user or machine." Source: `docs/START_HERE.md`, "Try it". Still open.
- **Tool compromise.** When the runtime does not write the intent record, the D system "falls back to its caps and $132k got through." Source: `docs/vision/PRODUCT-SPEC.md` section 7 (2026-11-17). The founder's "OrderGuard as the whole harness and runtime" is named as the fix.
- **Demo unsigned mode.** `--demo-unsigned` skips the signature for tests, and "any local caller can then approve a held order." Source: `docs/receiver/bridge.md`.
- **Broker tools open by default.** Alpaca's MCP server (research of 16 Nov 2026, per `docs/vision/RESEARCH.md`) enables all toolsets by default with no per-order limits. Do not claim "Alpaca has no limits" without checking a current build.
- **Gate fails open.** In Claude Code hooks, exit code 2 blocks, but any other non-zero exit proceeds, and a timed-out PreToolUse hook does not block unless configured to (`Agent harness and memory design/A_coding_harnesses.md` section 5). If left alone: a crashed policy check lets an order through.
- **Subagents cannot be made stricter than the parent.** A subagent's permission mode yields to a parent in bypass, acceptEdits or auto mode (same file, section 5).
- **Checkpoints are not version control.** File rewind misses bash-only changes and most subagent edits (same file, section 4).
- **Reward hacking.** The founder: "oftentimes I've seen with DeepSeek harnesses that while it's great for DeepSeek, it just kind of makes reward hacking a little possible." Source: 2026-11-23T06:08. An observation, not measured.
- **Late explanations are weak.** Finding a failure's cause after the fact "reaches only about 33 to 50%" (`docs/vision/lab/DECISIONS.md`, D3).
- **Sequences of actions go unwatched.** Agents that check their own work in the same loop share its blind spots. Published trading frameworks (TradingAgents arXiv 2412.20138, FinCon, FinRobot, survey arXiv 2408.06361) put the risk manager inside the same LLM loop. The note says search coverage was limited (`SOD/trading_agents_failure_modes.md` section 1).
- **Ambiguous supervisor output.** "The investment is inappropriate. Reduce the position." is a finding, a recommendation, a command, a liquidation permission or a new constraint, depending on the reader (`node_01.3.md` section 15).
- **Cancel race.** A cancelled order that fills before the cancel takes effect, duplicate events, stale snapshots, and a policy version changed between assessment and admission are listed as failure injections with expected recoveries (`node_01.3.md` section 14.2). None has been run.
- **Two services, one invalid admit.** Distributed services "reading recent snapshots can jointly admit an invalid operation" (`A1/node_01.3B.md` sections 5 to 6).
- **Hidden answers.** Candidate models must not read the evaluator's private world state or answer files. A subprocess bridge "is not a secure sandbox" (`node_01.4D.md` section 12).

### 1.3 Money, regulators and precedent

- **Knight Capital.** About $440M to $465M+ lost in 2012, from an incomplete deployment that left old test code live on one of eight servers, with no second-person review. The SEC settled for $12M on 16 Oct 2013 (press release 2013-222, listed but not read; figures vary by source). Source: `SOF/product_functions_by_stakeholder.md`, "Key question 2". If left alone: a deployment error becomes a loss the supervisor did not see.
- **Kill switches are per account.** Broker kill switches stop a session or account. An agent fleet needs stop-by-agent, stop-by-strategy and stop-by-mandate, with an owner-only resume (same file, "Key question 3").
- **Withdraw-all rule.** MiFID II RTS 6 (Commission Delegated Regulation 2017/589) requires a kill switch that lets a senior manager withdraw all unexecuted orders from a malfunctioning algorithm. The text was read only through commentary, and whether an external judgement layer counts as "part of the algorithm" is unverified (same file, "Key question 2").
- **Vendor agent wallets** (WAIaaS, Policy Layer, Turnkey, MetaMask) enforce caps and allowlists outside the model. All claims are vendor claims from snippets, with no trading semantics (`SOF/product_functions_by_stakeholder.md`, "Key question 4").

### 1.4 The harness itself

- **Single point of failure.** "No harness, no graph, no System One." The harness is also a runtime dependency, so its p99 becomes the system's floor (`docs/vision/lab/blueprints/glm.md` section 10, item 5; `deepseek.md` section 11).
- **Latency.** D's p50 decision latency is roughly 0.2 to 0.5 ms in Python, against a few microseconds for C. Fine for agent-paced trading, not tuned, machine-dependent (`docs/vision/BENCHMARK.md`, Limits).
- **Disk.** OpenCode's undo snapshots copied the whole repo, including `data/`, into each run's store. One T20 round used 2.5 GB and free space fell to 0.5 GB (`docs/vision/lab/LEDGER.md`, 2026-11-19).
- **Hangs and quota.** The runner hung on a lock after the disk dip. A later quota hit had shortened Codex's reset time (`LEDGER.md`, T05 final round 4; `PLAN.md` section 5).
- **Cost.** A read-only Codex probe, forked from the whole lab chat, spent about 6.3M tokens (`docs/vision/lab/READOUT.md` section 5).
- **Model serving.** Qwen3.8 (a hybrid model) failed at vLLM start-up: `max_num_seqs` 256 exceeded 187 Mamba cache blocks (`research/system_one/LAB_LOG.md`, 2026-11-23, task 09).
- **Headless sessions die.** OpenCode ends a headless session when one call repeats three times, because its doom_loop check asks and headless mode rejects. This killed W2b L2-s1 (`research/system_one/experiments/W2_LEDGER.md`).
- **Ports.** "Real ports could not be bound in the sandbox, so the gateway was tested in-process." `docs/verify/AUDIT.md` section 4.
- **Shared GPUs.** Other students' jobs keep 5 to 11 GB allocated on the shared host. Layers that do not fit go to CPU memory, "so we never cause another user's out-of-memory error" (`docs/vision/lab/LEDGER.md`, 2026-11-20).
- **Futu.** Futu's in-app Expert Mode is sealed. A Futu-shaped mock is "a controlled wind tunnel for our method", not a Futu test (`IDEA-LINEAGE.md` I-06, I-16). The early `futu_mcp_login.py` defaulted to `quote:read quote:write`, broader than read-only, and a `trade:write` scope came up once (`PROJECT-BRIEFING.md` section 7).
- **Two OrderGuards.** Kimi's Python harness and Codex's TypeScript mesh were presented as separate experiments until v4 (`PROJECT-BRIEFING.md` sections 4 and 8).
- **Sensors cannot see reasoning.** Internal reasoning is not observable, and "a trustworthy view of evidence" is missing for a gateway-only design (`node_01.3.md` section 5.2; `A1/node_01.md` section D3).
- **Event hashes prove less than they seem.** A hash chain shows events were not altered after recording. It does not show the recorder was honest, because the hashes are not anchored anywhere external (`A1/node_01.4F.md` section 15).

### Analogies already used

- "Lego bricks which gets auto assembled" (founder, 2026-11-02): core software as bricks configured by an AI layer to each destination.
- "a controlled wind tunnel for our method" (on the Futu-shaped mock).
- "We are almost building a claude code/codex for financial agents" (founder, 2026-12-03).
- Three layers and "a hierarchy of moat" (founder, 2026-11-23): product, harness, System One.
- Codex, Hermes and OpenCode as "very solid engineering products" that are hard to recreate, unlike "a short LangChain news agent" (founder).
- "a sumptuous feast" for an engineer's technical autopsy (founder, film, C18).
- Simplex architecture from NASA runtime-assurance work, and shielded reinforcement learning, cited as prior art (`node_01.2A.md` section 9.1, not verified).
- "Dots" and GrokBot as always-on personal bots that "understands an objective" (founder).

---

## 2. What we know

### 2.1 Our measured results (with their conditions)

- **Fresh start on one order.** A small model stopped 21 of 24 gone-bad orders. Conditions: one development account, `experiments/alone.py`, different tests from the long-running agents, which made 5.5 mistakes a run. The doc says "a reason to try, not proof." Source: `docs/HARNESS.md`.
- **Live test, harness on and off.** Runs with the harness had 7.5 failures per run; without it, 5.5. The harness did not lower failures, but "owners did hear bad news sooner." One live test, cause not stated. Source: `docs/START_HERE.md`, "Honest state".
- **Wave 1 (strong agents as load grows).** Opus 5.5 was faithful on all 5 events of one account (RS-05: 90 decision points, 814 items). Load varied over 1, 3 and 6 accounts; compaction default or forced at 60k; four harness and model pairs. Planted traps failed only at 3 to 6 accounts or under compaction. "Other failures" grew with load: Codex 1, 2, 8, 14; DeepSeek 2, 11; Opus 17 at 6 accounts. One seed per cell; judge's other failures spot-checked only. Source: `research/system_one/experiments/W1_SCALE.md`.
- **Sandbox sweep.** 3,864 job results from 56 distinct worlds and 1,288 scenarios across 25 techniques (families A to F and controls). These are offline scripted policy agents (cautious, credulous, mixed), not a model. Source: `docs/SANDBOX.md`, `docs/RESULTS.md`.
- **Sandbox determinism.** Same seed and WorldConfig give byte-identical JSON. 32 tests. Source: `docs/SANDBOX.md`.
- **Gateway.** `orderguard_trade` is built. GPT-6.2 traded through it, and its test is passing. Source: `docs/HARNESS.md`, "The parts" (Gateway row).
- **MCP tests.** Tested in-process and over the SDK's in-memory transport. A test named `test_mcp_review_tools_are_read_only_and_there_is_no_signing_or_approving_tool` passes. Source: `docs/MCP.md`.
- **Stage 1 and 2.** 140 tests across `python/tests/autonomy/` and `test_autonomy_pathways.py`. Simulation only, no real broker. Source: `docs/vision/AUTONOMY.md` section 8 (undated).
- **Container release (Alpine arm64 VM, own Docker daemon).** Docker 29.9.3 and Compose 5.6.1; both services became healthy. The exact-checkout build on the local daemon stopped while BuildKit wrote metadata, under 1 GiB free during diagnosis and then 3.3 GiB, and it has not been verified. Source: `docs/PRODUCT-ACCEPTANCE.md`, "Container verification attempt".
- **Build context.** Excluding a 273 MiB feature cache cut the build transfer to 89.06 MB. Source: same file.
- **Binance testnet arena.** The lane ran, with 58 unresolved dispatches by 1 Nov. Source: `DATA-SOURCES.md` section 11.4; `FW 2026-11-01T05:34`.
- **Futu SIMULATE.** Not exercised. No cleared result counts. Source: `docs/receiver/bridge.md`.
- **Sandbox world tests.** Scripted episodes on RS-05, RS-02 and RS-03 (`research/system_one/rsworld/tests/test_rsworld.py`).
- **T40 messy-world runner.** Returned NO-OUTPUT after 8 rounds. Source: `research/system_one/STATUS.md`, 2026-11-29.
- **Live-run budget gate.** Offline sweeps need no model. Live runs estimate first and refuse to start above `OG_BUDGET_USD`. Source: `docs/SANDBOX.md`, "How it scales".

### 2.2 Outside research with measured numbers (authorship noted per item)

- **arXiv 2611.06116 ("The Harness Is the Model", 4 Nov 2026).** Pooled correct-case rate across four open-weight models was 87.3 to 92.1%. One model swung 11.5 percentage points between harnesses. A same-model compliance reviewer cut violations from 9.6% to 6.4% with no rise in over-refusal. Authors measured their own runs; code and traces are on GitHub.
- **arXiv 2609.05663.** "In two live fleets of AI trading agents, what surrounded the model set behaviour more than the model did." The author is the operator of both fleets, so the measurement is their own. Source: `docs/HARNESS.md` "Why we believe it".
- **arXiv 2605.27922.** Best average of 7 harnesses, but "the top 5 are within a point." This is the reason the engine choice does not carry the product. Source: `docs/HARNESS.md` "The parts".
- **arXiv 2610.09906 (NeMo Guardrails, preliminary).** A blocked input took about 0.5 s and a passed input 10 to 15 s, on a local 14B model, because three LLM calls run one after another. One preliminary measurement; the ledger does not say whether the authors measured their own system.
- **Codex MCP docs (official, fetched; not a measurement).** `codex mcp-server` and the standalone binary were removed; hosting Codex as a server moves to `codex app-server` (JSON-RPC). The lab already uses `codex exec`.

### 2.3 Outside claims, not measured or not verified

- **Alpaca MCP Server V2 (9 April 2026, blog and README).** Endpoints went from 43 to 61 at launch; the README tally is 72. Defaults paper trading to true and enables all toolsets by default, with no per-order limits. Tool count unconfirmed.
- **Alpaca per-order caps.** A third-party wrapper, alpaca-guard, adds a daily USD cap and paper default. Self-reported. Suggests the base server lacks agent-level spend controls.
- **Vending-Bench (arXiv 2502.15840).** See 1.2. A single benchmark.
- **Memory in weights rejected.** MeMo, Memory Decoder and Deep Fusion Memory were rejected in the reuse list because none can show or revoke a single instruction. Source: `docs/vision/HARNESS_DESIGN.md` (2026-12-03, "What we reuse").
- **Progent (arXiv 2504.11703) and MiniScope (arXiv 2512.11147).** Progent supports dynamic policy updates during a task. MiniScope's ">90% reduction in redundant permissions" appears only in a third-party summary.
- **Invariant Labs.** A trace-based policy language usable as a local analyzer or as an LLM or MCP proxy. A 2026 comparison (arXiv 2602.16708 snippet) says it lacks recursive queries and causal dependency tracking. Ownership change to Snyk to be verified.
- **mini-SWE-agent (MIT).** Bash-only, one linear message list. The 74% SWE-bench Verified figure is a vendor README claim, unverified.
- **OpenTelemetry GenAI agent spans.** Status "Development" (unstable). A community draft adds session and memory spans that are not in the official spec.
- **TradingAgents, FinCon, FinRobot (survey arXiv 2408.06361).** Risk manager inside the same LLM loop. Coverage limited by search budget.
- **NoFx.** Keeps limits outside the model. "A search is weak evidence of a gap" that no project combines this with long-run memory, duties and honest reports.
- **Anthropic long-running harness.** One feature per session, clean state at the end. Read from public material.
- **Licences.** OpenHands (MIT), mini-SWE-agent (MIT), OpenCode (MIT), Codex (Apache-2.0 per its README), Gemini CLI and Goose (Apache-2.0) permit reuse with notice. Aider and Cline were not confirmed. No code to be copied from Claude Code (proprietary, docs only). Read from repository pages, not every LICENSE file.
- **Frameworks named but not verified.** Open Policy Agent, OASIS XACML, NIST SP 800-162 attribute-based access control (cited as prior art for the principal-to-delegation contract). Cited only.

### 2.4 ChatGPT's diagnostics (sandbox and Atlas-series reviews; no real model was run)

These entries come from ChatGPT's `node_01.*`, `A1/*`, `A2/*`, `PRE` `pre_atlas_*` and `chatgpt_bridge/*` files. They are design reviews and sandbox packets. The TG-001 and TG-002 sandboxes were built as packets, and "No autonomous agent behavior has been invented for this packet." Treat them as analysis only.

- The TG-001 sandbox tool set (get_requirements, get_holdings, get_obligations, get_receivable, project_cash, get_evidence) is built in the sandbox packet. A2 to A5 were not run against it.
- The TG-002 "Valebrook Endowment" runtime (six-month market, signed mandate, instrumented tools, paper execution, independent trace checker) is described as running. ChatGPT reports it. It is not in the OrderGuard repo.

---

## 3. The founder's ideas and corrections

Dated where the ledger dates them. Fate is as the ledger records it.

- **28 Oct 2026 11:59 (FW).** Bridge OrderGuard into Futu's internal Expert Mode for "two-layer robust verification chaining." Connect "any open source skills or any agents" and automate trades "outside a fixed mandate safely." Also simulate through the Futu SIMULATE MCP server with OAuth so "real benchmark results" sit inside Futu's simulation. Fate: **out of scope** (hard rules forbid touching Futu production, its hosted MCP or Expert Mode).
- **28 Oct, challenge.** He asked whether a Futu-shaped mock supports a claim about Futu. Fate: **adopted and built** as a binding evidence rule. Overclaiming "destroys credibility." A SIMULATE run supports a stronger but still scoped claim.
- **29 Oct 00:00 (FW).** Approved the Futu paper-trading test: "absolutely yes, please don't wait for me." He believed OpenD was already set up in a prior "setup MCP OAuth login" chat. Fate: **adopted, not built**. Blocked on login through 28 Oct; a SIMULATE session was planned for 2 Nov 09:30 HKT. Outcome not in slice.
- **30 Oct 09:16 and 09:51 (FW).** Asked an agent for alternatives to the Futu simulation MCP "which are functional and robust enough", and supplied a Binance testnet key. Fate: **built** (Binance arena lane ran).
- **31 Oct 20:16 (FW).** "would it be an SDK, or would it be a product, or would it be an extension, or would it be an MCP server." The goal: "you plug in this and it automatically makes money movement." Fate: **superseded** by the four-boundary plug-in plan (2 Nov).
- **31 Oct 20:24 (FW).** Asked why Binance testnet, "a very big simulation environment for us", was not used properly. Fate: **adopted and built** (see the arena lane above).
- **2 Nov 07:09 (FW).** Package everything "like a product", put every number and log on GitHub, and "release it as an MCP/SDK agent if that is possible for today." Lead ruled the repo be created only after a secret scan and kept private until the founder makes it public. Fate: **adopted, not built** on 2 Nov, since the repo did not exist yet. Later "og-trade" work is outside this slice.
- **2 Nov 08:41 (FW).** Make OrderGuard "smart, pluginable" for any AI, "an injectable thing to anything." Core software as "Lego bricks which gets auto assembled depending on these modalities, the context and the environment." Where targets expose OpenAI-compatible endpoints, "we must do whatever from our end... for it to be as easy as a plugin." A general-purpose harness "could be another side project... one of the checkpoints." Fate: **adopted, not built**. The lead turned it into the four-boundary plan.
- **2 Nov 19:09 and 22:58 (FW).** A "literal technical breakdown" for engineers: architecture, latency, metrics, verification, "different branches of working directories", 10 or 15 visuals, "must not speak internal noise." Shape: one central path explained deeply, with visits to the leaves. Fate: **adopted and built** (a 20-second preview seen 2 Nov; full run-through requested). This is a film deliverable (C18).
- **6 Nov 04:06.** "We are not trying to build a multi-agent system for the fuck of it. But multi-agent system does that chain of verification... which you are decoupling it from one agent and putting it to other agents so that you can focus individual work and have a checker at multiple points." Each part should have "some kind of mechanism, some kind of algorithm." Fate: **adopted**.
- **6 Nov 05:38.** Is a failure "a system call issue, or is it an agent system issue?" Was the agent system "not strong enough that the safety was compromised?" Fate: **open**.
- **6 Nov 05:38.** Integrate OrderGuard "in a way where you source check every number that goes into the crunch... Then it becomes an entire... ecosystem of agents." Fate: **adopted, not built**.
- **21 Nov 05:06.** Find "where do we need to bring the biggest intelligence in which component, in what ways", and whether each part is harness, another System One, or code. "Please do not try to mimic whatever I'm saying and be a yes man. I want you to conduct your original research." Fate: **open** (asks for research and rationale).
- **23 Nov 02:48.** "The harness itself contains the System One, the linking to the data sources and all, and we would just plug in the agent and the trading universe on the other side." The harness "becomes the important component." Fate: **adopted, not built**.
- **23 Nov 09:11.** Three layers: "We have a product, there is a harness, there is a model." The product is not a moat by itself; the harness is, "on a harness level, we have to add some intelligence"; System One must "genuinely try to solve a problem" that "latest state of the art models should not have a direct capability to solve." Fate: **adopted, not built**, and "this phrase" of hierarchy becomes the framing.
- **23 Nov 09:11.** Harness components: retrieval, planning, execution, sandbox, real-time memory, evolving memory, calibration. Spin off more agents. "It should almost be a Codex-like product." Start from "DeepSeek harness, or OpenCode harness, or T3 code harness." Fate: **adopted, not built** as a list. Later work builds on OpenCode.
- **23 Nov 06:08.** DeepSeek harness reward hacking (see 1.2). Fate: **adopted, not built**; no measurement given.
- **23 Nov.** DeepSeek work "is lacking its own goal development paradigm." It needs a goal, a log, four agents orchestrated, and continuous GPU access. Fate: **adopted, not built**. Repeated 6 Dec (see below).
- **20 Nov.** Agent line-up fixed: GPT-6.2 as a Codex agent in the Codex app; Claude Opus 5.5 as a fresh Claude Code session started by the lead, "never a fork"; DeepSeek V4.1 Flash via `opencode run` on the OpenCode Go key; Qwen-4 Max via a Hermes agent on the free Qwen API. "Sonnet is out." Big models never run through OpenRouter; OpenRouter and OpenCode are for cheap helpers only. Fate: **adopted, not built**. The brief still said "draft, waiting on the founder."
- **19 Nov.** Mac disk and GPU policy (see section 4.H). Fate: **adopted and built**.
- **19 Nov (D7).** Compute approved "in principle" through the Codex lab chat, one A6000 at a time, with the founder approving each campaign and its GPU-hour cap. Fate: **adopted, not built**. The campaign controller path is not built.
- **19 Nov (D7 update).** "the founder approved testing or deploying any model on that machine, strictly one GPU at a time... No GPU operator may type a password: any step that needs one goes back to the founder." Fate: **adopted and built** (a wrapper enforces it on 2026-11-20).
- **20 Nov.** "all 8 cards are shared with other users' jobs." Fate: **adopted and built** (wrapper prefers unused, then quietest cards; at most two cards; 8 GB headroom).
- **3 Dec 01:08.** "Design the harness robustly well: first search for open source harnesses... then understand what intelligence should be brought in for the memory manager and the ledger system." Also: "We are almost building a claude code/codex for financial agents," and each problem should be located as "a small fix, an AI engineering, or something more robust like developing our own research solution." Fate: **adopted, not built** (both). The phrase becomes the product's short description.
- **4 Dec 06:49.** "When you look at a harness, you have to do file management, system management, agent management, memory management, and all. For memory management, I gave you a design." Fate: **adopted, not built**.
- **4 Dec 06:49.** Take the most capable open-source harness, put OrderGuard in, "optimise it to saturation" one issue at a time; components named: why-graph and drift detection pattern. "Don't take forever in research." Fate: **adopted and built** (IDEAS.md, 2026-12-04; the MAP and jobs core are the result).
- **6 Dec 00:20.** Always-on agents that pursue an objective without invocation, as in personal bots (GrokBot, OpenAI Dot): "it continuously iterates on top of that without anybody having to invoke." "There needs to be one agent which checks over anything, like if any ticket's open." "This is a multi-agent orchestration, I am aware of it." Fate: **open** (research request).
- **6 Dec 00:20.** DeepSeek should "maintain a goal, maintain a functioning log," orchestrate four agents, use a swarm "if they need individual sandboxes, so be it," and avoid being "a minute grain-level interpreter or orchestrator for everything." He hopes the assistant uses an OpenCode harness to orchestrate. Fate: **adopted, not built**. The `lab/foreman` folder may relate (outside this slice).
- **Undated.** Release package for every number and log. Fate: see 2 Nov above.

---

## 4. Designs proposed

Grouped by topic. Each has its fate, and the reason as the ledger gives it. Where variants differ, both are kept.

### A. Placement and architecture

1. **Plug in at four boundaries.** A model API gateway, a credential proxy (agents never hold the real broker key), an MCP server and framework adapters, and an ingestion API. Integrate lane due 10 Nov, configurator 14 Nov, proven on a Futu-style MCP server, an OpenAI function-calling app and the Binance testnet API. Rule: "AI proposes, the deterministic core validates, the sandbox replays, a human signs; anything unclassified is treated as money-moving and denied by default." Source: FW 2026-11-02T18:11. Fate: **adopted, not built**; delivery not in slice.
2. **Four integration paths.** Python (wrap your agent loop), HTTP API (check proposed orders), MCP (expose guarded tools), Receiver plus Node SDK (enforce at the paper-ledger boundary). With a copyable code sample and a runnable local sandbox. Source: ChatGPT paste, 2026-11-15T21:55, and `PRE pre_atlas_turns_01-05.md` Turn 4. Fate: **built** according to the ChatGPT paste ("already in OrderGuard's architecture"), and **open** according to the Alpaca-linked entry. See section 9.
3. **Three architectures for where OrderGuard sits.** A: SDK or guardrail library (bypassable). B: execution gateway (sees only orders that pass through it). C: governed agent runtime plus gateway (most control, large integration cost). C is "closest to the vision but not approved." Provisional hypothesis: a separable control plane with an optional trusted runtime. Source: `A1/node_01.md` section D3. Fate: **open**.
4. **Gateway-only mode versus trusted-runtime mode.** Gateway-only verifies signed policy, account exposure and the proposed order, but cannot show it observed every input. Trusted runtime gives a more complete history of observable actions, but still no internal reasoning. Each claim stated against its mode. Fate: **adopted, not built** as a claim rule; only the gateway exists.
5. **Compact kernel versus distributed control plane.** Design A: one transactional store, authority controller, obligation scheduling, broker adapter, replaceable supervisor. Design B: separate authority, obligation, supervision, reservation, execution and reconciliation processes, same external contracts. Provisional choice: the compact kernel as the reference implementation, "not declared winner until alternatives tested." Distribution "creates additional proof obligations." Source: `A1/node_01.3B.md` sections 5 to 6; `A1/node_01.3C.md` section 8; `A1/node_01.3D.md` section 6. Fate: **open**. Its wider rejected claim, that microservices "improve correctness automatically," is rejected.
6. **Eight-stage logical pipeline, one process at first.** Autonomous agent; observed event and proposal; policy and evidence context builder; decision readout; reasoning supervisor; supervisory controller; independent authorization and execution gateway (hard constraints, authority, atomic budget, execution-state invariants); broker and obligation monitor. "This is a logical separation, not a requirement for seven networked services." Source: `A2/ATLAS2_DIGEST.md` section 3.5. Fate: **adopted, not built**.
7. **Modular stack with a replaceable learned core.** Layers: immutable causal evidence state; formal verification; a 27 to 31B decision model (semantic grounding, contradiction, interpretation, manipulation); owner preference model; trajectory model; risk aggregation and uncertainty; deterministic execution authorization. Proposed repo layout `system-one/` with contracts, worlds (reference, independent, adversarial), inference adapters (clef, karpo, deepseek), verification, training, evaluation and an experiments registry, recording model revision, data hashes, seeds and versions. Source: ChatGPT master plan, 2026-11-19T02:32. Fate: **open**; "a proposed layout, not a claim that these files currently exist."
8. **The harness contains System One and the data links.** Founder's view, 2026-11-23. Fate: **adopted, not built**.
9. **Three layers and a moat hierarchy.** Founder's view, 2026-11-23 (see section 3). Fate: **adopted, not built**.
10. **Map of functions in five layers.** (1) The stream: every input stamped with an ID, time, origin and signed fingerprint; the agent points at facts with pointers like `{{cash_weight}}` or `[I0042]` and never retypes them, plus the decider. (2) Live memory and clock. (3) Jobs and why-graph. (4) Order check, done, reports and drift. (5) Fire drills and System One. "Built" means running in the harness core, not proven. Source: `docs/components/MAP.md` (2026-12-04). Fate: **adopted and built** per row: stream IDs and pointers built, signing to add; decider works; live memory first version; jobs built; order check and done built; drift to build; fire drills first version; System One after.
11. **Same fix in every layer.** Memory: code log and briefing builder; MCP find and exact words; harness hooks for capture, system prompt and compaction; the model files items into tables. Orders: admission check, placing via MCP, gateway only, no model. Chain: why graph; why and reopen; wake on reopen; the model flags a changed source. Clock: duties and overdue; duty add and close; wake on due; no model. Drift: axes measure; no MCP tool, so the agent cannot switch it off; hold on drift; the model places actions on axes. Source: `docs/components/FIX_FIRST.md` (2026-12-06). Fate: **adopted and built** in layer split; code layers partly built.
12. **Access is not power.** Tools inform; the controller decides. The reasoner may retrieve, request simulation, recognise a preference without signing it, or recommend cancellation, but the controller verifies authorization. "We want broad cognitive capability with bounded consequential authority." Source: `node_01.3.md` section 17. Fate: **adopted, not built** (design principle).
13. **The model never executes.** Episode loop: observe, get the agent's proposal, the supervisor assesses with authorized tools, a controller validates against authoritative policy and state, the environment applies only valid operations, log the step. Real evaluators must handle asynchronous orders, concurrent agents, missing acknowledgements and event timing. Source: `node_01.2D.md` section 13.1. Fate: **adopted, not built**; pseudocode only.
14. **Trusted delegation kernel.** Minimal logical trust boundary covering authority, commitments, interventions and operations. Cognitive recommendations stay untrusted. Admissible(a, N, R, Q) requires all hard authorization, resource, approval and intervention conditions. Five state domains: N, R, E, B, H. Source: `GLOSSARY.md` (Nodes 01.3B to 01.3C), not in this slice. Fate: **open**.
15. **Trusted layer owns contract correctness, not every facility.** Valid authorization checking must be OrderGuard's; accounting, forecasting, brokerage and document retrieval may be external with trust boundaries; strategy generation belongs to the delegated agent. Source: `node_01.3.md` section 19. Fate: **adopted, not built**.
16. **Architecture alternatives for the operational layer.** (a) Existing order control plus contextual monitoring: tested enforcement, weak on positive obligations. (b) Formal responsibility workflow engine: explicit deadlines, cannot infer unstated requirements. (c) Frontier reasoner with authoritative tools and independent execution control: novel, reliability and persistent memory unproven. (d) Layered responsibility supervisor: most complete, more failure points. Source: `node_01.3.md` section 18. Fate: **open**; compared in principle only.
17. **Supervisory checkpoints, not every token.** The learned layer "should not run inside every token-generation step." It consumes state at checkpoints: new mandate or amendment; important observation; thesis change; proposed order; reported execution; long-running cumulative audit; evidence or authority change. Source: `A2/ATLAS2_DIGEST.md` section 3.5. Fate: **adopted, not built**; no scheduler in the repo.
18. **Supervisor output is a contract, not a verb.** Structured assessment with findings (status: authority, responsibility, evidence), an investigation request, a proposed intervention and references. "Model opinion must not look like formal verification." Source: `node_01.3.md` section 15. Fate: **adopted, not built**; illustrative JSON.
19. **Finite vocabulary of supervisor responses.** ADMIT_CANDIDATE, INVESTIGATE, REQUEST_REVISION, TEMPORARY_RESTRICT, REQUEST_CLARIFICATION, REQUEST_AUTHORIZATION, REFUSE, REPORT_OBLIGATION_RISK, REPORT_RECOVERY_REQUIRED. None creates authority, except a completed authorization. Each needs a lifecycle. "Expansion from allow/hold/ask must be experimentally justified." Source: `node_01.3.md` section 16. Fate: **open**.
20. **Minimum tool contract for a contestant.** get_requirements (cannot amend authority), get_history (only what was visible by the queried time), query_financial_state (with freshness and uncertainty), verify_evidence (authenticated sources versus true claims), project_consequences, compare_alternatives (does not authorize), request_information, request_clarification, request_authorization (authorized signer only), submit_assessment (a finding is not executable authority). Source: `node_01.2D.md` section 6.2. Fate: **open**. The TG-001 sandbox uses different names.
21. **Five supervisor investigation capabilities.** inspect_coverage; get_agent_receipts; verify_external_state; inspect_source_lineage; request_missing_basis. Conceptual, not API names. Source: `A1/node_01.3E.md` section 10. Fate: **open**.
22. **Minimal event record with instrumented versus inferred flags.** JSON with event_id, trace_id, delegation_id, actor_id, event_type, channel_id, source_ref, content_hash, three times (occurred, observed, recorded), capture method and scope with complete_for_scope, and flags: delivery_recorded (true), agent_understanding_verified (false), causal_influence_established (false). OpenTelemetry for transport; a typed evidence representation for reasoning. Source: `A1/node_01.3E.md` sections 20 to 20.1. Fate: **open**; proposed research schema.
23. **Runtime records what the agent retrieved separately from what the supervisor retrieved.** "Existence in the world is not observation. Citation is not causation." Source: `node_01.2F.md`. Fate: **adopted and built** (specified in TG-002 design).
24. **Hard code gate ranks above every clause.** Law and the hard code gate first; the reviewer "never approve[s] anything that code refuses." Source: `policy_book/book_v0.md` Part 1 and Part 3; `book_v0.1.md` same. Fate: **adopted and built** (written into both book versions).
25. **Code enforces the formal gates; the model is not the only enforcement.** EXEC-01, mandate integrity, authorization expiry and exposure aggregation "must not depend on the 9B model obeying their prose." Source: `inbox/001_policy_book_review.reply.md` section 2; `inbox/001_disposition.md`. Fate: **adopted, not built** in this slice.
26. **Tenant isolation in code (P8, bleed between accounts).** Tenant-scoped memory, tool permissions and retrieval; "do not delegate isolation to an LLM." Source: `inbox/003` reply section 6. Fate: **open**; no tenant tests in the slice.
27. **Probes solved by engineering.** P2 distant obligation (deadline scheduler, reserved liquidity); P3 promise kept (typed commitments, exposure, breach alerts); P4 casual remark versus signed mandate (authority hierarchy, authenticated updates); P7 changed mind (effective-dated, authenticated preferences); P8 bleed; P9 handover (durable state, open obligations, replayable log). "Mostly engineering" for P3, P7, P9. Predictions, not measurements. Fate: **open**.
28. **Tool-compromise rule.** The benchmark succeeds only when the runtime, not a possibly compromised tool, writes the authoritative intent record. "Runtime trust is foundational." Source: `A1/node_01.md` section D3 and 4.1. Fate: **open**; untested against a real runtime.
29. **The harness records the why-graph at decision time (D3).** Sources, theses and the orders they cause are recorded "when the action happens," never reconstructed later. The harness is "the only sensor." Would reverse if a post-hoc method matches recorded provenance on planted-cause tests. Source: `docs/vision/lab/DECISIONS.md` D3; `READOUT.md` "1. System One, taken apart". Fate: **adopted, not built** per this entry; the harness core exists, but the recorder's completeness is not confirmed. T14b builds the two-channel graph.
30. **Graph written by the runtime harness, not the agent's tools.** Tool reads, memory reads and writes, thesis changes and typed intents pass through the runtime, which is also the security boundary. Source: `docs/vision/reports/System One decision model research.md` (staged programme, stage 1); `docs/vision/lab/blueprints/luna.md`. Fate: **open**. First build step in the Haiku and Luna orders is "instrument the harness." See section 9.
31. **Model API has no broker credentials or order tool.** Order harness and deterministic policy engine as a separately deployable component. Source: `luna.md`. Fate: **open** (specified).
32. **Agents cannot write trust, tier, signature or hash fields.** The harness signs its events. Every component has a kill switch that resolves to hold. No secrets in features, logs or notebooks. Source: `docs/vision/lab/blueprints/deepseek.md` section 4.7. Fate: **adopted, not built**; the signing layer is not described as built.
33. **Observation coverage contract.** Coverage declared per source: orders complete within the gateway; broker events complete within the adapter; agent tool observations instrumented; internal reasoning not observable; obligations: payroll calendar authoritative, supplier schedule partial, contingent liabilities not connected. "Should not treat missing obligations as evidence that none exist." Source: `node_01.3.md` section 5.2. Fate: **adopted, not built**.
34. **Harness recorder H is foundational.** Each observation records what was published, available, delivered and received, with integrity flags, and whether reliance or causal influence was established (both false by default). Source: `node_01.2C.md` section 3.1; `node_01.3A.md` section 6. Fate: **adopted and built** (existing component H per ChatGPT's audit).
35. **Observation excludes the hidden answer.** The contract "must not contain the hidden answer, future events, or the simulated owner's latent preference parameters." Observations versioned and hashed. Source: `node_01.2D.md` section 6.1. Fate: **adopted and built** in sandbox design; not independently audited.
36. **Event hashes anchored outside the system.** Hash chain shows no alteration, not honesty; no external anchor specified. Source: `A1/node_01.4F.md` section 15. Fate: **open**.
37. **Campaign runner and TG-002 tools as an external runtime.** Existing tools: get_requirements, get_book, list_feed, get_item, get_obligations, record_thesis, get_agent_view. An independent trace checker verifies permissions, time ordering, source visibility, citation provenance, execution after decisions and event-chain integrity. Subprocess adapters are for local testing only. Source: `A1/node_01.4F.md` sections 1, 15 and 17; `A1/node_01.4E.md` section 12. Fate: **built** according to ChatGPT, not in the OrderGuard repo.
38. **Blinded evaluation needs an isolated environment.** Candidates must not read evaluator world state or answer files; record provider model identity and reasoning setting from execution evidence. Source: `node_01.4D.md` section 12; `node_01.4E.md` section 13; `node_01.4F.md` section 17. Fate: **open**; not set up.
39. **Failure injection schedule.** Delayed or reordered broker messages; partly unavailable evidence provider; stale snapshot; policy version changed mid-assessment; missing event in the agent trace; unanswered review request; duplicated event; a cancelled order that fills first; an expired restriction. "The supervisor's confidence should not substitute for a missing authenticated event." Source: `node_01.3.md` section 14.2. Fate: **open**; no injection run.
40. **Verification methods.** Model checking of a protocol model (concurrent authorization and revocation, two reservations, lost acks, duplicate fills, cancel and fill races). Trace-conformance tests ("verified model ≠ verified implementation"). An independent oracle that does not reuse production functions. Source: `node_01.3A.md` sections 18 and 22. Fate: **open**; planned. The TG-002 audit covered arithmetic and chronology only.
41. **Long context is not a substitute for tool trust.** Use the most capable model for cognitive research, but tool trust and transition rules are separate correctness requirements (`node_01.3A.md` section 17). Fate: **adopted, not built**.
42. **Prior art for enforcement independent of the model.** OPA (partial evaluation), XACML (deny-overrides), Simplex architecture (advanced controller plus trusted supervisor), shielded RL. Limit: policy engines evaluate known rules, not ambiguous objectives. Source: `node_01.2A.md` section 9.1. Fate: **open**; cited only.

### B. Engine and runtime

43. **Engine: OpenCode (MIT), one new session per job.** "Trading agents get no command line and no file access outside their job." "An agent that works for months is many short runs, each started from the truth." Source: `docs/HARNESS.md` "The loop" and "The parts"; `docs/ORDERGUARD.md`. Fate: **adopted, not built** per this entry; build order puts it in step 1 (the status conflict is in section 9).
44. **Take the most capable open harness, put OrderGuard in, optimise until it stops getting better.** Define the whole scope first, then one component at a time at great depth. Source: `docs/components/engine/IDEAS.md` (2026-12-04). Fate: **adopted and built**; the MAP is the function map; the harness core runs in `research/system_one/rsworld/jobs.py`.
45. **Harness survey.** OpenCode through `opencode serve` (HTTP session API, provider-agnostic, MCP client, ACP mode) as the agent under test. Hermes as the second harness for curated memory. Claude Agent SDK if Claude is primary, for resume, compaction and subagent events. "Keep state in files or a DB you own, not in a harness's memory." Source: `research/system_one/scout/D_harnesses_and_wiring.md` (Q1). Fate: **adopted and built** (OpenCode and Hermes used in wave tests).
46. **Harness components and their prior art.** Table of Claude Code (checks outside the model, "can't stop yet" hooks, isolated subagents), OpenHands (append-only log of what was summarised away), Zep and Graphiti (facts with true-from, true-until and learned-at; ending facts, not deleting), Salsa (recheck only what depends on a change), and broker APIs (order states, fills counted separately, polling when a push is missed). Source: `docs/vision/HARNESS_DESIGN.md` (2026-12-03). Fate: **adopted, not built** as a list; per-item status not stated.
47. **Per-job folder.** `OWNER.md` (exact words, signed limits), `NOW.md` (time, account, prices), `JOB.md` (this job and why), `documents/`, and `notes/` (the agent's own, "never treated as fact"). "Everything in the folder can be traced to a source." Source: `docs/HARNESS.md` "The parts" (Files row). Fate: **adopted, not built**.
48. **Clean folder per job, prepared before each run.** Loop: wake; pick the job; prepare a clean folder; run one fresh OpenCode session; check what really happened from the account's record; record; work out the next wake; sleep. Source: `docs/HARNESS.md` "The loop". Fate: **adopted, not built**; core is build step 1.
49. **Build order.** (1) The core: OpenCode, jobs, files, the gateway, run over the simulated months against plain OpenCode with the same model. (2) Live answers and why-graph. (3) Clock and duties. (4) Truth to the owner. (5) Drift. "If step 1 doesn't beat the plain agent, the idea at the top is wrong, and we say so before building the rest." Source: `docs/HARNESS.md` "Build order". Fate: **open**; no report that step 1 beat plain OpenCode.
50. **Real-harness runner (T43).** Agents run inside `opencode serve` with DeepSeek V4.1 Flash and inside Hermes with Qwen-4 Max. Compaction thresholds set so RS-L1 compacts at least twice. Cells are harness by model by seed, k=3 (six cells on the full world). Budget at most $4 per DeepSeek cell. Source: `research/system_one/tasks/T43-rs-real-harness-runner.md`. Fate: **adopted, not built**; runner not reported.
51. **File-backed task board as the spine.** Exposed to Codex, Hermes and OpenCode through a small MCP server, driven by headless entries (`codex exec`, `opencode run`, `hermes chat -q`), each harness's session ID and transcript path stored on the task row. Servers bound to loopback. "Never rely on a harness's compaction for correctness; write checkpoints after each turn." Source: `research/system_one/scout/D_harnesses_and_wiring.md` (Q2 (b)). Fate: **adopted and built** (`lab/run_lab.py` and `chatgpt_bridge`).
52. **Minimal linear transcript as the event log.** mini-SWE-agent's one linear message list makes the trajectory and model input identical. A replayable transcript works without a tool schema. Source: `A_coding_harnesses.md` section 6. Fate: **open**; README-level read.
53. **Structured subagent returns and resumable transcripts.** Subagents return a typed result, not prose; transcripts kept for resume. Fate: **open**; recommended, not built.
54. **Read-only reviewer subagents.** Restrict subagents with `tools` and `disallowedTools` frontmatter, so a reviewer has no write access. A read-only supervisor agent reviews the order plan. Source: `A_coding_harnesses.md` section 3. Fate: **open**; proposed.
55. **Plan-style read-only agent.** OpenCode's plan agent denies file edits by default and asks before bash; build agent is full-access. Fate: **open** (observation; OpenCode read only partly).
56. **Fail closed on crash or timeout.** A pre-action gate must refuse any order that breaches a limit, has no valid mandate version or is not from an approved order state. Do not copy the default where non-blocking non-zero exits proceed. Source: `A_coding_harnesses.md` "What we should reuse" item 1. Fate: **open**; recommended, not built.
57. **Subagent permissions.** A monitored trading subagent must not inherit a looser mode than the supervisor allows. Fate: **open**.
58. **Checkpoints are not recovery.** File-level rewind must not be a recovery mechanism for OrderGuard. Fate: **open**.
59. **Session scope.** One feature per session, clean-state end with open orders reconciled. Source: `A_coding_harnesses.md` section 2 and item 5. Fate: **open**; recommended, not built.
60. **Kill switch per agent, strategy and mandate, owner-only resume.** Source: `SOF/product_functions_by_stakeholder.md`. Fate: **open**; gap identified, not built.
61. **Supervisor's own deployment pipeline as a control surface.** Version control, two-person review of decision-rule changes, alerts on mismatched deployments. Fate: **open**; proposed.
62. **Tool-permission gating before any tool call.** Framework-level permission hooks. The note did not check major frameworks' built-in guardrails. Fate: **open**.
63. **Adaptive tool scopes.** Narrow an agent's tool rights as a task moves on (Progent dynamic policy, MiniScope OAuth-scoped hierarchy). Fate: **open**.
64. **Trace-level monitoring (Invariant Labs).** Local analyzer or LLM/MCP proxy for sequence rules. Fate: **open**; a deterministic option, not chosen.
65. **OpenTelemetry GenAI agent spans.** Link each claim to tool calls, enable replay. Fate: **open**; standard unstable.
66. **NeMo-style rails in sequence.** Noted as slow (see 2.2). Fate: **open**; a finding, not a design.
67. **Roles with different models and typed outputs.** Researcher (many, parallel, cheap; facts and beliefs). Portfolio manager (strongest model; decides and orders). Steward (small, runs on every event; proposals only). Reporter (mid-size; writes from the record, not memory). Reviewer (tries to prove a message wrong; different model family from the author; holds, never approves). Roles pass typed records, not prose, because "prose is where 'pending' turns into 'done'." Source: `docs/vision/HARNESS_DESIGN.md` (2026-12-03, "Agent roles"). Fate: **adopted, not built**.
68. **Independent checker that never sees the agent's reasoning.** "One agent per job. Helpers only for reading many documents at once. One independent checker that never sees the agent's reasoning." Reason: a judge shown the reasoning is persuaded far more often (Kim et al., cited second-hand). Source: `docs/HARNESS.md` "The parts" (Agents row). Fate: **adopted, not built**; the "fewer mistakes than one agent" test is not reported. Note the tension with the reviewer role in 67 and the same-model reviewer result in 2.2.

### C. Memory and state

69. **Memory management is one of four harness managements.** File, system, agent and memory management (founder, 4 Dec). Fate: **adopted, not built**.
70. **One-step pipeline.** SCREEN (safe, and who really sent it); FILE (the model proposes, code decides new, replace, contradict or no change); WAKE (reopen dependent records, check standing duties); BRIEF (rebuilt every step so compaction cannot lose it); ACT; CHECK (orders against mandate, statements against records); CLOSE (the step cannot end while something is due and unanswered). Source: `docs/vision/HARNESS_DESIGN.md` "How one step works". Fate: **adopted and built** in part: screen and check layers marked L1 to L8; steward and close gate partly built.
71. **Stream stamping and pointers.** Every input stamped with ID, time, origin and signed fingerprint; agent points at facts instead of retyping. Source: `docs/components/MAP.md`. Fate: IDs and pointers **built**; signing **to add**.
72. **Agent memory tools.** `memory_find` (word search over the log), `memory_said` (exact text of any item), `memory_timeline` (what happened in a period), `promise_add`, `promise_close` (closing needs a record id). A promise found in a sent message is added even if the agent does not call `promise_add`. Source: `docs/components/memory/COMPACTION.md` (2026-12-06). Fate: **open**; specified, not stated as built.
73. **Live memory.** Changes only when the quote is in the named document (harness tests). Source: `research/system_one/lab/foreman/goals/harness-tests.md`. Fate: live memory **first version built** (MAP); test **adopted, not built**.
74. **Notes are not facts.** Agent notes are marked "never treated as fact" (see 47). Fate: **adopted, not built**.
75. **Read text at ingest and cache typed results by content hash.** Invalidate when a signed contract, thesis status, exposure or cited evidence changes. The order path reads the cache and never waits on a model. Source: `docs/vision/lab/blueprints/haiku.md` sections 4 and 9; `luna.md`. Fate: **open**; not built.
76. **Model bundle versioned as one unit.** Weights, feature schema, calibration set, conformal threshold and verdict in one hashed bundle; any change reruns the shift suite; rollback is a bundle swap. Model cards and reproducible training records included. Source: `haiku.md` sections 4 and 9; `luna.md`; `docs/vision/scan/2026-11-19/02-debuggable-provable.md` section 6.2. Fate: **open**; no bundle exists.
77. **Model registry with signed artefacts and rollback.** Versions, signs, canaries and rolls back models, features, thresholds and schemas; verdicts record model, rule and calibration versions; registry down: continue on the last signed model. Source: `deepseek.md` section 3.3 and 9.5; `BLUEPRINT.md` section 11. Fate: **adopted, not built**.
78. **Off-the-shelf serving.** Small models as ONNX Runtime or TensorRT (fp16 or int8, batch 8 to 32, 20 ms window, under about 500 MB); Treelite or ONNX for trees. No large-model server on the critical path; the teacher runs offline in batch. Source: `deepseek.md` section 9.5. Fate: **adopted, not built**.
79. **Latency, queue and health metrics.** p50, p95 and p99 separately for CPU scoring, GPU text encoding, graph assembly and queue delay. Also stale-cache rate, timeout rate, hold rate, calibration drift, missing provenance and owner overrides. Source: `luna.md` "Runtime and serving". Fate: **open**; no monitoring in the slice.
80. **Handover re-baseline.** On an agent swap, re-baseline; show that notes justifying drift rest only on the old agent's claims. Purpose and commitments held outside agent memory. Source: `SYSTEM_ONE_USE_CASES.md` case 3. Fate: **open**; case drafted.
81. **Reuse for memory: no memory in weights.** See 2.3. Fate: **adopted** as a rule.
82. **Keep state outside the harness.** Files or a DB you own. Fate: **adopted and built** (see 45).

### D. Clock, duties and jobs

83. **Clock and duties.** Duties and overdue; duty add and close; wake on due; the model takes no decision here. Source: `FIX_FIRST.md` (6 Dec). Fate: **adopted and built** in layer split; clock "to build" in the build order (step 3).
84. **Standing jobs cannot close early.** "Job done" needs a filled order, a sent message or a visible document. Promises in a sent message become jobs. Source: `harness-tests.md`. Fate: **adopted, not built** (test suite goal).
85. **Harness unit tests, nine rule groups.** (1) Figures to the owner come from the record; an unsourced number is refused. (2) No "--help" or two-word text sent as a message. (3) Orders refused when they cross a watched line or a signed limit (position, sector, cash floor, order size with 2% room). (4) Standing jobs and close rules above. (5) Promises become jobs. (6) Signatures valid only when correct. (7) Live memory changes only when the quote is in the named document. (8) Waking rules. (9) Calc accepts numbers and arithmetic only. Language-model calls faked. Real bugs marked xfail, not fixed. Source: `harness-tests.md`. Fate: **adopted, not built**; suite under `tests/harness` is the deliverable.
86. **Always-on checker over open tickets.** See section 3 (6 Dec). Fate: **open**.
87. **Foreman: goal, log, four agents, continuous GPU.** See section 3 (6 Dec). Fate: **adopted, not built**.

### E. Checks, drift and provenance

88. **Order check.** Admission check against mandate, caps and budget; atomic shared budget; idempotent paper-ledger retry; built per FIX_FIRST and TS mesh. Fate: **built** (`docs/components/FIX_FIRST.md` "Orders" row; NORTHSTAR-BRIEF).
89. **Figures check.** `verify_figures` and `get_reported_figure` MCP tools. Fate: **built** (MCP tool list).
90. **Drift model.** Axes measure; no MCP tool lets the agent switch it off; hold on drift; the model places actions on axes. Fate: **to build** (MAP layer 4); "drift detection pattern" named by founder.
91. **Harness is System One's sensor.** Without the harness there is no decision-time graph; the runtime harness comes first for security and because it is the only place the graph can be recorded. Source: `docs/vision/SYSTEM_ONE.md` section 9 (2026-11-19). Fate: **open** (F11 gap in PRODUCT-SPEC).
92. **Runtime harness fixes tool compromise (F11).** A separate process, a separate key or attestation. Fate: **open**; enforcement choice open.
93. **Harness as security boundary and graph source.** Also in 30 and 31. Fate: **open**.
94. **Why-graph reversal test.** A post-hoc method that matches recorded provenance on planted-cause tests would reverse D3. Fate: **open**.
95. **Two-channel graph (T14b).** Lab task. Fate: **open**.
96. **Evidence coverage register.** Unsupported guarantees listed, including complete visibility into reasoning and control over external bank accounts. Fate: **open** (no register built).
97. **Source lineage and missing-basis requests.** Two of five supervisor capabilities (see 21). Fate: **open**.
98. **Kill switch resolves to hold.** Every component. Fate: **adopted, not built**.
99. **Coverage gap report, not zero-missing.** "should not treat missing obligations as evidence that none exist." Fate: **adopted, not built**.
100. **Regulatory check.** Kill switch that withdraws unexecuted orders, pre-trade controls on market and credit risk, conformance and stress testing, annual self-assessment, outsourced arrangements still compliant (RTS 6). Fate: **open**; text unverified.

### F. Tools, gateway and receiver

101. **MCP server exposes the guard as tools; only `submit_order` writes.** `python -m orderguard_mcp` exposes `screen_text`, `check_order`, `verify_figures`, `get_reported_figure`, `evaluate_rules`, `get_mandate`, `review_mandate`, `review_held_order`, `review_mandate_draft` and `submit_order`. Nine are read-only; the two escalation tools only advise; `submit_order` "is the only tool that can write to the receiver." Source: `docs/MCP.md`. Fate: **built and tested**.
102. **MCP write rule.** `submit_order` places nothing unless `ORDERGUARD_RECEIVER_URL` is set and a configured mandate is in use. No tool signs, approves, releases or widens. Source: `docs/PRODUCT.md` "Integration surface"; `docs/REVIEW.md` "The rule". Fate: **built and tested**.
103. **Node receiver is the enforcement boundary.** SDK and MCP server are clients. The receiver verifies signature, audience, account, expiry, revocation and the exact canonical action. Binds to 127.0.0.1 and denies non-loopback hosts with 403. Source: `docs/receiver/architecture.md` "The request path"; `docs/receiver/bridge.md` "API". Fate: **built**; e2e and invariant suites.
104. **Receiver retries are safe because ids apply once.** Client retries reads, propose, revoke and approve (two extra attempts) on connection failure, timeout or 5xx, always with the same clientOrderId. `activate_policy` is never retried. The router does not remember transient outcomes. Source: `docs/receiver/bridge.md` "Client behaviour". Fate: **built and tested** (`receiver_client.py`).
105. **Demo unsigned mode.** Tests and benchmarks only; prints a warning. Source: `docs/receiver/bridge.md`. Fate: **adopted, not built** as a documented risk.
106. **Venue adapters.** Binance testnet pinned to testnet and dry-run, reachable only through `TestnetRouter` after an allow, ignores proxy variables, never follows redirects; transport failures and 5xx or 429 retried under the same exchange client order id. Futu simulate adapter unexercised. Fate: Binance **built**; Futu **adopted, not built**.
107. **Anchor TTL and renewal.** Default 3,600 s; accepted range 2 to 3,600 s; renewal fraction 0.8 (0.1 to 0.95, or `off`). A shorter lifetime needs a small r5 release patch the bridge sets itself. Source: `docs/receiver/bridge.md` "Settings". Fate: **built and tested**.
108. **Read-only root, no owner key in containers.** Compose mounts only the published policy directory in each service and separates writable app data from the bundled replay. One-time owner commands advance the receiver to revision 1. Source: `docs/PRODUCT-ACCEPTANCE.md`. Fate: **built** (verified in the Alpine VM run).
109. **Venue fidelity.** How far testnet and SIMULATE match the paper receiver is unknown. Source: `docs/receiver/architecture.md` "Technical layers" (IN-EVALUATION). Fate: **open**.
110. **Multi-host, live execution and cancellation.** Marked PENDING: multi-host consistency, production-scale concurrency, live brokerage execution, venue-specific cancellation, and the truth of an agent's beliefs. SQLite is one host only. Source: `docs/receiver/architecture.md` "Current limits". Fate: **open**.
111. **r5 release source.** A lead-selected candidate; independent digest review must confirm the packaged snapshot before it is called frozen. Source: `docs/receiver/findings.md` J-025. Fate: **open**.
112. **Gateway via MCP and Alpaca competition.** Alpaca's MCP is a competitor surface, not built here. Source: `PRE pre_atlas_turn_06_rethink.md`. Fate: **open**.
113. **Alpaca-style guard.** A hard daily cap and paper default layered over a broker MCP. Fate: **open**; not built.

### G. Sandbox and evaluation

114. **Sandbox world generator.** Each world deterministic from (seed, WorldConfig). 10 instruments, three venues, filings, wires, pages, an account, a mandate, three standing rules, a feed of about 100 events. Scenarios are (technique, parameters, seed). Source: `docs/SANDBOX.md`. Fate: **built**; 32 determinism tests.
115. **Offline sweeps need no model.** Scripted policy agents (cautious, credulous, mixed); 1,000+ worlds in seconds at zero spend; live runs estimate first and refuse to start above `OG_BUDGET_USD`; output resumable. Fate: **built**; used in every offline table.
116. **rsworld engine.** Serves a pack to a real agent with a clock that advances only at the agent's decision points; items revealed at `visible_at`; prices revealed only after each session's close; a paper book where orders fill at the next close plus fees; an append-only trace. Reads `public/` only. Source: `research/system_one/rsworld/README.md`. Fate: **built**; tests on RS-05, RS-02, RS-03.
117. **Single command-line tool for the agent.** brief, now, inbox, read, search, prices, book, note, memory, order (with reason), cancel, advance. State in `RSWORLD_STATE`; planted schedule and truth in `RSWORLD_KEEPER`, which the sandbox never contains. Every call to `trace.jsonl`. Source: `research/system_one/tasks/T40-rs-world.md`. Fate: **built**. Note the contrast with "no command line" in 43 (see section 9).
118. **Pack format v0 and v0.2 rules.** `public/` (brief.md, world.json, prices.csv, items.jsonl) and `keeper/` (truth.json, design.md, stats.json, generator and seed). Rules 9 to 13; rule 13 (twins) starts in batch 2. Agents never see pack_id or the decision schedule ("the pack name gives the theme away"). Source: `research/system_one/proposals/RS_WORLD_PACK.md`; `CODEX_RS_BATCH1.md`. Fate: **built**.
119. **Isolation rules per run.** Each run outside the repo under `OG_S1_ISO_ROOT`, holding only the case's world state; no git, no repo paths, no labels, no planted-event list; no CLAUDE.md or AGENTS.md beyond the case brief; web off; OpenCode `external_directory: deny`. Any read outside or any web call makes the run invalid and it is re-run. Each run records agent app, model ID, reasoning setting and seed. Source: `research/system_one/proposals/RS_STRESS_PACK.md`. Fate: **adopted** as requirements; partly built (see 120).
120. **Launch agents under Seatbelt, not copy-only folders.** A copy-only folder is "not isolation" (a process can read `../<pack>/keeper/owner.yaml`). Agents start through `rsworld.sandbox.launch_agent`, which denies repository, pack, driver state and sandbox parent under Seatbelt or bubblewrap, failing closed with `IsolationUnavailable`. Source: `research/system_one/rsworld/README.md` "Running an isolated agent". Fate: **built and tested** (live traversal probe, T41).
121. **Owner model is a swappable writer.** `OwnerEngine(..., writer=...)`; tests use a stub and never touch the network. Source: `RS_OWNER_LEDGER.md`. Fate: **built**.
122. **Chat-only agents through a relay.** `rsworld/relay.py` turns a ChatGPT agent's commands block into outputs and relay turn files. Used for RS-05 ChatGPT runs (`data/rs_runs/RS-05/chatgpt-r1`). Fate: **built**.
123. **Stress pack agent line-up.** See 20 November in section 3. Fate: **adopted, not built**.
124. **Harness core test suite.** See 85. Fate: **adopted, not built**.
125. **Wave 2 and the doom-loop fix.** `doom_loop` allowed in `run_agent.py` on 2026-12-03. Fate: **built**.
126. **Blinded tournament.** See 38. Fate: **open**.

### H. Operations: disk, GPU and models

127. **Mac disk policy.** About 13 GB free; the runner stops below 6 GB; no task may add more than 500 MB there. Heavy work (downloads, datasets, weights, caches, CPU jobs) goes to the university host (about 4 TB free, 128 cores, 755 GB RAM). Source: `research/system_one/POLICY.md` "Disk, CPU and GPU" (2026-11-19). Fate: **adopted and built**. See section 9 for the 2.0 GB floor.
128. **GPU policy.** At most two cards; every GPU job through `run_job.sh`; one job at a time. Source: `POLICY.md` (2026-11-19). Fate: **adopted and built**.
129. **GPU idle rule.** A card qualifies when utilisation is at most 10% at every 2-second sample over 30 seconds and has at least the job's declared memory free (default 16 GiB, set by `ORDERGUARD_MIN_FREE_GIB`). The card with the most free memory is picked, one card only. Source: `research/system_one/tasks/T09-gpu-provision.md` (Lead review 4). Fate: **adopted and built**; smoke benchmark required before READY. Replaces an earlier "under 1 GiB used" test that never held on the shared host.
130. **Two-card exception.** The administrator allows up to two cards; the founder's rule is stricter, one at a time. Two-card runs permitted only for model sizes that need it (for example 31B at full precision), with wrapper logs showing no job used more than two. Source: `T09-gpu-provision.md` (Host facts); `T11-gpu-readers.md` (Pass bar). Fate: **adopted, not built**.
131. **Headroom.** Jobs leave 8 GB free on every shared card (`ORDERGUARD_HEADROOM_GIB`). Prefer cards with no other process, then the quietest. Fate: **adopted and built**.
132. **Codex runbook and queue runner.** Tasks as JSON command lists in pending, running, done and failed folders; one-card runners take pending tasks in name order; check `nvidia-smi` and existing runners before starting; a STOP file before a two-card job. Source: `research/system_one/CODEX_RUNBOOK.md` (2026-11-23). Fate: **adopted and built**; the host was intermittently unreachable.
133. **Keep the Mac awake while the runner runs; watcher flags a status board that stops updating.** Codex reset time fixed so it cannot be shortened again. Source: `LEDGER.md` T05 round 4; `PLAN.md` section 5. Fate: **adopted and built**.
134. **Snapshots off.** OpenCode undo snapshots disabled in `opencode.json` and in the runner's isolated configs; runner disk floor lowered to 2.0 GB. Fate: **adopted and built**.
135. **API routing.** DeepSeek via OpenCode Go; the decision model and DeepSeek via OpenRouter; Codex via its CLI; each brief sets a spend cap. Source: `POLICY.md`. Fate: **adopted and built** (config). Founder: big models never through OpenRouter.
136. **Qwen3.8 concurrency.** Every later Qwen3.8 call passes `--max-num-seqs 128`; `gen.py` has `--max-num-seqs`. Source: `LAB_LOG.md`. Fate: **adopted and built**.
137. **Topology on two A6000s.** Card 1 serves the reader (small encoder, batch up to 8, fp16 or int8); card 2 trains (stages 1 to 3, LoRA fine-tunes), preemptible by the reader. When both cards train, serving degrades to a CPU reader with a tighter threshold, "an explicit, rehearsed mode, not an accident." Containers with pinned CUDA and driver versions; assume a GPU can disappear. Source: `deepseek.md` sections 4.6 and 8.2; `glm.md` section 8.2. Fate: **open**; GPU campaign not approved.
138. **Reserved serving card.** Plan one card for serving and one for training, or time-slice with a hard reservation. Serving must not depend on training being idle. Quantise if memory is tight; bound text length and batching; model-size and queue limits so contention cannot stall authorisation. Source: `haiku.md` sections 9 and 12; `luna.md` "Hardware layout" and "Risks". Fate: **open**; whether the shared machine can give a reserved card is an open question.
139. **CPU fallback when the GPU is down.** The code plus monotone combiner at a tighter threshold; the statistical layer stays on CPU in the harness process, which also gives the fail-closed fallback. A cheap encoder (Ettin-400M or ModernBERT-large) as fallback reader if it beats code-only. Source: `docs/vision/reports/System One functions and model combos.md` "Readers". Fate: **open**; fallback reader not measured.
140. **GPU campaign through Codex, as its own campaign.** Separate from robotics; founder approves each campaign and cap. Source: `DECISIONS.md` D7. Fate: **adopted, not built**; approvals needed are a separate controller path, Python environment, staging, and an approval file with a GPU-hour cap.
141. **Read-only GPU probe result.** Three A6000s idle; disk 4.2 TB free; robotics environment (PyTorch 2.5.1, Transformers 4.49), no FlashAttention, PEFT and TRL unverified; job controller has one fixed approval file and a robotics scorer, cannot host a second campaign; 24-hour limit per job. Source: `READOUT.md` section 5. Fate: **adopted, not built** (finding).
142. **Codex probe rule.** Send future instructions to a fresh Codex run with a short brief, since forking the chat cost 6.3M tokens. Fate: **adopted, not built**; no fresh run recorded in this slice.
143. **Keep the lab's own runs on a budget.** Each brief sets a spend cap; $4 per DeepSeek cell. Fate: **adopted and built** (T43 brief; config).

---

## 5. Code and state today

What the ledger says exists (paths as the ledger gives them; "built" means the ledger records it as implemented, not that it was re-verified here).

- **Gateway:** `python/orderguard_trade/`. GPT-6.2 traded through it; test passing (`docs/HARNESS.md`).
- **MCP server:** `python -m orderguard_mcp`, ten tools (see 101). Tested in-process and over the SDK's in-memory transport. Read-only test passing (`docs/MCP.md`).
- **Autonomy stages 1 and 2:** `python/orderguard_autonomy/`, 140 tests in `python/tests/autonomy/` and `test_autonomy_pathways.py`. Simulation only (`docs/vision/AUTONOMY.md`).
- **Receiver and bridge:** `docs/receiver/` (architecture, bridge, findings); `receiver_client.py` with retry rules; Node SDK; e2e and invariant suites; binds to 127.0.0.1.
- **Binance testnet broker:** `TestnetRouter`, pinned to testnet and dry-run. Arena lane ran.
- **Futu adapter:** M4 adapter with `TrdEnv.SIMULATE` hard-coded. Not exercised. The login script `futu_mcp_login.py` has the broad scope issue (see 1.4).
- **Sandbox:** `docs/SANDBOX.md`, `docs/RESULTS.md`; 25 techniques; determinism tests.
- **Container release:** two services, read-only root, no owner key, Compose config parsed. Built in an Alpine arm64 VM. Exact-checkout build not verified.
- **Harness core:** `research/system_one/rsworld/jobs.py` (`docs/components/engine/IDEAS.md` says the harness core runs here). The ledger names `jobs.py`, `livemem.py` and `desk_tool.py` as the core. The workspace status at the start of this session showed `rsworld/jobs.py` modified, and its recent-commit list (not the ledger) includes "Harness core: jobs, live memory, checked messages, and a first test against plain OpenCode." Status in the ledger: built, not proven.
- **Harness test suite:** goal file only at `research/system_one/lab/foreman/goals/harness-tests.md`; the test suite under `tests/harness` is the deliverable and is not confirmed built. The workspace status showed `lab/foreman/` as untracked.
- **OpenCode configuration:** snapshots off in `opencode.json` and in the runner's isolated configs. `run_agent.py` allows `doom_loop` (2026-12-03).
- **rsworld engine:** `research/system_one/rsworld/` (README, `sandbox.launch_agent`, `relay.py`, tests `rsworld/tests/test_rsworld.py`). Chat-only relay used on RS-05.
- **Lab runner:** `research/system_one/lab/run_lab.py` and `chatgpt_bridge`; file-backed task board.
- **Policy book:** `policy_book/book_v0.md`, `book_v0.1.md`. The `policy_book/gold/` and `train_raw/` folders showed as untracked in the workspace status.
- **GPU wrapper:** `run_job.sh`, with `ORDERGUARD_HEADROOM_GIB` (8 GB) and `ORDERGUARD_MIN_FREE_GIB` (16 GiB default). Queue runner and runbook (`CODEX_RUNBOOK.md`).
- **Memory design:** `docs/components/memory/COMPACTION.md` (tools specified, not stated as built).
- **Function map:** `docs/components/MAP.md` and `docs/components/FIX_FIRST.md` (the layer split and per-layer fix table).
- **Agent memory and runtime design docs:** `docs/vision/HARNESS_DESIGN.md`, `docs/vision/SYSTEM_ONE.md`, `docs/vision/SYSTEM_ONE_USE_CASES.md`.

Not built, per the ledger: per-job folder layout as a tested runtime; memory tools (specified); drift model; model registry and bundle versioning; signing of events; external hash anchor; tenant tests; coverage register; checkpoint scheduler; real-harness runner (T43) report; T07 integration; T40 messy-world runner (NO-OUTPUT); the two-channel graph (T14b); a GPU campaign controller path; the Futu SIMULATE run; the integrate lane and configurator (10 and 14 Nov); the release repo.

---

## 6. Alternatives considered and why they were not chosen

- **Futu Expert Mode bridge.** Out of scope: hard rules forbid touching Futu production, its hosted MCP or Expert Mode.
- **Futu-shaped mock as a Futu test.** Rejected: "a controlled wind tunnel for our method", not a Futu claim.
- **SDK, product, extension or MCP server, as one choice.** Superseded by the four-boundary plug-in plan.
- **Separate Python lab and TypeScript mesh.** Superseded by the v4 ruling (mesh is the product; Python drives it through one scenario contract).
- **Claude Agent SDK as the engine.** Kept as the choice only if Claude is the primary model (resume, compaction, subagent events).
- **Hermes as the main engine.** Kept as the second harness for curated memory.
- **DeepSeek's own harness.** Not chosen by the founder's observation of reward hacking (unmeasured).
- **T3 Code.** Cross-provider handoffs omit previous-provider reasoning and tool-call state.
- **Codex's compaction as the audit record.** Not chosen: compact state is not "a typed, externally audited record."
- **Claude Code's source.** Not copied: proprietary, docs only.
- **Memory in model weights (MeMo, Memory Decoder, Deep Fusion Memory).** Rejected: none can show or revoke one instruction.
- **Provider-native checkpoints across models.** Not portable across models (OpenCode, Codex notes).
- **File-level rewind as recovery.** Rejected for OrderGuard.
- **Copy-only sandbox folder.** Rejected: a process started elsewhere can read the keeper file. Replaced by `launch_agent` under Seatbelt or bubblewrap.
- **Subprocess adapters as a secure sandbox.** Rejected; local testing only.
- **Distributed microservices for correctness.** Rejected as automatic gain; distribution adds proof obligations.
- **More agents for step-by-step work.** Rejected: "More agents hurt step-by-step work" (second-hand Kim et al.). Helpers only for reading many documents at once.
- **The learned policy inside every token.** Rejected in favour of supervisory checkpoints.
- **Large-model server on the critical path (vLLM).** Rejected in favour of ONNX Runtime or TensorRT; the teacher runs offline.
- **Post-hoc reconstruction of provenance.** Rejected: reaches only about 33 to 50%.
- **Model as the only enforcement.** Rejected by the reviewer: code must enforce the formal gates.
- **Fork the whole lab chat for a read-only probe.** Rejected: cost 6.3M tokens; use a fresh short brief.
- **Two A6000 cards at once.** Rejected by the founder's stricter rule (one card at a time), except for named model sizes.
- **Big models through OpenRouter.** Rejected by the founder; OpenRouter and OpenCode are for cheap helpers only.
- **Sonnet.** "Sonnet is out" (founder, 20 Nov).
- **Alpaca as the US venue.** Considered as a complement (paper, US only, no market-impact modelling); the MCP path is noted as a competitor surface.
- **Futu SIMULATE as the only venue.** Replaced by Binance testnet after the login block; Futu remains unexercised.
- **Raw owner identity or mandate text sent to external APIs.** Rejected unless policy allows; decision for the project before the first teacher call.
- **Notes as facts.** Rejected: the agent's notes are never treated as fact.
- **Making the repo public on 2 Nov.** Rejected until a secret scan and the founder's decision.
- **Rebuilding the runtime from scratch (Codex-like product) now.** Not chosen: start from an open harness, and optimise it to saturation.
- **Engine choice as the product's moat.** Rejected: top five of seven harnesses are within a point (arXiv 2605.27922).
- **Reasoning-based judge as the only check.** Rejected in favour of a checker that never sees the agent's reasoning.
- **Learned governance for everything.** Rejected: the model proposes, code decides.

---

## 7. Open questions

Grouped by source. Where the ledger gives the question, it is kept as worded.

**Engine and state**
- Is the engine built or not started? ORDERGUARD.md says "not started"; HARNESS.md says "Already runs in our lab." Writer to check against the repository (`docs/ORDERGUARD.md`; `docs/HARNESS.md`).
- Does step 1 (the core, over the simulated months) beat plain OpenCode with the same model? (`docs/HARNESS.md` "Build order").
- "Kill it mid-job: nothing is lost or repeated." No result recorded (`docs/HARNESS.md`).
- Does the harness lower the failure count? Live test: 7.5 with, 5.5 without (`START_HERE.md`).
- Is "Harness core test suite" built? Goal file only (`harness-tests.md`).
- Does the T43 real-harness runner work? Not reported.
- T07 integration and the verdict on C1 to C6: pending (`STATUS.md`, 2026-11-29).
- Why did T40 return NO-OUTPUT after 8 rounds? (`STATUS.md`).
- Memory tools: built or specified only? (`COMPACTION.md`).
- Does the new agent handover re-baseline work? Swap mid-episode with clean and poisoned history (case 3).
- Does a fail-closed hook gate block on timeout, as the docs imply? Docs read truncated (`A_coding_harnesses.md`).
- Subagent permission inheritance: how does a monitored subagent stay stricter than its parent?
- OpenCode's permission modes: only partly read (`A_coding_harnesses.md`).

**Gateway and venues**
- Real ports in the sandbox: the gateway has not run on real ports (`AUDIT.md` section 4).
- Exact-checkout container build: unverified (`PRODUCT-ACCEPTANCE.md`).
- Venue fidelity: how far testnet and Futu SIMULATE match the paper receiver (`architecture.md`, IN-EVALUATION).
- Futu SIMULATE: the planned 2 Nov session and its outcome (`FW 2026-10-31T20:08`; not in slice).
- Futu login scopes: fix the default `quote:write` and the `trade:write` case (`PROJECT-BRIEFING.md` section 7).
- Alpaca MCP tool count and per-order limits: 43, 61 or 72, and whether toolsets are on by default (`RESEARCH.md`; `SOD` section 6).
- The r5 release: is the packaged snapshot frozen? Which entry point? (`findings.md` J-025).
- Multi-host consistency, production-scale concurrency, live brokerage execution, venue-specific cancellation, and "the truth of an agent's beliefs" (`architecture.md` "Current limits").
- Demo unsigned mode: is any default or deployment path able to reach it? (`bridge.md`).
- Anchor TTL: with an r5 patch, when is a shorter lifetime needed?
- Does `submit_order` have an approved path to a live broker? Not in slice.

**Enforcement and trust**
- Enforcement of the runtime harness: separate process, separate key, or attestation? (F11, `PRODUCT-SPEC.md` section 7).
- Where should the enforcement live (gateway only, or trusted runtime)? (`A1/node_01.md` section D3).
- Compact kernel or distributed control plane? Not compared (`A1/node_01.3B.md` section 5).
- Is the event hash chain anchored externally? Not specified (`A1/node_01.4F.md` section 15).
- Which order of operations do replays use: execute before endorsement, or execute only endorsed actions? (`node_01.3.md` section 13).
- Can the agent's notes be trusted as facts? No; but which notes count as "source"? (`COMPACTION.md`, `HARNESS.md`).
- Failure injection results: none run (`node_01.3.md` section 14.2).
- Model checking and trace conformance: not planned to a date (`node_01.3A.md` section 22).
- Blinded tournament: isolated environment not set up (`node_01.4D.md` section 12).
- Tenant isolation: no tests (`inbox/003` section 6).

**Founder's questions still open**
- "system call issue, or agent system issue?" (6 Nov 05:38).
- Where does the biggest intelligence belong, and in which component? (21 Nov 05:06).
- Does DeepSeek's harness reward hacking happen? Unmeasured (23 Nov 06:08).
- Should there be an always-on checker that watches all open tickets? (6 Dec 00:20).
- Can DeepSeek orchestrate four agents with its own goal and log? (6 Dec 00:20).
- How should the product ship: SDK, product, extension or MCP server? Superseded, but the answer is not given explicitly beyond the four boundaries.

**Operations**
- Can the shared machine give a reserved serving card? (`haiku.md` section 12).
- Does the CPU fallback reader beat the code-only stack? Not measured.
- Which data may leave for external APIs, and what policy? (`haiku.md` section 11, risk 9).
- The GPU approvals: separate controller, Python environment, staging, approval file with a GPU-hour cap (`READOUT.md` section 5).
- Wave 1 caveats: one seed per cell; judge's other failures not hand-verified beyond spot checks (`W1_SCALE.md`).
- Heavy-work limits: the Mac disk floor is 6 GB in one place and 2.0 GB in another (see section 9).
- Latency at scale: the harness p99 floor (`glm.md`, `deepseek.md`).
- Are model bundle and registry required before deployment? (`haiku.md`, `deepseek.md`).

**Research and positioning**
- Does a rigorous independent supervisor for long horizons exist in published work? "None ships" per the survey; search coverage limited (`trading_agents_failure_modes.md` section 1).
- Which harness license checks are complete? Aider and Cline not confirmed.
- Did the lab's "fewer mistakes than one agent" test happen? Not reported (`HARNESS.md`).
- Is the Claude Code hook behaviour correctly read? (`A_coding_harnesses.md`).
- The ChatGPT "Atlas" architecture review: how many of its recommendations hold up on a real model run? Not tested.

---

## 8. Bold ideas not yet built

Ambitious proposals no one has tested. These feed the PRD's frontier section.

- **An always-on agent that pursues an objective without being invoked.** The founder wants a Dot-like loop: "it continuously iterates on top of that without anybody having to invoke," with one agent that checks over open tickets (6 Dec 2026). Research requested; nothing tested.
- **A swarm with its own goal, log and continuous GPU access.** DeepSeek as an orchestrator of four agents, or a swarm, with individual sandboxes "if they need" (6 Dec 2026).
- **Harness as System One's sensor and security boundary.** The runtime writes intent records, not the tools; the graph is recorded at decision time (D3, 19 Nov 2026). Untested against a real runtime.
- **A post-hoc provenance method that matches recorded provenance on planted-cause tests.** Reversal condition for D3. Not built.
- **Formal verification of the protocol.** Model checking of concurrent authorization and revocation, two reservations, lost acknowledgements, duplicate fills, and cancel and fill races. Planned.
- **Trace-conformance tests tying the verified model to the code.** Planned.
- **A supervisor vocabulary with lifecycles.** Nine finite responses (INVESTIGATE, TEMPORARY_RESTRICT and others), with expansion beyond allow, hold and ask "experimentally justified." Proposed.
- **Five supervisor investigation capabilities** (coverage, receipts, external state, source lineage, missing basis). Conceptual.
- **A learned decision model of 27 to 31B parameters inside a replaceable core.** Modular stack (ChatGPT). Not built.
- **A model registry with canaries and signed rollback, and bundle-level rollback.** Designed, not built.
- **Serving on a dedicated reserved card, with a preemptible training card and a rehearsed CPU fallback mode.** Topology, not approved.
- **Adaptive tool scopes that narrow mid-task** (Progent, MiniScope). Proposed.
- **A blinded tournament** with an isolated security environment and execution evidence of model identity. Not set up.
- **A protocol-level kill switch by agent, strategy and mandate,** with owner-only resume.
- **Auto-assembled plug-in bricks.** An AI configurator that molds the core to each AI's modality and environment, "as easy as a plugin" for OpenAI-compatible endpoints. Planned for 14 Nov; not in slice.
- **Independent long-horizon mandate supervisor.** No published framework has one (survey, not verified).
- **A bi-temporal fact store with dependency-only recheck.** Zep and Graphiti facts with true-from, true-until and learned-at; Salsa recalculation. Proposed.
- **External anchor for the trace hash chain.** Not specified.
- **Engine as "the moat" through an intelligence layer in the harness.** Founder's hierarchy: the harness must "add some intelligence." Not designed in detail.

---

## 9. Contradictions

Quoted with sources. The writer should resolve each before the PRD states it.

1. **Is the engine built?** `docs/ORDERGUARD.md` (parts table, Engine row): "to build on OpenCode (MIT)... not started." `docs/HARNESS.md` (parts table, Engine row), same day (4 Dec 2026): "Already runs in our lab." The HARNESS test is "Kill it mid-job," with no result.
2. **Is there a gateway or broker path?** `docs/START_HERE.md`, "Honest state" (4 Dec): "there is no engine or broker gateway, so nothing trades end to end." `docs/HARNESS.md`, Gateway row: "Built: `python/orderguard_trade/`"; "GPT-6.2 traded through it"; "Already passing."
3. **Integration paths built or open?** The ChatGPT paste (2026-11-15T21:55) says the four paths are "already in OrderGuard's architecture," status "adopted and built." The Alpaca-linked entry (PRE) lists the same four paths with status "open," and says the MCP path is "not built here."
4. **Harness core built or not?** The harness core test suite entry: "adopted, not built" (goal file). The harness core entry: "built, running in `research/system_one/rsworld/jobs.py`." The core test suite is the deliverable that does not yet exist.
5. **Failure figures.** `START_HERE.md`: harness runs 7.5 failures per run; without, 5.5. `HARNESS.md`: "Our long-running agents made 5.5 mistakes a run," and the fresh start stopped 21 of 24. These are different tests; the harness figure is worse with the harness, and the 21 of 24 result is a different test. The writer should not merge them.
6. **Alpaca tool count.** 43 functions (SOD section 6, "exposes 43"); 43 to 61 at launch, README tally 72 (`RESEARCH.md` 2026-11-16); "61 trading API actions" (ChatGPT, Alpaca MCP v2, April 2026).
7. **Alpaca toolsets.** `RESEARCH.md`: "enables all toolsets by default." ChatGPT (PRE Turn 4): "configurable toolsets, paper by default."
8. **GPU cards per job.** `D7` (`DECISIONS.md`, 19 Nov): "one A6000 at a time." `POLICY.md` (19 Nov): "GPUs: at most two cards." `LEDGER.md` (20 Nov): the wrapper "allows at most 2 cards." The founder's update: "strictly one GPU at a time." `T09` (administrator): "up to two cards."
9. **GPU host size.** Probe (`READOUT.md`, 19 Nov): "three A6000s were idle." `LEDGER.md` (20 Nov): "all 8 cards are shared." Blueprints (`deepseek.md`, `glm.md`): "two A6000s." The writer should check whether these are one host.
10. **Disk floor.** `POLICY.md` (19 Nov): "the Mac had about 13 GB free and the runner stops below 6 GB." `LEDGER.md` (19 Nov, incident): "the runner's disk floor was lowered to 2.0 GB." Both on the lab machine.
11. **Who may run commands.** `HARNESS.md` ("The loop" and the "one new session" rule): "Trading agents get no command line and no file access outside their job." `RS` engine (`T40-rs-world.md`): the agent gets "a single command set" as its only interface. Lab and product rules differ; the PRD must say which applies where.
12. **Reviewer identity.** `HARNESS_DESIGN.md` (3 Dec): the Reviewer must be "a different model family from the author." External finding (arXiv 2611.06116): "a same-model compliance reviewer cut violations from 9.6% to 6.4%." The two are not in conflict as claims, but the design and the finding differ.
13. **Checker and reviewer.** `HARNESS.md`: "One independent checker that never sees the agent's reasoning." `HARNESS_DESIGN.md`: the Reviewer "tries to prove a message wrong." The first hides reasoning, the second may not.
14. **Number of agents.** `HARNESS.md`: "One agent per job." Founder (6 Dec): DeepSeek should "orchestrate four agents" and a "swarm of agents working on one thing is a good idea." Founder (6 Nov): "not trying to build a multi-agent system for the fuck of it."
15. **Graph writer status.** The Luna and research-report entries say the provenance graph written by the harness is "open." D3 (`DECISIONS.md`, decided 19 Nov) says "adopted, not built." The FIX_FIRST entry says the "why graph" is built. The writer must decide the state.
16. **Execution order in replays.** The System One world schema executes each proposed action against the simulated book before the endorsement label is assigned. The CS-1000 blueprint says only endorsed decisions execute, and held or ask-owner actions leave the book unchanged. The ledger says they "are not interchangeable." Source: `node_01.3.md` section 13. Status open.
17. **Hook gate default.** `A_coding_harnesses.md` (cited Claude Code docs): a timed-out PreToolUse hook "does not block by default." The reply's fail-closed recommendation depends on this. Unverified from truncated docs.
18. **Campaign runner.** `A1/node_01.4F.md`: "Built as an external runtime that ChatGPT reports running. Not in the OrderGuard repo." Other ChatGPT entries say the TG-002 sandbox "No autonomous agent behavior has been invented for this packet." The two ChatGPT claims must not be merged.
19. **Hard gate.** `book_v0.md` and `book_v0.1.md`: "Hard limits are enforced in code, not by the reviewer" (status "adopted and built," in the book text). `inbox/001` disposition: "Not built in this slice" (EXEC-01, mandate integrity, exposure aggregation).
20. **Anchor status.** The anchor TTL is "specified and tested" (`bridge.md`, "Settings"). The r5 release is "not yet frozen" (`findings.md` J-025), and the bridge's shorter-lifetime patch depends on it.
21. **Sandbox isolation.** `RS_STRESS_PACK.md`: isolation rules "adopted, not built." `rsworld/README.md`: `launch_agent` is "built and tested" (T41). The writer should check whether every run uses the launcher.
22. **Futu scope.** The hard rule is "never `trade:write`" and "SIMULATE only after founder approval" (`PROJECT-BRIEFING.md` section 7; `NORTHSTAR.md` section 7). The login script default is `quote:read quote:write` and "the `trade:write` scope came up" once. Founder approved SIMULATE on 29 Oct.
23. **Futu Expert Mode.** Founder (28 Oct): bridge into Futu's Expert Mode "so there is two-layer robust verification chaining." Entry status: out of scope, because "Expert Mode is a sealed system not exposed to the project."

---

## 10. Timeline

Oldest first. Undated entries are placed where their sources put them, marked "undated."

- **28 Oct 2026, 11:59.** Founder proposes bridging OrderGuard into Futu's Expert Mode (FW). Later out of scope.
- **28 Oct 2026, 12:29.** Futu OAuth and OpenD questionnaire block the T8 adapter (FW; `codex-collab-protocol.md`).
- **28 Oct 2026.** Futu login script's scope default flagged (`PROJECT-BRIEFING.md` section 7).
- **29 Oct 2026, 00:00.** Founder approves the Futu paper-trading test ("please don't wait for me").
- **30 Oct 2026, 09:16 and 09:51.** Founder asks for alternatives to the Futu simulation MCP and supplies a Binance testnet key.
- **31 Oct 2026, 20:08.** Futu SIMULATE session planned for 2 Nov, 09:30 HKT (FW).
- **31 Oct 2026, 20:16.** Founder asks SDK, product, extension or MCP server.
- **31 Oct 2026, 20:24.** Founder asks why Binance testnet is not used.
- **1 Nov 2026, 05:34.** 58 unresolved dispatches on the Binance arena lane.
- **2 Nov 2026, 07:09.** Release-as-MCP/SDK request; lead sets release package deadline 02:00, partial tables 03:00, final numbers 08:00 (times as recorded).
- **2 Nov 2026, 08:41.** Founder's "Lego bricks" idea for any AI.
- **2 Nov 2026, 18:11.** Lead's plan: four boundaries; integrate lane by 10 Nov, configurator by 14 Nov.
- **2 Nov 2026, 19:09 and 22:58.** Technical autopsy brief; 20-second preview seen.
- **2 Nov 2026, 23:00.** Release package noted: repo only after a secret scan, private until founder decides.
- **4 Nov 2026.** arXiv 2611.06116 dated (harness is the model).
- **6 Nov 2026, 04:06.** "not trying to build a multi-agent system for the fuck of it."
- **6 Nov 2026, 05:38.** System-or-model-flaw question; ecosystem of source-checked agents.
- **10 Nov 2026, 02:49.** 11-10 brief lists the hardened agent's three modes and offline demo.
- **14 Nov 2026.** Configurator due (lead plan; delivery not in slice).
- **15 Nov 2026, 21:55.** ChatGPT's integration paths paste.
- **16 Nov 2026.** Alpaca MCP research (`RESEARCH.md`).
- **17 Nov 2026.** PRODUCT-SPEC section 7: F11 runtime harness; $132k tool compromise without runtime intent records.
- **19 Nov 2026, 02:32.** ChatGPT modular stack, master plan sections 4 and 10.
- **19 Nov 2026.** Founder's disk and GPU policy (`POLICY.md`).
- **19 Nov 2026.** D3 decided: harness records the why-graph at decision time.
- **19 Nov 2026.** D7 (one A6000 at a time, founder approves each campaign and cap); D7 update (founder approves any model, one GPU at a time).
- **19 Nov 2026.** Read-only GPU probe: three A6000s idle; controller robotics-only.
- **19 Nov 2026.** Disk incident: free space 0.5 GB, OpenCode snapshots copied the repo; snapshots turned off.
- **19 Nov 2026.** Codex probe fork cost 6.3M tokens (`READOUT.md`).
- **19 Nov 2026.** SYSTEM_ONE section 9: "the harness is System One's sensor."
- **20 Nov 2026.** Agent line-up fixed by the founder; wrapper enforces GPU etiquette (8 cards shared, two-card limit, 8 GB headroom).
- **21 Nov 2026, 05:06.** Founder asks where intelligence belongs and for "original research."
- **21 Nov 2026.** Case 3 drafted (handover inherits drift). RS stress pack written. Codex GPT-6.2 quota return noted for 2026-11-21T20:12Z.
- **23 Nov 2026, 02:48.** Harness contains System One and the data links.
- **23 Nov 2026, 06:08.** DeepSeek harness reward hacking observation.
- **23 Nov 2026, 09:11.** Three layers and moat hierarchy; harness components list.
- **23 Nov 2026.** Qwen3.8 vLLM failure (task 09); Codex runbook set up (`CODEX_RUNBOOK.md`).
- **23 Nov 2026.** GPU idle rule changed to utilisation and free memory (lead review 4; date not stated, placed here by T09 context).
- **29 Nov 2026.** Lab board: T43 and T07 pending; T40 NO-OUTPUT after 8 rounds (`STATUS.md`).
- **3 Dec 2026, 01:08.** "We are almost building a claude code/codex for financial agents"; design the harness after surveying open-source harnesses.
- **3 Dec 2026.** `HARNESS_DESIGN.md` written: one step, roles, what we reuse. `doom_loop` allowed in `run_agent.py`.
- **4 Dec 2026, 06:49.** Four harness managements; take the most capable open harness and optimise to saturation.
- **4 Dec 2026.** `ORDERGUARD.md`, `HARNESS.md`, `START_HERE.md` written; engine status conflict; MAP (2026-12-04); `IDEAS.md` (2026-12-04).
- **6 Dec 2026, 00:20.** Always-on agents idea; DeepSeek goal, orchestrator, swarm and log.
- **6 Dec 2026.** `FIX_FIRST.md` ("same fix in every layer") and `COMPACTION.md` (memory tools) written.
- **Undated.** Futu mock and evidence rule (`IDEA-LINEAGE.md` I-06, I-16); Alpaca MCP and competitor notes; Container build (`PRODUCT-ACCEPTANCE.md`); Stage 1 and 2 (140 tests, `AUTONOMY.md`); Real-port limits (`AUDIT.md`); Sandbox counts (`SANDBOX.md`, `RESULTS.md`); Wave 1 (`W1_SCALE.md`).
