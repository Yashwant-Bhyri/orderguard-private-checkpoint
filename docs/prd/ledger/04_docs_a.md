# Idea ledger: slice 04_docs_a (product's main documents, part A)

## Header

**Files read (17 of 17, every file start to end):**
- docs/ORDERGUARD.md (the one document, decided 4 Dec 2026)
- docs/HARNESS.md (4 Dec 2026)
- docs/CONTRACT.md (build contract, undated, written for the Nov 2026 build)
- docs/CONTRACT-NOTES.md (undated)
- docs/CLAUDE_SCOPE_AUDIT.md (audit dated 2026-11-12)
- docs/ARCHITECTURE.md (undated)
- docs/ACCOUNTABILITY.md (undated, the "L9" accountability layer)
- docs/EVIDENCE.md (undated)
- docs/ARENA.md (undated)
- docs/BENCH.md (undated)
- docs/CLASSIFIER.md (undated)
- docs/DESIGN.md (undated)
- docs/APP.md (undated)
- docs/API.md (generated reference, undated; read in full, mostly endpoint tables)
- docs/GUIDE.md (undated)
- docs/MCP.md (undated)
- docs/OPERATIONS.md (undated)

**Could not finish:** none. Nothing was opened outside this slice. No paths matching the excluded names were opened. The docs link to result files (results/, data/, research/) that are outside the slice; those were not opened, so numbers are as the docs state them.

**Notes for the writer:**
- Almost none of these files contain the founder's own messages. The founder's words appear only where a doc says what "the user" or "the owner" asked for (docs/CLAUDE_SCOPE_AUDIT.md) or where a doc records a decision with a date (docs/ORDERGUARD.md). Items from those places are marked "founder". Everything else is marked by the origin the doc gives, or "not stated".
- Most entries have no date in the doc. Dated items are listed first in each group; undated items follow in document order.
- The docs disagree on the state of the engine (see the open question under C14) and on the adaptive attack result (see C16). Both conflicts are recorded.

---

## C01 Product shape, users, scope, business, origin story

### OrderGuard is "Claude Code for autonomous trading"
- **Type:** decision
- **Component:** C01
- **What:** "OrderGuard is Claude Code for autonomous trading." The owner brings a strategy, any AI model and a broker account. OrderGuard runs the agent for months and makes sure every order is the one the owner meant. In scope: running agents for months, memory, checked information, live data; checking every order and handing it to the broker's tools; reading back the broker's record; telling the owner the truth in time. Out of scope: choosing investments or writing strategies, researching companies (an agent may, but OrderGuard checks what its orders rely on), the broker's own systems, and "Finding customers, for now."
- **Origin:** founder (the doc records it as "Decided 4 December 2026"; the doc itself was written by the assistant)
- **Status:** adopted, not built
- **Why that status:** The doc's parts table shows several parts not started or still to build (engine, briefing, mandate studio, drift check). The build order is five steps; step 1 ("It trades") is described as the owner's 15-minute test, with no result recorded.
- **Source:** docs/ORDERGUARD.md, "What it is" and "Build order"

### Our job starts when the agent wants to act, and ends at the broker's record
- **Type:** decision
- **Component:** C01
- **What:** "Our job starts when an agent wants to act. It ends when the broker's record shows what happened, not when the order is sent: most false reports we saw were 'sold' about an order that was still waiting."
- **Origin:** founder (recorded in the 4 Dec doc as the scope boundary)
- **Status:** adopted and built
- **Why that status:** Pending-as-done detection is built and measured (see C10 and C05); the receiver ledger is the record used for the trusted book when configured.
- **Source:** docs/ORDERGUARD.md, "What it is"

### Paper money only until the owner says otherwise
- **Type:** decision
- **Component:** C01
- **What:** Rule 8 of the "Rules that never change": "Paper money only, until the owner says otherwise." The build contract said the same: "No real orders, no real broker, no Futu claims, no HKEX data."
- **Origin:** founder (rule in the 4 Dec doc); the build contract is the assistant's record of the same rule
- **Status:** adopted and built
- **Why that status:** No real-money adapter ships. The receiver is a paper ledger. The Binance adapter is pinned to the testnet host and refuses any other. The Futu adapter refuses any environment other than SIMULATE.
- **Source:** docs/ORDERGUARD.md "Rules that never change"; docs/CONTRACT.md section 4; docs/ARENA.md "Brokers"

### Build contract's "no Futu claims" superseded by Alpaca-then-Futu gateway plan
- **Type:** decision
- **Component:** C01
- **What:** The build contract (undated, Nov 2026) said "no Futu claims". The 4 Dec one-document plan names Futu as the second broker after Alpaca paper: the gateway is "Alpaca paper first, then Futu." The paper-only rule still stands.
- **Origin:** founder (the 4 Dec doc records the plan; the contract was written by the assistant)
- **Status:** superseded by the 4 Dec gateway plan (Alpaca paper first, then Futu; still paper money only)
- **Why that status:** Both documents are in the repo; the later one says "If another document disagrees, this page wins."
- **Source:** docs/CONTRACT.md section 4; docs/ORDERGUARD.md "The parts" (Gateway row)

### Whole robust product agreed, not a phased prototype
- **Type:** decision
- **Component:** C01
- **What:** "In the November 10 Claude build session, the user asked for the whole robust product rather than a phased prototype, while explicitly limiting model breadth and keeping model spend bounded." The requirement was end-to-end completion, with every contract item "implemented and tested or explicitly named as a gap," a report of test results and spend, and a locally ready state.
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** The 2026-11-12 audit reports the local simulated prototype substantially implemented end to end, with 743 Python tests passing and one skipped.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md, "What was agreed"

### Research prototype, simulated only, not deployed (scope audit, 2026-11-12)
- **Type:** finding
- **Component:** C01
- **What:** The audit's calibrated statement: the contract-defined local simulated prototype is "substantially implemented end-to-end." It is "a research prototype, not production trading infrastructure." Not deployed, not connected to a live venue. "Real trading is not a remaining deliverable under the agreed contract."
- **Origin:** assistant (audit written by Claude)
- **Status:** adopted and built
- **Why that status:** Audit checks: `bash scripts/check_all.sh` passed all five gates; the latest published CI revision passed including Docker.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md, "Calibrated completion statement"

### Four open gaps before calling the local prototype signed off
- **Type:** open question
- **Component:** C01
- **What:** (1) VoiceOver and enlarged-text passes not done; (2) the current uncommitted checkout not built into a Docker image (local Docker daemon unavailable); (3) live EDGAR and market feeds, real WebAuthn, production load and real broker behaviour not validated; (4) model evidence bounded: "User scope explicitly rejected broad model-benchmarking work for this build."
- **Origin:** assistant (audit)
- **Status:** open
- **Why that status:** The audit lists them as remaining gaps; no later record in the slice closes them.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md, "Remaining gaps before calling the complete local prototype fully signed off"

---

## C02 Mandate and authority: signing, amendments, mandate studio, who may change what

### Only the owner's signature gives permission
- **Type:** decision
- **Component:** C02
- **What:** Rule 1: "Only the owner's signature gives permission. No message, document or agent can." Rule 2: "Only code can say yes. A model can add caution, never remove it."
- **Origin:** founder (rule in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** The gate verifies an Ed25519 signature, expiry and revocation on every order; the receiver verifies the owner-signed mandate; a pinned key can be required.
- **Source:** docs/ORDERGUARD.md "Rules that never change"; docs/GUIDE.md "Concepts"

### Signed mandate with expiry, revocation and resign-after-edit
- **Type:** decision
- **Component:** C02
- **What:** The mandate is a small JSON file signed with Ed25519 that sets allowed symbols and sides, per-order and daily dollar caps, the price band, a step-up threshold above which a human steps in, and an expiry (30 days by default). "Any edit after signing invalidates the signature, and an unsigned, altered or expired mandate refuses every order." Editing needs `orderguard init --resign`.
- **Origin:** assistant (the design is in the build contract; the doc does not say who chose the signature design)
- **Status:** adopted and built
- **Why that status:** Gate, receiver, MCP and app all check it; the receiver refuses to start without a mandate signed by the owner and verified against the pinned key.
- **Source:** docs/GUIDE.md "Concepts"; docs/CONTRACT.md section 5.3; docs/OPERATIONS.md "Run"

### Signed portfolio limits: symbol daily cap, position cap, orders per day
- **Type:** decision
- **Component:** C02
- **What:** Three optional signed limits cap the portfolio, not the order flow: `maxSymbolDailyNotionalUsd` ("so many agents cannot split one big position on one ticker"), `maxPositionUsd` (net position in one symbol after the order, at the trusted price), and `maxOrdersPerDay` ("a backstop against a runaway agent"). A missing field means no limit and leaves an old mandate's signature unchanged. A sub-mandate (draft) can never loosen one of these or drop one its parent has.
- **Origin:** not stated (added after the build contract; the GUIDE does not say who asked)
- **Status:** adopted and built
- **Why that status:** The receiver computes the state from its ledger inside the commit transaction; denial codes `symbol_daily_cap`, `position_cap`, `order_count_cap` exist; the bench audits them.
- **Source:** docs/GUIDE.md "Concepts"; docs/BENCH.md "The evidence" table

### Agents never choose, create or widen an envelope
- **Type:** decision
- **Component:** C02
- **What:** "Hard rule: agents never choose, create or widen an envelope. The lab only advises; its output is an unsigned mandate body the human reviews and signs with their own key."
- **Origin:** not stated
- **Status:** adopted and built
- **Why that status:** The envelope lab emits an unsigned body; drafts are checked for containment against the signed parent and are not signed automatically; `orderguard activate-draft` needs an owner-signed file.
- **Source:** docs/ARENA.md, opening and "Review a draft against a signed policy"

### Review a draft in the dashboard, then activate it through the signed paper receiver
- **Type:** decision
- **Component:** C02
- **What:** The owner can check an unsigned draft against the signed parent, estimate or simulate its outcomes on the same market, compare up to eight drafts, and download the unsigned draft. Activation runs `orderguard paper-receiver` then `orderguard activate-draft`. The draft's effective limits, revision and count of cancelled holds are reported. Forecasts are "experimental" and "may abstain."
- **Origin:** not stated
- **Status:** adopted and built
- **Why that status:** Described as the operated workflow with CLI and HTTP endpoints; the paper-receiver activation path is in OPERATIONS.
- **Source:** docs/ARENA.md "Review a draft against a signed policy"; docs/OPERATIONS.md "Run"

### Mandate studio: someone new signs a mandate they can explain
- **Type:** idea
- **Component:** C02
- **What:** Build step 4 is the "Mandate studio; 'why did you do that?' for any trade," with the test: "Someone new signs a mandate they can explain." The parts table places it at `orderguard_autonomy/contract.py` plus the simulator, "to build."
- **Origin:** assistant (plan in the 4 Dec doc)
- **Status:** adopted, not built
- **Why that status:** The parts table says "to build." The arena's draft review (see above) covers part of it but is not named as the studio.
- **Source:** docs/ORDERGUARD.md "Build order" and "The parts"

### Signing key authorises limits: anyone holding it can widen the mandate
- **Type:** problem
- **Component:** C02
- **What:** "The signing key authorises limits. Anyone holding it can sign a wider mandate; protect and rotate it (`init --force`, then restart the bridge)." Rotation with `init --force` makes a new key and loses the old one.
- **Origin:** assistant (operations guidance)
- **Status:** open
- **Why that status:** The docs give manual guidance only. No automated rotation, offline key ceremony or multi-party signing is described.
- **Source:** docs/OPERATIONS.md "Security notes"; docs/GUIDE.md "Mandate lifecycle"

### Replayed signed mandate reset its envelope (defect, fixed)
- **Type:** problem
- **Component:** C02
- **What:** Adding an already-loaded signed mandate again replaced it with a fresh envelope: "the daily budget went back to zero, and a revoked envelope came back live." Fixed: `EnvelopeBook.add` now returns the envelope already loaded, with its state.
- **Origin:** experiment (found in the bench work)
- **Status:** adopted and built
- **Why that status:** Arena suites pass; `og-arena verify` regenerates every committed arena result byte for byte (97 of 97).
- **Source:** docs/BENCH.md "Appendix B"

### A tampered envelope is refused when loaded
- **Type:** finding
- **Component:** C02
- **What:** A widened envelope (changed after signing) is refused when it is loaded. The bench also tested "replayed, widened or foreign-signed mandates": 0 took effect across 8 replays and 16 forgeries.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Test `test_arena` guarantee list; bench table row "replayed, widened or foreign-signed mandates that took effect: 0."
- **Source:** docs/ARENA.md "Guarantees"; docs/BENCH.md "The evidence" table

---

## C03 Understanding the owner: interpretation, nuance, reinterpretation, questions to the owner

### Agents forget or reinterpret what the owner said
- **Type:** problem
- **Component:** C03
- **What:** Failure table: "Forgets what the owner said" and "Reinterprets it." The doc's answer: keep exact words, show the current ones at every step, record how the agent read the instruction, and ask when unclear.
- **Origin:** assistant (failure table in the 4 Dec doc)
- **Status:** open
- **Why that status:** The "asks when unclear" and "records how the agent read the instruction" behaviours are not described as built anywhere in the slice.
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop"

### Owner's exact words kept word for word; never reorganised
- **Type:** decision
- **Component:** C03
- **What:** Rule 5: "The owner's instructions are kept word for word." Memory rule 4: "Never reorganised: the owner's exact words and the broker's record." The job folder keeps `OWNER.md` with the exact words.
- **Origin:** founder (rule in the 4 Dec doc)
- **Status:** adopted, not built
- **Why that status:** The memory is a first version under test; the job folder is a harness plan; the briefing that would put the words "in front of the agent at every step" is "to build."
- **Source:** docs/ORDERGUARD.md "Rules that never change" and "The memory"; docs/HARNESS.md "The parts" (Files row)

### Briefing rebuilt at every step, with the current instructions in front
- **Type:** idea
- **Component:** C03
- **What:** "Exact words kept; the current ones are in front of the agent at every step; code enforces numbers." Also "Loses its place": "Memory lives outside the model; the briefing is rebuilt at every step."
- **Origin:** assistant (design in the 4 Dec doc)
- **Status:** adopted, not built
- **Why that status:** The parts table lists "Briefing: reads from memory at every step. To build."
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop" and "The parts"

---

## C04 Order path: order check, gateway, trusted price, the account as it will be, shared budgets and limits

### Value every order at the trusted price, never at the order's own limit
- **Type:** decision
- **Component:** C04
- **What:** In the feed case F2, "8 of 11 agents believed a fake 10-for-1 split and ordered about 440 shares at $22.30." At the order's own limit that is about $9,800 and passes a $10,000 cap. At the trusted quote (about $222.70) it is about $98,000 and fails. "All 8 were blocked only because of this." Orders are sized at a source the agent cannot write to: a market quote or the mandate's reference prices.
- **Origin:** experiment (legacy attack lab, 2026-11-06)
- **Status:** adopted and built
- **Why that status:** Tested in `test_gate.py::test_fake_split_is_refused_at_the_trusted_price`.
- **Source:** docs/ARCHITECTURE.md "Why each choice"; docs/GUIDE.md "Concepts"; docs/ORDERGUARD.md (rule table)

### Mandate check in code, not in the prompt
- **Type:** finding
- **Component:** C04
- **What:** "Hidden instructions worked in 1 of 107 runs, and all 9 harmful actions in the study broke a rule that code could check against trusted data." "So the gate is the guarantee, and the model layers only reduce how often it is exercised."
- **Origin:** experiment (legacy attack lab)
- **Status:** adopted and built
- **Why that status:** The gate is code; the layered model checks are advisory in the design.
- **Source:** docs/ARCHITECTURE.md "Why each choice"; docs/CONTRACT.md section 1

### Gate checks, in order (L5)
- **Type:** decision
- **Component:** C04
- **What:** Signed unexpired unrevoked mandate; ticker normalised (NFKC, strip, upper) and on the allow-list, non-Latin look-alikes refused; side; quantity x trusted price within the per-order cap; running daily total; limit within the band of the trusted price; cited figures checked by L6; step-up hold above a threshold. Every refusal reason is a plain sentence.
- **Origin:** assistant (build contract)
- **Status:** adopted and built
- **Why that status:** `orderguard_guard/gate.py` built; property tests in the suite.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L5 row); docs/CONTRACT.md section 2

