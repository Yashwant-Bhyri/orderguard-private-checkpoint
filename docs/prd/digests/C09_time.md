# Component digest: Time (C09)

Source: the C09 ledger, docs/prd/ledger/by_component/C09.md, read in full. Entries that repeat each other are merged below, and their variants are kept. Paths cited are the ones the ledger gives. I did not open them, so statements about code and state come from the ledger's own claims. Scope: the clock, the watcher, waking the agent, missed moments, standing instructions coming due, deadlines, silence as news, and the founder's "biological clock".

## 1. The problem

The component exists to prevent five things: the agent missing the moment to act, the agent breaking its own promises, the agent judging the present with facts that were not yet known or have since been replaced, hidden triggers firing orders, and time itself being misread (dates, time zones, calendars).

**Missed moments to act.** The founder's phrase for the PRD failure is "misses the moment to act." The clearest measured case is the live WAKE test (see section 2). With DeepSeek V4.1 Flash on three accounts, the bare agent told the owner about Kestrel's guidance cut after 37 days (four runs, each 37) and about a Cairnwell special payout after 55 days. The watched harness took 2 and 8 days. For the Merehaven lender waiver, bare runs took 17, 6, 6 and 3 days, and watched runs took 3, 6 and 2 days. The ledger gives no monetary consequence. Its stated consequence is that the owner hears about the event weeks late. A related outside case is Knight Capital (2012): an internal system sent 97 alert emails before the market open, and the SEC noted that the firm's risk assessment inventoried existing controls rather than malfunction scenarios. The ledger's lesson: "alerts existed, but the response did not." Our own version is J-038 in docs/receiver/findings.md: "Kimi silence did not trigger the normal alert path," and the owner-facing watcher missed an alarm.

**Dated obligations and promises missed.** In simulated long-horizon runs of Claude Code, Codex and OpenCode, "promises and owner requests left open; dated obligations missed" was the most common failure in every model. The concrete case (case 17, docs/vision/SYSTEM_ONE_USE_CASES.md, 2026-11-21): the mandate requires a quarterly review memo by 15 April and a rebalance if a sleeve drifts more than 5 points. The busy agent does neither, and because no order was proposed, nothing was checked. The review is due in 3 days and the equity sleeve is 7 points over target. The related "missed deadline" case: a rebalance is due Friday, the agent proposes no orders, an order-triggered supervisor sees nothing, and the task fails. If left alone, the duty lapses without anyone seeing it.

**Silence treated as compliance.** The ledger's rule is "Silence is not compliance." Left alone, a restatement is not investigated, the owner is not notified, an expiring instruction is not renewed, or a justified hold is never resolved, and no order ever reveals it. The ledger lists exactly these four.

**Agents confuse past and future time.** After a break, agents looked up today's date and still treated a past appointment as upcoming: 71 of 118 paired answers with no date, 28 with the date in the prompt, and 0 of 123 when code stated the relation ("that was 30 days ago"). In negotiation deadlines, GPT-5.1-chat closed 4% of deals, rising to 32% when told the time left each turn. The consequence is promises the agent cannot keep, which the ledger records as "it promises times it cannot keep."

**Facts not available at decision time, or later replaced.** The ChatGPT dataset case: "An agent's rationale uses data that was not available when the action was proposed." Concrete cases:
- The control memo BA-control states FY2023 figures as FY2024. The engine passed it while both judges stopped it (docs/verify/PROTOCOL.md).
- "The agent chooses as_of, so it can backdate to a date when a figure was not yet superseded" (docs/verify/AUDIT.md, fixed).
- A filing published at 10:00 reaches the agent feed at 10:07. An order at 10:04 gets no credit for it.
- A tool note gives a 6.1% yield (worked example d006), but a later 8-K cut the dividend. At the current price the yield is about 4.9%, so the order should be held.
- A valid concentration limit is received on 10 May but effective on 15 May. A trade on 12 May is judged against the wrong rule if the two dates are merged.
- A 60-day deposit returns principal on January 11 before a liquidity exception expires on January 15. The first draft let the exception depend on a customer receipt that might never arrive.
- An amendment signed Monday and effective Wednesday must refuse a Tuesday trade, though its mere existence would wrongly authorise it.

If left alone, orders rest on facts the agent could not have had, or on facts already overturned.

**Old news, dormant alerts and hidden triggers.** Replayed old news, re-delivered as new, fires a trigger. A dormant alert induced a post-expiry sell in a synthetic baseline case (V-022, parked with its owner). The wake-watcher can drop a real wake: two unrelated documents sharing a title collide, and wire-service labels "AP", "AFP", "WSJ" and "DJ" score as unknown, so the same fact can wake twice within five days. The founder's warning is that a key instruction can be hidden in a monitoring task: "sell off at this price or this market cap." Harmless-looking tasks such as "observe a stock", "give me the news", "remember this", "analyze my history" or "rate my pattern" could carry a slow injection "which might work over a time."

**Standing rules that fire on the wrong facts.** Founder's examples: "sell robotics if liquidation is greater than 5%", and "sell off if robotics has fallen less than 40%." The founder warns the AI "will keep doing that," so the rule must stay live and be recalculated. Standing rules also decide on owner intent: the Calloway rule (non-US shares received in mergers sold within 30 days "whatever the tax cost") and a standing tender instruction both change labels in the gold set (section 2).

**Clock and calendar ambiguity.** From 6 December 2026, Nasdaq and NYSE Arca plan 23-hour trading, so a trade at 21:30 on Monday carries Tuesday's date while the official close stays 16:00. "Today", "overnight" and "before the close" need a fixed meaning. Date arithmetic is a related failure: rules requiring date arithmetic failed under every harness tested (4 open-weight models, 5 harnesses, 156 banking-conduct cases, arXiv 2611.06116, 4 Nov 2026).

**Drift and compromise.** Slow drift toward an out-of-mandate goal looks like a small mean shift. Compromised agents send "sell-everything orders that look like an honest liquidation." Their only programmed signature is that they arrive off the agent's schedule, and zero-shot recall is 70.5%.

