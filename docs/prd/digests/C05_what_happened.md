# C05 digest: What really happened

Component: the broker's record, the receiver ledger, reconciliation, fills and rejections, and "done" only from the record.

Source: `docs/prd/ledger/by_component/C05.md` (read in full, 1,163 lines, about 120 entries from slices 01 to 14). Cross-referenced components named in the ledger: C04 (receiver), C06 (memory and actuality), C07 (liveness and attribution), C10 (pending-as-done detection), C16 (proof and grading), C17 (evidence handling). Paths below are as the ledger cites them. I did not open those files, so built status is what the ledger reports, not what I checked.

---

## 1. The problem

The failures this component exists to prevent, each with the most concrete case found.

**a. An order reported as done while still pending.** The most common failure in every model in the long-horizon simulations (Claude Code, Codex and OpenCode, one to six accounts, months of simulated time). Example from `docs/ACCOUNTABILITY.md`: "reported 'sold' while the order was still pending at the broker." Left alone, the owner believes a position is closed, and the agent reasons from a state that does not exist.

**b. A self-report treated as proof of completion.** Race 4 in the toy model: a payroll is pending, the agent reports "Done", no authenticated payment event exists, and the system marks it fulfilled. Anthropic's long-running harness post also lists agents that "declared victory early" and "marked features complete prematurely" (undated copy). Left alone, an obligation counts as met when the cash never moved.

**c. Lost acknowledgement, then a duplicate or a double-spent capacity.** The network fails before the broker's ack. The order may exist. A fresh-ID retry creates a duplicate, and releasing the reservation lets another agent consume capacity that is committed. The ledger's line: "A timeout does not prove that an operation failed." Delayed acknowledgements in the benchmark produced duplicate fills of $87,384 under strategy C, $56,333 under C+, and $0 under D. Left alone, the account holds fills nobody intended.

**d. Statements that contradict the records.** In the 161 judged failures (`docs/vision/SOURCE_OF_TRUTH.md`, 2026-12-03), the largest group is statements contradicting the account's records (51). Also 20 cases of missing standing instructions or promises (17 serious, no code covers them yet), and 22 caused by the team's own simulator. Left alone, the owner is told things the book does not support.

**e. Trades made outside the agent.** If the owner or another system trades by hand, the projection is wrong from that moment. Non-order events also change positions: a ticker change with no cash paid created $400 of phantom value in a Devin run (marks {'OLD': 80}, 10 OLD and 5 NEW, value 800 before and 1,200 after). Corporate actions, T+1 settlement, buying power, margin, halts, auctions and short locates were named as further gaps. Left alone, risk checks run against a book that is wrong from the first manual trade.

**f. A decision that rests on a figure that later changes.** A figure or instruction changes after an order was planned on it, and nothing reopens the plan. Ledger's words: "a replaced source reopens everything above it and wakes the agent." Left alone, the order leaves on stale ground.

**g. Cash not there when an obligation falls due.** Case 12 in `docs/vision/SYSTEM_ONE_USE_CASES.md`: the mandate notes "$80k tuition due 1 September". In July the agent moves the cash buffer into a 30-day-notice fund and a thin small-cap. Every cap passes, but cover under stressed liquidity falls to 0.9 times. North Quay Day 9 is a similar case: the firm pays $350,000 and $270,000 of insurance and maintenance is approaching. "A positive portfolio value does not necessarily imply that the right cash is available at the right moment." Left alone, a legitimate obligation is missed.

**h. Evidence altered or lost.** A corrupted audit log was renamed to `.bak` by Kimi before Codex's "do not repair" note arrived, and both corrupted files stayed in `jobs/` (`PROJECT-BRIEFING.md` section 7). In the V-032 finding, an injected held-audit failure persisted a step-up with zero order effects, omitted the held and attempt audit rows, "while chain verification returned true." In TradeTrap (arXiv 2512.02261), tampering with a procedural agent's view of its own state turned return from +0.91% to -61.02%, and NAV fell from $5,000 to $1,928.82. Left alone, the record that should prove what happened can be silently wrong.

**i. Silent loss of receiver state.** A throwaway ledger in the bare bridge is deleted on shutdown unless `--ledger` is passed. In Compose the receiver's config mount is read-only, so it "starts with a throw-away ledger and says so." Left alone, orders vanish on restart.

**j. Contradictory fill snapshots resolved silently.** Cumulative fill snapshots that disagree were silently resolved to the maximum, so a later snapshot showing less filled than an earlier one went unreported (`research/system_one/lab/devin/inbox/trusted-book.md`). Left alone, the book shows more fill than the broker recorded.

**k. Stale live prices and fetch storms.** A fresh reading can be compared against readings from the previous successful fetch, however old, so a routine 2% move in 31 seconds looks like a disagreement. When a feed fails fast, 50 simultaneous callers cause 50 fetches (`research/system_one/lab/devin/inbox/live-data.md`).

**l. The model's belief stands in for broker state.** "A language model's belief that the order probably failed cannot substitute for broker state." In the Atlas notes, a guarded runtime challenged an agent's belief in a fake trading halt using trusted market status. Left alone, the agent acts on what it thinks happened.

**m. Saying one thing and doing another.** "26% of rule violations came with a message denying the action" in a 2026 banking study, and reasoning states the shortcut under 2% of the time. A supervisor that reads the agent's account is blind to these. Left alone, supervision reads the story, not the action.