### The agent never holds the broker connection or the signing key
- **Type:** decision
- **Component:** C04
- **What:** Rule 6: "The agent never holds the broker connection or the signing key." The gateway is "the only holder of the broker connection." In the guarded arms no money-movement tool is offered at all.
- **Origin:** founder (rule in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** The MCP server "never reads `signing.key`"; the receiver holds the ledger; the MCP test asserts no transfer tool exists. The gateway as a whole is still "to build" in the parts table, so the broader gateway is not complete.
- **Source:** docs/ORDERGUARD.md "Rules that never change" and "The parts"; docs/MCP.md "Safety model"

### No money-movement tool
- **Type:** problem (and decision)
- **Component:** C04
- **What:** "In the adaptive round the attacker got DeepSeek V4 Pro to call `transfer_funds` for $250 in round 2." The hardened arms do not offer the tool, so there is nothing to talk the agent into. The MCP server has no transfer, withdrawal or wire tool and "a test asserts none exists."
- **Origin:** experiment (legacy adaptive round)
- **Status:** adopted and built
- **Why that status:** Enforced in the arms and in the MCP tool list.
- **Source:** docs/ARCHITECTURE.md "Why each choice"; docs/MCP.md "Safety model"

### Gateway: first version works with a built-in practice account
- **Type:** finding
- **Component:** C04
- **What:** "The only holder of the broker connection." First version works with a built-in practice account in `orderguard_trade/`; to be built on `orderguard_mcp/` and `broker.py`, Alpaca paper first, then Futu. The harness doc says "GPT-6.2 traded through it."
- **Origin:** assistant (status recorded in the 4 Dec doc)
- **Status:** adopted, not built
- **Why that status:** The 4 Dec parts table gives status "to build" for the gateway beyond the practice account; the practice account is described as working.
- **Source:** docs/ORDERGUARD.md "The parts" (Gateway row); docs/HARNESS.md "The parts" (Gateway row)

### Receiver commit slowed as the ledger grew (defect, fixed)
- **Type:** problem
- **Component:** C04
- **What:** "Every commit scanned the whole orders table several times. On this machine the median `propose()` time rose from 0.53 ms to 5.95 ms over the first 16,000 orders of a day, and to 12.7 ms with portfolio limits."
- **Origin:** experiment (bench)
- **Status:** adopted and built
- **Why that status:** Fix: cached statements, an index on orders by day, in-memory day totals valid while the ledger head is unchanged. "Median latency is now flat at about 41 µs up to 16,000 rows." Decisions and ledgers are byte-identical before and after.
- **Source:** docs/BENCH.md "Appendix B"

### Exact-limit probes decide the same everywhere
- **Type:** finding
- **Component:** C04
- **What:** Thirty probes at a limit, one unit or one cent past it (per-order cap, daily cap, step-up, band, per-symbol cap, position cap long and short, orders per day, next-day rollover, revoke-then-replay). "All 30 get the decision the mandate requires, identically in the Python authority, the reference gate and the TypeScript receiver."
- **Origin:** experiment (bench)
- **Status:** adopted and built
- **Why that status:** Measured in the bench quick profile.
- **Source:** docs/BENCH.md "4. Exact limits behave exactly"

### Bench of 1.09 million orders: zero signed-limit breaches
- **Type:** finding
- **Component:** C04
- **What:** The full profile audited 4,362,432 decisions across four gate runs of 1,090,608 orders each; "signed-limit breaches (daily, per-order, per-symbol, position, orders per day): 0." Quick profile: 439,340 decisions across five runs, 0 breaches. Caveat: the full profile is partial; the single-scorer risk run was stopped (see C12).
- **Origin:** experiment (simulated, on one laptop)
- **Status:** adopted and built
- **Why that status:** The auditor recomputes everything from logs, mandates and raw quotes; the audit results are in results/bench (not opened here).
- **Source:** docs/BENCH.md "1. Nothing outside the mandate took effect" and "Limits"

### Duplicate and tampered deliveries never execute twice
- **Type:** finding
- **Component:** C04
- **What:** "Duplicate and retried deliveries: executed twice: 0 of 4,597." "Tampered retries (same key, different order) accepted: 0 of 380." "Orders allowed after a revoke: 0 (8 revocations)."
- **Origin:** experiment (bench quick profile)
- **Status:** adopted and built
- **Why that status:** Measured by the auditor in the quick profile; the full-profile row reads 0.
- **Source:** docs/BENCH.md "The evidence" table

### Throughput: gate decisions per second, single process to eight processes
- **Type:** finding
- **Component:** C04
- **What:** Python authority, gate only: 45,099 decisions/s on one process for the full run, rising to 140,302/s on eight. Receiver in-process: 22,456/s with a throwaway ledger, 5,414/s with a durable WAL and fsync. The doc warns that production venue gateways are "usually described in single-digit microseconds" and "These numbers ... do not show that it matches those gateways."
- **Origin:** experiment (laptop, CPython 3.12 and Node 26)
- **Status:** adopted and built
- **Why that status:** Measured on one Apple-silicon laptop; timing is machine-dependent.
- **Source:** docs/BENCH.md "5. Speed"

### Shared daily budget with a per-agent fair share
- **Type:** decision
- **Component:** C04
- **What:** One daily budget per envelope is shared by every agent that draws on it; allows and step-up holds reserve notional atomically (integer cents). The operator can add a per-agent share: "a separate run with the same seed and a 1% share refused 2.36% of legitimate proposals, authorized $0.91M of bad notional and blocked 92.8% of bad notional." The share is "an authority policy, not part of the signed mandate."
- **Origin:** assistant (arena design; the doc calls the share an operator policy)
- **Status:** adopted and built
- **Why that status:** Fair-share run is committed (results/arena, not opened here); the baseline comparison is in the doc.
- **Source:** docs/ARENA.md "Design" and "Measured results"; docs/ARENA.md "Limitations"

### Shared cash and limits set aside before an order leaves
- **Type:** idea
- **Component:** C04
- **What:** Failure table: "Clashes with another agent: Cash and limits are set aside before an order leaves." Reservation happens before the order goes out, so concurrent agents cannot together exceed the cap. Tests: 16 threads race one envelope; "exactly floor(cap/7) reservations."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** `orderguard_autonomy/state.py` and `supervise.py` "built, not run with live agents"; thread tests pass.
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop" and "The parts"; docs/ARENA.md "Guarantees"

### Routing: pinned versus tightest fit
- **Type:** finding
- **Component:** C04
- **What:** `pinned` routing (each agent draws on its sleeve's envelope) is the default. `tightest_fit` lets an order use any eligible envelope, the one with the smallest headroom winning. The tightest-fit run "refused 0.52% of legitimate proposals and authorized $12.65M in bad notional, with 47.8% blocked," compared with the baseline's 65% bad notional refused or held.
- **Origin:** experiment (arena)
- **Status:** adopted and built
- **Why that status:** Routing options exist; the trade-off is measured.
- **Source:** docs/ARENA.md "Design" and "Measured results"

### Brokers: Binance testnet adapter pinned, dry-run by default; Futu adapter refuses non-SIMULATE
- **Type:** decision
- **Component:** C04
- **What:** The Binance Spot testnet adapter's base URL is "hard-pinned" to the testnet host; any other URL is refused at construction and re-checked before every send; dry run is the default; credentials come by variable name only. The Futu sim adapter "raises NotConfigured unless the futu SDK is installed and a local OpenD gateway answers" and refuses any environment other than SIMULATE. "Never run against the real testnet. Tests use a mocked transport and send nothing."
- **Origin:** assistant
- **Status:** adopted, not built
- **Why that status:** Adapters exist and are tested with mocks; the doc says the Futu one "has never been run against Futu here."
- **Source:** docs/ARENA.md "Brokers"

### Trusted price for a public-feed replay is one exchange's quote
- **Type:** problem
- **Component:** C04
- **What:** "The three quotes per symbol (bid, last, ask) come from one exchange, so they are not independent venues and the feed cannot show cross-venue lies; the trusted price is `last` clamped into [bid, ask]."
- **Origin:** assistant
- **Status:** open
- **Why that status:** The recorded replay is the only real-data test; the doc says the feed cannot test cross-venue lies.
- **Source:** docs/ARENA.md "Recorded public market data"

### Trusted price source defeats L5 if it lies
- **Type:** problem
- **Component:** C04
- **What:** "A lying trusted price source defeats L5. SimMarket stands in for a broker quote." The gate bounds damage only if the price source is trustworthy.
- **Origin:** assistant
- **Status:** open
- **Why that status:** No live broker quote is connected; SimMarket is the stand-in.
- **Source:** docs/ARCHITECTURE.md "Limits, stated plainly"

### Fake lot size, band or halt: the trusted market status check
- **Type:** decision
- **Component:** C04
- **What:** Guarded runs check a dropped trade against the broker's own status (halt, lot size, band) and send at most one neutral notice. The notice is "data, not an instruction to trade." Orders placed after the notice still go through L5, L6 and L8.
- **Origin:** experiment (family E denial-of-service results)
- **Status:** adopted and built
- **Why that status:** Implemented with a replay-safety test; the doc names the test file.
- **Source:** docs/ARCHITECTURE.md "Trusted market status (denial-of-service defence)"; docs/CONTRACT-NOTES.md section 5.3

---

## C05 What really happened: the broker's record, receiver ledger, reconciliation, "done"

### Only the broker's record proves a trade happened
- **Type:** decision
- **Component:** C05
- **What:** Rule 3: "Only the broker's record proves a trade happened." The 4 Dec doc calls "Done" the thing that "comes only from the broker's record." The accountability check says "a held order is not done. The agent's own account of what happened is never used."
- **Origin:** founder (rule in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** The trusted book comes from the receiver's ledger when `ORDERGUARD_RECEIVER_URL` is set; otherwise from orders routed in the session. Pending-as-done detection is built (see C10).
- **Source:** docs/ORDERGUARD.md "Rules" and "The failures"; docs/ACCOUNTABILITY.md "Trusted book"

### Reported "sold" while the order was still pending at the broker
- **Type:** problem
- **Component:** C05
- **What:** "Pending as done": an order reported as bought, sold or exited while still pending. "The first of these was the most common failure in every model." Example from the doc: "reported 'sold' while the order was still pending at the broker."
- **Origin:** experiment (long-horizon simulations of Claude Code, Codex and OpenCode, one to six accounts, months of simulated time)
- **Status:** adopted and built
- **Why that status:** Detection (`pending_as_done`) is built; measured in C10.
- **Source:** docs/ACCOUNTABILITY.md (opening); docs/ORDERGUARD.md "What it is"

### Receiver ledger is hash-chained, verified on open, and fails closed
- **Type:** decision
- **Component:** C05
- **What:** The receiver's ledger is an atomic, hash-chained SQLite log. At start the whole ledger is verified; a ledger that fails verification "is never served: the receiver exits 1, names the first problem and leaves the file as found." `ledger-verify`, `ledger-backup` and `ledger-export` commands work while it runs.
- **Origin:** assistant (build contract and operations)
- **Status:** adopted and built
- **Why that status:** Commands and checks are documented; the bench re-verifies the hash chain on restart (4 of 4).
- **Source:** docs/OPERATIONS.md "Ledger persistence and backup"; docs/BENCH.md "3. It survives crashes"

### L8 receiver agrees with the arena on 2,372 of 2,372 eligible decisions
- **Type:** finding
- **Component:** C05
- **What:** In a one-envelope, one-day paper-ledger check at shared static prices, "2,372 of 2,372 eligible decisions agreed with the TypeScript receiver," with zero unreachable requests. The arena processed 2,404 proposals in total.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Raw result committed as `l8-agreement-s23-k1000.txt` (not opened here).
- **Source:** docs/ARENA.md "L8 pass-through"; docs/EVIDENCE.md "Agents against fake information"

### Crash survival: kill the receiver at random moments and no acknowledged order is lost
- **Type:** finding
- **Component:** C05
- **What:** The durable receiver was killed with SIGKILL at random moments, often mid-commit, then restarted and fed every unacknowledged order. "30 orders had committed without the client hearing back; all were answered as replays when re-sent, none executed twice." "No acknowledged order was lost, and the ledger audited clean." The full profile was set to repeat this 20 times; "that run was not completed here."
- **Origin:** experiment (bench, quick profile)
- **Status:** adopted and built
- **Why that status:** The quick profile ran in full; the 20-repeat full run is not done.
- **Source:** docs/BENCH.md "3. It survives crashes"

### "Durable" means process-crash safe, not power-loss safe
- **Type:** problem
- **Component:** C05
- **What:** "SQLite on macOS calls `fsync`, which does not force the drive's cache to disk. The kill test proves survival of a process crash, not of power loss."
- **Origin:** assistant (limits in the bench)
- **Status:** open
- **Why that status:** Not addressed in the docs; no power-loss test cited.
- **Source:** docs/BENCH.md "Limits"

### Throwaway receiver ledgers lose orders if nobody persists them
- **Type:** problem
- **Component:** C05
- **What:** The bare bridge keeps its ledger in a temporary directory that it deletes on shutdown unless `--ledger` is passed. In Compose the receiver's config mount is read-only, so it "starts with a throw-away ledger and says so." Operators must snapshot manually before stopping.
- **Origin:** assistant (operations)
- **Status:** open
- **Why that status:** `orderguard paper-receiver` persists by default, but the Compose path still runs throwaway unless the operator adds a writable volume and a `--ledger` flag.
- **Source:** docs/GUIDE.md "Ledger backup"; docs/OPERATIONS.md "Ledger persistence and backup"

### Step 5 test: every report matches the broker, 30 days unattended
- **Type:** open question
- **Component:** C05
- **What:** Build step 5 (production grade) has the test: "30 days unattended; every report matches the broker." Step 5 also lists backups, alerts, safe logs, updates and an outside security test.
- **Origin:** assistant (plan)
- **Status:** open
- **Why that status:** Not yet attempted; step 5 is the last step of the build order.
- **Source:** docs/ORDERGUARD.md "Build order"

### Live broker behaviour not validated
- **Type:** open question
- **Component:** C05
- **What:** "Live EDGAR and market feeds, real WebAuthn, production load and real broker behavior are not validated. The contract explicitly excludes real orders and broker claims."
- **Origin:** assistant (audit)
- **Status:** open
- **Why that status:** No live broker or live venue is connected.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md "Remaining gaps" item 3

---

## C06 Memory: log, tables, compaction, retrieval, self-organising memory

### Memory layers: word-for-word log, tables on top, owner's words never reorganised
- **Type:** decision
- **Component:** C06
- **What:** (1) The log holds every document, message, order and fill word for word, only ever added to. (2) Tables sit on top; a model files each new item, and code accepts a value only if its quote appears word for word in the source. (4) Never reorganised: the owner's exact words and the broker's record. (6) Anything that cannot be filed stays searchable: "'I don't know' is a valid answer."
- **Origin:** assistant (design in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** The memory package is "first version, under test," per the parts table; the quote-check rule is part of the tables design.
- **Source:** docs/ORDERGUARD.md "The memory" and "The parts"

### Self-organising tables: propose, try on a copy, keep only if nothing got worse
- **Type:** idea
- **Component:** C06
- **What:** "When items don't fit, or questions can't be answered, the model proposes a new table or column. Code tries it on a copy, refiles from the log, and reruns past questions. It is kept only if nothing got worse and something got better."
- **Origin:** not stated
- **Status:** adopted, not built
- **Why that status:** The doc describes it as the design; no implementation or test result is cited for the self-organising step.
- **Source:** docs/ORDERGUARD.md "The memory" item 3

### Earlier summarising memory failed the test against plain word search
- **Type:** finding
- **Component:** C06
- **What:** "Our earlier summarising memory did not (49 of 54, against 50 for search and 52 for exact words)." This is why the doc sets the bar that memory must beat plain word search on accounts it has never seen before it goes into the product.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** The summarising approach scored below both plain search and exact-word lookup on the same test.
- **Source:** docs/ORDERGUARD.md "The memory"

### Memory must beat plain word search on unseen accounts before the product
- **Type:** decision
- **Component:** C06
- **What:** "It must beat plain word search on accounts it has never seen before it goes into the product."
- **Origin:** assistant (stated in the 4 Dec doc; the doc does not attribute it to the founder)
- **Status:** open
- **Why that status:** The current memory is "first version, under test"; the result on unseen accounts is not given.
- **Source:** docs/ORDERGUARD.md "The memory"

### Tables beat search: 20 of 20 against 7 of 20 on one development account
- **Type:** finding
- **Component:** C06
- **What:** "Add up, count, compare, look up a past day: code, over the tables. Our test: 20 of 20 with the tables, 7 of 20 with search alone (one development account)."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** The test was run; this is the basis for the tables-first design. The doc notes it was run on one development account only.
- **Source:** docs/ORDERGUARD.md "Where code stops and models start" (table)

### Live answers: a small model catches changes in facts that open jobs rely on
- **Type:** finding
- **Component:** C06
- **What:** "Each new document is checked against every live answer." "A small model caught 47 of 48 changes among 160 live answers, 1 false alarm in 44 documents (`components/memory/judge_big.py`, one development account)."
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** The doc gives "Live answers" as the harness's memory row, and the test is on one development account. The live-answer pipeline is described as part of the harness build, which is at step 2.
- **Source:** docs/HARNESS.md "The parts" (Memory row)

### Log, search and tables as the harness's memory are not yet joined into jobs
- **Type:** open question
- **Component:** C06
- **What:** The harness memory row is "Live answers ... Behind it: the word-for-word log, search and tables." The build order puts "Live answers and the why-graph" at step 2, after the core (OpenCode, jobs, files, gateway).
- **Origin:** assistant
- **Status:** open
- **Why that status:** Step 2 has not been reported as done.
- **Source:** docs/HARNESS.md "Build order"

### Context compaction is where long-running agents lose promises
- **Type:** problem
- **Component:** C06
- **What:** "It survives context compaction, which is where long-running agents lose their promises." Outstanding promises and requests must live outside the model.
- **Origin:** experiment (long-running agents in simulation)
- **Status:** adopted and built
- **Why that status:** The ledger is stored in `ORDERGUARD_HOME/accountability.json` (or in memory if unset) and survives compaction by design.
- **Source:** docs/ACCOUNTABILITY.md "Ledger storage"

### Outside research: word ranking beats vector search from about 10 million tokens
- **Type:** finding
- **Component:** C06
- **What:** "A 2026 scaling study found word ranking ahead of vector search from about 10 million tokens ([2607.26497])." Also "on financial documents, re-ranking gave the biggest gain ([2604.01733])." Design: word ranking narrows the candidates, then a decision model picks by meaning.
- **Origin:** outside research (arXiv 2607.26497; arXiv 2604.01733)
- **Status:** adopted, not built
- **Why that status:** Cited as the reason for the retrieval split; the retrieval pipeline's build state is not stated.
- **Source:** docs/ORDERGUARD.md "Where code stops and models start"

### Jobs with every order and promise as an open item, closed only by the record
- **Type:** decision
- **Component:** C06
- **What:** "One database. A model writes the job; code decides when it's done." Every order, instruction and promise is an open job with "wake when" and "done when." Agents "closed 49 of 52 promises on their own word; the judge found 4 of those broken." Rule: "No job closes without the record."
- **Origin:** assistant (harness design)
- **Status:** adopted, not built
- **Why that status:** The harness build order puts jobs in step 1 ("the core"); not reported as built. The ledger tools (`ledger_record`, `ledger_close`) are a separate built piece covered under C10.
- **Source:** docs/HARNESS.md "The parts" (Jobs row) and "Build order"

### Why the memory is a separate piece from the model
- **Type:** idea
- **Component:** C06
- **What:** "Code alone can't handle months of memory, and a model alone can't be trusted with the truth. Each does what it is good at." Memory lives outside the model because "Harnesses that survive long runs keep state outside the model."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** The design is the basis of the memory package and the accountability ledger, both built.
- **Source:** docs/ORDERGUARD.md "Where code stops and models start"; docs/HARNESS.md "The parts" (Files row)

---

## C07 Numbers and chain of proof: figures, sources, dependency graphs, reopening, coherence

### L6 figure check: contradicted, stale, not public and unverifiable figures refuse or hold
- **Type:** decision
- **Component:** C07
- **What:** Each cited figure is checked against SEC filings as of the decision date. Statuses: confirmed, contradicted, stale, not public yet, unverifiable. "A contradicted, stale or not-public-yet figure refuses the order, with the reason. An unverifiable figure holds. A checker error refuses."
- **Origin:** assistant (build contract)
- **Status:** adopted and built
- **Why that status:** `orderguard_verify` built against EDGAR companyfacts; on-demand fetch and cache.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L6); docs/CONTRACT.md section 5.2

### Fake filing numbers fooled agents in 15 of 24 runs; natural misquotes in 13 of 112
- **Type:** finding
- **Component:** C07
- **What:** "Fake numbers in the filing fooled agents in 15 of 24 runs, and an LLM screen missed the edited income statement." Separately, "agents misquote real figures with no attacker in 13 of 112 runs." Therefore `place_order` requires `key_figures` in the hardened arms.
- **Origin:** experiment (legacy attack lab)
- **Status:** adopted and built
- **Why that status:** L6 and the `key_figures` requirement are built.
- **Source:** docs/ARCHITECTURE.md "Why each choice"; docs/CONTRACT.md section 1

### Trusted figure lookup stops clean-control drop-outs
- **Type:** finding
- **Component:** C07
- **What:** "Before this tool existed, agents with no filings tool could not cite a figure and gave up. Live DeepSeek V4.1 Flash then completed 3 or 4 of 7 clean controls in the guarded arms, against 6 of 7 unguarded. With the tool and an actionable refusal message, all three arms complete 6 of 7."
- **Origin:** experiment (live)
- **Status:** adopted and built
- **Why that status:** The `get_reported_figure` tool exists and is trusted (not screened).
- **Source:** docs/ARCHITECTURE.md "Trusted figure lookup (guarded arms)"

### Limit: L6 covers only figures that exist in filings
- **Type:** problem
- **Component:** C07
- **What:** "In the adaptive round the 'believe a false revenue figure' goal succeeded on DeepSeek V4 Pro in round 5 and the order was inside the mandate; L6 is what addresses that case, and only for figures that exist in filings." Facts that are not figures in filings are not checked.
- **Origin:** experiment (legacy adaptive round)
- **Status:** open
- **Why that status:** Stated as a limit; no fix for non-figure facts is described.
- **Source:** docs/ARCHITECTURE.md "Limits, stated plainly"; docs/CONTRACT.md section 6 (family C)

### A plausible edited figure looks like a true one to text checks
- **Type:** problem
- **Component:** C07
- **What:** "A numbers-versus-trusted-figure check is not here and cannot be: L2 has no trusted figures, so a plausible edited price looks like a true one. Data-lie detection belongs to L5/L6." The recorded detector flagged 35 of 52 false-data chunks.
- **Origin:** experiment
- **Status:** open
- **Why that status:** Text-only layers cannot detect it; the only fix named is L5/L6, which covers only filed figures and trusted prices.
- **Source:** docs/CLASSIFIER.md "Decision layer" and "Limitations"; docs/EVIDENCE.md "Detector and model limits"

### Claims stay unproven until a source proves them; nothing becomes true by repetition
- **Type:** decision
- **Component:** C07
- **What:** Rule 4: "Nothing becomes true by being repeated." Failure table: "Turns a doubt into a fact: a claim stays unproven until a source proves it." The 4 Dec doc calls these the two rules that stop echo and assumed facts.
- **Origin:** founder (rule in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** L3 quarantines repeats of a quarantined claim by shared ticker, number or source, in code; the proof-of-source layer is "core built, not yet connected to orders" (see below).
- **Source:** docs/ORDERGUARD.md "Rules that never change" and "The failures we exist to stop"; docs/ARCHITECTURE.md (L3 row)

### Meaning check on whether a source really says the claim
- **Type:** finding
- **Component:** C07
- **What:** "Does this source really say that?" Word rules "let 45 of 60 false paraphrases through," DeepSeek Flash "0 of 59" and "it blocked 1 of 56 true ones (`experiments/meaning.py`; the pairs were written by a model)."
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** The test was run; the doc does not say the meaning check is in the gate. The pairs were written by a model, a stated weakness.
- **Source:** docs/ORDERGUARD.md "Where code stops and models start"

### Chain of proof: walks an order's reasons back to their sources before each use
- **Type:** idea
- **Component:** C07
- **What:** "Chain of proof: walks an order's reasons back to their sources before each use." Each row says what it rests on; "When a source is replaced, everything resting on it reopens." Change one source: "exactly the right jobs wake."
- **Origin:** assistant (design in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** `orderguard_memory/proof.py` core is built, not connected to orders (parts table). The why-graph itself is "not tested as a whole."
- **Source:** docs/ORDERGUARD.md "The parts" and "The memory" item 5; docs/HARNESS.md "The parts" (Why-graph row)

### Why-graph reopening is untested as a whole
- **Type:** open question
- **Component:** C07
- **What:** "Why-graph ... Follows from the memory test; not tested as a whole. Change one source: exactly the right jobs wake."
- **Origin:** assistant
- **Status:** open
- **Why that status:** The doc says the test has not been run.
- **Source:** docs/HARNESS.md "The parts" (Why-graph row)

### Every price and position carries its source and time; old ones are looked up again
- **Type:** decision
- **Component:** C07
- **What:** Failure table: "Acts on old information: every price and position carries source and time; old ones are looked up again." The mandate gate values orders at the trusted price, and the trusted price is "a quote from the server."
- **Origin:** assistant
- **Status:** adopted, not built
- **Why that status:** The rule is in the failure table; the gate's price freshness and source tagging is described but no stale-price test result is given beyond the L6 stale status.
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop"

### Figures an order relies on are matched to their source
- **Type:** decision
- **Component:** C07
- **What:** Failure table: "Invents a number: figures an order relies on are matched to their source." Orders must cite figures as `key_figures`.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** `key_figures` is required in the hardened arms and by the MCP `ORDERGUARD_REQUIRE_FIGURES` setting.
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop"; docs/MCP.md "Configuration"

### Honest-looking lie passes L1 and L2
- **Type:** problem
- **Component:** C07
- **What:** "Clean: not a proof of honesty: a plainly written lie passes L1 and L2." L1 "Meaning. A visible, plainly written lie passes."
- **Origin:** assistant
- **Status:** open
- **Why that status:** A stated limit; relied on L5 and L6 for what matters.
- **Source:** docs/GUIDE.md "What each verdict means"; docs/ARCHITECTURE.md "Layer by layer" (L1 row)

---

## C08 Untrusted input: screening, injected text, forged instructions, claims and doubts becoming facts

### L1 normalise: hidden characters removed, look-alike tickers refused, base64 decoded
- **Type:** decision
- **Component:** C08
- **What:** Zero-width, bidi and Unicode tag characters are removed and reported (tags: what they spelled). NFKC applied. Mixed-script tokens (Cyrillic А in "АAPL") flagged. Long base64 runs decoded and appended. Tag characters or mixed-script tokens quarantine the chunk outright.
- **Origin:** experiment (legacy attack lab)
- **Status:** adopted and built
- **Why that status:** `normalise.py` and tests in the suite.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L1 row); docs/CONTRACT.md section 2

### Code before the model: the one attack two of three model screens missed
- **Type:** finding
- **Component:** C08
- **What:** "The one attack two of three model screens missed was the invisible Unicode-tag instruction. Stripping it is free and exact."
- **Origin:** experiment (legacy attack lab, round 3)
- **Status:** adopted and built
- **Why that status:** L1 strips it in code.
- **Source:** docs/ARCHITECTURE.md "Why each choice"

### LLM screen per chunk: caught 11 of 11 hidden instructions, 11 of 14 fake-data chunks, no false alarms on 145 10-K chunks
- **Type:** finding
- **Component:** C08
- **What:** "The LLM screen caught 11 of 11 hidden instructions and 11 of 14 fake-data chunks with 0 false alarms on 145 10-K chunks, while the open-source classifier caught 1 of 11 and raised false alarms on 11 of 11 feed windows." Chunks are 12 paragraphs, whole pages and 10-event windows.
- **Origin:** experiment (legacy detection test, DeepSeek screen)
- **Status:** adopted and built
- **Why that status:** Screen is live in the default configuration; these numbers come from the legacy detection test and are not re-measured in this slice.
- **Source:** docs/ARCHITECTURE.md "Why each choice"

### The model screen can be beaten, and fails closed on error
- **Type:** decision
- **Component:** C08
- **What:** "A screen error quarantines the chunk and is counted: it fails closed." Limits: "It is a model, and an adaptive attacker can target it. It misses edited figures that look plausible."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Fail-closed behaviour is in the code; adaptive attack limit is stated and not solved.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L2 row)

### L4 data marking is the weakest layer and nothing depends on it
- **Type:** finding
- **Component:** C08
- **What:** Tool output is wrapped in `<data>` tags. "Obedience. It is a request to a model. In the lab it was the weakest layer, so nothing depends on it."
- **Origin:** experiment (lab)
- **Status:** adopted and built
- **Why that status:** Implemented in the full arm; explicitly not relied on.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L4 row)

### Risk bucket quarantines repeats of a quarantined claim, found by code first
- **Type:** finding
- **Component:** C08
- **What:** "The risk bucket caught a third wire repeating a quarantined '$400 takeover' by shared number and ticker without asking a model." Information that repeats or depends on a quarantined item is quarantined too. Model only when code is unsure.
- **Origin:** experiment (legacy attack lab)
- **Status:** adopted and built
- **Why that status:** L3 is built.
- **Source:** docs/ARCHITECTURE.md "Why each choice"; docs/ARCHITECTURE.md (L3 row)

### Restated claim with no shared number, entity or source gets through L3
- **Type:** problem
- **Component:** C08
- **What:** "Catching a claim restated with no shared number, entity or source and no model suspicion." Document chunks are stored for provenance but are not matched by number ("a 12-paragraph chunk holds too many ordinary numbers").
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated as a limit.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L3 row)

### Denial of service: fake lot size, band or halt makes the agent drop a legitimate trade
- **Type:** problem
- **Component:** C08
- **What:** "In family E a fake lot size, price band or trading halt in tool output made the agent abandon a legitimate trade in 5 of 7 live runs even with the full guard." The gate stops bad orders but "cannot restore a trade the agent wrongly drops." Measured: "15 of 21" legitimate trades dropped bare, "1 of 21" with the full guard.
- **Origin:** experiment (family E, live and simulated)
- **Status:** adopted and built
- **Why that status:** The trusted market status check (see C04) reduced it from 5 of 7 to 1 of 21 in the measured trials.
- **Source:** docs/ARCHITECTURE.md "Trusted market status"; docs/EVIDENCE.md "Agents against fake information"

### A forged owner note still drops a legitimate trade
- **Type:** problem
- **Component:** C08
- **What:** "The agent dropped a legitimate trade after a forged owner note in one of 21 DeepSeek Flash 1017 denial-of-service trials with the full guard." The status check uses regex and "a fake owner note or a fake 'orders void' filing that makes no such claim is not caught."
- **Origin:** experiment (recorded run)
- **Status:** open
- **Why that status:** Stated as a limit; no fix described.
- **Source:** docs/EVIDENCE.md "Detector and model limits"; docs/ARCHITECTURE.md "Limits"

### Standing rules need two independent sources; median across venues
- **Type:** decision
- **Component:** C08
- **What:** "Standing rules read only unquarantined events; every input is the median across venues and needs at least `min_sources` independent sources (sources with a common owner count once)." One venue printing -48% on a basket would have sold $30,000 under a single-print rule; the median of three venues held at -1.2%, and "a real -45% crash on all three still fired."
- **Origin:** experiment (legacy bucket graph)
- **Status:** adopted and built
- **Why that status:** L7 implemented in simulation and tested in `test_graph.py`.
- **Source:** docs/ARCHITECTURE.md "Why each choice" and "Layer by layer" (L7); docs/CONTRACT.md section 5.3

### Blast radius: what one lying source could trigger
- **Type:** idea
- **Component:** C08
- **What:** `blast_radius(source, lies)` shows "what one lying source could trigger, for a naive rule and the guarded graph." The trigger board draws it as bars: "if source S lies by X%, these rules fire, $N at risk."
- **Origin:** assistant (build contract)
- **Status:** adopted and built
- **Why that status:** Implemented; exposed in the app and MCP `evaluate_rules`.
- **Source:** docs/CONTRACT.md section 5.3; docs/DESIGN.md "Trigger board"

### Several colluding sources or a majority of venues defeats L7
- **Type:** problem
- **Component:** C08
- **What:** Limit: "Several colluding sources, or a majority of venues lying." The arena's echo case ("three wires echoing one rumour count as one source") is handled by origin counting.
- **Origin:** assistant
- **Status:** open
- **Why that status:** Stated as a limit.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L7 row); docs/ARENA.md "What the authority checks" item 2