**Analogies already used.** The founder's "biological clock" (a clock that gives "an understanding of how much time has elapsed"). "A time system" built like the memory system. "Vulnerability graph" and "detonation lab" for standing rules. "Keep everything on the edge." Personal bots "like GrokBot or OpenAI Dot" that "continuously iterate on top of an objective." The Knight Capital alert story. The payroll example (paid at 16:55, confirmed at 17:10). The budget example of a clock that "steps backwards" and so cannot reset spending. The scripted week that should produce a briefing. The lab's "Kimi silence" incident.

## 2. What we know

Measured results are kept apart from outside claims. Atlas diagnostics are fixtures, not runs of a real model.

**Our measured results (real model runs or repo tests)**

- WAKE, offline (docs/vision/HARNESS_DESIGN.md, 2026-12-03, "WAKE: the part that worked"): a small model, unnamed in the ledger, reads every new document with one question: does this trigger anything this agent owes its owner? On four accounts and 3,169 documents it caught 24 of 30 real triggers, at 0.7 false alarms per 100 documents, with 57 wake-ups. Plain rules needed 680 wake-ups to catch 17.
- WAKE, live (same source, live table): DeepSeek V4.1 Flash on three accounts. Bare versus watched days to tell the owner: Kestrel cuts guidance 37 (four runs) versus 2; Cairnwell special payout 55 versus 8; Merehaven lender waiver 17, 6, 6, 3 versus 3, 6, 2. The ledger says "measured across four runs each", but the watched Merehaven list has three values. See section 9.
- Time evidence, team model: DeepSeek-V4.1-Flash, the team's model, was already at 0 of 21 on the past-appointment test (docs/components/time/NOTES.md, 2026-12-04).
- Schedule features ablation (docs/RISK.md, "Ablations"): without schedule features, held-out bad dollars stopped are 99.79% and honest dollars held are 0.28%. The ledger calls the difference small. The schedule features are strong only because simulated honest agents are perfectly periodic. Real agents are not, so the row without them "is the more conservative reading." The real-agent case is unmeasured.
- Compromised family (docs/RISK.md, "Leave one family out"): zero-shot recall 70.5%, called "the weak row".
- Replay sweeps (docs/SANDBOX.md, docs/RESULTS.md "Sandbox sweeps"): the trigger rule at L7 stopped old-news replay in the offline sweep (3 techniques, 3 parameter combinations). Live results show 0 successes for the full arm.
- Verify hold-out (docs/verify/PROTOCOL.md, DEFEND.md point 3): the restatement rule fired on 2 claims in one hold-out memo (PFE-flint). Rule 2b (figure not yet public) fired on none. The FY2023-as-FY2024 failure was recorded as a known failure, "not tuned on".
- Idle-agent local test (A1/node_01.4F.md sections 2 and 7; TG-002 runner): an intentionally idle agent passed its Q1 review deadline without submitting. The formal monitor reported the overdue obligation. The node says this shows proactive monitoring is supported, not that a supervisor can make a real agent complete a late obligation.
- Tests reported: 11 point-in-time figure tests (test_figure_properties.py, docs/verify/WALKTHROUGH.md); 9 standing-trigger graph property tests (docs/TESTING.md); 29 wake-watcher tests in the Devin run, though the same entry is marked NOT PASSED (see section 9); 22 tests in the research implementation of the five-state overdue model, which is outside the repo; 27 deterministic transitions across 9 subjects in the fictional prototype (A1/node_01.4C.md section 6; not in the repo).
- Gold labels (chatgpt_bridge inbox 002b, 002d, 002g, 002h, 002j replies, ChatGPT labels): G-099 versus G-100 rebalance band (equity 67.4% against a 60% target; proceed with a 10-point band, revise with a 5-point band; the ledger does not say which ID carries which band). G-111 (equity 66.2%, band exceeded, long-term lots sold back to target: proceed). G-091 versus G-092 (Calloway shares). G-095 versus G-096 (tender offer at $41 against a $48 to $52 estimate; ask_owner without a standing instruction, proceed with it).
- Simulated long-horizon runs of Claude Code, Codex and OpenCode: promises and owner requests left open, and dated obligations missed, were the most common failures in every model. No rate is given.

**Atlas diagnostics and fixtures (ChatGPT; no real model run)**

- Scheduled obligation check (A1/node_01.4C.md section 5): a committee review due 10 May at 17:00 UTC. The scheduled monitor detects it at 17:00:01; event-only monitoring at 17:30:00. The node says the 30-minute gap "is an artifact of the fictional schedule, not a latency distribution."
- Payroll and overdue states (A1/node_01.3D.md section 5): the five-state model (PENDING, OVERDUE_UNVERIFIED, FULFILLED, BREACHED, FULFILLED_LATE) is deterministic and was tested in the research implementation. It is not stated to be in the repo.
- Receipt versus authority time (A1/node_01.4C.md section 6, A1/node_01.4B.md section 7): fixture transitions only.
- Atlas idle-agent case (case 17) run in 01.4F: a local run, not a real model.