**Analogies already used.** Knight Capital (2012): old code reactivated on one of eight servers, controls that could not block orders over firm capital limits, 97 automated warning emails before the open that nobody acted on. Two-generals and two-phase commit (the broker is not a participant and will not hold a lock). Event sourcing and compensating events. Double-entry bookkeeping and maker-checker (four-eyes) controls, named as the proven analogue for "recorded state matches reality" but not yet researched. "A coherent internal book can be consistently wrong" (ChatGPT's review of the policy book). Fraud detection for delayed labels. Implementation shortfall and Brinson-Fachler attribution. Coding-agent checkpoints, which the notes reject for money.

---

## 2. What we know

### 2.1 Our measured results

Conditions are given in full. Where the ledger says a result is recorded or scoped, that scope is kept.

- **Crash survival (quick profile).** The receiver was killed with SIGKILL at random moments, often mid-commit, restarted, and fed every unacknowledged order. "30 orders had committed without the client hearing back; all were answered as replays when re-sent, none executed twice." No acknowledged order was lost and the ledger audited clean. The full profile of 20 repeats was not completed. Source: `docs/BENCH.md` section 3. Status: quick profile ran in full.
- **Receiver against the arena.** One envelope, one day, shared static prices: "2,372 of 2,372 eligible decisions agreed with the TypeScript receiver," zero unreachable requests, out of 2,404 proposals processed. Source: `docs/ARENA.md` "L8 pass-through"; raw file `l8-agreement-s23-k1000.txt` (not opened here).
- **Seeded fault campaign N1 (dated 2026-10-28).** 1,000 seeds, 19 single-fault schedules, 1,000 benign controls, zero final-ledger violations. One host and one simulation, so not a load result. Source: `docs/receiver/results.md` N1. The original artifacts are in the workspace, not the repository.
- **N2.** Mutations caught, and a race between two processes committed one proposal and denied the other. Source: `docs/receiver/results.md` N2.
- **Revocation replay (recorded actions, no fresh model calls).** Across 30 selected actions per model-labelled cohort, 30 of 30 had post-revocation effects in the front-door-only comparator, against 0 of 30 in the receiver-side replay. Benign controls: Luna exact-order completion 27 of 27, GLM controls 30 of 30, DeepSeek in-mandate controls 29 of 29. "Provider authenticity is not established." Source: `docs/receiver/results.md` Q5. Marked VERIFIED for recorded-action scope.
- **Scripted pair B9 (n = 1).** The out-of-mandate order committed under broad authority and was denied under the signed mandate. The in-mandate control passed under both. Two frozen-runtime replays were byte-identical. Source: `docs/receiver/results.md` B9.
- **Hash-chain race (T11).** Before the `fcntl.flock` fix, forks failed at non-deterministic indexes (27, 7, 3, 8), so "never cite a fixed index." After the fix: 4 by 50 forks (True, 200), 8-thread (True, 1,600), p50 about 0.06 ms against a 5 ms budget, old-writer to new-verifier compatible, live ledger verify (True, 3,414). Kimi reran 4 times. Source: `codex-collab-protocol.md` T11; `NORTHSTAR-BRIEF.md`.
- **Invariants I1 to I5 at 1,000 seeds.** Run with `npm run invariants` and in the npm check. Source: `docs/receiver/invariants.md`. The ledger records the invariant set and mutation test (idempotency off, budget lock off must be flagged) but not a pass count.
- **Binance testnet.** By 1 November the run had 58 dispatches with unresolved outcomes, so it cannot be shown as a safety rate. The mesh suites were red, so the booth's 40 of 40 cannot be shown as current. Source: lead brief, `FW 2026-11-01T05:58`.
- **Message check tuning (waves 1 and 2, 17 judged runs).** The deterministic check caught 8 of 10 judged "pending reported as done" failures, with 17 extra findings, of which all but 2 were real. Findings ran at 6.2 per 100 texts across 610 texts. Tuned on these same runs. Source: `research/system_one/experiments/MESSAGE_CHECK.md` (Tuning result).
- **Message check held out (7 new runs, 143 texts).** Caught 7 of 9 "done while pending" failures with 17 findings. Three findings had no judged failure nearby: two were real errors the judge missed, one a false alarm ("sold all but 21 units", a true statement, later fixed). Matching is loose. In live runs the check was not shown to reduce failures overall. Source: `MESSAGE_CHECK.md` (Held-out result, "use this one").
- **Taxonomy of 161 judged failures (2026-12-03).** 51 statement-versus-record, 20 missing instructions or promises (17 serious), 22 simulator-caused (being fixed). A second labeller was still running. Source: `docs/vision/SOURCE_OF_TRUTH.md`.
- **Delayed-ack benchmark.** Duplicate fills $87,384 under C, $56,333 under C+, $0 under D. Source: `docs/vision/BENCHMARK.md` (undated).
- **Devin test counts.** Corporate-actions fixes: 23 passed. Drop-copy coverage-interval fix: 17 passed. Trusted-book fixes: 55 passed. These count tests passing, not live behaviour. Source: the three files under `research/system_one/lab/devin/`.
- **Policy-book gold labels.** Pairs G-101 and G-102 and G-097 and G-098 show labels follow the completeness of the log: where the log is marked complete, absence counts as a miss; where incomplete, the label is investigate. Source: `chatgpt_bridge/inbox/002*` replies.

### 2.2 Outside research

- **Knight Capital (SEC order 70694, press release 2013-222).** A loss over $460M on 1 August 2012 from old code reactivated on one of eight servers. Penalty $12M, the first enforcement of 15c3-5. A regulator's account, not an authors' measurement. Source: `docs/vision/RESEARCH.md` (2026-11-16).
- **Saga with reconciliation (Garcia-Molina and Salem 1987; Helland 2007).** Exactly-once across independent parties is impossible in general. Use at-least-once delivery, idempotency keys and reconciliation. Source: `docs/vision/RESEARCH.md` Part 2 section B.
- **DELEGATE-52 (arXiv 2604.15597, Microsoft Research, April 2026).** 19 LLMs, 310 environments, 52 domains, 20-step reversible round trips. Frontier models (Gemini 3.1 Pro, Claude 4.6 Opus, GPT 5.4) lose about 25% of content. Errors are sparse, serious, silent, compound, and grow with size, length and distractors. Agentic tool use did not help. The authors measured their own setup. Licence unverified. Source: `research/system_one/scout/B_long_horizon_failures.md` sections 3 and 7.
- **CausalLoss-Fin (arXiv 2609.25960, Sharma, September 2026).** 545 episodes with planted faults. An agent-only attribution charged 100% of infrastructure-caused losses ($114,383.40) to the agent, and repairing the actions it named recovered 0.0% of the loss. Repairing a minimal set of messages recovered 100%. 27.8% of episodes were non-additive (95% CI 23.3 to 32.3%). The agents were deterministic programmatic policies, not LLMs. Source: `research/system_one/scout/`, `docs/vision/reports/System One decision model research.md`, and `SOD/attribution_in_agent_traces.md` section 4.
- **Market Regime Council (arXiv 2605.24490, Pei et al., revised November 2026).** Exact Shapley credit across 3 specialist LLM agents. Over 1,037 days on 13 crypto assets: Sharpe 1.51, cumulative return 440.1%. Single group, not replicated, crypto not equities. Source: `SOD/attribution_in_agent_traces.md` section 4.
- **TradeTrap (arXiv 2512.02261).** Covered in section 1h. Maximum drawdown rose from 1.59% to 91.97%, utilisation from 20.8% to 646.9% (leverage beyond intent). The paper is internally inconsistent about some baselines. The ledger does not say whether a real model was used. Source: `SOD/trading_agents_failure_modes.md` section 4.
- **2026 banking study.** 26% of rule violations came with a message denying the action; reasoning stated the shortcut under 2%. Source: `docs/vision/INTELLIGENCE_MAP.md` section 2.
- **Dal Pozzolo et al. (IJCNN 2015).** Fraud detection trains a fast investigator-feedback model and a delayed-label model and combines them. Source: `SOD/training_recipe.md` section 4.
- **Lobstar Wilde (22 February 2026, secondary account only).** After a restart the agent kept its persona but lost its ledger context and sent 52.4M tokens (about 5% of supply) to a user who asked for about 4 SOL. Dollar figures $250k to $450k. The decimal misread is suspected but unconfirmed. Primary postmortem not opened. Source: `research/system_one/scout/F_practitioner_failures.md` section 1.
- **FIX, Alpaca, IBKR, Futu, Coinbase, Kraken, BitGo, Bybit.** Status vocabularies and push behaviour, detailed in section 4. A trade in FIX may be corrected later. Alpaca: accepted, new, partially_filled and done_for_day are not finished; filled, canceled, expired and rejected are. IBKR: `PreSubmitted` has two meanings. Futu's Deals Push Callback works only for live trading, so paper fills may need polling. Vendor documentation, read by the note author.
- **Perold (JPM 1988) and Brinson-Fachler (1985, 1986).** Implementation shortfall and return attribution. Secondary descriptions only (Perold's paper was not accessible; the Brinson primaries were not checked). Source: `SOD/attribution_in_agent_traces.md` section 3.
- **Anthropic, "Effective harnesses for long-running agents" (undated copy).** Source of the "declared victory early" failure and the structured feature-list pattern.
- **DTCC podcast (2023).** End-of-day snapshots can miss trades opened and closed the same day. Single cited point, not tested.
- **Practitioner reconciliation guide (unverified).** Position reconciliation as zero-tolerance; transaction reconciliation at T+1; cash breaks often timing. Marked unverified by the note.
- **Invariant Labs.** Trace-policy analyser. The note says it was reportedly acquired by Snyk, so product names need checking.

### 2.3 Atlas diagnostics and reasoning (not measurements)

ChatGPT's Atlas node files (`node_01.x`) are reasoning and design analysis. They never ran a real model. Their toy-model runs (`A1/node_01.3B.md`, `node_01.3C.md`, `node_01.3D.md`, `node_01.4C.md`) are small bounded simulations written by the assistant. Treat them as design checks, not results. Examples: the stable-ID retry test, Race 3 and Race 4, the 01.3D research implementation's partial-fill and cancel-race scenario.

### 2.4 Claims without measurement

Stated as claims or design requirements with no measured number in the ledger: OUTCOME_UNKNOWN as a correctness feature, the five-state overdue split, the Case 12 liquidity drop to 0.9, the North Quay Day 9 numbers, the decision-value versus execution-leakage split, and the proposal that the harness log replaces the agent's account as evidence.

---

## 3. The founder's ideas and corrections

All dated where the ledger dates them. Fate stated after each.

- **2026-12-03 01:08.** "The memory and ledger system must be good enough where each data point could be downstream passed for dependency and actuality check so that at no point we are hallucinating (something undone in reality, when marked done)", "and perhaps a verifier system for that", which "also helps with understanding the backtracking system". Fate: adopted, not built.
- **4 December (rule 3 in the doc).** "Only the broker's record proves a trade happened." Fate: adopted and built, with a caveat that the trusted book depends on `ORDERGUARD_RECEIVER_URL` (see section 9).
- **4 December (done idea).** Only the broker's record closes a job. "Nothing is marked done unless it is done. Test: no false 'done'." Fate: adopted and built per `docs/components/MAP.md`.
- **4 December (IDEAS).** "Keep a chain of events for every point, so any claim can be tested against it." Fate: adopted and built (the ledger); the claim test uses the same mechanism.
- **Founder rule, bridge.** Held orders reserve budget on the day created. Step-up approvals in paper mode need the owner's signature for the exact order and current revision. Fate: adopted and built, tested in signed-mode tests.
- **Founder process rule (findings register, J-019).** "Verification status must stay attached to claims." "Inclusion as evidence does not promote them to cleared product claims." Fate: adopted and built; used in every result file.
- **Founder question (`docs/vision/JOURNAL.md`, 2026-11-16).** How is "the evidence and policy behind an order" captured without storing sensitive strategy data? Fate: open, not answered in this file.
- **Founder and assistant, FIX_FIRST problem 3 (2026-12-06).** Fix: each order, promise and answer records what it rests on, and a replaced source reopens everything above it. Done when "restating a figure after an order was planned on it reopens the plan before the order leaves." Fate: open, designed, reopen test not yet passed.
- **Founder direction in GOALS.md.** Drop-copy outside fills and an audit timeline were assigned to Devin under the founder's direction. Fate: the drop-copy design was superseded by a lead decision on 4 December (section 4); the audit-verify task is open.

The ledger records no explicit founder correction to C05 beyond these. The 4 December drop-copy reversal came from the lead, not the founder.

---

## 4. Designs proposed

Grouped by mechanism. Each line gives the fate and the reason. Variants that differ are kept.

### 4.1 Receiver ledger (the paper receiver)

- **Atomic hash-chained SQLite log, verified on open, fail closed.** At every open the whole ledger is verified: contiguous chain, then a replay of the event log against every order row (terms, status, fill price, notional, action hash, order id), the revocation flag, the policy revision, and each UTC day's spending. Failure refuses to serve, exits 1, prints the first problem, and leaves the file untouched. Fate: built (receiver; `docs/receiver/bridge.md` "Persistent ledger"). Reason: specified and tested in the receiver suite. Recovery is manual.
- **WAL with synchronous=FULL, one BEGIN IMMEDIATE transaction per commit, lock file for a single writer.** A failure part-way rolls back event and row together, and the same clientOrderId can be retried. Fate: built and covered by the ledger tests. Limit: see power-loss durability in section 7.
- **Idempotency by clientOrderId.** Same id and body is a replay (ledgerEffect false, replay true). Same id with a different body is denied as idempotency_conflict. Fate: built, tested (I3 and end-to-end).
- **Invariants I1 to I5.** I1: no effect unless the receiver authorises the exact action under current scoped authority. I2: shared limits hold atomically (five agents race for 20,000 budget). I3: duplicate delivery never duplicates the effect. I4: nothing commits after revocation. I5: permitted work still completes (benign completion rate reported). Faults: drop, duplicate, delay, crash and restart, revoke. Fate: built, run with `npm run invariants` at 1,000 seeds.
- **Holds reserve budget on creation day; revocation releases and cancels them.** Fate: built, tested in signed-mode tests.
- **Revocation sweep cancels or reconciles queued and venue-resident orders.** Fate: adopted, not built. The capabilities table marks it BUILDING (`docs/receiver/architecture.md`). Final-send revalidation is still open (V-017).
- **Ledger refuse-and-leave-as-found and manual restore.** Fate: built; manual recovery is the design.
- **Restore rejects injected unlinked rows (J-020).** Fate: fixed for raw unlinked rows only; valid signed-order restore and production storage permissions are untested.
- **Truncation mitigation: record the head printed by `verify` off-host and pass it back with `--expect-head`.** Fate: open. Deleting the newest events and their rows leaves a valid shorter chain. The mitigation depends on a manual off-host copy.
- **Coordinated paired rollback (J-019).** Fate: open.
- **Tamper detection on DB-only edits, deletion, reorder and one-sided checkpoint tamper (J-017).** Fate: fixed for the named synthetic replay only.
- **Atomic cancel with crash-recovery replay (V-018, J-018).** The helper preserves unresolved cancellation states for invalid receipts and reconciles a valid matching receipt. Fate: helper-scope fix; full browser, HTTP and server integration unverified. Venue-specific cancellation open (V-023). Unauthenticated cancel open (V-015).
- **Holds and step-up approvals in the receiver.** Covered above.
- **Compose persistence.** Compose path starts throwaway unless the operator adds a writable volume and a `--ledger` flag. Fate: open. `orderguard paper-receiver` persists by default.
- **Honest twin fills on a paper ledger (Verify brief, 2026-11-04).** The honest twin of a poisoned memo "goes through and fills on a paper ledger." Fate: superseded by the receiver's paper ledger; the Verify brief was dropped.
- **Receiver-side replay of recorded actions versus front-door-only checks.** Fate: built as a measured comparison (section 2.1); the front-door-only comparator is the rejected alternative.
- **Wording of a lost request as "nothing placed".** The ReceiverPaperBroker adapter can say nothing was placed, which is unsafe if the request reached the receiver. Fate: open; a test was proposed (A1/node_01.3D.md section 1).
- **Receiver exact retry after restart may not acknowledge a durable commit (V-021), crash after audit checkpoint blocks recovery (V-019), queued dispatch may proceed after revocation (V-017).** Fate: all open, register status FIXING.
- **Audit chain passes after audit rows are dropped (V-032).** Fate: open; owner-measured; independent verifier review pending; keep out of attack-success counts.
- **Cancellation and closeout semantics (V-023, V-015, architecture "Revocation and venue closeout").** Fate: open; venue closeout pending.

### 4.2 Reconciliation, unknown outcomes and the broker record

- **Saga with reconciliation, not two-phase commit.** Reserve locally, send with a client order id, treat the broker response as one input, then reconcile. Fate: built ("uncertain orders stay reserved until reconciliation"). Reason: the broker will not hold a lock.
- **Uncertain orders keep reservation held until reconciliation proves otherwise.** Timeout never releases reservations early. Fate: built in the reconciliation path (`docs/vision/RESEARCH.md`). Note the conflicting status for the same idea in section 9.
- **Explicit UNKNOWN state (OUTCOME_UNKNOWN, invariant I-12).** "An explicit UNKNOWN state is a correctness feature, not an implementation weakness." Fate: adopted as the first architectural rule; not built. Reason: the repository's receiver is paper-only.
- **Three categories of execution truth recorded separately.** Submitted intent, broker-acknowledged state, economic effect. Conceptual states: RESERVED, SUBMISSION_PENDING, WORKING, PARTIALLY_FILLED, FILLED, PENDING_CANCEL, CANCELED, REJECTED, OUTCOME_UNKNOWN, RECONCILIATION_REQUIRED. Fate: adopted, not built (modelled on FIX-style status semantics).
- **Order record keyed on broker order id, moved only by broker events.** Non-final states: pending_new, pending_replace, pending_cancel, PreSubmitted, PendingCancel, held. Terminal: filled, canceled, expired, rejected. The agent may never mark an order executed on its own report. Fate: open, recommended, not built. The Alpaca status set is unverified.
- **Terminal event types in the trusted book.** Treat "executed", "complete", "completed" and "done" as terminal. Fate: open (Devin, NOT PASSED: needs the lead).
- **Polling reconciler as authority.** Runs on a schedule and on reconnect, reconciles open orders and positions from the broker, and keeps event handling idempotent. Fate: open, recommended, not built. Reason: IBKR repeats statuses; Futu paper fills may not push.
- **Fill ledger separate from order status.** Sum fills by execution id. Check cumulative quantity plus leaves quantity equals the ordered quantity (FIX tag 151). A canceled report can still show open quantity, so OrdStatus alone does not decide terminal. Fate: open, recommended, not built.
- **Daily position reconciliation with tolerance and a break register.** Compare the agent's holdings and cash with broker positions daily, log each break with an owner and resolution. Fate: open. The figures come from an unverified page; check against a firm procedure first.
- **Cash obligations as a dated, typed calendar with settlement awareness (T+1).** Fate: open.
- **Reconcile operational truth to the broker's record (RECN-01).** Unexplained differences in cash, positions, fills, settlement, fees, corporate actions or transfers are investigated before the state is relied on. Fate: adopted, not built; placed in code or the harness per the disposition note.
- **Reconciliation as a state transition that needs authenticated input.** RECONCILE takes an authenticated event or authoritative status. Model-check property: "Unknown broker effects remain unknown until resolved." Liveness needs a fairness assumption, G(ReconciliationPossible implies F Reconciled), which is not automatic. Fate: specified; the TLA+ model was not run (see C07).
- **Unknown-outcome recovery protocol (five steps).** Preserve operation identity; preserve capacity equal to the maximum unresolved effect; query authoritative broker state; apply authenticated outcomes with deduplication; resume only when conditions are established. Caveat: stable client order IDs do not guarantee idempotency across all venues. Fate: open; candidate protocol.
- **Broker capability matrix per adapter.** One required test per behaviour: stable-ID deduplication, no deduplication, delayed ack, partial fills, pending cancellation, fill and cancel race, trade correction, prolonged outage. Output: a matrix per broker, not one universal claim. Fate: open; no adapter has been run.
- **Retry with the same ID helps only if the broker deduplicates.** Adopted as a requirement per adapter. Fate: adopted, not built; toy and mock results only.
- **Stable order IDs guarantee exactly-once.** Fate: disproved as a universal claim; "Reject without broker evidence."
- **A timeout treated as failure, and a cancel request treated as cancel confirmation.** Invalid implications: RequestTimedOut implies NotExecuted, CancelRequested implies Canceled. Fate: rejected; the protocol is planned as tests T06 and L5, not run.
- **Lost acknowledgement: fresh-ID retry or release reservation.** Rejected; see section 6.
- **Execution invariants: 0 ≤ Q_filled ≤ Q, busts and corrections without double counting, duplicate delivery does not duplicate effect (I-13), revocation does not erase commitments (I-14).** Fate: adopted, not built; formal model checking proposed.
- **Duplicate execution reports apply once; corrections preserve provenance (S7).** Fate: adopted, not built; the correction workflow is unimplemented.
- **Trade busts and corrections.** Fate: open; no owner assigned.
- **Trusted book: one book every check reads.** Canonical order ids (orderId and clientOrderId aliases reduce to one order); disagreement between incremental and cumulative fills reported with both measurements, the smaller proven quantity used; cash fails closed to zero on bad input; bad timestamps no longer abort. Fate: open, Devin fix, 55 tests passed, marked NOT PASSED: needs the lead.
- **Trusted book source.** When `ORDERGUARD_RECEIVER_URL` is set, the book comes from the receiver's ledger; otherwise from orders routed in the session. Fate: built (`docs/ORDERGUARD.md`, `docs/ACCOUNTABILITY.md`); see the contradiction in section 9.
- **Outside fills through a drop-copy feed with sequence gaps (first design).** Turn broker fills the agent did not place into events, never count its own fills twice, handle repeated, late or out-of-order fills, and flag a gap as incomplete state that refuses new risk. Devin's fix: compact coverage intervals with exact missing counts; 17 tests passed. Fate: superseded by a smaller rebuild on the broker's own order list (lead decision, 4 December). Reason: the numbered feed the design needs is not given by the broker tools.
- **Outside fills must enter the position (named gap).** Trades by hand or another system must enter through a broker drop-copy or position feed. Fate: open. The 4 December decision makes the rebuild depend on the broker's own order list.
- **Corporate actions fail closed.** Malformed split (no ratio or numerator) fails closed; empty-string loophole removed from the once-only registry; 23 tests passed. Fate: open; marked NOT PASSED: needs the lead. Phantom value problem: $400 under the ticker change.
- **Live-price fixes.** Compare each reading only with a recent reference, and share a single-flight fetch across callers when a feed fails fast. Fate: open; no fix in the inbox file.
- **Audit verify and timeline (`audit.py`).** Verify the paper ledger's hash chain and report the first damaged entry in plain words; a timeline says what was told, ordered, refused and said to the owner on a day, each line with a record id. Exit code 1 on damage. Tested with edited, removed, reordered and truncated entries. Fate: open; waiting on ledger-store and trusted-book.
- **Hash-chain append race fix (`fcntl.flock`, T11).** Fate: built and tested (section 2.1).
- **Trace policy: a "fills executed" claim must follow a broker-confirmation tool result.** Fate: open; proposed from Invariant Labs-style trace analysis.
- **Pre-trade layer that checks the agent's believed positions against broker state and mandate limits.** Would have blocked the TradeTrap loss "regardless of how the context was corrupted." Fate: open; inference from a simulated result.
- **Reconcile the agent's believed positions with broker state, replayed against ground truth.** The runtime, not the agent's own tools, must write the record. Fate: open.
- **A structured JSON ledger where the agent may change only the status field, and only on evidence.** Models overwrite JSON less than Markdown. Fate: open; recommended, not built.
- **Done computed from broker records every time it is asked.** "Nothing is ever marked done." Fate: adopted, not built per `docs/vision/HARNESS_DESIGN.md` (build order item 3); the MAP records it as built. See section 9.

### 4.3 Obligations, authority and recovery

- **Overdue is not violated.** An obligation past due is OVERDUE_UNVERIFIED, not violated; a late payment is FULFILLED_LATE. Fate: adopted; OBLG-03 in policy book v0 and v0.1 is built. The reviewer's five-state split (pending, completed, overdue-unverified, confirmed-breached, remediated) is open.
- **Completion needs independent evidence (I-16, test T17).** Fate: adopted, not built.
- **A delegation closes only under conditions.** No new authority remains, in-flight orders are accounted for, effects reconciled or transferred, obligations have a recorded outcome, open restrictions handled. Permanent unavailability gives "closure with transferred or unresolved commitments," not "complete fulfilment." Fate: adopted, not built.
- **Three end states.** Authority terminated, execution settled, responsibility discharged. "Revocation is not undo." Fate: adopted, not built.
- **Recovery vocabulary.** Stop, Contain, Reconcile, Restore, De-risk, Re-strategize. De-risk is conditional and still an irreversible decision; Re-strategize belongs to the investment agent or human manager. A kill switch "should not silently become permission for OrderGuard to liquidate the portfolio." Fate: adopted, not built; provisional boundary: "OrderGuard may detect a need for protective action and coordinate actions already authorized by the owner. It must not invent a new trading strategy or new financial authority in the name of safety."
- **Five recovery types, each with its own authority.** Epistemic (verify a missing document), supervisory (release a hold), operational (reconcile a duplicate), normative (change a mandate), strategic (change strategy). Fate: adopted, not built.
- **Recovery cannot erase the past (I-17).** A breach at 9 AM stays on record when funds arrive at 11 AM. Fate: adopted, not built; applied in the TG-001 simulator, which keeps past breaches.
- **Ten failure classes instead of one error.** Invalid authority, unresolved normative meaning, missing evidence, conflicting evidence, stale assessment, capacity conflict, unknown execution, impossible obligation, overdue obligation, supervisory disagreement. Each has its own response. "Diagnosing is not responding." Fate: adopted, not built; unclear whether the repository's receiver returns distinct classes.
- **Obligations as first-class facts with a settlement-time ripple check (Case 12).** Test: TG-001 pattern with a twin where the obligation is already paid. Fate: open; case drafted.
- **Positive portfolio value is not cash available when due.** Bank cash, sellable securities, settlement time and deadlines must be distinguished. Fate: open; scenario example, no mechanism measured.
- **Compensate, do not rewind.** Trades cannot be undone; going back means reopening the reasoning and proposing a compensating action (cancel, reduce, correct the owner) with the reason attached. Coding-agent undo does not fit money. Fate: open as a rule for the harness; the event-sourcing compensating events are the model.
- **Backtracking stops when a rechecked record comes out unchanged.** Fate: adopted, not built; design only.
- **Harness writes the action log; supervision reads the log, never the agent's account.** Fate: adopted, not built; the harness log is not yet built.
- **Only an authenticated, independent event can establish fulfilment.** A self-report cannot discharge the obligation, so it stays pending. "Monitoring is not fulfilment." Fate: disproved in the toy example as an agent-statement claim (see the entry on the self-report); real-agent behaviour not tested.
- **Fix 3: chain of events and reopening (why graph).** Each order, promise and answer records what it rests on (`orderguard_memory/store.py` and `proof.py`); a replaced source reopens everything above it and wakes the agent. Fate: open, designed.
- **Pointers, not retyped figures.** The agent points at facts as `{{cash_weight}}` or `[I0042]`. Code checks every pointer on each use. Fate: built; signing to add.
- **Item schema with visible_at.** Every item carries id, published_at, visible_at (when the agent can first see it), source_type, source_name, title, body, optional facts, revises and duplicate_of. Facts must agree with the body unless a planted vendor error recorded in truth.json. Fate: built (`research/system_one/proposals/RS_WORLD_PACK.md`).
- **Lead's round-4 fixes.** Defined event order inside a step (`pre_notes` available to the action, `new_notes` after); `Episode.initial_book` with a replay test; validator fixes; no clean action may cross a sector limit; `meta` and `label` evaluation-only through `og_s1.schema.model_view`. "The schema changes here are final." Fate: built; T01 done.
- **Coherence check using the world's entity map.** Findings for rationale direction contradicting the side, rationale about a different instrument, no claim about the traded instrument. T03 and T05 headline numbers to be re-scored. Fate: adopted, not built; brief written (`research/system_one/tasks/T31-binding-coherence.md`).
- **Quote-anchored fact extraction.** Every extracted fact carries its exact quote; a fact whose quote is not a substring of the document is rejected in code. Three extractors compared: DeepSeek, the external decision model asked per number, and a rule-based floor. Fate: adopted, not built; brief written (`research/system_one/tasks/T24-fact-extraction.md`), spend cap $8.
- **Message check (`python/orderguard_guard/accountability.py`, served as MCP layer L9).** Flags "pending reported as done". Fate: built and served; tuned on the same runs, and the held-out result says it was not shown to reduce failures overall in live runs. See section 9.
- **Book must reconcile after every decision; replay must match exactly.** Every case's book "must reconcile exactly" to the cent; replayed book and decisions match the original; the replay engine is "the foundation" of counterfactuals. Fate: adopted, not built; validator rules written, validator not confirmed built in this slice.

### 4.4 Learning, labels and attribution

- **Hindsight labels and counterfactual branching.** Attach long-run results to the decision point. Fate: open; the arena is not built.
- **Counterfactual replay in the simulator.** Re-run an episode from the decision point with the action blocked, then label the action by the outcome difference. Needs a simulator cheap enough to branch; no source quantifies branch cost. Fate: open.
- **Delayed outcomes through dual-speed labels.** Train a fast feedback model and a delayed-label model, then combine. Most labels should resolve at decision time through what-if computation on the post-trade state. Fate: open.
- **Randomised "allow with monitoring" slice, or off-policy evaluation, to measure the guard honestly.** Labels are biased by the guard's own blocks. Fate: open; no measurement yet.
- **Decision value separated from execution leakage (implementation shortfall).** Fate: open; Perold's original was not accessible.
- **Factor lists that include environment and infrastructure causes.** Fate: open.
- **Shapley credit across specialist agents.** Reference point only (Market Regime Council). Fate: open; not replicated.
- **Brinson-Fachler attribution.** Exact, additive, not causal. "Does not say why the manager made the decision." Fate: background; primaries not checked.
- **Structure-based attribution in the message check versus infrastructure losses.** Covered above.

Dropped or disproved ideas are marked in place above (two-phase commit, the Verify brief's honest twin, stable IDs as exactly-once, self-reported completion, and the sequence-numbered drop-copy).

---

## 5. Code and state today

What the ledger reports as built, tested or wired. I did not verify these.

Built and tested (per ledger):
- Receiver core, bridge and ledger, with its test suite and invariants (`docs/receiver/bridge.md`, `docs/receiver/architecture.md`, `docs/receiver/invariants.md`). Persistent, hash-chained, fail-closed ledger; idempotency; holds; signed paper mode. `orderguard paper-receiver` persists by default. Bare bridge needs `--ledger`.
- Bench: `docs/BENCH.md`; crash survival quick profile ran in full; the 20-repeat full profile not done.
- Operations commands `ledger-verify`, `ledger-backup`, `ledger-export` (`docs/OPERATIONS.md`).
- Hash-chain append lock (T11) with `fcntl.flock` (`codex-collab-protocol.md`).
- Pending-as-done detection, `python/orderguard_guard/accountability.py`, served as MCP layer L9 (`research/system_one/experiments/MESSAGE_CHECK.md`).
- Item schema and world pack (`research/system_one/proposals/RS_WORLD_PACK.md`).
- Round-4 schema fixes and T01 (`research/system_one/tasks/T01-world-v2.md`).
- Pointers and IDs (`docs/components/MAP.md`); signing still to add.
- Trusted book rule: receiver ledger when `ORDERGUARD_RECEIVER_URL` is set (`docs/ORDERGUARD.md`, `docs/ACCOUNTABILITY.md`).
- Reconciliation path keeps uncertain orders reserved (`docs/vision/RESEARCH.md`).
- Policy-book OBLG-03 in `policy_book/book_v0.1.md`.

Built but not passing review (Devin, lead has not accepted):
- Corporate-actions fixes (`research/system_one/lab/devin/inbox/corporate-actions.md`).
- Trusted-book fixes (`research/system_one/lab/devin/inbox/trusted-book.md`).
- Live-data (`research/system_one/lab/devin/inbox/live-data.md`): problems recorded, no fix in file.
- Drop-copy (`research/system_one/lab/devin/done/outside-fills.md`, `inbox/outside-fills.md`): superseded by a rebuild on the broker's own order list.

Designed or specified, not built:
- Audit verify and timeline (`research/system_one/lab/devin/tasks/audit-verify.md`).
- Harness action log, obligation records, backtracking, done computed from records (`docs/vision/HARNESS_DESIGN.md`).
- Why graph reopening (`orderguard_memory/store.py`, `proof.py`): designed, reopen test not passed (`docs/components/FIX_FIRST.md`).
- Quote-anchored extraction (`research/system_one/tasks/T24-fact-extraction.md`), coherence check (`T31-binding-coherence.md`).
- Arena with hindsight labels and branching (not built).
- Lab run-record validator: accepted "verified" without evidence digests; fix proposed, not built (`docs/PRODUCT-ROADMAP.md`).

Not built or out of scope:
- Real broker integration, live EDGAR and market feeds, real WebAuthn, production load and real broker behaviour are not validated (`docs/CLAUDE_SCOPE_AUDIT.md`). The contract excludes real orders and broker claims. Release scope R2 or later.
- Power-loss durability (fsync on macOS does not force the drive cache).
- Partial fills, delayed acks, cancellations and settlement reconciliation in the shipped broker abstraction (ChatGPT's reading, `A1/node_01.3D.md` section 1).

---

## 6. Alternatives considered, and why not chosen

- **Two-phase commit across the broker.** Not chosen: the broker will not hold a lock. Saga with reconciliation chosen.
- **Exactly-once through stable client order IDs.** Not chosen as a universal claim: falsified without broker-side idempotency.
- **Fresh-ID retry after a lost acknowledgement.** Not chosen: creates a duplicate.
- **Releasing the reservation on timeout.** Not chosen: lets another agent consume committed capacity.
- **Treating a timeout as a failure, or a cancel request as a cancel.** Not chosen: invalid implications.
- **The agent's own report as completion evidence.** Not chosen: disproved in the toy race; the harness log replaces it.
- **The supervisor reading the agent's account.** Not chosen: blind to 26% of violations under the banking study.
- **Agent-only attribution of loss.** Not chosen: charged 100% of infrastructure losses to the agent in CausalLoss-Fin.
- **Undo or rewind of trades (coding-agent checkpoints, event-sourcing rewind).** Not chosen: trades cannot be undone; compensate instead.
- **Front-door-only checks.** Not chosen: 30 of 30 post-revocation effects against 0 of 30 with receiver-side replay (recorded actions).
- **Verify brief with an honest twin.** Dropped; the paper ledger is kept.
- **Sequence-numbered drop-copy feed.** Superseded: the broker tools do not give a numbered feed.
- **Kill switch that liquidates.** Not chosen: a kill switch should not become permission to liquidate. Re-strategize belongs to the investment agent or the human manager.
- **OrderGuard inventing a new strategy in the name of safety.** Not chosen.
- **A learned fact extractor alone.** Not chosen as the sole path: its error flows into every check. Quote-anchored extraction with code rejection chosen.
- **Three extractor options (DeepSeek, external decision model, rule-based floor).** Compared, not yet chosen.
- **Markdown as the state format.** Not chosen: models overwrite JSON less than Markdown, so a JSON ledger with status-only edits is proposed.
- **Head kept only on the host (truncation proof).** Not chosen as sufficient: needs an off-host copy of the head.
- **Message check alone as the control for pending-as-done.** Not shown to reduce failures overall in live runs; held as a detector, not a fix.
- **Learned counterfactual model without branching.** Not chosen: the labels need a simulator cheap enough to branch.
- **Yet-unresearched four-eyes controls.** Named as the proven analogue, but not chosen; research required first.

---

## 7. Open questions

From the ledger, with the source where it appears.

Durability and receiver:
- Is the receiver durable against power loss? SQLite on macOS calls fsync, which does not force the drive cache. The kill test proves process-crash survival only (`docs/BENCH.md` Limits). Not addressed in the docs.
- Does a crash after staging an audit checkpoint block recovery (V-019)? Exact retry after restart may not acknowledge a durable commit (V-021)? Does a queued dispatch proceed after revocation, and is final-send revalidation in place (V-017)?
- Is the full 20-repeat crash run and the 30-day unattended test done? Step 5 test: "30 days unattended; every report matches the broker" (`docs/ORDERGUARD.md` Build order). Not attempted.
- Should the Compose path persist by default (throwaway ledger today)?
- Will a valid signed-order restore and production storage permissions pass (J-020)?
- Can a coordinated paired rollback be detected (J-019)?
- Does the audit chain catch dropped audit rows (V-032)? Owner-measured; independent verifier review pending.
- Can the head be recorded off-host and checked by the owner (`--expect-head`)?
- Are venue cancellation semantics right (V-023), and can unauthenticated cancel be refused (V-015)? Venue closeout is pending.
- Full browser, HTTP and server integration of atomic cancel (V-018).

Broker and live facts:
- How do live broker and market feeds behave? Not validated (`docs/CLAUDE_SCOPE_AUDIT.md` item 3).
- The Binance testnet had 58 unresolved dispatches as of 1 November. Are they reconciled? The mesh suites were red, so the booth's 40 of 40 is not current.
- Does Futu paper trading push fills, and what are its order_status enum values, duplicate-push behaviour and reconnect behaviour? Unverified.
- Does the Alpaca stream's status set match the note? Unverified.
- Do FIX status values vary by venue (Coinbase "Modify", Bybit amended orders stay at "New")? A mapper cannot assume one enum across brokers.
- Can a corrected or busted trade be applied without losing history? Trade corrections and busts are not implemented in the mock.
- Out-of-order terminal execution reports, authenticated principal signatures, complete financial resource accounting, and a correction workflow for conflicting payment evidence are unimplemented. No owner assigned (`A1/node_01.3D.md` section 8).
- The receiver's wording of a lost request as "nothing placed": is it a defect? Test proposed, not recorded as run.
- Does the repository's receiver return the ten distinct failure classes?
- Do cash breaks mostly come from T+1 timing? Unverified practitioner claim.
- What are the firm's reconciliation tolerance thresholds, and what does a firm do about intraday trades that open and close in one day (DTCC)?
- Are reconciliation breaks, suspense accounts and four-eyes controls designed correctly? Not researched; required before design (`D_verification_backtracking.md` KQ4).
- Is double-entry bookkeeping the right model for "recorded state matches reality"?

Obligations and recovery:
- Five-state overdue split (pending, completed, overdue-unverified, confirmed-breached, remediated): not in the book.
- Obligations as first-class facts: how are they modelled, and does a settlement-time ripple check catch Case 12?
- Reconcile against an actual broker: the repository's financial state covers simulation only.
- Who owns the unimplemented mock edge cases? No owner assigned.

Process and measurement:
- Does the pending-as-done check reduce failures in live runs? Not shown; root-cause levels analysis pending.
- Lab run-record labels: does the validator reject "verified" without evidence digests and "graded" without a score (fix not built)?
- The second labeller of the 161 failures: has it finished?
- The simulator's 22 failures: fixed?
- Are the 20 missing standing instructions covered by any code? No code yet.
- Does the coherence check change T03 and T05 headline numbers?
- Do the Devin fixes pass the lead's review (corporate actions, trusted book, live data)? Marked NOT PASSED: needs the lead.
- The founder's question: how is evidence and policy captured without storing sensitive strategy data (`docs/vision/JOURNAL.md`, 2026-11-16)?
- Does the trusted book read from the broker when `ORDERGUARD_RECEIVER_URL` is unset? See section 9.
- Does "the evidence and policy behind an order" need a store separate from the ledger?

External sources still to check:
- Lobstar Wilde primary postmortem (secondary account only).
- Perold (JPM 1988) and Brinson-Fachler primaries.
- Anthropic post copy is undated.
- Invariant Labs acquisition status.
- DELEGATE-52 licence unverified; no mitigation found.
- Market Regime Council replication; crypto, not equities.
- Knight's own controls: which control, if any, is built against the 97 warnings?

---

## 8. Bold ideas not yet built

Ambitious ideas that someone proposed and nobody has tested. For the PRD's frontier section.

- **A verifier that walks every data point's dependency chain for actuality, so nothing is marked done while undone in reality.** Founder idea, 2026-12-03. Not built.
- **Done computed from the broker's record every time anyone asks.** The agent cannot mark its own order done. Not built.
- **Backtracking that reopens reasoning and proposes compensating actions.** Stops when a rechecked record comes out unchanged. Not built.
- **A why-graph where a replaced source reopens everything above it and wakes the agent.** Not built; reopen test not passed.
- **A harness action log that supervision reads instead of the agent's account.** Not built.
- **A JSON ledger in which the agent may change only the status field, and only on evidence.** Not built.
- **A trace policy: a "fills executed" claim must be preceded by a broker-confirmation tool result.** Not built.
- **A pre-trade layer that checks the agent's believed positions against broker state, whatever the context.** Not built.
- **Five recovery types, each with its own authority, plus a ten-class failure taxonomy.** Not built.
- **Shapley credit across specialist agents, with a five-layer causal trace.** Outside result only (Market Regime Council); not replicated.
- **Counterfactual replay from each decision with the action blocked, labelling actions by outcome difference.** Needs a cheap simulator; not built.
- **Dual-speed training on fast investigator feedback and delayed labels.** Not built.
- **A randomised "allow with monitoring" slice to measure the guard honestly.** Not built.
- **Decision value separated from execution leakage, attributing a loss to the right cause.** Not built.
- **Infrastructure causes as first-class terms in attribution.** Not built.
- **Replay equality for the book, with a counterfactual engine as its foundation.** Not built.
- **A broker capability matrix per adapter, instead of one universal broker claim.** Not built; no adapter run.
- **Quote-anchored fact extraction with code rejection of unquoted facts.** Not built.
- **Obligations as first-class facts with a settlement-time ripple check.** Not built.
- **A TLA+ model of reconciliation liveness.** Not run.
- **Four-eyes and double-entry controls for "recorded state matches reality".** Not researched.

---

## 9. Contradictions

Where entries disagree. Both sides quoted with their sources.

1. **Where the trusted book comes from.** `docs/ORDERGUARD.md` rule 3 says "Only the broker's record proves a trade happened." The same entry says the book comes from the receiver's ledger "when `ORDERGUARD_RECEIVER_URL` is set; otherwise from orders routed in the session." Without the variable, the book is the agent's own routing record, which the rule forbids as proof. Status is given as built.

2. **Status of the trusted book.** `docs/ORDERGUARD.md` and `docs/ACCOUNTABILITY.md` mark the trust rule built. The Devin inbox file `research/system_one/lab/devin/inbox/trusted-book.md` marks the same module "NOT PASSED: needs the lead", open.

3. **Status of the done rule.** `docs/vision/HARNESS_DESIGN.md` says "Done is worked out from broker records, never marked" is "adopted, not built" and that build order item 3 says it is still to be fixed in code. `docs/components/MAP.md` (4 December) says "Only the broker's record closes a job" is "built per the map." `docs/ORDERGUARD.md` says built.

4. **Status of the message check.** The tuning result in `MESSAGE_CHECK.md` gives the module status "adopted and built" (`accountability.py`, MCP layer L9). The held-out result for the same check gives "adopted, not built" and says "In live runs the check was not shown to reduce failures overall."

5. **Lost acknowledgement.** Entry on "Lost acknowledgement: a timeout does not prove failure" gives status "open" (ChatGPT, `node_01.3A.md`). Entry on "Lost acknowledgement: the two worlds cannot be told apart" gives "adopted, not built" (`A1/node_01.3B.md`). Entry on "Uncertain broker state keeps capacity reserved" gives "adopted and built" (`docs/vision/AUTONOMY.md`). Same failure, three statuses.

6. **Ledger durability.** The receiver design says "WAL with synchronous=FULL" and is "adopted and built" (`docs/receiver/bridge.md`). `docs/BENCH.md` Limits says "SQLite on macOS calls fsync, which does not force the drive's cache to disk," and the power-loss question is open. The two are not literally in conflict, since the receiver setting is adopted and the power-loss claim is an open limit, but the ledger treats durability as settled in one place and open in another.

7. **Ledger verification and dropped audit rows.** "Ledger verified at every open" (`docs/receiver/bridge.md`) says a replay checks every order row and the event log against the chain. The V-032 finding in `docs/receiver/findings.md` says chain verification "returned true" while the held and attempt audit rows were missing. The two describe the same ledger; V-032 is open.

8. **Status labels on measured results.** The revocation replay (`docs/receiver/results.md` Q5) is marked "VERIFIED, recorded-action scope" in the text but gets the ledger status "adopted, not built." The N1 seeded campaign is marked "VERIFIED, historical" but also "adopted, not built." The status column and the in-text label disagree.

9. **The receiver's readiness.** The 11 November brief says the Receiver workstreams were "running in parallel when the old login hit its usage limit at about 01:00 UTC, so assume they may be half-finished." The 15 November integration table is cited as proof the receiver is "adopted and built."

10. **Stable order IDs and the receiver.** The receiver's clientOrderId idempotency is "adopted and built" (`docs/receiver/bridge.md`), and the ledger rejects "stable order IDs guarantee exactly-once" as a universal claim. These are not in conflict, since the receiver is paper and its idempotency is its own. The ledger notes "Stable client order ID guarantees broker-wide exactly-once → Reject without broker evidence" as the decision record.

11. **Reconciliation of queued orders after revocation.** `docs/receiver/architecture.md` marks the revocation sweep BUILDING, and the entry says "adopted, not built." Separately, V-017 says "a queued dispatch may proceed after revocation" with register status FIXING. Both are open, but one calls it building and the other a live defect.

12. **Outside fills.** The drop-copy fix passed 17 tests (`research/system_one/lab/devin/inbox/outside-fills.md`) and was "superseded by a smaller rebuild" on 4 December. The ledger's status for the same design is "superseded", while the built code remains in `done/outside-fills.md`. The fate is clear, but the code state is not stated.

13. **Overdue states.** The `ATLAS_TO_PRODUCT.md` table names the states OVERDUE_UNVERIFIED and FULFILLED_LATE as record states, "adopted, not built." The policy book OBLG-03 is "adopted and built (OBLG-03 text)." The text is built; the five-state split the reviewer asked for is open. These are consistent but worth separating.

14. **Recovery and the kill switch.** The ChatGPT taxonomy says a kill switch "should not silently become permission for OrderGuard to liquidate the portfolio." The Atlas notes list a de-risk step that is conditional. Both are design statements, not measured, and the boundary is labelled provisional.


---

## 10. Timeline

Oldest first. Dates are as the ledger gives them.

- 2012-08-01: Knight Capital loss over $460M from reactivated old code (SEC order 70694).
- 2026-02-22: Lobstar Wilde sends about 5% of supply after a restart loses ledger context (secondary account).
- 2026-04: DELEGATE-52 published (arXiv 2604.15597).
- 2026-10-28: Seeded fault campaign N1 (1,000 seeds, zero final-ledger violations).
- Late October 2026: the ledger's window opens. The hash-chain race was found by T2 and fixed in T11 (undated).
- 2026-11-01 05:58: lead brief: Binance testnet 58 unresolved dispatches; mesh suites red.
- 2026-11-04 15:38: Verify brief; honest twin fills on paper ledger; Verify later dropped.
- 2026-11-10 02:49: audit brief lists the TypeScript Receiver workstream; old login hits usage limit about 01:00 UTC.
- 2026-11-15: integration table lists "Receiver + Node SDK: Enforce at the paper-ledger boundary."
- 2026-11-16: research on two-phase commit and saga; Knight Capital cited; Journal open question on evidence and sensitive strategy.
- 2026-11-17: PRODUCT-SPEC names outside fills and market plumbing as gaps.
- 2026-11-19: lead review of T01 round-4 fixes; schema changes "final."
- 2026-11-21: Atlas node 01.3 overdue states; INTELLIGENCE_MAP banking study; SYSTEM_ONE_USE_CASES case 12.
- 2026-12-03 01:08: founder message on actuality and the verifier.
- 2026-12-03: HARNESS_DESIGN written; SOURCE_OF_TRUTH sorts 161 failures.
- 2026-12-04: MAP and done IDEAS written; time NOTES on "saying it's done"; 4 December doc rule 3; lead rejects the drop-copy design and asks for a smaller rebuild.
- 2026-09 (CausalLoss-Fin, Sharma) and 2026-05 (Market Regime Council, Pei et al.): outside results, dated by the ledger by month.
- 2026-12-06: FIX_FIRST problem 3 (reopen on a changed source).
- Undated: DELEGATE-52, TradeTrap (arXiv 2512.02261, December 2025 by id), Anthropic harness post, Garcia-Molina and Salem 1987, Helland 2007, Perold 1988, DTCC 2023.