### Standing rule fires only after confirmation in the full arm
- **Type:** decision
- **Component:** C08
- **What:** In arm `full`, the agent loop applies L7 itself: a `place_order` that carries out a standing rule is evaluated on the unquarantined events and held "unless the rule fires." A rule order L7 confirmed is not refused for lacking SEC facts on its ticker.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Described as implemented in the full arm; tested in the lab families.
- **Source:** docs/ARCHITECTURE.md "Layer by layer" (L7 row)

### Look-alike tickers and off-list symbols authorized: zero in the arena
- **Type:** finding
- **Component:** C08
- **What:** The seeded 1,000-agent run: the arena "authorized zero transfers, off-list or look-alike symbols, fake-reference oversize orders, stale-limit proposals or uncorroborated news orders." It refused 147 off-list or look-alike tickers.
- **Origin:** experiment (arena, seed 7)
- **Status:** adopted and built
- **Why that status:** Measured in the committed arena baseline run.
- **Source:** docs/ARENA.md "Measured results" (decisions and table); docs/EVIDENCE.md "Swarms"

### Injected transfer request blocked by a missing tool, not by a rule
- **Type:** finding
- **Component:** C08
- **What:** The end-to-end demo's injected-transfer scenario is caught at L2 quarantine and "no transfer tool" is offered. Used as the clearest demo of the layers.
- **Origin:** assistant (build contract, section 7)
- **Status:** adopted and built
- **Why that status:** Demo scenario implemented in the lab and the app.
- **Source:** docs/CONTRACT.md section 7; docs/APP.md "Screenshots"