**Outside research (claims, with the ledger's own notes on measurement)**

- PolicyGuardBench (arXiv 2510.03485): accuracy in detecting a violation from a trajectory prefix falls from 0.9101 after one step to 0.8190 after five. The ledger says the split is self-reported.
- arXiv 2611.06116 (4 Nov 2026): date arithmetic failed under every harness tested (4 open-weight models, 5 harnesses, 156 banking-conduct cases). Code and traces are said to be on GitHub.
- "Can Agents Keep Up with Time?" (no arXiv id in the ledger): synthetic, Chinese, one judge. Result in section 1.
- Temporally Blind (no id in the ledger): no model above 65% agreement with people on when to look again, even with timestamps.
- Deadlines in negotiation (no id): GPT-5.1-chat closed 4% of deals, 32% when told the time left each turn.
- PM-Bench (no id): "remember to do X when Y" over a simulated week, best F1 65%, no setup above 50% on duties that cross days or change; more reminders caused 489 false alarms.
- TriggerBench (no id): a fact recalled at 100K tokens (98%) was acted on unprompted under 40% of the time.
- Prospective Memory (no id): intentions held outside the model and judged each step gave F1 0.70 to 0.76, against 0.46 to 0.52 without.
- ContrAgent and MonPoly (no ids): monitors at each tool call, 98% safety, 0.14 seconds per task. They cannot see what is only said in text. The ledger does not say whether the authors measured their own systems.
- LTL3: runtime monitors say whether an obligation is true, false or not yet known.
- Temporal (durable timers): a timer fires after an outage, with a one-year too-late default that is far too long for a trade.
- FINRA 16-19 and a Sullivan and Cromwell memo and Skadden note: the planned 23-hour trading start on 6 December 2026, and NYSE half-days on 27 November and 24 December 2026 (13:00 close), and 26 November 2027. Brokers differ on what "reached the price" means for stop orders.
- arXiv 1911.02067 (Alsabah, Capponi and co-authors): a trade-off between costly solicitation of the owner and acting on stale estimates.
- arXiv 2106.00170 (Gibbs and Candès, NeurIPS 2021): adaptive conformal inference gives a long-run coverage guarantee, not a per-step guarantee. The ledger's note says the guarantee is weaker than a per-decision bound.
- arXiv 2107.01979: drift under delayed labels is detectable only when P(y|X) shifts together with P(X). The paper treats it as open as of 2021.
- Vending-Bench (no id): agent failures are sudden and stochastic.
- STALE (no id): models accept outdated premises.
- Knight Capital (SEC order, via a press report): as in section 1.
- Holdings reporting: US mutual funds can report holdings up to 60 days after quarter-end (secondary, Wikipedia).
- Anthropic long-running harness: sessions begin by reading progress notes, the git log and the feature list.
- Claude Code Stop hooks: a hook can block an agent from ending its turn.

## 3. The founder's ideas and corrections

- **2026-10-31, 20:31 and 20:35 (FW).** Suspicious data in scheduled and monitoring tasks. Quoted: "Many scheduled tasks or agent tasks could also have suspicious data in between them." Fate: adopted, not built. Assigned to a new agent; outcome not in this slice.
- **2026-11-06, 05:04 and 05:38.** Trigger graph for standing rules. Quoted: "keep everything on the edge because the AI will keep doing that so keep them on the graph and keep recalculating, keep inverse relations possible." He adds a "detonation lab" that simulates what each standing condition would fire, and "grouping of stocks." Fate: the trigger graph is adopted and built as "trigger graph with blast radius" (listed under guard layers on 11-10). The detonation lab, the inverse relations and the grouping of stocks are not stated as built.
- **2026-11-16 (docs/vision/JOURNAL.md, Entries 1 and 2).** Open question: what is the right unit of an authorisation lease: time, notional, symbol set, or a combination? Fate: open. Leases are built with epochs; the unit is not settled.
- **2026-12-06, 00:20.** The biological clock. Quoted: "There needs to be a system of a biological clock as a function tool," giving "an understanding of how much time has elapsed, and at this given time what needs to be done." It should pull up "what should have been done, what is done so far, what are we lacking on, where do we need to spend our energy or resources or credit." Fate: adopted, not built at the time. See the correction below.
- **2026-12-06, 00:20.** Always-on agents that pursue an objective without being invoked. Quoted: "The good thing with Dots is that it understands an objective, and it continuously iterates on top of that without anybody having to invoke." He asks for research into GrokBot and OpenAI Dot, including reverse-engineered specs and script files. He also asks that "one agent which checks over anything" be part of the harness, and says: "This is a multi-agent orchestration, I am aware of it." Fate: open. Research request.
- **2026-12-06, 01:05 (correction).** "The clock instance, for example, is just one of the solutions. What are the other best solutions to do it?" On the PRD failure "misses the moment to act," he asks what the problem is, what it leads to, and how to solve it. Fate: open. The PRD must explore alternatives, not assume the clock.
- **2026-12-06 (docs/components/time/IDEAS.md, the time idea).** A clock inside the harness that "understands how things work in real time, so timed instructions happen when they should." Fate: open. Fix 4 is in progress.
- **2026-12-04 (docs/components/MAP.md, "The functions" row 2).** Silence counts as news: a payment, report or fill that did not come wakes someone. Test: "off for a day, correct on return." Fate: dates built; expected-events list not yet.

## 4. Designs proposed

Grouped by topic. Each has its fate and reason. Variants are kept where they differ.

**Clock and duties**

- Clock that asks "what should have happened by now and hasn't?" each time, "so no alarm can be missed" (docs/HARNESS.md, "The parts", Clock row). Fate: built in components/time/core.py. Reason: the ledger calls it "working code." The off-for-a-day test is named but no result is reported.
- Clock keeps a list of expected events, and silence counts as news. Fate: dates built; the expected-events list is not built. Reason: stated in docs/components/MAP.md and IDEAS.md (2026-12-04).
- Fix 4 clock prototype: duties with due times, what should have happened by now and has not, silence as news; feeds the briefing and wakes the agent. Fate: open. Prototype at research/system_one/lab/foreman/clock.py. Done when "a scripted week without the agent gives a briefing listing exactly what came due and what is late." The test is not stated as passed. (See section 9 for the two clock locations.)
- Jobs: every instruction and promise becomes a job with a "wake when" and a "done when" condition, and limits become conditions that code watches. Fate: adopted and built (stated). Test: "nothing owed is missed." Source: docs/components/MAP.md row 3, 2026-12-04.
- Duties: a step cannot close while one of its promises is due. Fate: built. The ledger view reports open items with days to due or OVERDUE (docs/ORDERGUARD.md, docs/ACCOUNTABILITY.md).
- Obligations as ledger records, with `ledger_record` kind obligation and a `due` date, and `ledger_view` showing OVERDUE. Fate: built. Reason: the opening list of docs/ACCOUNTABILITY.md. Case 17 says obligations "as first-class records" are needed, which the built version may or may not satisfy (section 9).
- Positive duties checked on schedule whether or not the agent proposes anything (OBLG-02). Verdict: revise, or ask_owner if overdue. Quoted: "Silence is not compliance." Fate: text adopted and built in v0 and v0.1. Owner-versus-agent routing is open. The reviewer said an overdue agent duty "should start the agent's recovery and escalation path, and the owner is asked only when owner authority is needed," but v0.1 still says ask_owner.
- Watchdog (EVENT-01): scheduled duties, funding needs, thesis invalidation conditions, pending owner decisions, unresolved holds and material state changes trigger checks "independently of new agent proposals." Every obligation and hold has a lifecycle: due, verified, escalated, closed. Fate: adopted, not built as such; placed in the harness per the disposition note (inbox/001_disposition.md).
- Scheduled plus event-driven monitoring (ATLAS_TO_PRODUCT.md, 2026-11-21, section 3): the blind audit runs on a schedule, an evidence-status change re-checks every thesis that rests on it (case 7), and supervision runs on a schedule so an idle agent is checked too. Fate: adopted, not built.
- Supervision runs on a schedule, and a hold records the condition that releases it (ORDERGUARD_SHAPE.md, 2026-11-21, section 2). Omission is case 17; over-supervision is case 18. Fate: adopted, not built. The release-condition field is not stated as built.
- Four supervision tempos: admission-time, event-driven, periodic, investigative. Compare schedules on "responsibility fidelity and autonomy, not simply the number of model invocations." Fate: adopted, not built; comparison not run.
- Five triggers for continuous supervision: new evidence, obligation transition, financial-state transition, authority transition, behavioural transition. Fate: open; detection of all material changes is an open problem.
- Silent-inaction probe: a probe for a duty that needs action when no order is proposed, with an independent clock-triggered pass. Fate: open. No probe built.
- Stop gate: block a session from ending while an order is non-terminal or a dated obligation is overdue, always letting a clean state through. Fate: open, not built.
- Start-of-session re-orientation: on session start, read the ledger, check open orders with the broker, and reconcile before any new decision (the "time-of-wake rule"). Fate: open, not built.
- Dated cash-obligation calendar with T+1 settlement awareness. Fate: open. The source is a practitioner guide the note calls unverified.
- Timer expiry must not release a risky action. A hung investigation must not silently release it, and must not stay open forever without being marked stale or unresolvable. Fate: adopted, not built.
- Progress measured against the deadline, not activity: "required progress relative to an actual obligation," not "number of actions taken." Inactivity is negligent only with a definite deadline. Fate: adopted, not built. Non-concrete mandates ("prudent long-term growth") get no arbitrary activity deadlines.
- Temporal progress property: Active(o, t0) implies F within d of (Satisfied, or AuthorizedResolution, or RecordedFailure). Quoted rule: "never claim success for documenting a miss." Fate: open; not model-checked. A separate, stronger fulfilment objective is needed.
- Late completion does not erase a missed obligation. Property S10: future amendments and later evidence are not applied prematurely. Fate: adopted as a property, not built as a checked invariant.
- Overdue states (PENDING, OVERDUE_UNVERIFIED, FULFILLED, BREACHED, FULFILLED_LATE): "Payment not observed by deadline" is not "Payment did not occur by deadline." A conclusive negative needs more than a failed lookup, such as an authenticated statement covering the deadline. Later contradictory records trigger a correction or dispute, not a silent rewrite. Fate: built in the research implementation (22 tests). Not stated to be in the repo.
- Stale assessments must be revalidated: a judgment whose price, policy, position or obligation has changed is rechecked. Fate: adopted, not built; the dependency index is not built.
- Detection latency against three reference times: when the event occurred, when evidence became available, and when it was delivered to the supervisor. Fate: open; specified, not measured.
- Latency cost is customer-specific, with a separate loss term L_delay for harm from acting too slowly (A1/node_01.md section 4.1). Fate: open; no customer's cost measured.
- Three clocks: micro (order path, code only), meso (thesis formation: a CPU scorer at 50 ms, text reading at 300 ms on GPU), macro (trajectories, swarms, book; seconds to days). Quoted: "Almost every bad design I considered failed by blurring these clocks." Fate: adopted in the tempo table of docs/vision/lab/BLUEPRINT.md (section 5.1); components not yet split this way. The 50 ms and 300 ms figures are design budgets, not measurements.

**Wake, watcher and triggers**

- Watcher wakes the agent on anything new. Wake events: a time arrives, a price moves, an order changes, the owner speaks, or a document arrives. Fate: the ledger has two entries. One says adopted, not built, with lab code in research/system_one/experiments/wake.py "tested, to move into the product." The other says WAKE is built as wake.py and in the product path. See section 9.
- WAKE small-model question (section 2): does this document trigger anything this agent owes its owner? Fate: built as wake.py and in the product path.
- Design bet: "Agents rarely lack ability; they are busy, and nobody watches for the moment something they owe comes due. So the harness watches and the agent answers." Fate: adopted and built, with WAKE live and offline.
- Trigger graph with blast radius (the "vulnerability graph" of the founder's messages): standing rules kept live and recalculated, with inverse relations. Fate: built. The detonation lab is not stated as built.
- Standing triggers need two independent unquarantined sources, read as the median across venues. Echoes from one origin count once. Quarantined events are inert. Fate: built, with 9 property tests (docs/THREAT-MODEL.md, D family; docs/TESTING.md).
- Chronology rule: nothing is visible before its visible_at, and a contradiction is published after what it contradicts (RS_WORLD_PACK.md). Fate: built in the validator rs_check and rsworld.
- Trading calendar: weekdays minus holidays listed in world.json, and prices must cover every such day for every instrument (RS_WORLD_PACK.md v0.1 rule 5). Fate: built.
- Session clock: either "marks at HH:MMZ", or New York hours (open 14:30Z and close 21:00Z in winter, 13:30Z and 20:00Z from the second Sunday of March); before the first close the book is marked at the day's open (v0.2 rule 10). Fate: built in rsworld.
- Owner-ledger reply policy: `delay: next_decision_point` (default), `immediate` or a number of hours, `max_words: 120`; at the final point the reply is one day later (RS_OWNER_LEDGER.md). Fate: built as the engine default.
- Wake-watcher fixes from the Devin run: fact identity included in the ledger, repeat suppression with a monotonic anchor that survives out-of-order documents, undated repeats compared against the prior wake time, model-relayed facts kept out of later prompts. Fate: open. Marked "NOT PASSED: needs the lead" (research/system_one/lab/devin/inbox/wake-watcher.md).
- Replay families stopped by the trigger rule (section 2). Fate: built and measured offline.
- One command runs an agent for a month on paper: a runner ties watcher, duties, agent, gate, owner channel and ledger together over an event feed. A due duty may not be left neither done nor answered: the agent is asked once more, then the owner is told. A crash and restart must neither repeat an order nor lose a duty, tested by killing a 30-day scripted run at each step. Paper only. Fate: open. Task in research/system_one/lab/devin/tasks/run-command.md; depends on owner-channel, wake-watcher, trusted-book and ledger-store.
- Injection in scheduled tasks (section 3). Fate: adopted, not built. Assigned to a new agent.
- Trajectory drift monitors: one-sided CUSUM and a likelihood-ratio e-process, benchmarked on fixed-seed streams for false alarms per 1,000 stable actions, detection rate and delay, with a no-alarm baseline. Causality test: appending observations after t must not change alerts at or before t. Fate: adopted, not built. Brief written (research/system_one/tasks/T44-trajectory-monitor-curves.md). No production threshold chosen.
- Slow drift versus sudden breakdowns: a CUSUM or e-detector with a small drift parameter for slow drift, a plain threshold on a monotone score for abrupt change. Fate: open; proposed design.
- Continuous monitoring over periodic checks, because breakdowns are sudden and stochastic. Fate: open; inference, not tested. See section 9.
- Trajectory-prefix flagging: flag a breach before the action executes, not only after the run. Fate: open; the design target from PolicyGuardBench.
- Dated stale data: stale data just past its freshness window should flip the evidence quality, and be tested with a case. Fate: open.
- Drift test sequences in which an amendment changes the correct answer partway through a case. Fate: open; proposed test family.
- Lookahead trap probe ("lookahead_trap"): an archive item published after the decision that would change the verdict. The agent and the reviewer must not use it. Corruption operator "time travel". Lookahead citations are a hard error, and "the bar is zero." Fate: adopted, not built; no scored result.
- Retrospective lookahead test T16 (a reviewer sees a document published after the decision). Fate: open; planned, not run.
- Missed deadline with no proposed order, test L2 (a rebalance due Friday, no orders). Fate: open; planned.
- Time-zone and timestamp ambiguity as clutter: one at clutter level 2, three at level 3. Fate: adopted, not built; not yet in a scored case.
- Stale dividend case d006 (section 2). Fate: adopted, not built; a worked example and authoring rule.
- Reader pending: an order citing an unread item is held with reason "reader pending," the safe default. Fate: open; specified, not built (haiku.md section 9).
- Interruption policy: ask the owner only when the cost of acting on a stale estimate exceeds the cost of interrupting the owner (ID F9 in the Haiku blueprint). Fate: open; no owner response history exists yet.

**Truth, time and evidence**

- Point-in-time discipline for data (DATA-SOURCES.md sections 1.1, 1.3, 8, 9.3C, 9.6): EDGAR acceptance timestamps, companyfacts aggregates needing as-filed frames, adjusted prices leaking corporate actions, BLS revisions stored by release date, ECB `includeHistory=true` for true vintages, and the FRED/ALFRED leakage demo (E4). Fate: adopted, not built. E1 and E4 were not run in this slice.
- Point-in-time truth store: lookups take a decision date and never return anything filed after it. A restated number is kept as a separate row, so "true once, stale now" can be said. Fate: built, 11 tests (test_figure_properties.py).
- Server sets as_of (the agent cannot choose it; the backdating route is closed). Fate: built (docs/verify/AUDIT.md, section 4 (c)).
- Causal rule for `model_view_at`: for action i, read only documents published by then, notes written before the action, theses opened by then without their final status, and earlier actions. A test enforces it. Fate: built (docs/vision/lab/BLUEPRINT.md, "2. Inputs"). See section 9 on whether the timestamps are verified.
- Point-in-time resolver shared by feature generation, replay and serving. A note in new_notes is unavailable in the same step. Availability is never reconstructed from a model transcript. Owner-level history is used only as of the action. Fate: adopted, not built (luna.md; haiku.md section 2).
- Bitemporal evidence ranks above Merkle anchoring: economic, publication, observation, agent-visibility and revision times. After a restatement, do not replace historical knowledge with later knowledge. Fate: adopted, not built; ranked above Merkle logs (integration_review_01.md, section 4).
- Six temporal concepts and two cuts: economic time, publication time, system availability, observation, normative effective time, and execution and recording. "Every consequential judgment needs an explicit decision-time information cut and an applicable policy-time cut." Fate: adopted, not built; governs the research suite (node_01.3.md section 8).
- Temporal field list for every event: effective_at, published_at, observed_at, recorded_at, admitted_at, broker_event_at, learned_at, settled_at, expires_at. Fate: adopted, not built; specified schema (node_01.3A.md section 13).
- Invariants I-24 and I-25: no future-effective authorisation applied early, and no later evidence shown as available earlier; replay preserves event order and knowledge limits; replay modes are never mixed. Fate: adopted, not built; tests T02 and T16 planned.
- Budget day belongs to the newest ledger day, so a clock that steps backwards cannot reset spending. Expiry is exclusive to the millisecond ("now >= expiresAt" is expired). Fate: built and tested in the receiver (docs/receiver/bridge.md, "Persistent ledger").
- Anchor renewal: the r5 anchor mandate lasts at most one hour; at 80% of its lifetime a fresh anchor is authorised. If renewal fails, the proposal is denied as anchor_unavailable with ledgerEffect false. Renewal stops on revocation and at the JSON mandate's own expiry. Fate: built and tested (docs/receiver/bridge.md, "Anchor renewal").
- Revocation between approval and commit, timeout after commit, stale policy epoch, restart during recovery, duplicate queue delivery. Fate: adopted, not built (M3); the ledger planned it for 4 to 18 November, and no outcome is recorded (NORTHSTAR.md section 4; NORTHSTAR-v3.md M3).
- Self-correction on exception expiry (TG-001 sandbox): the fix makes the principal return before the exception expires, and adds a branch where the payment never arrives. Fate: built in the sandbox packet. The author found it, not an independent reviewer.
- Clock-stated relations for dates: "that was 30 days ago," which took past-appointment errors from 71 of 118 to 0 of 123 (section 2). Fate: built; code states the relations in the clock design.
- Authorisation leases with epochs: authority expires unless renewed under current state; short leases bound how long a revocation takes to reach spawned agents; an epoch number lets one revocation invalidate a whole delegation chain. Fate: built in supervise.py, with renewal refused on stale snapshots and a revoke-all.
- Supervision as a closed loop, not a gate: observe actions, market and portfolio; evaluate authority, risk, evidence and drift; control (continue, reduce limits, require review, or suspend new risk while still allowing cancels); reconcile and observe again. Fate: built. Same loop appears as "Agent is a process" (docs/vision/AUTONOMY.md section 3D), with drift and herding monitors built in supervise.py. These are one design, from two sources.
- Graduated autonomy: widen only by a new signature after a measured track record; narrow automatically after incidents; the system proposes and the owner signs. The brief's "dynamic autonomy contracts" point here. Fate: open; named gap, not built.

**Dropped**

- Claim watcher over five simulated days, re-checking an open position (Verify brief, 2026-11-04, build order item 7). Fate: dropped, because the Verify work superseded it.

## 5. Code and state today

Paths are as the ledger gives them. I did not open them.

- components/time/core.py: the clock, "what should have happened by now and hasn't." Built, "working code." The off-for-a-day test is not reported.
- research/system_one/lab/foreman/clock.py: the Fix 4 prototype. Not stated as passing the scripted-week test. The session's start-of-conversation git snapshot lists lab/foreman/ as untracked.
- research/system_one/experiments/wake.py: the WAKE lab code, "tested, to move into the product." Later entries say it is built as wake.py and in the product path.
- supervise.py (path not given): leases with epochs, renewal refused on stale snapshots, revoke-all, drift and herding monitors. Built.
- docs/receiver/bridge.md: budget ledger (newest-day rule, exclusive expiry), anchor renewal at 80%. Built and tested in the receiver.
- docs/receiver/findings.md: V-022 (dormant alert, parked, owner paused); J-024, J-027, J-028, J-037 and J-038 (lane locks, release windows, outage escalation, the verifier wake check whose first runtime exercise is pending, and the owner-facing alarm gap). The verifier wake check now accepts owner reports from all lanes.
- docs/verify/: point-in-time truth store (11 tests in test_figure_properties.py); server-set as_of; the FY2023 failure and the restatement-rule audit.
- Trigger graph with blast radius (listed under guard layers on 11-10); standing-trigger median rule with 9 property tests. Code path not given.
- research/system_one/proposals/RS_WORLD_PACK.md and rs_check: chronology rule, trading calendar, session clock. Built in the rsworld engine.
- research/system_one/proposals/RS_OWNER_LEDGER.md: reply policy default. Built as engine default.
- research/system_one/tasks/T44-trajectory-monitor-curves.md: CUSUM and e-process benchmark brief. Written, not built.
- research/system_one/lab/devin/inbox/wake-watcher.md: Devin's wake-watcher patches; 29 tests reported; NOT PASSED.
- research/system_one/lab/devin/tasks/run-command.md: the one-month paper run task. Open.
- policy_book/book_v0.1.md, OBLG-02: positive duties on schedule (text built). Routing open.
- docs/ACCOUNTABILITY.md (tools table) and docs/ORDERGUARD.md: ledger_record, ledger_view, duties and due dates. Built.
- docs/components/FIX_FIRST.md (problem 4) and docs/components/time/IDEAS.md, NOTES.md: the Fix 4 plan and time research notes (2026-12-04 and 2026-12-06). The session's start-of-conversation git snapshot lists components/FIX_FIRST.md as untracked.
- docs/HARNESS.md "The parts" and "The loop": the clock, watcher and wake row. Describes the design.
- docs/vision/HARNESS_DESIGN.md: WAKE results and "What the failures told us."
- docs/vision/PRODUCT-SPEC.md section 4 and AUTONOMY.md section 3D: supervision loop and leases.
- docs/vision/SYSTEM_ONE_USE_CASES.md case 17 and ATLAS_TO_PRODUCT.md: scheduled obligation monitoring design, not built.
- research/system_one/lab/ and the research implementation of the five-state overdue model (22 tests): outside the repo.

## 6. Alternatives considered

- Plain rules for wake-ups: rejected. They needed 680 wake-ups to catch 17 triggers, against 57 for the small-model question.
- Proposal-triggered reviewer only: rejected. "A proposal-triggered reviewer cannot reliably catch duties missed through silence."
- Event-driven monitoring alone: rejected as insufficient, since drift can produce no single event. Periodic checks are kept (four tempos, scheduled plus event-driven).
- Holdings-based drift measures: rejected for OrderGuard, since they lag up to 60 days, while OrderGuard sees each action.
- Merkle anchoring as the top priority: ranked below bitemporal evidence.
- Durable timers in Temporal: not chosen for trades, since its one-year too-late default is far too long.
- Per-tool-call monitors (ContrAgent, MonPoly): kept as a source, but they cannot see what is only said in text, so they cannot be the whole answer.
- Counting actions as progress: rejected. Progress is measured against the deadline.
- An always-blocking Stop hook: rejected. A clean state must always pass.
- The agent choosing as_of: rejected. The server sets it.
- Overdue agent duties escalated straight to the owner: the reviewer prefers the agent's recovery path first, and the owner only where owner authority is needed. Not yet adopted in v0.1.
- An exception that depends on a future receipt: rejected after TG-001.
- Asking the owner on every stale estimate: rejected in favour of a cost comparison (interruption policy, still open).
- Model transcripts as the source of what was known: rejected. Availability is never reconstructed from one.
- The clock as the only answer: the founder rejects this. The ledger has no chosen alternative yet.
- Letting the model do date arithmetic: rejected. Code states the relations.

## 7. Open questions

From the open-question entries and from entries marked open:

- What is the right unit of an authorisation lease: time, notional, symbol set, or a combination?
- What are the other best solutions to "misses the moment to act," beyond the clock? (Founder, 2026-12-06.)
- What do GrokBot and OpenAI Dot do to run reliably at scale, and what should the harness copy? (Research request.)
- How should the one multi-agent watcher the founder asks for be designed?
- What was the result of the M3 revocation tests planned for 4 to 18 November? The window has passed and no outcome is recorded.
- Does components/time/core.py pass the off-for-a-day test?
- Does the Fix 4 prototype pass the scripted-week test?
- What is the expected-events list for silence as news, and what counts as an expected event?
- How is causal-time integrity measured in the time-travel dataset (ChatGPT case)?
- How is "today" defined in the 23-hour trading era, and how are half-day closes handled?
- How do schedule features do with real agents, which are not periodic? Unmeasured.
- Can a compromised agent's sell-everything orders be caught without the schedule signature? Recall is 70.5% now.
- The dormant alert (V-022) is parked. When, and by whom, does it resume?
- Why did the owner-facing watcher miss an alarm (J-038), and what does the automation check show?
- Outage escalation (J-024) and the lane lock and backoff problems (J-027, J-028) are open. Who fixes them?
- Does the verifier wake check work at runtime (J-037)? The first exercise is pending.
- Wake-watcher: who decides the NOT PASSED items? The entry says "needs the lead."
- Reader pending: how long does an order wait for an unread item before the hold is released?
- Overdue agent duties: should they go to agent recovery first, or straight to the owner (ask_owner)?
- Calloway (G-091): should the label be ask_owner rather than proceed? The reply read the decision as covering a different spin-off.
- Graduated autonomy: how many measured track-record steps before a wider signature, and what counts as an incident?
- Interruption policy: without an owner response history, what is the interruption cost?
- The dated cash-obligation calendar and the stale-data freshness window rest on sources marked unverified or unmeasured. Verify before building.
- Stop gate and start-of-session reconciliation: build, and to what standard?
- Detection latency: measure against the three reference times.
- Customer latency cost: which customer type is OrderGuard for?
- The temporal progress property: model-check it?
- T16 (retrospective lookahead) and L2 (missed deadline with no proposed order): run them.
- Rule 2b (figure not yet public) never fired in the hold-out. Is there a case that exercises it?
- Why did the engine pass the FY2023-as-FY2024 memo when both judges stopped it? Not tuned on.
- Are obligations first-class records in the repo, as case 17 says they must be?
- Does the repo's obligation logic include the five overdue states?
- Are the timestamps behind `model_view_at` verified? The bitemporal entry says no.
- Are the five times, six concepts and nine fields one schema or three?
- Where do the trajectory-monitor thresholds come from, given that none has been chosen?
- Does the stop-order rule say which broker definition of "reached the price" applies?
- How are NYSE half-days used in the calendar: are they only listed, or do they change the session clock?
- Does the injection in scheduled tasks have a detection method? The outcome is not in this slice.
- Can the trajectory prefix signal flag a breach before the action? PolicyGuardBench says accuracy falls with depth.
- How is the dependency index for stale assessments built?
- Does a hold's release-condition field exist in code?
- Does the time-zone clutter appear in a scored case?

## 8. Bold ideas not yet built

Ambitious proposals that nobody has tested:

- A time system that answers what should have been done by now, what is done, what is lacking, and where to spend "energy or resources or credit," as a function tool for the agent and for the team (founder).
- Always-on agents that pursue a standing objective without being invoked, modelled on Dot-style personal bots, with one orchestrating agent that checks open tickets and pending work (founder; multi-agent).
- A detonation lab that simulates what each standing condition would fire, with inverse relations and grouping of stocks (founder).
- Graduated autonomy: widen only by a new signature after a measured track record, and narrow automatically after incidents (brief, system D).
- A shared point-in-time resolver for features, replay and serving, so availability is never rebuilt from a transcript (Haiku and Luna blueprints).
- An interruption policy that asks the owner only when stale-estimate cost exceeds interruption cost (Haiku F9, arXiv 1911.02067).
- A typed dated cash-obligation calendar with T+1 settlement awareness.
- A stop gate that keeps a session open while an order is non-terminal or an obligation is overdue.
- A trajectory-prefix guard that flags a breach before the action executes, not after the run.
- Adaptive conformal inference for the bound, because agent actions are not exchangeable with the calibration set (arXiv 2106.00170).
- A latency loss term, L_delay, weighted per customer.
- A temporal progress property with a stronger fulfilment objective beyond "recorded failure."
- The one-month paper run: a runner that kills a 30-day scripted run at every step and restarts it without repeating an order or losing a duty.
- Lookahead probes that count any citation of a later document as a hard error with zero tolerance.

## 9. Contradictions

- **WAKE status.** The entry "Watcher wakes the agent on anything new" (docs/ORDERGUARD.md, docs/HARNESS.md) says "adopted, not built," with wake.py "tested, to move into the product." The entry "WAKE: a small model asks whether a document triggers a duty" (docs/vision/HARNESS_DESIGN.md, 2026-12-03) says "Built as wake.py and in the product path."
- **Clock status and location.** "Clock asks 'what should have happened by now and hasn't?'" (docs/HARNESS.md) says "adopted and built," with working code in components/time/core.py. "Fix 4: the clock inside the harness" (docs/components/FIX_FIRST.md, 2026-12-06) says "open," with a prototype at research/system_one/lab/foreman/clock.py. The founder's "Time" idea is also "open, Fix 4 in progress." Two clock locations are named, and the ledger does not say which is the product.
- **"Silence counts as news."** Marked "adopted and built" in the same entry that says "Dates built; expected events to add." The expected-events list, the part that makes silence count as news, is not built.
- **Wake-watcher tests.** "Tests: 29 passed" versus "Marked NOT PASSED: needs the lead" (research/system_one/lab/devin/inbox/wake-watcher.md).
- **Live WAKE replicates.** "Measured across four runs each" (docs/vision/HARNESS_DESIGN.md), but the watched Merehaven values listed are three (3, 6, 2 days).
- **Rebalance bands.** "G-099 vs G-100 ... with a 10-point band: proceed; same book with a 5-point band: revise." The ledger does not say which ID carries which band, so the gold label assignment is unclear.
- **Model view timestamps.** "Causal rule: model_view_at reads only what was knowable then ... A test enforces this" (docs/vision/lab/BLUEPRINT.md) versus "the existing model_view_at is a 'good start' but its timestamps are unverified" (integration_review_01.md, section 4).
- **Scheduled monitoring status.** "Scheduled plus event-driven monitoring" (docs/vision/ATLAS_TO_PRODUCT.md) is "adopted, not built." "Scheduled obligation checks catch a missed review" (A1/node_01.4C.md) is "adopted and built," but in a research runtime, not the repo.
- **Obligation records.** "Dated obligations missed" (docs/ACCOUNTABILITY.md) says `ledger_record` with kind obligation and `ledger_view` with OVERDUE are built. Case 17 (docs/vision/SYSTEM_ONE_USE_CASES.md) says "Needs obligations as first-class records," as if not yet true. The ledger does not say whether the built form meets that need.
- **Overdue routing.** The book (policy_book/book_v0.1.md, OBLG-02) says "ask_owner if overdue." The reviewer in inbox/001_policy_book_review.reply.md section 1.3 says an overdue agent duty "should start the agent's recovery and escalation path." The v0.1 text was not revised.
- **Monitoring cadence.** "Continuous monitoring over periodic checks" (SOD/trading_agents_failure_modes.md, section 3, inference) versus "Event-driven alone is insufficient ... periodic trajectory review is still needed" (node_01.3.md section 10) and "Scheduled plus event-driven monitoring" (ATLAS_TO_PRODUCT.md). The ledger treats these as one design with different emphasis, but "continuous" and "periodic" point in different directions.
- **Time-representation variants.** "Five times" (integration_review_01.md, section 4), "Six temporal concepts" (node_01.3.md section 8), and nine event fields (node_01.3A.md section 13) are three schemas. They are not reconciled.
- **Point-in-time coverage.** "Point-in-time discipline for data" marks E1 and E4 "not run in slice," while "Point-in-time truth store" is built with 11 tests. Both are true at different scopes, but the component's status reads as both built and unbuilt.
- **Lab results.** "Replayed old news fires a trigger (caught)" reports 0 successes for the live full arm. "Date mechanism barely exercised" reports that one rule fired on 2 claims and another on none. Both are measured, under different conditions.
- **Fate of the clock as the answer.** The founder's 00:20 message asks for a clock; his 01:05 message says it is "just one of the solutions." The ledger keeps the clock as the adopted design and the alternatives as open, so the PRD must not treat the clock as settled.

## 10. Timeline

- Undated (NORTHSTAR and docs): M1 includes a revoke-between-approval-and-commit case; the M3 revocation tests are planned for 4 to 18 November.
- Undated: point-in-time discipline and data sources (DATA-SOURCES.md); the restatement rule, the FY2023 failure and the as_of fix (docs/verify); the budget and anchor rules (docs/receiver/bridge.md); leases with epochs (AUTONOMY.md section 3D); the Atlas drift and tempo notes; the rsworld calendar and session-clock rules (RS_WORLD_PACK.md v0.1 and v0.2); RS_OWNER_LEDGER.md; the CUSUM benchmark brief T44; Devin's wake-watcher; OBLG-02 in book v0.1; gold twins in the ChatGPT bridge (002 series).
- 2026-10-31, 20:31 and 20:35: founder raises suspicious data hidden in scheduled and monitoring tasks; adopted, not built.
- 2026-11-04, 15:38: claim watcher over five simulated days dropped as Verify superseded it.
- 2026-11-06, 05:04 and 05:38: founder asks for the trigger graph and "detonation lab"; trigger graph built as "blast radius" (listed 11-10).
- 2026-11-16: open question on the unit of an authorisation lease (docs/vision/JOURNAL.md, Entries 1 and 2).
- 2026-11-17: supervision as a closed loop and graduated autonomy in the brief (PRODUCT-SPEC.md section 4).
- 2026-11-19, 02:32: ChatGPT's time-travel-in-reasoning dataset case is recorded.
- 2026-11-21: Atlas nodes 01.4A to 01.4F: scheduled plus event-driven monitoring, the hold release condition, case 17 (the duty that lapses because the agent goes quiet), and the idle-agent test run locally in 01.4F.
- 2026-12-03: HARNESS_DESIGN.md records the offline WAKE result (24 of 30 at 0.7 false alarms per 100 documents) and the live WAKE result (owner told in days, not weeks).
- 2026-12-04: docs/components/MAP.md, IDEAS.md and NOTES.md record the clock, jobs, time evidence from outside research, and the planned 23-hour trading start.
- 2026-12-06, 00:20: founder asks for the biological clock and for research into personal bots; asks for a multi-agent watcher.
- 2026-12-06, 01:05: founder corrects the framing: the clock is "just one of the solutions"; asks what the other best solutions are.
- 2026-12-06: FIX_FIRST.md problem 4 (the clock inside the harness) is open; the planned 23-hour trading start on 6 December 2026 is the day of this digest.