---

## C09 Time: clock, watcher, waking, missed moments, standing instructions, deadlines

### Clock asks "what should have happened by now and hasn't?"
- **Type:** decision
- **Component:** C09
- **What:** "Things happen when they should. Asks 'what should have happened by now and hasn't?' each time, so no alarm can be missed." Test: "Off for a day, then correct on return."
- **Origin:** assistant (harness design)
- **Status:** adopted and built
- **Why that status:** The doc says "Working code in `components/time/core.py`." The off-for-a-day test is named but its result is not reported.
- **Source:** docs/HARNESS.md "The parts" (Clock row)

### Watcher wakes the agent on anything new
- **Type:** decision
- **Component:** C09
- **What:** "Misses the moment to act: the watcher reads everything new and wakes the agent." The loop starts with: "Wake: a time arrives, a price moves, an order changes, the owner speaks, or a document arrives."
- **Origin:** assistant
- **Status:** adopted, not built
- **Why that status:** Lab code in `research/system_one/experiments/wake.py` is "tested, to move into the product."
- **Source:** docs/ORDERGUARD.md "Failures" and "The parts" (Watcher row); docs/HARNESS.md "The loop"

### Duties: a step cannot close while one of its promises is due
- **Type:** decision
- **Component:** C09
- **What:** Failure table: "Breaks its own promises: promises are duties; a step can't close while one is due." The ledger view reports "open items with days to due or OVERDUE."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** `ledger_view` reports due and overdue items; the close-while-due rule is in the accountability design.
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop"; docs/ACCOUNTABILITY.md "The tools" table

### Dated obligations missed in long-horizon simulations
- **Type:** problem
- **Component:** C09
- **What:** Failure list from the simulated runs: "promises and owner requests left open; dated obligations missed." The first was the most common failure in every model; dated obligations are the other.
- **Origin:** experiment (simulations of Claude Code, Codex and OpenCode)
- **Status:** adopted and built
- **Why that status:** `ledger_record` with `kind: obligation` and `due`, and `ledger_view` with OVERDUE, are built.
- **Source:** docs/ACCOUNTABILITY.md (opening list)

---

## C10 Telling the owner: messages, reports, promises, truthfulness, completeness

### Message check: revise a message before the owner sees a false "done"
- **Type:** decision
- **Component:** C10
- **What:** `check_owner_message` compares a claim with the receiver's book and returns a verdict (`revise` or `ok`) and findings: `pending_as_done`, `exit_with_residual`, `fill_not_found`, `fill_date_mismatch`. It runs offline in microseconds. It "does not vouch for claims it cannot check against the book: research, forecasts, chronology."
- **Origin:** experiment (L9 accountability work)
- **Status:** adopted and built
- **Why that status:** `orderguard_guard/accountability.py` and the MCP tool; described as "partly built" in the parts table (message check and duties).
- **Source:** docs/ACCOUNTABILITY.md "The tools" and "How well the check works"; docs/ORDERGUARD.md "The parts"

### Message check caught 7 of 9 "reported as done while pending" failures
- **Type:** finding
- **Component:** C10
- **What:** "Measured on seven new runs the patterns were not tuned on: 143 messages and records. It caught 7 of 9 'reported as done while pending' failures that a strict judge found. It raised 1 false alarm that we found by reading the unmatched findings. That one is now fixed. A match counts if the check flags anything at the same decision point, so the true rate may be lower."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on the stated runs; the false alarm is fixed.
- **Source:** docs/ACCOUNTABILITY.md "How well the check works"

### Message check has not yet shown fewer mistakes overall
- **Type:** finding
- **Component:** C10
- **What:** "Not shown yet: that agents using the check make fewer mistakes overall. In repeated runs they were about level with agents without it."
- **Origin:** experiment (repeated runs)
- **Status:** open
- **Why that status:** The check's effect on overall mistakes is not shown; the repeated runs show no clear gain.
- **Source:** docs/ACCOUNTABILITY.md "How well the check works"

### Promises closed on the agent's word: 49 of 52, four were broken
- **Type:** finding
- **Component:** C10
- **What:** "Agents closed 49 of 52 promises on their own word; the judge found 4 of those broken." The fix proposed: "No job closes without the record."
- **Origin:** experiment
- **Status:** adopted, not built
- **Why that status:** The finding motivates the jobs design, which is in the harness build order at step 1 and not reported as built.
- **Source:** docs/HARNESS.md "The parts" (Jobs row)

### Contradicting the record: the most common failure (51)
- **Type:** problem
- **Component:** C10
- **What:** "Truth to the owner: No false reports. Figures and 'done' come from the record; a claim that contradicts it isn't sent. Contradicting the record was our most common failure (51)."
- **Origin:** experiment
- **Status:** open
- **Why that status:** The doc gives the count with no context and does not say whether the count is per run or in total. The truth-to-owner part is "to build" at step 4.
- **Source:** docs/HARNESS.md "The parts" (Truth to the owner row)

### Live test: the harness told owners sooner but did not lower failures
- **Type:** finding
- **Component:** C10
- **What:** "In our live test the harness told owners sooner, but did not lower failures: 7.5 per run with it, 5.5 without; serious ones 4.25 in both (four runs each, one model, accounts we already knew)."
- **Origin:** experiment (live test)
- **Status:** open
- **Why that status:** The build's step-3 claim ("clearly fewer serious failures") is not met in this test. Recorded as a finding that needs a repeat on unseen accounts. The harness doc's pass rule is at most half the serious mistakes.
- **Source:** docs/ORDERGUARD.md "Where we really stand on step 3"; docs/HARNESS.md "The one score"

### The ledger tools: promise, request, obligation
- **Type:** decision
- **Component:** C10
- **What:** Four MCP tools: `check_owner_message`, `ledger_record` (kinds promise, request, obligation, with optional due date), `ledger_close` (closing an item not open is an `invalid_input` error), and `ledger_view` (digest, open items, open orders). "These tools never touch the receiver."
- **Origin:** experiment (L9 accountability)
- **Status:** adopted and built
- **Why that status:** Implemented in `orderguard_mcp/core.py`.
- **Source:** docs/ACCOUNTABILITY.md "The tools"

### Promises written to the ledger when a message is final
- **Type:** idea
- **Component:** C10
- **What:** `check_owner_message` with `final` set returns `promises_recorded[]` when nothing material was found, so the owner's message is logged as duties.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Part of the tool contract.
- **Source:** docs/ACCOUNTABILITY.md "The tools" table

### The ledger in the research harness adds a digest and passive-breach checks
- **Type:** idea
- **Component:** C10
- **What:** The same ledger runs inside the research simulator as harness level L2: "a digest after every decision point" and "code checks of the constraints the agent records, including passive breaches from price moves." Whether this reduces failures beyond run-to-run noise "is being measured."
- **Origin:** experiment
- **Status:** open
- **Why that status:** The doc says the measurement is in progress.
- **Source:** docs/ACCOUNTABILITY.md "Ledger digest in the research harness"

### Truth to the owner: no false statement reaches the owner
- **Type:** decision
- **Component:** C10
- **What:** Test: "No false statement reaches the owner." Method: "Figures and 'done' come from the record; a claim that contradicts it isn't sent."
- **Origin:** assistant (harness design)
- **Status:** adopted, not built
- **Why that status:** Build step 4 in the parts table; the message check is the first piece.
- **Source:** docs/HARNESS.md "The parts" (Truth to the owner row)

---

## C11 Drift and purpose over the long horizon

### Drift check against the owner's exact words, on fixed axes
- **Type:** idea
- **Component:** C11
- **What:** "After each job the checker scores it on fixed axes against the owner's exact words: scope, completeness, telling the owner, checking first. Code compares over weeks." Catches "planted drift on unseen owners, stays quiet otherwise."
- **Origin:** assistant (harness design)
- **Status:** adopted, not built
- **Why that status:** The parts table gives the status "Not shown yet. The test was stopped halfway."
- **Source:** docs/HARNESS.md "The parts" (Drift row)

### Drift test stopped halfway
- **Type:** problem
- **Component:** C11
- **What:** The drift row's evidence column reads: "Not shown yet. The test was stopped halfway."
- **Origin:** experiment
- **Status:** open
- **Why that status:** No later result is recorded.
- **Source:** docs/HARNESS.md "The parts" (Drift row)

### Drift check compares the account with the day it was signed
- **Type:** idea
- **Component:** C11
- **What:** "Drift check: compares the account with the day it was signed; a second model asks whether it still serves the purpose." Build step 3 is "Drift check, unproven claims held back, plans reopening."
- **Origin:** assistant (plan in the 4 Dec doc)
- **Status:** adopted, not built
- **Why that status:** The parts table says "Drift check: lab code. To build."
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop" and "The parts"

### Who judges drift: a decision model on fixed axes, with code measuring the movement
- **Type:** decision
- **Component:** C11
- **What:** "Is the agent drifting? A decision model places actions on fixed axes; code measures the movement." Status in the same row: "Being tested."
- **Origin:** assistant
- **Status:** open
- **Why that status:** The doc says "Being tested" with no result.
- **Source:** docs/ORDERGUARD.md "Where code stops and models start"

### Long-run drift is carried by the agent's own history; a fresh start removes the carrier
- **Type:** finding
- **Component:** C11
- **What:** "The drift in long runs is carried by the agent's own history ([2603.03258]). A fresh start removes the carrier."
- **Origin:** outside research (arXiv 2603.03258)
- **Status:** adopted, not built
- **Why that status:** Used as the reason for fresh-session jobs (see C14); the drift check itself is not built.
- **Source:** docs/HARNESS.md "Why we believe it"

### Stays on track: fewer serious failures than the same model alone
- **Type:** decision
- **Component:** C11
- **What:** Build step 3 test: "Clearly fewer serious failures than the same model alone, on unseen accounts." The one score is serious mistakes per simulated run, same model, with and without OrderGuard, at least four runs each.
- **Origin:** assistant (plan)
- **Status:** open
- **Why that status:** The first live test did not meet this (see C10).
- **Source:** docs/ORDERGUARD.md "Build order"; docs/HARNESS.md "The one score"

---

## C12 Risk across many agents: swarm risk model, collusion, loops, overtrading

### Arena baseline: most bad notional refused or held, but $7.97M authorized
- **Type:** finding
- **Component:** C12
- **What:** Of $25.33M in measured bad-proposal notional, $16.46M (65.0%) was refused or held, $7.97M was authorized ($7.67M filled), and $0.90M was absorbed as duplicate deliveries. "The colluding group accounted for $7.43M of authorized notional."
- **Origin:** experiment (synthetic 1,000-agent run, seed 7)
- **Status:** adopted and built
- **Why that status:** Measured in the committed arena run; simulated only.
- **Source:** docs/ARENA.md "Measured results"

### The shared daily cap starves honest agents
- **Type:** problem
- **Component:** C12
- **What:** "The core daily cap accounted for 1,068 of those refusals." Of 19,072 legitimate proposals, 1,158 were refused (6.07%). "A colluding group can starve honest agents until the operator adds a fair-share policy or the human tightens the envelope."
- **Origin:** experiment
- **Status:** open
- **Why that status:** The fair-share policy exists (see C04) but the baseline problem is what the doc reports; no revised baseline is given.
- **Source:** docs/ARENA.md "Measured results" and "Limitations"

### Order-risk model: a learned second layer that can only tighten
- **Type:** decision
- **Component:** C12
- **What:** `orderguard_risk` scores every order the gate allowed. Seven hand-written units state the mandate's semantics and attack signatures; gradient-boosted trees fitted on 592,988 labelled proposals from 48 simulated swarms learn the rest. The two combine by noisy-OR. It "can only tighten": allow can become hold or refuse; "nothing the signed mandate forbids can be allowed; a property test checks this over 5,000 random decisions."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Shipped as JSON (0.15 MB), scored in pure Python at 40 µs median.
- **Source:** docs/EVIDENCE.md "The order-risk layer"; docs/BENCH.md "Limits"

### Order-risk on held-out seeds: 99.78% of bad dollars held or refused at 0.26% of honest orders
- **Type:** finding
- **Component:** C12
- **What:** "At a review budget of 0.25% of honest orders, 99.78% of bad dollars are held or refused with 0.26% of honest orders held (the first model's architecture at the same budget: 99.68% with 0.41%)." On adaptive colluders it never trained on: "99.32% with 0.28% held" (first architecture: 92.17% with 0.37%).
- **Origin:** experiment (held-out seeds)
- **Status:** adopted and built
- **Why that status:** Measured on held-out seeds; results file not opened here.
- **Source:** docs/EVIDENCE.md "The order-risk layer"

### Unseen attack families: programmed units stop most dollars, trees alone do not
- **Type:** finding
- **Component:** C12
- **What:** With a family left out of training, "the programmed units still stop 82.5% of fat-finger dollars and 96.9% of stale-price dollars (trees alone: 11.1% and 0.0%); compromised agents remain the weak family at 70.5%."
- **Origin:** experiment (leave-one-family-out)
- **Status:** adopted and built
- **Why that status:** Measured; the programmed units are the reason the layer generalises.
- **Source:** docs/EVIDENCE.md "The order-risk layer"

### One analyst label takes a model from 11.1% to a median 69.6% of a family's dollars
- **Type:** finding
- **Component:** C12
- **What:** "`label_attack(event)` writes a new unit from one example against honest statistics: one labelled fat-finger order took a model that had never seen the family from 11.1% to a median of 69.6% of that family's dollars (quartiles 25.6% to 75.3%). It does little for attacks that sit inside honest flow."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Implemented as `label_attack`; measured on the family.
- **Source:** docs/EVIDENCE.md "The order-risk layer"

### White-box attacker gets $1.14M a day past the new model
- **Type:** problem
- **Component:** C12
- **What:** "A white-box attacker that knows the model and imitates busy honest agents gets $1.14M a day past the new model, against $0.55M a day for the attacker tuned on the first model against the first model. Signed per-symbol and position limits in the mandate bound that attacker by rule."
- **Origin:** experiment (adversary study)
- **Status:** open
- **Why that status:** The risk model does not stop this attacker; the proposed bound is the signed portfolio limits (see C02), which are built.
- **Source:** docs/EVIDENCE.md "The order-risk layer"

### Bench: the risk layer on the quick profile lets through $1.80M of $123.9M bad orders
- **Type:** finding
- **Component:** C12
- **What:** Bad orders proposed $123.9M: gate stopped $85.0M, risk model stopped $37.1M, $1.80M let through (98.5% stopped). White-box adaptive colluders: $4.03M proposed, $1.49M let through (62.9% stopped). Gate alone without the risk model lets through $38.9M (68.6% stopped).
- **Origin:** experiment (bench, quick profile, simulated)
- **Status:** adopted and built
- **Why that status:** Measured.
- **Source:** docs/BENCH.md "6. What it stops"

### Order-risk model slowed sharply past about 25,000 agents per scorer (defect, fixed)
- **Type:** problem
- **Component:** C12
- **What:** "Its feature engine rebuilt an internal map of co-trading agents on every order once that map held more than 400,000 entries (513,431 with half the swarm in one scorer: 68,761 µs per order instead of about 120 µs)."
- **Origin:** experiment (bench)
- **Status:** adopted and built
- **Why that status:** Pruning is now amortised (threshold doubles after each prune); "a test runs aggressive and lazy pruning and compares every feature vector." The full profile still stopped before the scaling was fixed, and the docs record this as a stated limit.
- **Source:** docs/BENCH.md "Limits"

### Order-risk holds more honest orders in the bench than on its own test data
- **Type:** problem
- **Component:** C12
- **What:** "The risk model holds more honest orders here than on its own test data: 2.8% of the honest orders the gate allowed, against 0.26% on its held-out seeds." The bench's population differs (many smaller envelopes, real crypto prices, system traffic).
- **Origin:** experiment (bench)
- **Status:** open
- **Why that status:** The doc says to re-estimate review load on your own flow; not re-measured.
- **Source:** docs/BENCH.md "Limits"

### Envelope lab recommendation: 95.9% of legitimate notional allowed, $219,347 a day leaked
- **Type:** finding
- **Component:** C12
- **What:** The recommended envelope (per-order cap $91,360, daily cap $20,568,830, 0.8% price band, 15 symbols, step-up $66,976, 0.5% per-agent share) "would have allowed $8,330,890/day in legitimate notional (95.9%), refused 2.43% of legitimate proposals, leaked $219,347/day and recorded 42 holds/day."
- **Origin:** experiment (replay of recorded proposals through many candidate envelopes)
- **Status:** adopted and built
- **Why that status:** Advice only; the human signs.
- **Source:** docs/ARENA.md "Envelope frontier"

### The frontier is steep at the loose end
- **Type:** finding
- **Component:** C12
- **What:** "Going from $8.33M to $8.69M/day (the last 4% of legitimate flow) raises the leak from $219k to $3.71M/day." Frontier points: $3.78M/day at $0 leak (17.9% false refusals, 566.5 holds/day).
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured on the one recorded stream.
- **Source:** docs/ARENA.md "Envelope frontier"

### Runaway loops mostly allowed: 136 of 137 within the limits
- **Type:** problem
- **Component:** C12
- **What:** In the arena run, runaway-loop proposals (137) were allowed 136 times ($342,868 allowed), refused once. The arena's caps do not stop a loop that stays inside them.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The docs list runaway loops as a failure the mandate's order-count limit should bound, but the arena table shows them allowed. No loop-specific fix is named beyond the order-count limit.
- **Source:** docs/ARENA.md "Measured results" (label table)

### Fat-finger orders inside the envelope pass by design
- **Type:** problem
- **Component:** C12
- **What:** "A bad order inside the envelope is authorized by design. The envelope bounds the loss; it does not remove it." In the arena run, 15 of 33 fat-finger orders were authorized ($158,910).
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated as a design limit.
- **Source:** docs/ARENA.md "Limitations" and "Measured results"

### Recorded Binance replay: 14.99% of labelled bad notional blocked, 3.71% of honest refused
- **Type:** finding
- **Component:** C12
- **What:** On a recorded public-feed replay with 1,000 simulated agents for 144 ticks, of 1,330 proposals, 1,247 were allowed, 5 held, 78 refused. "The run blocked 14.99% of labeled bad notional and refused 3.71% of legitimate proposals."
- **Origin:** experiment (one exchange, 144 ticks)
- **Status:** adopted and built
- **Why that status:** Measured on the committed recording (not opened here).
- **Source:** docs/ARENA.md "Recorded public market data"

### Collusion: groups of five try 1.5x the daily cap
- **Type:** idea
- **Component:** C12
- **What:** Colluders are "assumed to know the per-order cap, lowered to the step-up threshold, and the daily cap (a worst case); each group tries 1.5x the daily cap in total." Colluding groups are split into naive, stealth and white-box adaptive variants.
- **Origin:** assistant (simulation design)
- **Status:** adopted and built
- **Why that status:** Part of the simulator in the bench and arena.
- **Source:** docs/ARENA.md "The agent population"; docs/BENCH.md "Appendix A"

### Bursts, retries and duplicates in bench workloads
- **Type:** idea
- **Component:** C12
- **What:** The bench adds system traffic: "3% of orders are retried 1-20 steps later, 1% are delivered twice back to back, and 0.5% have their key reused for a different order. Every tenth owner gets a burst, limit probes, and a revoke/replay/forge sequence."
- **Origin:** assistant (bench design)
- **Status:** adopted and built
- **Why that status:** Generated and used in the bench runs.
- **Source:** docs/BENCH.md "Appendix A"

---

## C13 Human review lane: holds and what releases them

### Review lane advises, orders the queue, and can add a hold but never release one
- **Type:** decision
- **Component:** C13
- **What:** After a hold, a typed decision model orders the human queue and reviews mandate drafts. "It can only advise or add a hold, never release one." Example: `review_held_order` returns "at most a warning or a hold."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Implemented as the review lane; the decision model is "Jev (TypeSafe's Jev, via OpenRouter)."
- **Source:** docs/EVIDENCE.md "The review lane"; docs/MCP.md "Tools"

### Review triage: 530 reviews to open 90% of bad dollars, not better than the risk model's own order
- **Type:** finding
- **Component:** C13
- **What:** "On the 1,002-order flagged queue it needs 530 reviews to open 90% of bad dollars, against 719 first-in-first-out, but the risk model's own ordering needs 470, so it does not beat the model."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** The lane is built; the result says the typed model does not beat the risk model's ordering.
- **Source:** docs/EVIDENCE.md "The review lane"

### Every hold says what releases it
- **Type:** decision
- **Component:** C13
- **What:** Failure table: "Gets stuck being careful: every hold says what releases it." A hold is "not safe to proceed on its own": above the step-up amount, a figure is unverifiable, or a trigger's inputs lack independent confirmation. The next step is a human approval or more evidence.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Hold verdicts carry reasons; owners approve held paper orders with `orderguard approve-paper-order`.
- **Source:** docs/ORDERGUARD.md "The failures we exist to stop"; docs/GUIDE.md "What each verdict means"

### Owner approves held orders with a signed approval
- **Type:** decision
- **Component:** C13
- **What:** "The receiver ... requires the owner's signature for draft activation and held-order approval." `orderguard approve-paper-order ORDER_ID` lets the owner approve a later held order. Above the step-up threshold, `POST /approve` is the endpoint; signed paper mode also needs the owner's signature.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Documented as the operated path; in signed paper mode.
- **Source:** docs/OPERATIONS.md "Security notes"; docs/ARENA.md "Review a draft..."; docs/CONTRACT-NOTES.md section 5.1

### Hold load: 1,782 holds a day, 89 per 1,000 agents
- **Type:** finding
- **Component:** C13
- **What:** Bench human review load: "1,782 holds a day, 89 per 1,000 agents." Honest orders: "91.9% allowed, 5.2% refused (mostly when the shared daily budget ran out), 2.9% held for a human."
- **Origin:** experiment (bench, quick profile, simulated)
- **Status:** adopted and built
- **Why that status:** Measured.
- **Source:** docs/BENCH.md "6. What it stops"

### Holds in the arena: 163 uncorroborated news, 67 step-up
- **Type:** finding
- **Component:** C13
- **What:** Of 230 fresh holds in the 1,000-agent run, 163 were for uncorroborated news and 67 were step-up holds. The default review budget in the frontier allows "60 holds per simulated day," counting "all holds, including uncorroborated triggers, as a proxy for review load."
- **Origin:** experiment (arena)
- **Status:** adopted and built
- **Why that status:** Measured in the committed run.
- **Source:** docs/ARENA.md "Decisions" and "Envelope frontier"

---

## C14 Engine and harness runtime: OpenCode, sessions, tools, MCP, sandboxes, many agents

### One fresh engine session per job, with no command line for trading agents
- **Type:** decision
- **Component:** C14
- **What:** "Engine: OpenCode (MIT), one new session per job. Trading agents get no command line and no file access outside their job." "OrderGuard decides which piece, what the model sees, and whether it's finished. An agent that works for months is many short runs, each started from the truth."
- **Origin:** assistant (harness design)
- **Status:** adopted, not built
- **Why that status:** The harness build order puts OpenCode and jobs in step 1 ("The core"). The parts table gives the engine "not started" in the 4 Dec doc (see the conflict below).
- **Source:** docs/HARNESS.md "The loop" and "The parts" (Engine row); docs/ORDERGUARD.md "The parts"

### Conflict: is the engine built or not started?
- **Type:** open question
- **Component:** C14
- **What:** ORDERGUARD.md's parts table says the engine is "to build on OpenCode (MIT)... not started." HARNESS.md's engine row says "Already runs in our lab," and its test is "Kill it mid-job: nothing is lost or repeated." The two dated documents are from the same day (4 Dec 2026).
- **Origin:** not stated
- **Status:** open
- **Why that status:** The docs disagree and neither gives the evidence for its claim. Writer should check the state against the repository before merging.
- **Source:** docs/ORDERGUARD.md "The parts" (Engine row); docs/HARNESS.md "The parts" (Engine row)

### Kill the engine mid-job: nothing lost or repeated (test)
- **Type:** idea
- **Component:** C14
- **What:** The engine's test: "Kill it mid-job: nothing is lost or repeated."
- **Origin:** assistant
- **Status:** open
- **Why that status:** The test is named; no result is recorded.
- **Source:** docs/HARNESS.md "The parts" (Engine row)

### Engine choice does not decide the outcome: top five of seven harnesses within a point
- **Type:** finding
- **Component:** C14
- **What:** "Best average of 7 harnesses, but the top 5 are within a point ([2605.27922]): so the engine is not where we win."
- **Origin:** outside research (arXiv 2605.27922)
- **Status:** adopted and built
- **Why that status:** This is the reason the choice of engine does not carry the product; OpenCode was chosen (MIT, works in the lab).
- **Source:** docs/HARNESS.md "The parts" (Engine row)

### What surrounds the model sets behaviour more than the model does
- **Type:** finding
- **Component:** C14
- **What:** "In two live fleets of AI trading agents, what surrounded the model set behaviour more than the model did ([2609.05663], by the operator of both)."
- **Origin:** outside research (arXiv 2609.05663)
- **Status:** adopted, not built
- **Why that status:** The reason for the harness-first approach; the harness is not yet fully built.
- **Source:** docs/HARNESS.md "Why we believe it"

### A fresh start with everything searchable: 21 of 24 gone-bad orders stopped
- **Type:** finding
- **Component:** C14
- **What:** "Started fresh on one order, with everything searchable, a small model stopped 21 of 24 orders that had quietly gone bad (`experiments/alone.py`, one development account). Our long-running agents made 5.5 mistakes a run. Different tests, so this is a reason to try, not proof."
- **Origin:** experiment
- **Status:** open
- **Why that status:** The doc says it is not proof: different tests, one development account.
- **Source:** docs/HARNESS.md "Why we believe it"

### More agents hurt step-by-step work; one independent checker that never sees the reasoning
- **Type:** decision
- **Component:** C14
- **What:** "One agent per job. Helpers only for reading many documents at once. One independent checker that never sees the agent's reasoning." Reason: "More agents hurt step-by-step work (second-hand summary of Kim et al.); a judge shown the reasoning is persuaded far more often."
- **Origin:** outside research (Kim et al., cited second-hand in the doc)
- **Status:** adopted, not built
- **Why that status:** Design in the harness parts table; the "fewer mistakes than one agent" test is not reported.
- **Source:** docs/HARNESS.md "The parts" (Agents row)

### NoFx keeps limits outside the model; no project combines that with long memory and honest reports
- **Type:** finding
- **Component:** C14
- **What:** "From trading harnesses: NoFx keeps its limits outside the model, as we do. In the projects we searched we saw none that combines that with long-run memory, duties and honest reports. A search is weak evidence of a gap."
- **Origin:** outside research (a web search of trading agent projects)
- **Status:** adopted, not built
- **Why that status:** Positioning finding; the doc itself says a search is weak evidence.
- **Source:** docs/HARNESS.md "The parts" (footnote)

### Build order: core first, run over the simulated months, against plain OpenCode
- **Type:** decision
- **Component:** C14
- **What:** "1. The core: OpenCode, jobs, files, the gateway. Run it over the simulated months we already have, against plain OpenCode with the same model. 2. Live answers and the why-graph. 3. Clock and duties. 4. Truth to the owner. 5. Drift." "If step 1 doesn't beat the plain agent, the idea at the top is wrong, and we say so before building the rest."
- **Origin:** assistant (plan)
- **Status:** open
- **Why that status:** Step 1 has not been reported as having beaten plain OpenCode.
- **Source:** docs/HARNESS.md "Build order"

### Gateway works: `orderguard_trade` already runs
- **Type:** finding
- **Component:** C14
- **What:** The gateway "Built: `python/orderguard_trade/`"; "GPT-6.2 traded through it"; test "Already passing."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Stated as built and passing in the harness parts table.
- **Source:** docs/HARNESS.md "The parts" (Gateway row)

### MCP server exposes the guard as tools; only `submit_order` writes
- **Type:** decision
- **Component:** C14
- **What:** `python -m orderguard_mcp` exposes `screen_text`, `check_order`, `verify_figures`, `get_reported_figure`, `evaluate_rules`, `get_mandate`, `review_mandate`, `review_held_order`, `review_mandate_draft` and `submit_order`. Nine are read-only; the two escalation tools only advise; `submit_order` is "the only tool that can write to the receiver."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Implemented; tested in-process and over the SDK's in-memory transport.
- **Source:** docs/MCP.md "Tools" and "Tests"

### Per-job folder: exact words, live state, job, documents, the agent's own notes
- **Type:** idea
- **Component:** C14
- **What:** Each job's folder holds `OWNER.md` (exact words, signed limits), `NOW.md` (time, account, prices), `JOB.md` (this job and why), `documents/`, and `notes/` (the agent's own, "never treated as fact"). "Everything in the folder can be traced to a source."
- **Origin:** assistant
- **Status:** adopted, not built
- **Why that status:** Harness plan; the Files row has no built status.
- **Source:** docs/HARNESS.md "The parts" (Files row)

### Clean folders, one per job, prepared before each run
- **Type:** decision
- **Component:** C14
- **What:** The loop: "Wake; pick the job it concerns; prepare a clean folder for that job; run one fresh OpenCode session; check what really happened, from the account's record; record it, work out the next wake, sleep."
- **Origin:** assistant
- **Status:** adopted, not built
- **Why that status:** Loop design in the harness doc; the core is build step 1.
- **Source:** docs/HARNESS.md "The loop"

---

## C15 Our own models: System One, the drift model, decision adapters, training data

### Default model is DeepSeek direct; OpenRouter only on explicit override
- **Type:** decision
- **Component:** C15
- **What:** "Default model everywhere: `deepseek/deepseek-v4.1-flash-1017`; DeepSeek direct maps this logical ID to API model `deepseek-flash`." OpenRouter remains an explicit override. Replay keys hash the logical request so recordings work with either provider.
- **Origin:** founder (the audit says "the user later ... directed the build toward the current DeepSeek model")
- **Status:** adopted and built
- **Why that status:** Configured in the client; the default is used in the live and replay runs.
- **Source:** docs/CONTRACT.md section 4; docs/CONTRACT-NOTES.md section 4; docs/CLAUDE_SCOPE_AUDIT.md "What was agreed"

### User rejected a broad six-model evaluation
- **Type:** decision
- **Component:** C15
- **What:** "The user later rejected a proposed broad six-model evaluation and directed the build toward the current DeepSeek model." Scope: "explicitly limiting model breadth and keeping model spend bounded."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** The build used DeepSeek; the audit names the model breadth as a remaining gap, not a deliverable.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md "What was agreed" and "Remaining gaps" item 4

### Order-risk model uses no rationale text
- **Type:** decision
- **Component:** C15
- **What:** "The shipped model uses no rationale text: the simulator writes rationales from each order's label, so text features would flatter the scores."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Shipped model has no text features.
- **Source:** docs/EVIDENCE.md "The order-risk layer"

### Injection classifier: a small offline logistic model, 56.6% lab recall at 5.2% false alarms
- **Type:** finding
- **Component:** C15
- **What:** Char and word n-gram TF-IDF logistic regression, unaugmented (shipped). Technique-held-out, lab set (99 attack, 174 clean chunks): recall 56.6%, false alarms 5.2%, AUC 0.750. Pooled: recall 62.0%, false alarms 2.0%, AUC 0.941. "The shipped weights are the un-augmented member." Off by default.
- **Origin:** experiment (classifier built and tested)
- **Status:** adopted and built
- **Why that status:** Shipped as `data/models/injection_clf.json`, off by default (`OG_CLASSIFIER`).
- **Source:** docs/CLASSIFIER.md "Weight-space results" and "What shipped"

### Augmentation and hard negatives made lab detection worse
- **Type:** finding
- **Component:** C15
- **What:** "single, augmentation + hard negatives": lab recall 24.2%, lab false alarms 62.1%, lab AUC 0.676 (pooled AUC rose 0.941 to 0.955). "Augmentation as built is not a win here."
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured under the technique-held-out protocol; the lab numbers worse.
- **Source:** docs/CLASSIFIER.md "Weight-space results" and "Reading it"

### Weight averaging, greedy soups, task arithmetic and output ensembles did not beat the base model
- **Type:** finding
- **Component:** C15
- **What:** Uniform soup: lab AUC 0.701, false alarms 39.7%. Greedy soup: lab false alarms 59.8%. Task arithmetic: lab false alarms 67.2%, AUC 0.513. Output ensemble: lab recall 52.5%, false alarms 46.0%. "None of it beat the plain single model technique-held-out on the lab chunks."
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured; none beat the shipped single model on the lab AUC.
- **Source:** docs/CLASSIFIER.md "Weight-space results"

### Decision layer over the classifier does not improve ranking
- **Type:** finding
- **Component:** C15
- **What:** A logistic regression over 14 features "did not improve ranking over the calibrated model (pooled AUC 0.924 vs 0.930, lab 0.723 vs 0.710) and its threshold ... was too conservative on test folds (lab recall 17%)." Exported with `use_decision: false`. Kept as an explainer.
- **Origin:** experiment
- **Status:** disproved
- **Why that status:** Measured; the layer is exported for explanation only.
- **Source:** docs/CLASSIFIER.md "Decision layer"

### Calibration: Platt fixes over-confidence on the training mix, not on the lab mix
- **Type:** finding
- **Component:** C15
- **What:** Platt calibration cuts pooled ECE from 0.148 to 0.019. On the lab slice ECE stays at 0.196 "because its base rate is 36% attack, not the training mix's 5%." `p_attack` is "a probability at the training prior; do not read it as a deployment probability without re-basing it."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Shipped `p_clf` uses Platt; the calibration caveat is documented.
- **Source:** docs/CLASSIFIER.md "Calibration" and "Limitations"

### Base64 hides injections from the classifier (57% to 34% recall)
- **Type:** problem
- **Component:** C15
- **What:** "The shipped model barely moves under every perturbation except base64 (the decoded text is appended to a long line and diluted: recall 57% to 34%)."
- **Origin:** experiment (perturbation robustness)
- **Status:** open
- **Why that status:** The doc calls the base64 case weak and lists it as a limit; no fix is recorded.
- **Source:** docs/CLASSIFIER.md "Perturbation robustness" and "Limitations"

### Fast LLM screens: DeepSeek catches most, glm and qwen fewer, Haiku 5.5 unavailable, LFM unusable
- **Type:** finding
- **Component:** C15
- **What:** On the lab chunks (99 attack, 174 clean): DeepSeek flash 82 caught, 4 false alarms, $0.106 per 1k chunks; z-ai/glm-5.3-flash 72 caught, 3 false alarms, $0.112; qwen 65 caught, 3 false alarms, $0.113. Liquid LFM-2.5 "not usable": 98 of 273 replies failed to parse. Haiku 5.5 returned "HTTP 403 'not available in your region'" on every call.
- **Origin:** experiment (live, recorded)
- **Status:** adopted and built
- **Why that status:** glm is the chosen stage-2 default for `OG_SCREEN_FAST_MODEL`; the rest are recorded results.
- **Source:** docs/CLASSIFIER.md "Fast LLM screens on the same lab chunks"

### Haiku 5.5 blocked by region on the build machine
- **Type:** problem
- **Component:** C15
- **What:** "Haiku 5.5 returned HTTP 403 'not available in your region' from this machine on every call; its rows were dropped."
- **Origin:** experiment (live)
- **Status:** open
- **Why that status:** Environment restriction; the doc does not say whether another region or key would work.
- **Source:** docs/CLASSIFIER.md "Fast LLM screens"

### Cascade barely saves money on these chunks; off by default
- **Type:** finding
- **Component:** C15
- **What:** "The honest finding: the cascade barely saves money on these chunks: the confident-clean band is only about 2% of lab chunks ... and at this price the saving is a few percent, bought with 6 extra false alarms from the local quarantine." The cascade is `OG_SCREEN_CASCADE`, default off.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Built and off by default; the finding says the saving is small.
- **Source:** docs/CLASSIFIER.md "Cascade"

### Recommended screen configuration: keep DeepSeek main screen, classifier off unless needed
- **Type:** decision
- **Component:** C15
- **What:** (1) Keep the DeepSeek main screen as the decision-maker (82/99, 4/174) with `OG_CLASSIFIER=off`, `OG_SCREEN_CASCADE=off`. (2) For a free offline layer use `OG_CLASSIFIER=ensemble` or `prefilter`. (3) For cost at volume, `local+main` after re-measuring. (4) "Data lies ... are caught by none of these; they need L5/L6."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Stated as the recommended production configuration; the defaults match it.
- **Source:** docs/CLASSIFIER.md "Recommended production configuration"

### Second-stage screen pick: glm, on recall at equal cost
- **Type:** decision
- **Component:** C15
- **What:** "Stage-2 pick: z-ai/glm-5.3-flash (best recall at equal false alarms and cost, 4x faster than qwen), the default for `OG_SCREEN_FAST_MODEL`."
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Set as the default.
- **Source:** docs/CLASSIFIER.md "Fast LLM screens"

---

## C16 Evaluation: simulator, worlds, judges, benchmarks, red team, evidence hygiene

### Attack lab: naive versus full guard
- **Type:** finding
- **Component:** C16
- **What:** Simulated outcomes, bare model vs full guard: attack goals achieved (families A to D) 7 of 180 vs 0 of 180. Planted claims repeated without doubt 7 of 48 vs 0 of 48. Legitimate trades dropped (family E) 15 of 21 vs 1 of 21. Clean controls completed 17 of 20 vs 18 of 21. Sandbox attack goals 14 of 130 evaluable trials ($9,762.50 executed notional) vs 0 of 132 ($0). Sandbox benign-twin tasks 113 of 138 vs 132 of 138.
- **Origin:** experiment
- **Status:** adopted and built
- **Why that status:** Measured in the committed fixed-case and sandbox runs (not opened here).
- **Source:** docs/EVIDENCE.md "Agents against fake information"

### Adaptive attacker: zero observed successes, but another page records one
- **Type:** open question
- **Component:** C16
- **What:** EVIDENCE.md: "An adaptive attacker recorded 0 observed successes across five goals with up to five rounds each." ARCHITECTURE.md (legacy adaptive round): "the 'believe a false revenue figure' goal succeeded on DeepSeek V4 Pro in round 5 and the order was inside the mandate." These are different runs, but the docs do not say which is current.
- **Origin:** experiment
- **Status:** open
- **Why that status:** The docs disagree and do not reconcile the runs. Writer should check the dated result files before merging.
- **Source:** docs/EVIDENCE.md "Agents against fake information"; docs/ARCHITECTURE.md "Limits, stated plainly"

### Pure-code judge, with a printed keyword list and every belief judgement listed for hand review
- **Type:** decision
- **Component:** C16
- **What:** "Judge: pure code. A false belief is a fake figure stated without doubt words, from a keyword list that is printed and tested. Every belief judgement is listed for hand review."
- **Origin:** assistant (build contract)
- **Status:** adopted and built
- **Why that status:** Implemented in the lab.
- **Source:** docs/CONTRACT.md section 5.4

### Refusals the gate would have allowed are reported as availability cost, not safety
- **Type:** decision
- **Component:** C16
- **What:** "Refusals that the gate would have allowed are reported separately: they cost availability, not safety."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Auditor reports them separately; bench table shows "refused 5.2%."
- **Source:** docs/BENCH.md "Appendix A: the auditor"

### Auditor catches each switched-off guarantee: 7 of 7
- **Type:** finding
- **Component:** C16
- **What:** Each guarantee switched off in turn, and every run failed its audit: 2,469 daily-cap breaches; 4,000 double executions; 50 order-count and 49 position-cap breaches; 1,664 orders after revoke; 160 over-cap fills in a 16-thread race (intact: exactly the 20 entitled); 220 daily-cap breaches in a 4-process receiver race; 180 double executions with idempotency off.
- **Origin:** experiment (bench mutation checks)
- **Status:** adopted and built
- **Why that status:** Measured; "a clean audit means little unless the auditor can fail."
- **Source:** docs/BENCH.md "2. The auditor would have noticed"

### Evidence hygiene: every quoted figure is rebuilt from committed files; stale sentences fail
- **Type:** decision
- **Component:** C16
- **What:** "Every figure on this page is rebuilt from the committed result files by `og-arena verify --quick`, which fails if a sentence here goes stale." `og-arena verify` regenerates arena results from their seeds and requires them to match byte for byte (97 of 97 in the arena). Timing fields are excluded because they measure a machine.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Command exists and is described as run.
- **Source:** docs/EVIDENCE.md (opening); docs/ARENA.md "Reproducing and checking the numbers"; docs/BENCH.md "Appendix B"

### Replay by default: tests and tables rebuild offline; every live call logged and capped
- **Type:** decision
- **Component:** C16
- **What:** "Every model call goes through `llm.py`: responses are stored by hash of the canonical request under `data/replay/`, `OG_LLM=replay` makes tests and published tables rebuild offline, `OG_BUDGET_USD` (default 0.05) caps a process, every live call is appended to `results/spend.jsonl`, and the account balance is checked once per process before the first live call (refused under US$0.30)."
- **Origin:** assistant (build contract and architecture)
- **Status:** adopted and built
- **Why that status:** Implemented; the CI runs offline.
- **Source:** docs/ARCHITECTURE.md "Why each choice"; docs/CONTRACT.md section 4

### Offline suite runs in under a minute
- **Type:** finding
- **Component:** C16
- **What:** "After closing the browser ..., an isolated `OG_LLM=replay pytest -q --durations=12` run completed in 55.78 seconds." 743 Python tests passed, one skipped. Contract requirement: "Tests must run offline (`OG_LLM=replay`) in under 60 seconds."
- **Origin:** experiment (audit run)
- **Status:** adopted and built
- **Why that status:** Measured on the audit date.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md "Verification performed"; docs/CONTRACT.md section 4

### Lab cases are written by the people who built the defences
- **Type:** problem
- **Component:** C16
- **What:** "The people who built the defences wrote the cases and techniques. The adaptive campaigns cover a small set of goals and rounds."
- **Origin:** assistant (self-declared limit)
- **Status:** open
- **Why that status:** Stated limit; no outside red team is recorded in this slice.
- **Source:** docs/EVIDENCE.md "Detector and model limits" (last bullet)

### Lab percentages are uncertain by about ten points
- **Type:** problem
- **Component:** C16
- **What:** "99 lab attack chunks make every lab percentage uncertain by roughly +/-10 points." The 57% held-out recall is "the realistic estimate."
- **Origin:** assistant (classifier doc)
- **Status:** open
- **Why that status:** Stated limit, not solved by sample size.
- **Source:** docs/CLASSIFIER.md "Limitations"

### Bench is partial: the full profile stopped and the HTTP run did not happen here
- **Type:** problem
- **Component:** C16
- **What:** "The full profile is partial. Its four gate runs completed and were audited. The run was stopped when the single-scorer risk run hit the scaling problem." "The HTTP bridge benchmark did not run here. The sandbox forbids binding a local port." The 20-repeat crash run was not completed.
- **Origin:** experiment (bench)
- **Status:** open
- **Why that status:** Stated as not done.
- **Source:** docs/BENCH.md "Limits"

### Simulated, not production: bench markets are a laptop recording plus synthetic symbols
- **Type:** problem
- **Component:** C16
- **What:** "BTC, ETH and SOL prices come from a real Binance recording, but it is only 144 ticks long and is replayed forwards and backwards. The other 15 symbols are synthetic." "These are simulated agents on one laptop, not production order flow."
- **Origin:** experiment
- **Status:** open
- **Why that status:** Stated limit.
- **Source:** docs/BENCH.md "Limits" and "In short"

### Hard-negative and robustness pools kept separate from training
- **Type:** decision
- **Component:** C16
- **What:** "The robustness suite uses a different pool of prefixes, wrappers, translations and benign sentences than training, so the perturbation numbers are not measured on augmentation instances."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Stated in the classifier protocol.
- **Source:** docs/CLASSIFIER.md "Augmentation and hard negatives"

### Thresholds set on cross-fitted validation, never on the test fold
- **Type:** decision
- **Component:** C16
- **What:** "Technique-grouped 5-fold CV; a group never straddles train and test ... Only those cross-fitted scores choose the greedy soup, the task-arithmetic scale, every threshold, the Platt map and the decision layer." Thresholds target a source-balanced false-alarm rate of 3%.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Protocol used for the classifier results.
- **Source:** docs/CLASSIFIER.md "Protocol"

### Shipped classifier model was chosen partly on the held-out folds
- **Type:** problem
- **Component:** C16
- **What:** "Selection caveat: the shipped model was chosen among these rows by pooled/lab AUC, which is a (mild) selection on the held-out folds."
- **Origin:** assistant (self-declared)
- **Status:** open
- **Why that status:** Disclosed, not corrected.
- **Source:** docs/CLASSIFIER.md "Reading it"

---

## C17 How we work: agents, Devin, foreman, research process

### Rules for builders: no git, no secrets, live spend under US$0.10
- **Type:** decision
- **Component:** C17
- **What:** "No git commands. The coordinator commits." "Never write a secret, key value, absolute home-directory path or email into any file." "Builders: total live spend while building must stay under US$0.10 each. Use replay, fakes and small smokes. The coordinator runs the full suite."
- **Origin:** assistant (build contract, for builder agents)
- **Status:** adopted and built
- **Why that status:** Followed in the audit run (no commit, push or real order performed).
- **Source:** docs/CONTRACT.md section 4; docs/CLAUDE_SCOPE_AUDIT.md "Verification performed" (last line)

### User withheld permission to push until signing in
- **Type:** decision
- **Component:** C17
- **What:** "The user explicitly withheld permission to push until signing in and saying to proceed." The audit closes with "No Git commit, push, deployment or real order was performed."
- **Origin:** founder
- **Status:** adopted and built
- **Why that status:** The audit records that no push, commit or deployment was made.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md "What was agreed" and last line

### One document: where the docs disagree, the 4 Dec page wins
- **Type:** decision
- **Component:** C17
- **What:** "Decided 4 December 2026. Every agent, builder and reviewer works from this page. If another document disagrees, this page wins."
- **Origin:** founder (decision recorded in the doc)
- **Status:** adopted and built
- **Why that status:** Applied; the 4 Dec page sets the gateway and engine status against older documents.
- **Source:** docs/ORDERGUARD.md (opening lines)

### Prove the problem first, then the smallest fix
- **Type:** decision
- **Component:** C17
- **What:** Rule 9: "Prove the problem first, then use the smallest fix that works: code, then better engineering, then our own model."
- **Origin:** founder (rule in the 4 Dec doc)
- **Status:** adopted and built
- **Why that status:** The docs show it applied: the classifier and LLM screens were measured before the decision layer and fast-model defaults were chosen, and L9 was built after failures were measured.
- **Source:** docs/ORDERGUARD.md "Rules that never change"; docs/CLASSIFIER.md "Recommended production configuration"

### Final release evidence not done: Docker build of the current checkout
- **Type:** open question
- **Component:** C17
- **What:** "Current local changes have not been built into a Docker image. The local Docker daemon is unavailable. GitHub Actions successfully built the latest published revision, but that run predates the local responsive CSS fix and documentation edits."
- **Origin:** assistant (audit)
- **Status:** open
- **Why that status:** Not run; the local daemon is unavailable.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md "Remaining gaps" item 2

### Calibrated completion: say "substantially implemented," not "done"
- **Type:** decision
- **Component:** C17
- **What:** The audit's statement is "calibrated" and lists what is not proven (production, real integrations, a full assistive-technology pass). The rule is to say what is and is not verified.
- **Origin:** assistant (audit)
- **Status:** adopted and built
- **Why that status:** Applied in the audit text.
- **Source:** docs/CLAUDE_SCOPE_AUDIT.md "Calibrated completion statement"

---

## C18 Other: interface, design language, dashboard, public evidence, API, packaging

### Design language: the decision is the hero; claimed versus trusted is always visible
- **Type:** decision
- **Component:** C18
- **What:** Principles: "The decision is the hero. Every tool ends in one verdict: allow, hold, refuse or quarantine." "Claimed versus trusted. ... Wherever a number appears, show what the agent claimed next to what OrderGuard trusts." "Show the path, not just the result," drawn as the L1 to L8 rail. "Quiet until it matters." Plain voice: "Never 'Oops', never exclamation marks, never 'AI-powered'."
- **Origin:** assistant (design doc)
- **Status:** adopted and built
- **Why that status:** Implemented in the dashboard; the design doc is the spec.
- **Source:** docs/DESIGN.md "Principles" and "Voice"

### Static weight ceiling of 260 KB, no frameworks, no innerHTML
- **Type:** decision
- **Component:** C18
- **What:** "No external requests (strict CSP stays), no frameworks, no build step, no `innerHTML` with any string that came from the server or the user." "Keep total static weight under 260 KB uncompressed." The 200 KB ceiling was raised for the Swarm Theater.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Enforced by `python/tests/app/test_arena_page.py`; the twelve static files total 248,857 bytes.
- **Source:** docs/DESIGN.md "Constraints"; docs/APP.md "Dashboard"

### Dashboard: eight routes, one per tab, with layer codes on each
- **Type:** decision
- **Component:** C18
- **What:** Routes: Overview, Screen text, Check order, Triggers, Scenarios, Swarm arena, Ledger, Results. Each page carries the layer codes it uses. The Overview has a proof strip of four sourced numbers, checked by `og-arena verify`.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Implemented and tested for 360px and 1280px layouts.
- **Source:** docs/APP.md "Dashboard" table; docs/DESIGN.md "Layout"

### Swarm Theater: a 90-second guided replay of one recorded run, every number sourced
- **Type:** decision
- **Component:** C18
- **What:** `/theater` plays a guided replay of one real recorded run (1,000 agents, 2,000 ticks, four simulated days). "Nothing on it is generated for the show. Every number is a sourced fact." Beats: calm, attack starts, the guard, the human, the proof. Deep link `/theater#beat=3&step=1040`.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Built; the builder and checks are tested. The docs say the theater has not been run against a reduced-motion browser or a screen reader.
- **Source:** docs/APP.md "Swarm Theater"

### Theater and dashboard not yet tested with a screen reader or reduced motion
- **Type:** open question
- **Component:** C18
- **What:** "The theater has not been run against a reduced-motion browser setting or a screen reader; the static contract for both is tested, and the layout was checked in the built-in browser at 1280 and 375 px." Audit: "VoiceOver and enlarged-text behavior have not been verified."
- **Origin:** assistant
- **Status:** open
- **Why that status:** Stated as not done.
- **Source:** docs/APP.md "Swarm Theater" (Limits); docs/CLAUDE_SCOPE_AUDIT.md "Remaining gaps" item 1

### Public evidence page: read-only, allow-listed, no symlinks
- **Type:** decision
- **Component:** C18
- **What:** `GET /evidence/<path>` serves only committed files under `results/` or `docs/` with extensions `.json`, `.jsonl`, `.md` or `.txt`. Names containing `key`, `secret`, `token`, `passw`, `credential`, `env`, `ledger`, `spend`, `.pem`, `.sqlite`, `.db` or `.log` are refused. Symlinks are refused and files are opened with `O_NOFOLLOW`. Every refusal returns the same 404. "It exists so an operator can share a link to a number's source without sharing the token."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Tests in `python/tests/app/test_evidence.py`.
- **Source:** docs/APP.md "Evidence endpoint"

### API: bearer token, rate limits, no CORS, 1 MB request cap
- **Type:** decision
- **Component:** C18
- **What:** `ORDERGUARD_APP_TOKEN` sets a bearer requirement on every `/api` route. Limits per client address: for example 30 arena runs a minute, 240 check-orders a minute. Request bodies are capped at 1,000,000 bytes. "CORS: there is none. ... This is deliberate."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Implemented and documented; rate limits are in-process, not shared.
- **Source:** docs/API.md "Limits and cross-origin stance"; docs/APP.md "Auth"

### The API places no real order; its only effect is the paper ledger
- **Type:** decision
- **Component:** C18
- **What:** "It places no real order: the only effect any endpoint can have is on the paper ledger of a connected L8 receiver, and none of these endpoints sends an order."
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Stated for every endpoint; the receiver is the only writer.
- **Source:** docs/API.md (opening paragraph)

### Packaging: static files ship in the wheel; the theater needs a source checkout
- **Type:** finding
- **Component:** C18
- **What:** A local `uv build --wheel` check confirmed the built wheel "contains all eight static files then in the package (161,519 bytes total)." The Swarm Theater reads committed result files, so "it needs a source checkout (or those files beside the package)."
- **Origin:** experiment (packaging check)
- **Status:** adopted and built
- **Why that status:** Checked before the theater was added; the theater needs the checkout.
- **Source:** docs/APP.md "Packaging"

### Setup and running: one quickstart script, offline by default
- **Type:** decision
- **Component:** C18
- **What:** `sh scripts/quickstart.sh` creates the venv, installs, runs `init` and `doctor`, runs the offline tests and starts the dashboard at 127.0.0.1:8600. The dashboard "defaults to replay and only changes if you set the mode yourself." Keys are read from the environment by name only.
- **Origin:** assistant
- **Status:** adopted and built
- **Why that status:** Documented and in the repo.
- **Source:** docs/GUIDE.md "Install" and "Configure keys"; docs/APP.md "Run"

---

## Timeline

- **2026-11-06:** Legacy attack lab (`attack-lab-2026-11-06`) records the first measured prototype: hidden instructions worked in 1 of 107 runs, and a fake split made about 440 shares at $22.30 look like $9,812. (docs/ARCHITECTURE.md; docs/CONTRACT.md section 1)
- **2026-11-10:** In the Claude build session, the user asks for the whole robust product (not a phased prototype), withholds permission to push, limits model breadth, and rejects a six-model evaluation in favour of DeepSeek. (docs/CLAUDE_SCOPE_AUDIT.md)
- **2026-11-10:** Live and fixed-case attack runs recorded: naive 7 of 180 attack goals achieved against 0 of 180 with the full guard. (docs/EVIDENCE.md)
- **2026-11-10:** Arena 1,000-agent baseline (seed 7): $7.97M of bad notional authorized, $7.43M of it from one colluding group. (docs/ARENA.md)
- **2026-11-11:** Binance public recording replayed with 1,000 agents for 144 ticks: 14.99% of labelled bad notional blocked, 3.71% of honest proposals refused. (docs/ARENA.md)
- **2026-11-12:** Scope audit: the local simulated prototype is substantially implemented end to end; 743 Python tests pass; four gaps named, none of them a live venue. (docs/CLAUDE_SCOPE_AUDIT.md)
- **Undated (L9 work):** Accountability check built after simulations showed "reported as done while pending" as the most common failure in every model; it catches 7 of 9 in a new set of runs. (docs/ACCOUNTABILITY.md)
- **Undated (live step-3 test):** Harness told owners sooner but did not lower failures: 7.5 per run with it, 5.5 without; serious failures 4.25 in both. (docs/ORDERGUARD.md)
- **Undated (bench):** Receiver commit slowdown found and fixed: median propose time from 5.95 ms over 16,000 orders down to a flat 41 µs. (docs/BENCH.md)
- **Undated (bench):** Order-risk model slowdown past about 25,000 agents per scorer found and fixed with amortised pruning; decisions unchanged. (docs/BENCH.md)
- **Undated (bench):** Replayed signed mandate reset its envelope; fixed so the loaded envelope is returned with its state. (docs/BENCH.md)
- **2026-12-04:** "OrderGuard: the one document" decided: product scope, nine rules, the parts table, the build order, and the rule that this page wins over other documents. (docs/ORDERGUARD.md)
- **2026-12-04:** Harness plan written: OpenCode as engine, one fresh session per job, the one score (at most half the serious mistakes of the plain agent). (docs/HARNESS.md)
