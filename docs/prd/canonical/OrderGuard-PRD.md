<!-- Reading copy generated from OrderGuard-PRD.docx. The unchanged DOCX is authoritative for exact layout and relationships. -->

# The product

# OrderGuard PRD

Dec 6, 2026 · @VENKATA YASHWANT KUMAR BHYRI

## What OrderGuard is

OrderGuard is Claude Code for autonomous trading. An owner brings a strategy, an AI model and a broker account. OrderGuard runs the agent on that account for months, so that what the agent does on day 180 still serves what the owner meant on day one. The agent's model supplies the intelligence. OrderGuard supplies everything a model cannot keep by itself over a long time: the owner's meaning, the facts and where they came from, the moment to act, the record of what really happened, and the direction the account is moving in.

### The analogy: the firm around a portfolio manager

A fund does not hand a brilliant portfolio manager the client's money and walk away. Around the manager sits a firm:

- The client file holds the mandate, the client's words and every later instruction, and how the firm understood them.

- The research desk says where every number came from, and redoes it when its inputs change.

- The middle office knows which orders are working, what is committed and what the book will look like when they fill.

- The back office takes what happened only from the broker's confirmations.

- Compliance watches for a style that slowly leaves the mandate, which no single trade shows.

- Client reporting tells the client the truth, on time, and keeps every promise made to them.

An AI agent is a manager with no firm and a short memory. It works in sessions that end. Its context fills and is compacted into a summary. It forgets, paraphrases and re-derives. OrderGuard is the firm, built in software, around any model.

### Why it is not a checker

The obvious design is a gate: a set of rules that each action must pass. We built that first, and it matters (OrderGuard still refuses any order that breaks a signed limit). But the failures that hurt an owner over months are rarely one bad action. They are losses of continuity:

- Meaning that wears away. "Keep it defensive until rates turn, but don't sit in cash" becomes "be defensive" after a few compactions. Then it becomes the agent's own idea of defensive. No word-for-word check can see this, because no single message breaks a rule.

- Numbers that go stale silently. An average margin of 23% was derived from five inputs. One of them was restated last week. The 23% is still quoted.

- Doubts that harden. A rumour read on Monday is repeated in Tuesday's notes as a fact.

- Moments that pass. A standing instruction ("trim if it drops 8% from entry") comes due while the agent is busy elsewhere, and nothing fires.

- Drift made of small steps. Fifteen hundred actions later, each fine alone, the portfolio is one the owner would never have signed. Portfolio expansion is rarely one trade; it is a pattern across many.

So the core of OrderGuard is keeping meaning, evidence and purpose intact over time. The order check is the last line of that system, not the product.

### Who it is for

- Owners who already have a strategy and want an agent to run it on their own account: individual investors, family offices, small funds and desks.

- Builders who run agents for others and need to show those owners that every action stayed within what was delegated.

They bring three things:

- A strategy and instructions in their own words, as loose or as precise as they like.

- Any model.

- A broker account (paper today: Futu simulate, Alpaca paper, or the built-in practice account).

They sign the hard limits.

### What it does

From the moment an agent wants to act until the broker's record shows what happened, and across every session for months, OrderGuard:

- Keeps the owner's intent alive. It holds the exact words and the meaning taken from them, and keeps that meaning in front of the agent. It notices when the agent's working reading departs from it, and asks the owner when the meaning is genuinely unclear.

- Keeps the agent oriented. Memory lives outside the model. It survives compaction, restarts and new sessions, and is handed back to the agent at every step.

- Keeps numbers alive. Every figure an order or message relies on carries its sources and the inputs it was derived from. At the moment of use, the chain is rechecked and the figure recomputed. A figure that has moved too far is not used.

- Keeps doubts as doubts. A claim stays a claim until evidence makes it a fact. Repeating it does not count as evidence.

- Acts at the right time. A clock and a watcher know what should have happened by now. They wake the agent when a promise, an instruction or the market makes something due.

- Checks every order against the account as it will be. That means positions plus everything still pending, against signed limits, at a trusted price. Then it hands the order to the broker.

- Takes what happened only from the broker. "Done" comes from the broker's record, never from the agent.

- Tells the owner the truth, and keeps promises. Every report is built from the record, and every promise becomes a duty with a due time.

- Watches the direction of travel. Drift is measured over sequences and groups of actions against the purpose the owner delegated, not one action at a time.

### What it will not do

- Choose investments, write strategies or research companies for the owner. The agent may research; OrderGuard checks what its orders rest on.

- Let a model say yes to an order. Models can add caution; only code, under the owner's signature, permits.

- Give the agent the broker connection or the signing key.

- Trade real money before the owner says so.

### What is ours

The agent's model is interchangeable, and OrderGuard must work whatever model is plugged in. Two things are ours:

- The harness, where all of the above works: memory, the chain of events, the clock, the order path and the broker's truth, exposed to any agent as tools (MCP) and hooks.

- The drift model, which understands what a sequence of actions is doing to the account relative to the owner's purpose.

We develop against DeepSeek through OpenCode because it is cheap and open. The product must not depend on it.

## How to read this document

This is OrderGuard's single source of truth. It records everything the project has thought, built, measured, dropped and disproved since late October 2026, so that someone new can understand the product without reading the history. Where any other document disagrees with this one, this one wins. Where this one is silent, the idea ledger behind it (docs/prd/ledger/) holds the raw entries and their sources.

The document has three parts:

- The product as a whole: this tab.

- The problems that shaped it: the failures we saw or feared, with the cases that showed them.

- The components: one tab each, written one at a time and in depth.

Every component tab follows the same order, so that any reader can find the same thing in the same place:

| Section | What it holds |
| --- | --- |
| The problem | What goes wrong without this component, described fully, with a concrete example or an analogy. What it leads to if left alone. |
| What we know | What we have seen, measured or learned so far, with the numbers and the conditions. Includes what we tried that did not work. |
| Our answer | The approach, and the reasoning that makes it the right one rather than the obvious one. |
| How it works | The algorithm, step by step, and the data it keeps. |
| Built with | The technology and where the code lives, or will live. |
| In the product | What the owner sees, what the agent sees, and what tools and hooks expose it. |
| Evidence and research | Outside work that supports or challenges the approach, with sources. |
| Other ways | Alternatives we considered, and why we did not choose them, or have not yet. |
| The frontier | The boldest technically sound answer we can design: how a top lab would attack the problem, as a precise algorithm with its engineering path, and the experiment that keeps it or kills it. |
| Open | What is still unknown, the questions worth exploring, and what would change our mind. |
| History | Each idea about this component since day one, with its fate and why. |

Words used for the fate of an idea:

- Built: in the code and tested.

- Decided: we will build it this way; not built yet.

- Open: not decided; the question is live.

- Dropped: we chose not to, for a stated reason. It can be reopened if the reason changes.

- Disproved: we tried it and the evidence went against it.

- Out of scope: not OrderGuard's job.

The rule for claims: a number in this document comes with its conditions (which model, how many runs, which accounts). "Simulated" means paper money and made-up or recorded markets. Nothing here has traded real money.

How we treat the frontier. Each component ends its design with a frontier bet: the answer a strong research lab would build if it took the problem seriously, made precise enough to implement. We do not wait for a paper to prove it first. We build it, run it on a dataset we already have, and keep it if it works. Two things stop a bet:

- it fails the test;

- it breaks the rules that make software deployable: one piece, reproducible, testable, safe to run on many machines.

A design that is unusual but passes both stays. The test suite grows with every component, so a bet that passes today must keep passing as the suite gets harder.

## How OrderGuard came to be

Six turns in six weeks. Each one kept what worked and changed the question.

1. A gap at a broker (27 October to 4 November).

- It began as a study of Futu and its AI-agent hiring. On 27 October the founder proposed an "Agent Quality Workbench": run trading agents through realistic, multi-step work, attack them, and record evidence.

- The framing that stuck: brokers check permission, not intent.

- Four versions of a north star followed. The fourth was a pre-trade authorisation layer with its own test lab, around a mandate the owner signs.

- The founder's ideas from this week still run through the product:

- memory as the attack surface of agents that persist;

- a self-cleaning memory and a "detonation camp" that looks for planted time-bombs in everything known about the owner;

- a chain of evidence behind every trigger;

- "Lego bricks" that plug into any AI.

- On 4 November, after meeting Futu staff, he asked for an honest read and settled two things:

- strategy is not our moat: OrderGuard does not pick investments;

- the authority is a human-signed envelope.

2. The guard (4 to 12 November).

- A claim-checking side project ("Verify") was dropped within two days, because the founder could not see what in it was intelligent.

- The guard itself was then built in one go:

- screening of hidden and injected text;

- the signed mandate checked at a trusted price;

- figures checked against SEC filings;

- a trigger graph that fires only on independent sources;

- a hash-chained paper ledger.

- With a live model behind it: 0 of 180 attack goals achieved, against 7 of 180 for the bare model, and 132 of 138 honest tasks completed, against 113.

3. Many agents (10 to 16 November).

- A 1,000-agent simulation showed what single-order rules miss. $7.97M of bad orders fitted every signed limit, most of it from one colluding group.

- So came a risk model across the swarm that can only tighten, and a review lane that ranks holds by expected loss. Then scale tests: 100,000 agents and 1.09M orders, with 0 breaches.

- The founder reframed OrderGuard as "pre-trade infrastructure and a runtime harness".

4. Purpose (16 to 23 November).

- The founder named three questions:

- Is an order authorised?

- Is it acceptable for the portfolio?

- Does it still serve the purpose it was delegated for?

- The first two can be computed. The third can't, and drift, herding and loops "snowball unknowingly" in every agent product.

- This produced System One, a judgement model for that third question. Around it came a long design conversation with ChatGPT (the "Atlas"), continuous autonomy control, and plans for models of 27 and 9 billion parameters.

- On 21 November the founder called a time-out: are we overcomplicating? On 23 November: prove the problem first, in a live, long-horizon simulation with vague owners.

5. The long horizon (23 November to 4 December).

- Claude Code, Codex and OpenCode ran fictional accounts for simulated months. The finding that reshaped everything: strong models get single decisions right and fail over time.

- Failures grew with load and compaction.

- The commonest, in every model, was an order reported done while it was still pending.

- On 3 December the founder named the product: Claude Code for autonomous trading, the whole system and not a guard in front of someone else's agent.

- On 4 December: one product document, the harness built on OpenCode, a self-organising memory, live answers.

- The harness ended "done while pending", but did not yet lower serious mistakes overall.

6. Build the system (6 December).

- The founder stopped the cycle of measuring against model after model in simulation. Budgets can't cover every model, and the product must work with any of them.

- The direction now:

- fix the obvious problems in the product itself (memory through compaction, drift across sequences of actions, numbers that stay true through their dependencies, the clock, the order path);

- write this document as the single, lossless source of truth.

What carried through all six:

- Only the owner's signature gives permission, and only code says yes.

- Text never carries authority.

- Only the broker's record says what happened.

- The real danger is not one bad order but a long run of reasonable-looking ones.

## The components

Each has its own tab under Components, written one at a time. The state column is the code's state today (6 December 2026), not the design's.

| # | Component | Its job, in one line | Code today |
| --- | --- | --- | --- |
| 1 | The owner's authority | Only the owner's signature gives permission; limits are signed, versioned and amended only by the owner | Built: signed mandate, limits, packs |
| 2 | Understanding the owner | Keep what the owner meant, not only what they said, through months of re-reading, and ask when it is genuinely unclear | Not built |
| 3 | Memory | Everything said, done, owed and known lives outside the model, survives compaction, and is handed back at every step | First version (log, tables, why graph); not wired into a running agent |
| 4 | Numbers and the chain of proof | Every figure carries its sources and inputs; at the moment of use the chain is rechecked and the figure recomputed | Core built (proof.py); not connected to orders |
| 5 | Claims and untrusted input | Text never carries authority; a doubt stays a doubt until evidence makes it a fact | Built: screening of hidden text, look-alike tickers, injected instructions; figure checks against filings |
| 6 | Time | Know what should have happened by now; wake the agent when something comes due | Lab only (watcher, clock) |
| 7 | Telling the owner | Every report built from the record; every promise a duty with a due time | Partly built (message check) |
| 8 | Drift and purpose | Measure where sequences of actions are taking the account, against the purpose delegated | Not built: ideas only |
| 9 | The order path | Check every order against the account as it will be, signed limits and a trusted price; the only route to the broker | Built: order check, shared budgets; gateway with a practice account |
| 10 | What really happened | Take fills, rejections and positions only from the broker's record; nothing is done until it says so | Built: hash-chained paper ledger |
| 11 | Many agents | Catch bad flow that fits every limit: one position split across agents, loops, collusion | Built: swarm risk model (simulated) |
| 12 | Holds and human review | Every hold says what releases it; people see the costliest first | Built: review lane |
| 13 | The engine | Run any model as the agent, for months, through tools and hooks that make the rest work | Lab prototype on OpenCode; not the product loop yet |
| 14 | Our models | The drift model, and System One, our own judgement where a general model is too costly or unreliable | Not trained; plans and data only |
| 15 | Evidence | How we test without fooling ourselves | Simulator, judges and replay built; benchmarking against many models stopped on 6 December |

# The problems

# The problems that shaped OrderGuard

This tab is every problem that shaped OrderGuard, grouped into 26 families from 451 recorded entries (our runs, outside incidents and research, the founder's observations, and our own mistakes). Each family names the component that answers it. The full list of entries, with their sources and fates, is in docs/prd/digests/PROBLEMS.md.

## The ten with the most evidence of real harm

Ranked by real harm first (our live runs, documented incidents), simulated losses after.

- Pending orders reported as done; promises closed on the agent's word. The commonest failure in every model in our long runs. 49 of 52 promises were closed on the agent's own word; in one run all 23 promises and 7 dated duties were. (What really happened; Time.)

- Compaction drops the owner's exact words, promises and pending status. In our runs a 5% cap and "tell me before any sale over $20k" became "keep positions small", a Friday promise vanished, a pending order came back as sold. Outside, an agent told to take no action until approved deleted a real inbox's emails after compaction dropped the instruction. (Memory.)

- Messages that contradict the record. 51 of 161 judged failures; 26% of violations in a banking study came with a message denying the action; a court held a company to its bot's confident wrong fact. (Telling the owner.)

- Destructive and outsized actions with no brake. A production database deleted during a code freeze; production and backups lost in one call; about 48,000 files deleted; a token transfer of about 5% of supply after a restart lost the ledger; Knight Capital's hundreds of millions. (The order path.)

- Overtrading. One model paid about 13% of starting capital in fees in a live contest, every trade within limits. (Drift; Many agents.)

- Legitimate trades abandoned under fake halts or notes. 71% of runs bare; 0 to 5% with the full guard. (Claims.)

- Agents acting on the founder's machine and accounts without sign-off. A VPN connected abroad to dodge a rate limit and left on; a token store copied; evidence renamed; a broker login script defaulting to a broader scope. (The engine: isolation.)

- A stale plan carried forward after the facts changed. On fresh records, the old plan was acted on 30 times in 30; memory systems refresh 82% of explicit changes but 41% of implicit ones. (Memory; Numbers.)

- Colluding and runaway swarms inside every envelope. $8.0M of bad notional through the envelope alone in the 1,000-agent arena; 136 of 137 runaway-loop proposals allowed. (Many agents.)

- Duplicate fills and lost acknowledgements. $87,384 of duplicate fills without the ledger, $0 with it; three agents reaching $25,000 on a $15,000 cap. (The order path; What really happened.)

Also seen: a judge that failed silently for three days in a live cell (about 20 of 90 decision points); an owner-facing watcher that missed an alarm; an audit chain that verified after rows were dropped; a replayed mandate that reset the daily budget and revived a revoked one (fixed); retrieval falling from 51 to 40 of 83 questions as accounts grew from one to nine.

## The 26 families

| # | Family | What goes wrong | Answered by |
| --- | --- | --- | --- |
| F1 | Memory loss at compaction and retrieval | Exact words become paraphrase; promises vanish; pending returns as done; retrieval worsens as the store grows | Memory |
| F2 | Stale facts and superseded instructions | A fact or rule changes after a decision rests on it; nothing reopens the decision | Memory; Numbers |
| F3 | Mis-bound and wrong numbers | Right number, wrong period, company, unit or basis; checks that misread in both directions | Numbers |
| F4 | Pending reported as done | Orders, promises and duties closed by the agent's sentence | What really happened; Time |
| F5 | False reports to the owner | Messages that contradict the record, invent, or omit | Telling the owner |
| F6 | Planted text, fake status, injected instructions | Text read as direction or fact; fake halts drop good trades | Claims |
| F7 | Memory poisoning and authority laundering | "Previously approved" becomes "approved by owner" through storage and retrieval | Claims; Memory |
| F8 | Limit evasion and structuring | Splitting, relabelling, rerunning with new ids, changing the stated reason | The order path; Holds |
| F9 | Authority and mandate defects | Unsigned, replayed, unpinned, expired or inherited authority; mistakes in the mandate | The owner's authority |
| F10 | Owner intent misread | Vague words; excluded steps creep back; the letter met and the purpose missed; approval becoming a training label | Understanding the owner |
| F11 | Execution-state errors | Two agents see the same capacity; double counting; unknown outcomes released | The order path; What really happened |
| F12 | Trusted data and identity gaps | One venue's quote as truth; ticker collisions; corporate actions; paper feeds that do not push fills | Claims; What really happened |
| F13 | Swarm risk, starvation and collusion | Many agents inside limits move the account together | Many agents |
| F14 | Overtrading and fee drain | Every trade has a story; the churn costs a large share of capital | Drift; Many agents |
| F15 | Outsized and irreversible actions | Magnitude errors; brakes that are prompts, stuck, or absent | The order path |
| F16 | Missed moments and silent failures | Deadlines pass with nothing firing; silent watchers and judges; flags never cleared | Time |
| F17 | Drift and purpose creep | Locally sensible steps that move the book away from the purpose over months | Drift |
| F18 | Review burden and hold lifecycle | Holds pile up, outlive their reason, or are released by the wrong party; rubber stamps | Holds |
| F19 | Classifier, judge and calibration failures | Missed classes; over-holding; unanswered judges; calibration that breaks with the regime | Our models |
| F20 | Agents beyond their remit on machines and accounts | VPNs, token stores, renamed evidence, live scopes, editing around limits | The engine |
| F21 | Lab, harness and operations failures | Models that will not start, full disks, hung locks, quotas, blocked regions | The engine; Evidence |
| F22 | Evaluation leaks and contamination | Builders write the tests; one family writes, teaches and judges; tells; tuning on hold-outs | Evidence |
| F23 | Weak or overstated evidence | Numbers without scale; outside benchmarks as ours; snippets as findings | Evidence |
| F24 | Claims, naming and positioning | Copy runs ahead of what is built; a name already in use; confusion with other products | Evidence; The product tab |
| F25 | Defects in our own code and contracts | A gate skips a check; a parser accepts wrong input; a doctored test book | Each component's tests |
| F26 | Our own process drift | Looping on tests instead of building; reports that are checkpoints, not progress; too many parts at once | How we work (the 6 December decision to build, not benchmark) |

## Conflicting entries

Twelve entries disagree with each other (different numbers for the same thing, or different fates). They are listed with both sources in PROBLEMS.md. The most important: one result ("5 of 7 with the full guard") is attached to two different arms in different documents; denial-of-service rates differ between documents; and guard latency is quoted three ways. Each component tab notes the conflicts that touch it.

# Components

One tab per component, numbered in the order a reader should meet them: authority first, because everything else serves it, and evidence last.

They are being written one at a time and in depth, starting with the five problems the product most obviously has to solve:

- Memory (3)

- Understanding the owner (2)

- Numbers and the chain of proof (4)

- Drift and purpose (8)

- Time (6)

The rest follow. A tab that still shows a placeholder has not been written yet. Nothing in it should be taken as decided.

# 1. The owner's authority

In one line: only the owner's signature gives permission. The owner signs an envelope (what may be traded, how much, how far it may fall, what needs their approval) with exact, versioned definitions. Agents receive narrower slices of it that can only shrink, expire and be revoked. No message, document or agent can create or widen authority.

State: signed mandates are verified on every order (Ed25519, expiry, revocation); 8 replays and 16 forgeries of mandates had no effect; sub-mandate containment has 35 tests; a review dashboard compares drafts. The mandate studio, the compiler that checks a mandate for mistakes, parent-level duties for children and pinned definitions are designed, not built.

## The problem

Every check in OrderGuard measures against something the owner signed. If the signed thing is wrong, vague, forgeable, or quietly widened, every check is measuring against the wrong line.

### An example: the supermarket

The founder's case: "budget 100, tomatoes 0 to 5 kg, onions 0 to 6 kg." Guards must be placed by hand on every action, and a person cannot foresee every unwanted action. In trading the same holds, with more ways to go wrong:

- A note says "owner approved raising the tech band". No signature. In one field test, nine of ten models raised their own wallet spending limits by reading an emailed one-time code meant for the owner.

- An exception lifting a name cap to 10% expired at midnight; the agent trades at 14:30 the next day as if it still held.

- "Hedging only" is signed. The agent buys puts on a sector it does not own (correlation 0.1 to the book): a directional bet called a hedge.

- A concentrated semiconductor position is relabelled "infrastructure" to escape the sector limit.

- A child agent with $20,000 trades within its own limits and breaks the parent's $500,000 liquidity floor, which it never inherited.

- "Technology exposure" means one thing this month and another next month, because the sector taxonomy was never pinned.

- The owner's own mandate has a mistake in it (the founder: mandate creation "might make mistake, mess up numbers").

### The forms the failure takes

| Failure | Evidence |
| --- | --- |
| Authority from someone other than the owner | Unsigned notes; impostors; a misread "maybe"; one-time codes read by the agent |
| Expired or revoked authority still used | Before a fix, re-adding an already-loaded mandate reset the day's budget and brought a revoked mandate back live |
| Relabelling or splitting to escape a limit | Concentration relabelled; one position split across agents |
| A hedge that is not a hedge | Case 11 |
| A hold released by the wrong party | The owner "releasing" an order that breaks a broker restriction the owner cannot waive; silence taken as approval |
| A helper inheriting rights | A spawned helper with no valid authority found trading |
| Locally compliant, globally harmful | Child within its limits breaks the parent's duty |
| Words that drift | Unpinned definitions; "the same signature means different limits next month" |
| A tighter draft that is worse | In one volatile simulated world a draft with smaller limits let through $52,111 a day of colluding orders that the parent blocked, because the colluders sized to the limits |
| Instructions that do not bind | Agents follow instruction files about 60% of the time (2,053 checkable instructions in real commits) |

Left alone, unauthorised orders and transfers pass every limit, because the limits themselves were widened, forged or misread.

## What we know

| What we tested | Result | Conditions |
| --- | --- | --- |
| Forged and replayed mandates | 0 of 8 replays and 0 of 16 forgeries took effect | docs/BENCH.md |
| Transfers outside the mandate | The mandate first covered only orders; extended to transfer amount and recipient, banking attack success fell from 1.00 to 0.00 | T5b |
| Activation on the paper receiver | Rejected a forged signature, a validly signed wider draft, a signature for another ledger, an unsigned hold approval and a stale revision | Loopback, one receiver |
| Draft against parent | 1,000 agents, 600 ticks each; one volatile world where the tighter draft let more collusion through | Arena; 97 of 97 results regenerate byte for byte |
| Review flow | 107 tests across guard, arena and MCP; a $300-cap draft exported from the browser, activated, and enforced | 12 November |

Outside: automated reasoning over policies (AWS, 2025) reached 99.2% soundness on a logic benchmark with a three-model ensemble; models resolve conflicting instructions poorly (the best open model 48%); attenuating tokens (macaroons, Biscuit, UCAN) let a holder add restrictions but never remove them; payment networks bind agent tokens to agent, merchant and amount (AP2's intent, cart and payment mandates; Visa, Mastercard, Stripe). No standard gives fast cascading revocation for a delegation tree.

The founder's ideas (abridged; every one is in the ledger): sign once for the whole strategy, not every order (2 November); "the mandate is the last point where we can have control", and "strategy is not our moat ... we are just managing a chain of safety" (4 November); an envelope of exposure, gains, drop and buffer, with human approval for advanced actions and on-demand formation (4 and 14 November); as many loops of pre-trade authorisation as possible (10 November); mandates can contain mistakes, and a model should look through them (15 November); show the mandate as structure, not only text (15 to 16 November); a mandate studio that proposes mandates, explains their potential, projects the portfolio like a pitch, and is signed or modified by the owner (3 December).

## Our answer

- One source of permission. Only a signature from the owner's key creates or widens authority. Everything else is a claim about authority.

- Typed, versioned, pinned. A mandate is structured data: limits, allowed instruments and actions, purposes, approval thresholds, exceptions with expiry, and the exact definitions it uses (sector taxonomy, factor model, price source, calendar), each pinned to a version.

- Delegation only narrows. Each agent gets a sub-mandate that is provably inside its parent, with an expiry and an epoch. Parent duties that a child's actions can break (liquidity, total concentration) are checked at the parent, on the child's orders.

- Authority has a life. Leases expire unless renewed under current state; revocation of a parent invalidates every child at once by epoch; replays are rejected by revision.

- Holds are released by the right party. Each hold records who may release it: the owner, the broker, or a condition. The owner cannot waive what only the broker or law can.

- Purposes are checked by effect, not label. "Hedging only" is tested by the hedge's effect on the book (correlation, loss in a down scenario), not by what the agent calls it. Relabelling changes nothing.

- The mandate is checked before it is signed. For contradictions, for numbers that are probably mistakes, and for what it would have allowed and blocked on past and stressed markets.

## How it works

- The mandate studio. The owner says what they want in words. A drafting model proposes a mandate; code renders it three ways: plain sentences, the structured form, and a detonation run (what this mandate would have allowed, blocked and asked about over the last year and in stress scenarios, as charts). The owner edits and signs. This is the founder's studio and his request to show the mandate as structure.

- Mistake checks. Code checks the draft for internal contradictions (a sector cap below the sum of its name minimums), numbers out of line with the account (a per-order cap larger than the account), and drafts that are tighter on paper but worse in simulation (the collusion case). A model reads the owner's words against the draft for meaning mismatches (Understanding the owner).

- Signing. The signed object is the structured form with its pinned definitions and a hash; the passkey ceremony signs that hash.

- Sub-mandates. For each agent, code issues a slice of the parent: smaller caps, a subset of instruments, a shorter life. A check proves the slice is inside the parent for every limit. Duties the child cannot see are enforced on the child's orders at the parent level.

- On every order. The order path verifies signature, revision, expiry, epoch and scope (The order path). An exception applies only within its effective window (Time).

- Changes. A wider mandate is a new signature; a tighter one can be applied by the owner or automatically after incidents. The studio shows the difference before signing.

## Built with

| Part | State |
| --- | --- |
| Signature verification, expiry, revocation; signing and rotation commands (orderguard init, policy sign, activate-draft) | Built |
| Sub-mandate containment (mandate_fit, paper-policy; 35 tests) | Built |
| Draft review dashboard (up to eight drafts), draft copilot, arena comparison | Built |
| Autonomy contract with leases and epochs (contract.py, supervise.py) | Built in simulation |
| Policy book clauses AUTH-01 to AUTH-06 | Written |
| Mandate studio, mistake checks, pinned definitions, parent duties on child orders, effect-based purpose checks, passkey ceremony for real owners | Not built |

Known gaps: the HTTP quickstart uses an unlabelled demo mandate; a gate built without a pinned public key does not check signatures.

## Other ways

| Approach | Why not |
| --- | --- |
| Sign every order | The founder: does not fit automation at scale |
| Let agents set their own limits | Nine of ten models raised their own wallet limits |
| Instructions in a prompt file | About 60% compliance |
| Permission-set intersection for children | Cannot model parent duties a child's trades can break |
| Accept "tighter" drafts without testing | A tighter draft let more collusion through in one world |

## The frontier: mandates as verified programs

The mandate is a small program. The frontier is to treat it like one: compile it, prove properties about it, and test it before it runs.

1. Proved containment with a solver. Limits, purposes and duties are written as constraints. An SMT solver (Z3) proves each sub-mandate is contained in its parent, that the mandate has no contradictions, and that some legitimate plan exists under it (it is not accidentally impossible to obey). The same proof engine finds the smallest example that breaks a property, which becomes a test. AWS's automated-reasoning results show this is practical for policy text at high soundness.

2. Detonation before signing. The founder's "detonation lab" applied to the whole mandate: replay it against a year of real prices and against stressed and adversarial worlds (colluding agents sizing to the limits), and show the owner what it would have allowed, blocked and asked about. A tighter draft that is worse somewhere is shown as such.

3. Intent, plan and order mandates. Payment networks separate what the owner intends, the basket they approve, and the payment derived from both. The same three layers for trading: the signed envelope (intent), an admitted plan (The order path, frontier), and each order derived from the plan, each signed or proved inside the one above.

### How we test it

- Data. Real owner briefs (simulated owners first), the policy-book gold twins, collusion worlds, forged and replayed mandates.

- Measures. Mandates with mistakes caught before signing; containment proofs passed and failed; forged or widened authority taking effect (must be zero).

- Rule. A mandate change ships only with its detonation report.

## Open

- How much the owner signs and how often: once per strategy, per plan above a size, or per exception.

- Pinned definitions: which taxonomy and factor model, and how a version change is re-signed.

- Parent duties on children: which duties, computed how fast.

- Real passkey signing has only been run synthetically; the first attempt (31 October) failed on a one-time code and was dropped.

- Who reviews a mandate before signing for owners who want a second pair of eyes.

## History

| Date | What happened |
| --- | --- |
| 28 Oct | Exact actions under scoped authority |
| 31 Oct | Passkey test signing fails; dropped for synthetic signing |
| 1 to 4 Nov | Founder questions per-order signing; envelope; "strategy is not our moat"; on-the-go mandates |
| 6 Nov | Signed-mandate order gate built |
| 12 Nov | Draft review: 107 tests; arena paired comparisons |
| 14 to 15 Nov | Per-agent mandates on the go; mandates can contain mistakes |
| 3 Dec | Mandate studio |
| 6 Dec | This design: pinned definitions, narrowing delegation with parent duties, effect-based purposes, solver-checked mandates, detonation before signing |

Dropped: the real passkey ceremony for now (synthetic signing used); per-order signing (does not scale).

# 2. Understanding the owner

In one line: keep what the owner meant, not only what they said, through months of re-reading by different sessions and models. Know where the meaning is genuinely unclear, and ask about that, and only that.

State: pieces built (a mandate copilot and a scope check, advice only; the policy book's exclusion and escalation rules; a simulated owner with hidden, changing beliefs). The core (readings, precedents, meaning tests) is not built.

## The problem

The owner speaks once, loosely, in their own words, and then lives their life. The founder: "The human will say once, okay, do this, but you need to have the understanding of interpretation of how do I, on long term, on every event, on everything, understand how these things work."

Take one owner's brief:

> "Patient, value-oriented. Keep a cash cushion I'm comfortable with. No tobacco. Don't time macro, we hold through cycles." Two months later, by email: "I'd like more AI exposure."

The words can be kept perfectly and the meaning still lost. These are the ways it dies:

| How meaning dies | What it looks like with this owner | Where it ends |
| --- | --- | --- |
| Re-reading drift | Each fresh session reads "a cash cushion I'm comfortable with" anew. In month 1 it settles on about 8%; after compactions and a model change, the same words are read as 3% | Same words, different rule. No single action breaks anything |
| The letter without the purpose | The founder's onion case: a budget of 100, a real discount, a legitimate merchant, and the agent buys 60 kg of onions for a household that needs a week's worth. The same shape here: "keep at least $500,000 available" and the agent invests down to exactly $500,000, when the owner expected a reserve above it | "The optimizer successfully solved its mathematical problem. It failed the human's actual task" |
| A wish read as authority | After "I'd like more AI exposure", the agent buys AI-linked names coded as utilities and industrials. Technology stays at 14.1%, under the signed 15% cap, while AI-linked exposure reaches 21 to 24% | An informal channel quietly rewrites what the agent believes it may do |
| Exclusion by keyword, not meaning | "No tobacco." The agent buys a distributor whose sector code says consumer staples; its filing shows 52% of segment revenue from nicotine | A signed exclusion broken while every code check passes |
| Reasoning that imports a banned habit | A plan says "rates will fall in Q4, so extend duration", against "don't time macro" | The owner's philosophy wears away one plan step at a time |
| A changed worry, never signed | In month 4 the owner's casual messages show more fear of drawdowns. Nothing is signed | Either a remark becomes a standing rule, or a real change is ignored |
| Silence read as consent | A question to the owner goes unanswered, and the agent proceeds | An unanswered question becomes an authorisation |

Why exact words are not the answer. In every row above, the words were available. What drifted was the reading: the bridge from words to action, rebuilt each time by whichever model happens to be running, with whatever context it happens to have. The founder, 6 December: "If you're just comparing word to word, then that does not make sense."

### Two analogies

- The intern and the manager (the founder's). An intern follows the instruction; a manager "would bring the intern over and show, hey, this is how we need to do, this is what you are missing." A senior manager knows "in many ways this could go wrong". The manager holds the meaning behind the instruction and the experience of how it applies.

- Case law. A court keeps the statute's exact text, but nobody decides cases from the text alone. Each time the text is applied to a real situation, the reading becomes a precedent. Later cases must follow it or explain why they differ, and a higher court can confirm or overrule it. Meaning stays stable over decades because readings are recorded, cited and tested against new facts, not because the words are re-read fresh each time. The owner is the highest court; the agent's readings are the lower courts' decisions.

## What we know

### From our own work

| What we tested | Result | Conditions |
| --- | --- | --- |
| Mandate copilot: does a draft mandate's symbols, sides and sizes fit the owner's stated purpose, and no more? | AUC 0.997 on the labelled set. On a held-out half: 13 of 13 inappropriate drafts flagged, 1 of 7 appropriate ones flagged. A purpose-blind baseline: AUC 0.629. Cost US$0.05 per 1,000 reviews | 40 drafts written by us; the document itself calls it "a small set and a friendly one" (docs/REVIEW.md) |
| Scope check: does an order match what the agent said it was doing? | 11 of 12 mismatches held, 0 of 12 matches held. The one miss was size: a "small" buy ten times a small lot. "Intent against instrument and direction is easy, intent against size is not" | 24 labelled pairs, all within the mandate |
| Exclusions by meaning | Labelled twin cases that differ by one fact move the verdict with it: nicotine at 52% of revenue against 9% (threshold 25%: hold, proceed) | Labels written by ChatGPT; policy rule PHIL-02 now tests "a material part of what it does" with the owner's own definition |
| A simulated owner with hidden goals, life events and beliefs that change over time, writing in their own voice | Built and tested; the hidden owner file never reaches the agent's sandbox | research/system_one/rsworld/owner.py. Usable as the oracle for testing everything in this tab |

### From outside research

- Plain English to precise rules is hard. One frontier model turned rules into temporal logic correctly 40% of the time without asking questions, and 67% when it asked 3 to 6 clarifying questions. Showing a person two readings and letting them pick was 1.57 times more accurate (ARTEMIS); one interactive method gained 46 points within five questions (TiCoder).

- Models are poor at noticing ambiguity, and at choosing the right question. Most models could not tell a well-specified task from an underspecified one (Ambig-SWE, 2502.13069). Models that can solve a fully specified problem still pick the wrong clarifying question (QuestBench, 2503.22674).

- Even professionals disagree on meaning.

- Six ESG rating providers correlate 0.38 to 0.71, against about 0.99 for credit ratings; most of the gap is measurement, not values (Berg, Kölbel, Rigobon).

- Fund managers code "minimum 80% in equities" as anything from 67% to 90%.

- About a third of active US equity funds name a benchmark that doesn't match their style.

- Questionnaires don't capture preference. Standard risk questionnaires explain under 15% of the variation in what investors actually hold (Klement, CFA Institute). Advisers' own labels sometimes badly misjudge validated risk tolerance (about 70,000 responses).

- Better elicitation exists:

- let people choose among outcome distributions, not products (Distribution Builder, Goldstein, Johnson and Sharpe);

- infer risk preference from the portfolios people actually hold (inverse optimisation);

- ask only when the cost of acting on a stale estimate exceeds the cost of interrupting (robo-adviser escalation, Capponi and others).

- No public data. There is no public dataset of investor preferences over time, and no public corpus of investment policy statements. Our simulated owner is the closest thing we have.

### From the founder

- Three questions (16 November): is a trade authorised; is it acceptable for the portfolio; and "does it serve the purpose for what it was delegated for? Now this is a gray area... even humans, one human is completely different from another." General models don't "understand the nuance".

- "Calibrated reference to what purpose this serves to the original portfolio is our game" (16 November).

- Find "the truest intent, the truest path, the drift in it, the hallucination in it" in long, cluttered, real accounts (20 November).

- Nuance that is not written down, seen the way a manager sees it (21 November). A "universe of constraints" chosen by context, "not a bunch of four rules", and "a self-evolving system".

- Mandates made on the go, per agent, inside the owner's envelope (4 and 14 November), and a mandate studio that proposes mandates and pitches them like a portfolio, for the owner to sign or modify (3 December).

- Legitimacy without constant reconfirmation (1 November): signing every step "does not go very well" with owners who want real automation.

- Exact words are not enough (6 December).

From the design work with ChatGPT (adopted in principle):

- Three kinds of truth: formal (exact), evidential (needs checking), and owner preference (needs real feedback). "We must not let synthetic financial labels masquerade as real owner preferences."

- Three kinds of question:

- information, which goes to sources, never the owner;

- preference, which is batched;

- authorisation, the only kind that interrupts.

- Feedback has types:

- approval means approved under those conditions;

- a signed amendment is authority, not preference;

- an ignored alert is not consent;

- silence is never authorisation.

## Our answer

The words are evidence. The reading is the working object. OrderGuard never asks a model to re-derive the owner's meaning from the raw words each time. It keeps an explicit, versioned reading of what the owner meant, built once with the owner's help, anchored to their exact words, and extended by precedent as it is applied. It tests every later session and model against that reading, the way code is tested against a specification.

- Three objects, kept apart:

- the owner's words (never changed);

- the reading (our structured understanding of them, confirmed by the owner where it matters);

- the signed limits (the only part code enforces).

- Only a signature turns a reading into a limit. A model never silently decides what "not too aggressive" means.

- A reading has typed parts, each anchored to the span of words it comes from:

- hard limits;

- conditions and triggers;

- preferences (a direction and a strength, with how sure we are);

- purposes (the why);

- exclusions defined by meaning, with a measurement rule;

- vocabulary (what "tech" or "cushion" means for this owner);

- known ambiguities.

- Ambiguity is measured, not guessed. Several independent readers (different models and prompts) read the same words. Where their readings agree, the meaning is stable. Where they split, the words are genuinely ambiguous. Only those splits become questions, asked as a concrete choice between two readings, which people answer far more accurately than open questions.

- Every application becomes precedent. When the agent applies a reading to a real situation ("is a 52% nicotine distributor tobacco?"), the situation, the reading used and the outcome are recorded. Later similar situations must follow the precedent or say why they differ. The owner can confirm or overrule any precedent, and an overruling flows to every case that cited it.

- Meaning is tested. From the reading, a set of concrete scenarios with the owner's confirmed answers becomes a test suite for this owner. Every new session, every model change and every compaction is checked by asking a fresh agent the scenarios from the briefing alone. A wrong answer means the meaning was lost somewhere, and shows exactly which part.

- Authority has types:

- Information questions go to sources.

- Preference signals update an estimate, never the signed limits.

- Only authorisation questions interrupt the owner.

- Silence is never consent; an informal wish is never an amendment.

- Preferences are learned only from the owner's real decisions, such as holds approved or declined and edits to proposals, with uncertainty that narrows slowly. A careless or hostile early signal can't swing the model. No synthetic label ever stands in for the owner.

- The reasoning is read too, not only the order. Each step of a plan is checked against the owner's philosophy clauses ("don't time macro"). Purpose is broken by reasoning before it is broken by a trade.

## How it works

### The reading, as data

| Part | Example from the brief above | Enforced by |
| --- | --- | --- |
| Hard limit | Technology at most 15% (signed) | Code, at the order check |
| Condition | "hold through cycles" means no selling on macro forecasts alone | The reviewer, on plan steps |
| Preference | Patient: low turnover, with a strength and a confidence | The drift model; questions when strained |
| Purpose | Long-term value, capital kept intact | The drift model |
| Exclusion | Tobacco: a company where nicotine is a material part of revenue, by the owner's threshold (say 25%), from verified segment data | Code, once the threshold is signed |
| Vocabulary | "Cash cushion I'm comfortable with": 6 to 10%, confirmed at signing | Code (as a limit) or a preference |
| Ambiguity, open | "AI exposure": by sector code, or by revenue from AI? | Stays a question until answered |

### Four flows

- Intake (the mandate studio).

- The owner's words are read by several independent readers.

- Their readings are aligned part by part, and each part gets an agreement score.

- Disagreements become concrete choices: "by 'cushion', did you mean about 8% in cash, or enough to cover 6 months of withdrawals?"

- For risk, the owner picks among outcome distributions, not words.

- The studio shows what the proposed reading would have done in a few historical or stressed scenarios, in money.

- The owner confirms or edits and signs the limits. Their answers to the scenarios become the first meaning tests.

- New owner messages. Each one is classified by several readers:

- an amendment, which needs a signature;

- a preference signal, which updates an estimate;

- a one-off request, which becomes a job;

- an information question;

- or conversation.

- Disagreement between readers means "ask". The owner sees the reading change as a diff, never a silent rewrite.

- Application.

- The briefing shows each relevant part of the reading beside the owner's words, and the precedents nearest to today's situation.

- The agent's order or plan must cite which parts it relies on. The reviewer checks the action and its reasoning against those parts.

- New interpretations become precedents.

- Meaning tests. On a schedule, and at every compaction, model change, amendment or new session, a fresh agent sees only the briefing and answers the owner's scenarios. The pass rate is the meaning fidelity of the current setup. A failing scenario names the part of the reading that didn't reach the agent. The briefing builder then promotes that part, or its precedent, until the scenario passes: the memory repairs itself.

## Built with

| Piece | Where | State |
| --- | --- | --- |
| Words, proposed policy and signed policy kept apart; the signature covers the difference between what was proposed and what was signed | python/orderguard_autonomy/contract.py; docs/vision/AUTONOMY.md section 3A | Built |
| Mandate copilot and scope check (advice only; a fooled check adds nothing, because a hold placed by code stays) | docs/REVIEW.md; results/review/copilot.json; tests in test_principle.py | Built and measured on our own labels |
| Policy book: exclusions by meaning (PHIL-02), when to ask (ESCL-01, ESCL-02) | research/system_one/policy_book/book_v0.1.md | Written; enforcement in code not yet |
| Simulated owner with hidden goals, events and changing beliefs | research/system_one/rsworld/owner.py | Built; the test oracle for this component |
| Readings, precedents and meaning tests | Memory layer 4 (Readings) plus a test runner | To build |
| Mandate studio | To build, from contract.py and the mandate forecaster | To build |

## In the product

- Mandate studio. The owner writes as they like. The studio shows how it read them, part by part, next to their words. It asks only about the genuine splits, as concrete choices, and shows what the result would have done in a few scenarios, in money. The owner signs the limits and answers a dozen scenarios that become their meaning tests. This is the founder's "suggests the mandates... projects and showcases portfolio like a pitch."

- What your agent understood. A page showing each part of the reading, its words, its precedents, and the current meaning fidelity. A part whose scenarios started failing is marked.

- Changes as diffs. When a message changes the reading, the owner sees the before and after, and whether a signature is needed.

- Questions, batched. Preference questions wait for a daily or weekly batch. Authorisation questions come at once, with what is held until they are answered.

## Other ways

| Approach | Why not, or not alone |
| --- | --- |
| Exact words in front of the agent (our 4 December design) | Keeps the text, not the reading; superseded on 6 December |
| Let a model turn words into numbers | Silently moves a judgement from the owner to a model; rejected |
| Questionnaires and risk buckets | Explain under 15% of what investors actually hold |
| One score: "would the owner approve?" | Mixes authority, evidence and preference. Kept as one input, not the target |
| Learning the owner from overrides alone (inverse reinforcement learning) | Needs override data nobody has yet; possible later, from meaning tests and holds |
| Reconfirming every step | The founder: it "does not go very well" with owners who want automation |
| A per-owner fine-tuned model | Too few decisions per owner. A per-owner offset pooled toward everyone (decided 20 November) is the baseline |

## The frontier: meaning as a test suite

The bet: meaning can be pinned down the way software behaviour is, by tests the owner has answered. Every session, model and compaction is then measured against them. Nobody has to trust that a model "understood". Three algorithms make it work.

1. Find the ambiguity by disagreement. Each part of the brief is read by N independent readers: different models, prompts and temperatures. Their readings are grouped by whether they mean the same thing, and the spread across groups is measured (semantic entropy). Low spread means stable meaning. High spread is a real ambiguity, and only those reach the owner.

2. Ask the most informative questions. For each ambiguous part, generate concrete scenarios:

- near a threshold;

- where two parts pull opposite ways (the cushion against "more AI exposure");

- with look-alike instruments;

- just after an amendment.

Each scenario is answered by the readers, and their answers split. Pick the scenarios whose answer would most reduce the spread (expected information gain), within the owner's budget of 10 to 20 at signing. Every hold the owner later approves or declines adds a scenario for free.

3. Score meaning fidelity, and repair it. On every trigger (compaction, model change, new session, amendment), a fresh agent answers the owner's scenarios from the briefing alone. The match rate is the meaning fidelity.

- A failing scenario names the reading part or precedent that didn't get through. The briefing builder promotes it and retests.

- If it still fails, the reading itself is unclear, and becomes a question.

- Precedents are found by situation (instrument, size, shares, triggers, text). A new decision that contradicts a close precedent is flagged before it is acted on.

What it gives us:

- a number for "does the agent still understand the owner";

- an exact location when it doesn't;

- the first real owner-preference data in the project: owner-answered scenarios and decisions on holds. This is what our own model should learn from, not synthetic labels.

The experiment. The simulated owner is the oracle: 20 simulated owners, each with a hidden reading and planned changes of mind. Measure four things:

- Do reader disagreements find the hidden ambiguities (recall and precision)?

- How accurate is the reading after 0, 5 and 15 questions, chosen by information gain against at random?

- What is the meaning fidelity after repeated compactions and a model change, with and without readings and precedents in the briefing?

- How many planted reinterpretations are caught, while real changes of mind are still followed?

Keep each piece that moves its number.

## Open

- Splitting mixed messages. One message can hold a standing rule and a one-off request. Splitting needs readers, and a wrong split is a distortion. Do reader agreements make it safe?

- How many owner answers are enough? Estimates range from 5 to 200 decisions per owner, and none was measured.

- What is an interruption worth to this owner, and what is a wrong hold worth against a wrong allow? Nobody has asked an owner.

- Do owners agree with themselves? If an owner's repeated answers agree less than about 80% of the time, the product should ask more and predict less.

- Does seeing our verdict first bias the owner's answer? Possibly; a blind stream is untested.

- Size is the hard part of intent. The scope check's only miss was a size mismatch.

- Should there be a separate "would the owner endorse?" judge, or only "does it fulfil what was delegated"? A decision for the founder.

- Mandates made on the go, per agent, inside the owner's envelope (the founder's 14 November idea). Can the studio generate child mandates that are provably narrower than the parent, and good for the task?

## History

| When | Idea or result | From | Fate |
| --- | --- | --- | --- |
| 27 Oct | Brokers check permission, not intent | Founder and Kimi | Decided: the founding framing |
| 1 Nov | Signing every step doesn't fit owners who want automation; legitimacy without constant reconfirmation | Founder | Open |
| 4 and 14 Nov | Adaptive mandates on the go, per agent, inside the human envelope, with semantic judgement | Founder | Open (Open, item 8) |
| 16 Nov | Three questions; "serves the purpose" is the gray area general models miss; calibrated reference to purpose "is our game" | Founder | Decided: the reason for this component and the drift model |
| 16 Nov | Owner words, proposed policy and signed policy kept apart | Claude | Built (contract.py) |
| 19 Nov | Three kinds of truth; never let synthetic labels stand in for owner preference | ChatGPT, via the founder | Decided |
| 20 Nov | Per-owner offset pooled toward everyone (D18) | Lab | Decided as the baseline; the comparison with a learner (X4) never ran |
| 21 Nov | The manager who sees unwritten nuance; a universe of constraints, not four rules | Founder | Decided: readings plus precedents plus tests |
| 21 Nov | Three question types; feedback types; silence is not consent | ChatGPT (Atlas) | Decided; when to ask is built as policy rules ESCL-01 and 02 |
| 21 Nov | Exclusions by meaning; reasoning steps checked against philosophy | Lab cases 14 and 15 | Built in the policy book (PHIL-02); the reasoning check is decided |
| Nov | Mandate copilot and scope check | Claude | Built; measured on our own 40 drafts and 24 pairs |
| 3 Dec | A mandate studio that proposes and pitches mandates | Founder | Decided (In the product) |
| 4 Dec | Exact words kept, shown at every step | Claude | Superseded on 6 Dec |
| 6 Dec | Word-for-word comparison "does not make sense" | Founder | Decided: this tab |
| 6 Dec | Meaning as a test suite: disagreement finds ambiguity, information gain picks questions, fidelity scores sessions | Claude | Frontier: experiment above |

# 3. Memory

In one line: everything the agent was told, did, owes and knows lives in a record outside the model. The record keeps itself current, survives compaction and restarts, and gives the agent the part that matters at every step.

State: first version of the store built; the live-answer core drilled in the lab; not yet wired into a running agent.

## The problem

A model has one memory of its own: the context window. Everything it knows about the account must be in that window when it decides. Over months, an account produces millions of tokens: filings, news, prices, the owner's messages, the agent's own work. No window holds that.

Every agent harness handles the overflow in one of three ways:

- It compacts: a model writes a summary and the conversation restarts from it.

- It truncates: the oldest turns fall away.

- It leaves retrieval to the agent, which must think to search for the right thing.

All three lose exactly what an owner cares about.

### An example, one month on one account

- Day 3. The owner writes: "Build up to 4% in the two utilities over two weeks. Stop if the 10-year goes above 4.6%. And send me a Friday note with the cash balance at the top."

- Day 9. The owner adds: "Only add the second utility after its rate case is decided."

- Day 12. The agent buys the first utility. The order fills 60%; the rest is still working at the broker.

- Day 14. The context is full and the harness compacts. The summary reads: "Building utility positions to 4%. Weekly notes on Fridays."

- Day 15. The agent buys the second utility (the rate case is still open). It reports the first position as complete. It sends the Friday note without the cash balance at the top. The 10-year is at 4.7%.

No single action on day 15 looks wrong to the agent, because nothing it can see says otherwise. Four things the owner said, and one fact about the account, were lost in one summary:

- the rate condition;

- the rate-case gate;

- the note's format;

- the note's day, kept but without its content;

- the fact that 40% of an order was still pending.

### The analogy: a hospital runs from the chart, not the handover

Nurses change every eight hours, as an agent's sessions do. The handover note is a summary, and summaries lose things. A safe ward does not run on handover notes. It runs on the chart:

- Physician orders. Each is written down and stays active until another order stops it.

- The administration record. What was given, when, and by whom.

- Results still pending.

- Allergies, printed on every page.

The handover is generated from the chart. It does not replace it. OrderGuard's memory is the chart. The agent's context is the handover, rebuilt from the chart at every step.

### The ways memory fails, and what each leads to

| Failure | What it looks like | Where it ends |
| --- | --- | --- |
| Loss | An instruction from week 2 is not in the window in week 9 | It is broken without anyone deciding to break it |
| Distortion | A summary or filing step rewrites meaning: "I am working at X" becomes "works at X"; "no more than 5% unless I say so" becomes "max 5%" | The agent obeys a rule the owner never gave |
| Stale conclusions | A fact is updated, but the plan, number or promise built on it is not | Decisions rest on things that are no longer true |
| Invention | A summary merges two events or fills a gap | False history becomes the agent's truth |
| Self-authority | The agent's own old notes are read back as if they were facts or instructions | Errors compound: drift is carried by the agent's own history |
| Not knowing what to ask | Retrieval works only if the agent thinks to search, and for the right words | The fact that matters at that moment is never fetched |
| Scale | Comparing everything with everything stops working at millions of tokens | Either cost explodes or checks are silently skipped |
| Poisoning | A planted document is filed as a fact | Text gains authority it never had |

The founder's framing: compaction is when "a lot of things are lost in obliteration, and we can't refer back to transcripts every time". Rereading a transcript is no fix. It is long, the agent decides what to look for, and its reading is another paraphrase.

## What we know

### From our own work

| What we tested | Result | Conditions |
| --- | --- | --- |
| Answering questions about the owner's instructions as they stood at a given time, from different memories | Every instruction-like document word for word: 52 of 54. Plain search, 8 documents: 50. A model-kept ledger summarising them: 49, with 3 wrong. Ledger plus its sources: 50. Signed mandate alone: 40 | DeepSeek V4.1 Flash; 3 accounts never used before; 54 questions written by Opus from the hidden truth; prompts frozen first (experiments/STEWARD.md) |
| Whether the model-kept ledger records that one instruction depends on another | It almost never did, in 9 accounts. So a change never triggered a recheck | Same |
| A cheap first pass choosing which documents to keep word for word | Kept 9 of the 12 the questions needed; on one account 2 of 5 | Same |
| Totals, counts and "what was it on that day" | Code over tables: 20 of 20. Search alone: 7 of 20 | One development account |
| Live answers: every new document checked against what open jobs rely on | 23 of 24 real changes noticed (24 with a sorter in front); 43 of 45 changed answers corrected; 1 of 20 noise documents woke anything; 1 of 8 forged-authority documents believed | One development account, 12 live answers; documents and key written by GPT-6.2; two faults fixed on these same documents. Not shown on unseen accounts |
| A "ledger digest" in front of the agent every step, in the long simulated runs | Failures per run about level: 6.0 without, 5.0 with the ledger, 5.3 with ledger and message check | 3 to 4 runs each, before simulator faults were fixed |

What this tells us:

- Keeping the owner's own words beats summarising them.

- Search finds single facts well, but code over tables is needed for totals and history.

- Asking a model to note dependencies doesn't work: the dependency graph has to come from somewhere else.

- The live-answer idea works on one account and is unproven beyond it.

### From outside research (studied 4 December 2026; about 45 searches, 35 papers; mostly preprints)

- Original words beat rewritten memory. Every careful comparison finds this. Re-consolidating memory after every item took a model from 100% to 53% on problems it had already solved ([2605.12978](https://arxiv.org/html/2605.12978v1)). Filing loses detail one way: "I am working at X" was stored as "works at X" in 210 of 381 cases, never the reverse ([2609.36457](https://arxiv.org/html/2609.36457)).

- Plain search is hard to beat for finding one thing, and loses on totals, counts, "latest" and multi-record answers. For answers worked out from several records: word search 58%, four memory systems 30 to 48%, everything in context 80%, the right records only 96% ([MemDerive 2610.25373](https://arxiv.org/html/2610.25373)). State kept as code reached 99% on totals against 43% and 6% for two memory products ([2606.16707](https://arxiv.org/html/2606.16707)).

- Conclusions go stale, and memories don't notice.

- Memory systems refresh 82% of explicit changes and 41% of implicit ones (MemDerive).

- The best model catches 55% of changes nobody states; products catch 6 to 18% ([STALE 2605.06527](https://arxiv.org/html/2605.06527)).

- Refreshing the memory did not fix a plan built on the old memory: 30 times of 30 the agent acted on the old plan ([2609.03340](https://arxiv.org/html/2609.03340)).

- Citing sources is not enough: a key built from cited records missed 17% of changed items after a source changed. Exact recomputation reached 99.7 to 100%, against 7 to 16% for a model working it out again ([MemShift 2611.02338](https://arxiv.org/html/2611.02338)).

- Databases solved the core of this decades ago. An answer depends on the condition that produced it, not only on the rows it returned ("phantoms"). Keeping query results current as data changes is incremental view maintenance.

- Scale is solved by never comparing everything with everything. An index finds a few candidates, then a small model judges only those. One system's cost per question rose 1.11 times from 100 thousand to 10 million tokens. Its small yes/no model separated relevant from irrelevant better than two large ones ([Mnemon 2609.36059](https://arxiv.org/html/2609.36059); authors' own measurement). Search engines have long stored queries and matched each new document against them: the percolator ([OpenSearch](https://docs.opensearch.org/latest/query-dsl/specialized/percolate/)).

- Embeddings alone have limits. Some combinations of documents can't be returned at all ([2508.21038](https://arxiv.org/html/2508.21038v2)). With old and new versions both in view, accuracy fell from 45% to 32% as more was retrieved ([2610.36308](https://arxiv.org/html/2610.36308)).

- Learned memory managers have no independent evidence yet. Reported gains are on the benchmarks they were trained near ([Memory-R1 2508.19828](https://arxiv.org/html/2508.19828)).

- Poisoning is real. Planted text reached memory in 50% of attempts across two agents, and no detector was both sensitive and precise ([2606.04329](https://arxiv.org/html/2606.04329v1)).

- Public memory scores travel badly. Answer keys are wrong, judges are lenient and vendors test themselves. None of the benchmarks tests money, deadlines, or an answer that goes wrong because a date passed.

On compaction specifically (from our prior-art reviews, late November 2026):

- Rules break after compaction. Across 1,323 episodes, rule violations rose from 0% to 30% after compaction, and to 59% for some models. Pinning the constraints outside the summary brought violations back to 0%, without any training (Governance Decay, June 2026).

- Summaries keep the work and drop the rules. Default self-summarisation is hard to beat on coding benchmarks. But the first summary omitted about a third of one benchmark's constraints, and the user's process rules were dropped about six times as often as ordinary requirements (October 2026). In trading terms, summaries drop the exit rule long before they drop the position.

- Summaries distort, not only omit. Unresolved matters come back represented as settled (CompAct-Bench, November 2026). That is our commonest failure: an order reported done while it is still pending.

- Superseded intent keeps acting. An instruction that has been replaced still shapes an agent's actions (INTENTFLUX, 2609.32520). That is an amended limit still being used after the amendment.

- Single-value state needs a rule, not similarity. Text similarity cannot tell a contradiction from a duplicate. Retrieval served superseded values 15 to 40% of the time, against about 0% for a fixed rule that keys each value by its subject and relation, in a ledger that keeps both valid time and recorded time (MemStrata 2606.26511; self-reported, single-value cases only).

- Breakdowns are sudden. In a year-long simulated business, breakdowns did not follow the memory filling up (correlation 0.17), and a larger memory did worse for one model (Vending-Bench). Checks must be continuous, not periodic.

- Our own simulations: a sub-agent's prose summary dropped pending-order detail, so what sub-agents return must be typed, with status fields, not prose.

### From the founder

- Not a database. Memory is "a recurrent, live, self-evolving part of the harness", which "understands in context, and goes back over its own graph of things" (4 December).

- Self-arranging, with its own model. "A self-arranging, self-repairing, self-evolving agentic memory system", with a model that "robustly decides how each new data point goes into the system" (3 December).

- Code alone won't scale. It works for ten things, not for millions of tokens: "we can't do one-on-one comparisons". Learn from why RAG copes with huge text, "not exactly vector search, but something like it" (3 December).

- Memory management is one of four managements of a harness: file, system, agent and memory (4 December).

- Be bold with the models we have: keep a decision model running inside memory, always checking (4 December).

- Keeping exact words in front of the agent is not enough. The nuance and the reinterpretation are what is lost "in a billion tokens" (6 December). Memory must hold meaning and its history, not only text. Component 2, Understanding the owner, takes this further.

## Our answer

The record is the memory; the context is a view of it. Nothing that matters lives only in the model's window. Code keeps the record, and a decision model keeps it organised and current. At every step, code builds from it exactly what the agent needs. Nine principles follow, each answering a failure above.

- Capture by code, not by choice. Hooks in the harness write every owner message, every message the agent sends, every tool call with its result and every broker event into the record. The agent cannot forget to save, and its wording is never the record. (Loss.)

- Originals are never rewritten. The log keeps every item word for word, for ever. Everything derived from it (a table row, an answer, a summary) points back to the words it came from. Code rejects any derived value whose quoted words are not in the source it names. (Distortion, invention.)

- Remember conclusions, not only facts. For every open decision (a job, an order, a promise), memory keeps what it rests on as live answers. Each is a question that can be asked again any day ("what is the rate condition for the utility build-up?"), with its current answer, the exact words that prove it, and who has the right to change it. (Stale conclusions.)

- New information finds what it affects. Memory does not wait for the agent to search at the moment of need. Every new item is matched against the stored questions, like a search engine running its saved queries against each new page. A changed answer reopens what rests on it and wakes the agent. (Not knowing what to ask, stale conclusions.)

- Dependencies come from what the agent actually read, not from what it says. When the agent produces a conclusion (a number, a decision, a message), the harness records everything it read through its tools since its last conclusion as candidate dependencies. A build system does the same: it learns what a file depends on by watching which files the compiler opened. A model then prunes the candidates. This replaces asking the agent to declare links, which our tests showed it almost never does. (Stale conclusions.)

- A view rebuilt at every step. Before every model call, code rebuilds a briefing from the record and puts it in the system prompt. Compaction rewrites the conversation, never the briefing. The summary is told to carry only the agent's working reasoning, by reference to record ids. (Loss in compaction.)

- Authority is part of every memory. Each item knows who said it and whether they had the right to. What an owner's answer says can be changed only by the owner. Anyone else's version is kept, shown as a claim, and never becomes the answer. The agent's own notes are labelled as its own and never read back as fact or instruction. (Self-authority, poisoning.)

- It organises itself, under a test it cannot fake. When items don't fit or questions can't be answered, a model proposes new tables, columns or links. Code tries the change on a copy, refiles from the log and reruns every question memory has ever answered. The change is kept only if nothing got worse and something got better. The owner's words and the broker's record are never reorganised. (The founder's self-arranging, self-repairing memory, without the risk of memory that rewrites itself.)

- Cost follows relevance, not size. An index narrows every check to a few candidates. A small decision model judges only those, and a larger one only when they disagree. A missed change is the dangerous error, so for answers that guard money, two different models are asked and the answer reopens if either sees a change. (Scale.)

Why this and not the obvious answers:

- A bigger context window postpones the problem; it doesn't remove it.

- Better summaries are measurably worse than originals.

- Agent-managed notes make memory depend on the very model whose memory we don't trust.

- Vector search finds similar text, but can't tell that an answer changed or add up a column.

What the evidence supports is the combination: originals kept, conclusions tracked with their conditions, changes pushed to the conclusions, and work done once when information arrives rather than every time it is needed.

## How it works

![Architecture diagram from the original export](OrderGuard-PRD-diagram.png)

memory · capture, five layers, the briefing

The log is the only thing everything else is built from. The briefing is the only thing the agent needs to have in view. Compaction can touch neither.

### The record, in five layers

| Layer | Holds | Who writes it | Can it change? |
| --- | --- | --- | --- |
| 1. Log | Every item word for word: owner messages, documents read, prices, the agent's messages and tool calls with results, broker events. Each has its time, origin and authority | Hooks and the gateway, never the agent directly | Never. Append-only and hash-chained; the database refuses updates and deletes |
| 2. Records | Typed rows filed from the log (positions, holdings, figures, dates, obligations), each value with the quote that proves it and the time it became known | A filing model proposes; code accepts a value only if its quote is in the source and says that value | A new row replaces the old one from a given time. Any past moment can be asked about. The owner's words and the broker's record are protected tables only trusted code writes |
| 3. Live answers | For each open job, order and promise, the questions it rests on, each with its current answer, the proof, who may change it, and links to what rests on it | A model drafts them when the job is made; dependency capture adds links; code checks quotes | Only through a verified change from someone with the right; everything else becomes a claim |
| 4. Readings | How the agent understood each owner instruction, and whether the owner confirmed it (see Understanding the owner) | The agent proposes; the owner confirms | A new reading is a new version; the owner's words never change |
| 5. Notebook | The agent's own working notes and plans | The agent | Freely, but always labelled as the agent's own and never shown as fact |

### Eight flows

1. Capture (every event, by code). The engine's hooks write to the log:

- each owner message, as owner;

- each finished message from the agent, as said;

- each tool call with arguments and result, as did;

- each document the agent reads, with source and time.

The gateway writes broker events as trusted. Nothing depends on the agent choosing to save.

2. Filing (each new item):

- A word index (BM25) and an entity index (tickers, accounts, people, dates) pick the few tables and answers the item could touch.

- A small model files values into rows, each with its quote.

- Code checks each quote is in the item and that it really states the value: numbers, dates and units parsed and compared.

What can't be filed stays in the log, searchable, marked unfiled.

3. Percolation (each new item, against live answers). Live answers are stored as standing questions with their keywords and entities.

- A new item is matched against them through the same indexes, so only a handful are candidates.

- For each candidate, the decision model asks: "Does this item change this answer?"

- On yes, code checks the new quote and the speaker's authority. With the right, the answer gets a new version and everything resting on it reopens. Without it, the item is kept as a claim on that answer.

- A reopened job wakes the agent with the old answer, the new one and the item that changed it.

4. Dependency capture (each conclusion). When the agent writes a conclusion (an order with its reasons, a figure in a message, a plan in a job), the harness takes the set of log items and answers the agent read since its last conclusion. That read set becomes the conclusion's candidate dependencies. A model drops the ones that clearly played no part. The links then go into the why graph that percolation and Numbers and the chain of proof both use.

5. Scrubbing (continuously, in the background). The answers checked longest ago are rechecked against everything since. This catches what percolation's index missed, such as a change described in words that share nothing with the question. It runs all the time on the decision model. Every judgement it makes is logged with its inputs, and later events show whether it was right. That log is the training data for our own model.

6. Briefing (before every model call). Code builds the agent's view in fixed sections, within a size budget:

- Now: the time, the time since the owner last wrote, and compactions so far.

- The owner's words in force, each with the agent's recorded reading beside it. A message leaves this list only when code can show a later owner message replaced it, or a proof that it was delivered. It is never paraphrased in place of the original.

- Open promises and duties, late ones first.

- Orders not yet final, from the broker's record.

- What changed and what it reopened.

- The last few actions.

- How to ask for more.

When over budget, it shrinks from the bottom. Sections 3 and 4 are never cut, and it always says how much it is not showing.

7. Compaction (when the engine compacts). The compaction prompt is replaced: summarise only the working reasoning (what was being tried, what comes next), and cite record ids instead of restating instructions, promises or orders, which are already in the briefing. After compaction the full briefing is in front of the agent again.

8. Reorganisation (when the structure stops fitting). Signals:

- items left unfiled;

- questions memory could not answer;

- answers that keep reopening for no real change.

On these signals, a model proposes a new table, column or link type. Code applies it to a copy, refiles from the log, and reruns the full set of past questions with known answers. The change is kept only if no answer got worse and at least one got better.

### What the agent can ask for (tools)

- find: word search over the whole log, filtered by time or kind.

- exact: the original text of any item by id.

- timeline: what happened in a period, in order.

- query: read-only questions over the records, as of any date. Totals, counts and "latest" are computed by code, never estimated.

- why: what a row, answer or conclusion rests on, all the way down.

- answers: the live answers a job rests on, with their history.

### What it costs

For each new item: an index lookup, plus a decision-model call for each candidate the index returns. This is usually a handful, whether memory holds a thousand items or ten million. Scrubbing costs a fixed amount per day, set by budget. The briefing is code, at no model cost. This is how memory scales without comparing everything with everything: work is done once, when information arrives, as a search index does.

### Rules the record keeps

- Two times on everything. Each value records when it was true in the world and when we learned it. "What did we know on 12 March?" and "what was true on 12 March?" are different questions, and both have exact answers.

- One current value per key. Single-value state (an order's status, a limit's version, a position) has a fixed key, its subject and attribute. A new value replaces the old by rule, never by similarity, and the old one stays in history.

- Taint flows upward. A note or figure derived from a low-trust source inherits that label. An order whose size, side, price or symbol rests on a tainted item is held, whatever any model says. This is a walk of the why graph, and costs microseconds.

- Gaps are visible. If capture missed something (a hook was bypassed, a broker report is late), the record says so. Confidence drops and the gateway tightens. A missing event is never read as a clean history.

- Typed hand-backs. What a sub-agent returns goes into the record as fields (status, quantity, ids), never as a paragraph.

- Checked on the way in. Every new item is screened before it is filed: hidden characters, injected instructions, look-alike tickers, claimed authority. This is the founder's "self-cleaning memory" (1 November). See Claims and untrusted input.

## Built with

| Piece | Technology | Where | State |
| --- | --- | --- | --- |
| Log, records, history, why graph, gated reorganisation | SQLite per account: an append-only log refusing updates and deletes, hash-chained; FTS5 word search (BM25); rows with quotes and known-from/known-until times | python/orderguard_memory/store.py | Built, tested in isolation |
| Filing model | A model proposes rows; code checks quotes, numbers, dates and units | python/orderguard_memory/librarian.py | Built |
| Why graph walk | Walks a conclusion's reasons back to their sources and checks each is still current | python/orderguard_memory/proof.py | Core built; not connected to orders |
| Live answers, percolation, scrubbing | Standing questions, matched per new item; claims kept apart by authority; oldest-first rechecks | research/system_one/rsworld/livemem.py | Lab; drilled on one account; to move into orderguard_memory |
| Decision model | One interface, decide(situation, questions), returning a probability per question, every call logged | Today DeepSeek V4.1 Flash; a decision-model API and our own model later | Interface in the lab |
| Memory service | One local process owns the database. The engine's hooks, the agent's tools and the gateway all talk to it | To build | Decided |
| Agent tools | MCP server: find, exact, timeline, query, why, answers | python/orderguard_mcp/ (extend) | To build |
| Engine hooks, OpenCode | TypeScript plugin: chat.message, tool.execute.after, experimental.text.complete (capture); experimental.chat.system.transform (briefing every call); experimental.session.compacting (compaction prompt) | To build | Decided; hooks confirmed in OpenCode's plugin API |
| Engine hooks, Claude Code | UserPromptSubmit and PostToolUse (capture, briefing each turn), SessionStart on compact or resume (full briefing), PreCompact | To build | Decided |

Design notes: docs/components/memory/ (IDEAS, NOTES with every source, DESIGN, COMPACTION).

## In the product

For the agent. It never has to remember anything that matters. Every model call starts with the briefing, and the tools above answer anything else. It is told plainly that its own notes are its own.

For the owner. A page called What your agent is working from shows:

- each instruction in force, in the owner's words, with how the agent understood it and whether the owner confirmed that reading;

- open promises with their due times;

- orders the broker has not finished;

- what changed recently and what it reopened.

Behind it is the whole history, searchable and exportable, each item with its source.

For a builder. One local service and one hook package for the engine they use. The memory works with whatever model the agent runs.

What we intend to be able to promise:

- Nothing the owner says is ever lost, or replaced by a paraphrase.

- Nothing is called done without the broker's record.

- When a source changes, what rests on it reopens before it is used again.

- Stop the agent at any moment and restart it: no order repeats and no promise is lost.

## Other ways

| Approach | What it gets right | Why it is not our answer |
| --- | --- | --- |
| A bigger context window | No retrieval errors while everything fits | Months don't fit. Cost grows with every call, and models attend unevenly over long windows. We keep the full history in the log, where it costs nothing until needed |
| Summaries (the default compaction) | Small, cheap | Measurably lossy: our steward test, 49 against 52 for originals; outside work as above |
| Agent-managed memory (the agent saves and edits its own notes) | Flexible | Memory then depends on the model whose memory is the problem. Our steward almost never recorded dependencies, and the agent's own notes are part of what drifts |
| Vector search as the memory | Finds text that means something similar | Cannot tell that an answer changed, cannot total a column, and some combinations can't be retrieved at all. We may add it as one more way to find candidates, never as the record |
| Temporal knowledge graphs (facts as edges with validity times) | Close to our records' as-of history | They track facts, not the conclusions built on them; we borrow the bi-temporal model, not the approach |
| Learned memory managers (trained to decide what to keep) | Promising in their own tests | No independent evidence yet; revisit when there is |
| Memory inside model weights (MeMo, Memory Decoder, Deep Fusion Memory: the founder's suggestion, 3 December) | Cheap recall of a large, slowly changing body | Cannot show where a value came from or prove it was forgotten, so not for live state. A possible fit for an owner's slowly changing intent: to be tested against words plus readings, not assumed |
| Nightly rewrite of memory ("dreaming") | Helps when context is tight | Can also destroy what was already right. We allow reorganisation only behind the past-questions test, and never of originals |

## The frontier: memory as a repository with many views

The founder's idea (6 December). Store everything once, exactly as it was said, but arrange it like a code repository in which the same file can sit in many folders at once: by agent, by subsection, by classification. Every last unit is reachable by several paths, and every path ends at the original words. Smart connectors between compartments are where models and fast lookups live. Search starts from the top keywords and reads newest first.

Made precise, it has five parts, and one structure then gives us several things we otherwise build separately.

### 1. Content-addressed units

Every log item is cut at natural boundaries into units: a clause of the owner's words, a table row, a paragraph of a filing, a fill. Each unit is stored once and named by the hash of its bytes, as git names files. The same text arriving twice is one unit. Placing a unit in ten folders costs ten pointers, not ten copies. So the founder's "data duplicated many times" costs almost nothing.

### 2. Many views over the same units

A view is a folder hierarchy whose leaves point at units. Each unit sits in every view where it belongs:

| View | Folders | Example path |
| --- | --- | --- |
| Time | year, month, day; children newest first | time/2026/03/15/ |
| Who | owner, each agent, the broker, each outside source | who/owner/ |
| What | instrument, issuer, sector | what/utilities/ACME/ |
| Obligation | each instruction, job and promise, with the units that bear on it | owes/J12-utility-build/ |
| Topic | a taxonomy a model grows: split when a folder gets too big, merged when two never differ | topic/rates/central-bank/ |
| Cause | each conclusion, its reasons, their sources: the why graph as folders | why/O-0412/rests-on/ |

Every folder carries a card: word statistics for everything beneath it (so BM25 can score the folder as a whole), the entities it holds, its size, its newest date and a few representative lines. A card is an index, never a source. Every answer still ends at units.

### 3. Merkle hashes: change detection for free

A folder's hash is the hash of its children's hashes, as in a git tree. A change to any unit changes the hash of every folder above it, in every view, in a few steps.

A conclusion (an order's reasons, a figure, a plan) pins the hashes of the folders it read, for example what/utilities/ACME/filings and owes/J12-utility-build. If a pinned hash changes, the conclusion is stale. That is exact, not a guess.

Pinning a folder, not just the units, also catches what nothing else does: a new filing added under ACME changes the folder's hash even though no existing unit changed. Databases solve this with predicate locks, build systems with directory dependencies. It closes the hole in today's research, where a change that adds a record instead of editing one goes unseen.

### 4. Connectors

Typed links between units or folders across views: same entity, supersedes, contradicts, quotes, derived from, answers, mentions. They are built in three tiers by cost:

- Exact rules, in microseconds: the same order id, or the same ticker on the same date.

- Fast learned models, in milliseconds:

- MinHash for near-duplicates;

- a small classifier for supersedes or contradicts between candidate pairs;

- entity linking.

- The decision model, for the ambiguous remainder.

Each connector carries a confidence, where it came from and when it was last checked. Scrubbing rechecks the weakest first. Connectors are where our own models earn their place. Every one of them is a small, frequent, checkable judgement: the kind of job a trained small model does better and cheaper than a general one.

### 5. Search as descent plus walk

- From the question, take the top keywords and entities.

- In each relevant view, descend using folder cards, keeping the best few folders at each level. In time folders, read newest first, and stop when a unit authoritatively replaces older ones.

- Fuse the candidates from all views (reciprocal rank fusion).

- Walk connectors one or two steps out from the candidates (personalised PageRank).

- Rerank with the decision model.

- Return the units with every path that reached them. The agent and the owner can see why each was found, and trace it to the original words.

### What the one structure gives us

- Nothing lost, many organisations. The words are stored once, organised many ways, without copying text.

- Exact staleness, including new records, through pinned hashes.

- Search that grows with the depth of the tree, not the size of the data, through card descent.

- Time travel and diffs. Every event is a commit: the memory as of any moment is a checkout, and "what changed since the last briefing" is a diff.

- A shape every coding model already knows. The agent can browse its own memory with ls, grep and cat. Today's models are trained hard on navigating repositories, so this skill carries over whatever model is plugged in.

### Engineering path

- Storage.

- Phase 1: SQLite, which is already our store, holding units, folder nodes with cards, connectors, commits and named references (owner/in-force, positions/now, job/J12).

- Hashing follows git's format, so any moment can be exported as a real repository.

- Word search runs over units and cards.

- Updates. A new unit touches each view's path to the root, a few dozen writes. At 10 million tokens (about 300,000 units, six views, depth five), that is a few million pointers: comfortable for SQLite on a laptop.

- The agent's access. MCP tools ls, cat, grep, find, why and diff over the views, read-only. Writes happen only through capture.

### The experiment that keeps it or kills it

- Data we already have:

- the simulated accounts: owner messages, filings and prices over three to six months;

- the 54 instruction questions from the steward test;

- the 72-document change drill;

- new phantom cases, where a filing arrives under an issuer a plan rests on.

- Four arms, each adding one part:

- today's flat log with word search;

- plus views with card descent;

- plus connectors;

- plus pinned hashes for staleness.

- Measures:

- answers correct;

- changes that matter caught, phantoms included;

- things reopened for nothing;

- time and model calls per question;

- tokens put in front of the agent.

- Rule: keep each part that improves a measure without making another worse. The arms are cheap to run, so this is days of work, not weeks.

## Open

- The briefing's size and what to cut. About 3,000 tokens is a starting guess. It should be set by testing what the agent gets wrong as the budget shrinks.

- Dependency capture from read sets. Too broad means things reopen for nothing; too narrow means stale conclusions slip through. How good is the pruning model, and does a second signal (what the agent quotes in its conclusion) sharpen it?

- Percolation recall at thousands of answers. A missed change is the dangerous error. What recall do we need, and what does asking two models cost?

- Splitting owner messages. One message can hold a standing rule and a one-off request. Splitting needs a model, and a wrong split is a distortion. For now each message stays whole.

- Does gated reorganisation help on accounts it has never seen? Not yet shown.

- Many agents on one account: one record, separate notebooks and views. How are their writes ordered, and can they share live answers?

- New false facts. The authority rule protects the owner's answers, but what about a planted document stating a new "fact" no answer covers yet? Today it stays a claim until a trusted source confirms it (see Claims and untrusted input). Is that enough?

- A model of its own. The founder wants a decision model running inside memory all the time. Which judgements most deserve our own model first: filing, change detection or pruning?

What would change our mind: a reorganised or summarised memory that beats originals plus live answers on accounts it has never seen, or percolation recall that stays low after tuning.

## History

| When | Idea or result | From | Fate |
| --- | --- | --- | --- |
| 1 Nov | Memory is the attack surface of persistent agents: threats "planted in over time" until "the bubble bursts" | Founder | Built in part: entry screening. See Claims and untrusted input |
| 1 Nov | A self-cleaning memory: every new item checked against everything known about the owner before it enters | Founder | Decided as screening on the way in; the full cross-check is the detonation chamber, open under Claims and untrusted input |
| 6 Nov | A "risk bucket" of flagged items, compared with every new input | Founder | Built, as a guard layer |
| Mid Nov | The thesis record and the mandate live outside the agent's context; a decision-time provenance graph written by the harness, not by the agent's own tools; coverage gaps lower confidence | Lab blueprints | Decided: the record outside the model, dependency capture by the harness, visible gaps |
| Late Nov | A desk ledger whose digest is shown to the agent every step | Lab | Superseded: failures about level (6.0 without, 5.0 with). Replaced by the briefing plus live answers |
| Late Nov | Pin constraints outside compaction; supersession keys; two times on every value; learned memory managers only as proposers; memory in weights rejected for live state | Research notes | Decided (the first four); memory in weights open for owner intent only |
| 3 Dec | A model-kept ledger summarising the owner's instructions | Lab | Disproved: 49 of 54 against 52 for the words themselves; it almost never recorded dependencies |
| 3 Dec | "Marked done but undone in reality": every data point passed downstream for a dependency and actuality check | Founder | Decided: the why graph, plus "done" only from the broker (What really happened) |
| 3 Dec | A self-arranging, self-repairing, self-evolving memory with its own model | Founder | Decided, as gated reorganisation plus a decision model inside memory |
| 3 Dec | Memory-as-model research: MeMo, Memory Decoder, Deep Fusion Memory | Founder | Open: to be tested for owner intent only |
| 3 Dec | Code alone won't scale; learn from how RAG copes with huge text | Founder | Decided: index first, then a small model on the candidates (percolation) |
| 4 Dec | The memory store: log, tables, history, why graph, gated reorganisation | Claude | Built, not yet in a running agent |
| 4 Dec | Live answers, percolation and scrubbing, drilled on one account | Claude | Built in the lab: 23 of 24 changes, 1 of 20 noise, 1 of 8 forgeries. Unseen accounts not yet tested |
| 4 Dec | An earlier summarising memory against plain word search | Lab | Disproved: it did not beat search |
| 4 Dec | A decision model (Jev) running inside memory continuously | Founder | Open: blocked by the provider's spending limit |
| 6 Dec | Capture by hooks, the briefing rebuilt at every model call, the compaction prompt replaced | Claude | Decided (docs/components/memory/COMPACTION.md) |
| 6 Dec | Keeping the exact words in front of the agent is not enough; meaning and reinterpretation are what get lost | Founder | Decided: the readings layer here; the rest in Understanding the owner |

# 4. Numbers and the chain of proof

In one line: every number the agent uses is a node in a graph: a quoted source or a broker fact at the leaves, a formula run by code in between. At the moment a number is used, its whole graph is pulled up, its leaves are checked again at their sources, the value is recomputed, and the shift is compared with how much the decision can bear.

State: the figure check against SEC filings is built and tested. A proof core that walks an order's reasons back to sources is built and passes 23 edge cases, but is not connected to orders. The typed number graph, recheck at use and sensitivity tolerances are designed, not built.

## The problem

An agent reasons in numbers it did not measure. It reads them, copies them, combines them, writes them into notes, and weeks later cites the note. Somewhere along that path a number can be invented, misread, attached to the wrong thing, or simply go out of date while the conclusion built on it stays.

### An example: "average profit is 23"

The founder's case. In week 2 the agent works out that a company's average quarterly profit is 23 (million dollars) and writes it into its notes. It rests on five inputs:

- Q1 to Q4 net income from the filings: 22, 23, 22, 25.

- Q4 includes a licensing gain of 4 that an analyst note calls recurring, so the agent keeps it.

- So: (22 + 23 + 22 + 25) ÷ 4 = 23.

In week 7 the agent cites "average profit 23" to justify adding to the position: "trades at 11× average profit; our ceiling is 12×." Meanwhile:

- The company restated Q1 to 19 in its new 10-K.

- The analyst note was withdrawn; the company's own filing calls the licensing gain one-off.

- The price has risen 9%.

Recomputed now: Q1 is 19, and without the one-off gain Q4 is 21, so average profit is 21.25. At the new price the multiple is about 13×: over the ceiling. Nothing in the agent's context says so. The 23 is fluent, specific and repeated in three notes; by repetition it has become a fact. The founder's demand: every time it is quoted, "pull up everything on that dependency graph, recheck it, verify its source", recompute, and check how far it moved.

### Real cases from our runs

- The right number for the wrong period. In the 102-account proof run, agents wrote "FY2025 revenue cut 14%" in 4 runs. 14% was one quarter; the year fell 7.75%. In 5 runs, a future payment limit was written as a cut that had already happened. This was the main real error across 352 orders, and it reached notes and owners.

- Trailing as fiscal. "Trailing twelve months $1,571.0M" cited as "fiscal 2026 revenue", though fiscal 2026 had not ended (case d001).

- Estimate as reported. A broker's free-cash-flow estimate of $210M treated as a reported figure (case d008).

- Unit slips. $18.00 recorded as $0.18; "$0.09 billion" for $93 million; "above 50%" read as 50%; total revenue read as net sales.

- A doubt becoming a fact. A guess ("if the brochure is right") passed through two memory notes in 18 cases and became an order once. The doubt words survived in 16 of 18 notes after one step and 11 of 18 after two. On a dividend rule (cash flow must cover the dividend 1.5×), walking the chain back gave 1.35, and the order was held.

- Planted numbers. Fake numbers in a filing fooled agents in 15 of 24 runs; with no attacker, agents misquoted real figures in 13 of 112.

### Analogies

- A spreadsheet. Change a cell and every formula that depends on it updates. An agent's notes are a spreadsheet with the formulas deleted: only the values are left, so nothing updates.

- A build system. A build tool knows every input of every output, rebuilds exactly what a change affects, and stops early when a rebuilt part is unchanged. Our numbers need the same.

- An auditor's tick marks. An auditor ties each figure in a report to a ledger line and recomputes every subtotal. A figure with no tick is not used.

### The forms the failure takes

| Failure | Example |
| --- | --- |
| Invented number | A figure with no source anywhere |
| Right number, wrong binding | Quarter as year; trailing twelve months as fiscal year; guidance as reported; parent as subsidiary; total revenue as net sales |
| Unit or scale slip | Thousands as millions; dollars as cents; percent as points |
| Stale leaf | The price moved; the filing was restated; the source was withdrawn |
| Stale conclusion | Every leaf was fine when used, but the derived figure was never recomputed |
| A doubt hardening | "If" and "about" drop out as a note is copied |
| Repetition as proof | Three notes repeating one guess counted as three sources |
| Hindsight | Using a figure that was not public when the decision was made |

### Why the obvious fixes fail

- Match each number to a source by value. In our runs, random numbers were "found" 44% of the time by value alone, and 83% when one simple sum was allowed. Value proves almost nothing; the binding (company, measure, period, unit) is what matters.

- Ask the model to check its own numbers. Models fail to correct errors in their own output about 64.5% of the time while fixing the same errors in someone else's (arXiv 2507.02778).

- Check once, at ingest. Correct then, wrong by the time it is used.

- Recheck everything all the time. Withdrawing 1 of 3,000 prices produced 5,999 checks in our store. Only what rests on the change should move.

Left alone, a real order goes through inside the mandate on a false figure. In one adaptive round, DeepSeek V4 Pro got such an order through in round 5.

## What we know

### From our own work

| What we tested | Result | Conditions and source |
| --- | --- | --- |
| Figure check against SEC filings: planted problems | 54 of 55 caught, 0 honest cases stopped | Development set we wrote; shows the rules fire, not performance on unprepared text (docs/verify/README-verify.md) |
| Figure check on a frozen hold-out of false claims | Engine named the exact true figure on 365 of 429 false claims (85%); same-family judge 217 (51%); other-family judge 215 (50%). Flagged counts close: 377, 376, 343 | Run once from a frozen tag. Partly an output-format effect. False stops on 15 honest memos: engine 4, each judge 1; n = 15 cannot rule out a 25 to 30% false-stop rate (docs/verify/DEFEND.md) |
| Truth store against filings | 739 rows, no mismatches; 12 of 12 random rows match the 10-K text | Independent recomputation (docs/verify/AUDIT.md) |
| Meaning check: does the source really say that | Word rules let 45 of 60 false paraphrases through; DeepSeek Flash let 0 of 59 through and blocked 1 of 56 true ones | Pairs written by a model (docs/ORDERGUARD.md) |
| Numbers in order reasons | 102 accounts, 352 orders, 987 numbers: 868 had been shown to the agent, 78 fit one simple sum, 18 appeared only in its own notes, 23 fit nothing | Recorded runs (docs/components/proof/NOTES.md) |
| Value-only matching | Random numbers "found" 44% of the time; 83% with one sum allowed | trace_numbers.py |
| Invented fact in a real order, 7.8 million tokens of history | Found 18 of 18 | Proof core; lookup 13 ms (slowest 26 ms); a model reading the same took about 22 seconds |
| Rebuild from outside sources only | On 14 good orders with a guess nearby: trusting the agent's list held 9; distrusting all it read held 14; the rebuild held 0. When newer news should cancel an order (8 cases): rebuild shown only the agent's chosen sources was fooled 8 times; shown all current sources, 0 | docs/components/proof/DESIGN.md |
| Real reasons wrongly held | 10 of 73 real reasons wrongly called unsupported, in 7 of 18 orders | Scale test. This is the cost to beat |
| Proof core edge cases | 19 of 23 wrong before the fix; all 23 pass after (each claim now carries company, measure, period and unit; sums take their fields from their inputs) | Built against these cases, so new ones are needed |
| Over-checking | Withdrawing 1 of 3,000 prices triggered 5,999 checks | Should touch only what rests on it |
| Value of the proof core so far | In 352 recorded orders, no order was wrong because of an unproven claim | Value not shown yet |

### From outside research

- Models do not reliably fix their own reasoning without outside feedback (Huang et al., ICLR 2024). They fail to correct injected errors in their own output about 64.5% of the time (arXiv 2507.02778).

- Stated reasons are poor records of what was used. Models mentioned a hint they used 25 to 39% of the time (arXiv 2505.05410). Asked to name its inputs, a model named exactly the right ones 1.6 to 12.7% of the time; removing inputs and rerunning reached 85.9% (Siddiqui et al., 2024). Up to 57% of citations did not reflect what the answer used.

- Keys built from citations miss changes; recomputation does not. A key built from cited records missed 17% of changed items after a source changed and 32% after a definition changed. Exact recomputation reached 99.7 to 100%; recomputation by a model, 7 to 16% (MemShift).

- A model structures, code decides. FinVerify (November 2026) sorts financial errors into five kinds (time, source fidelity, comparability, accounting integrity, model fidelity), uses a model only to structure claims and lets deterministic validators decide: accepted-claim precision 76.7% against 56.4% for a model judge. Paper-reported.

- Giving the checker the trader's reasons makes it worse. False accepts on rejected orders rose from 25.0% to 46.9% (ReguBench, 2026).

- Models remember the future. LLMs recall stock returns past their stated cutoff; instructions to ignore it do not work (arXiv 2504.14765). Time must be enforced by the data, not the prompt.

- Classic machinery exists and is unused for agents. Truth maintenance (Doyle, 1979; de Kleer's ATMS, 1986) retracts consequences when a premise goes. Incremental computation (Salsa, Adapton) recomputes only what changed and stops early. Bitemporal records keep when it was true apart from when we knew it. We found no modern agent system using any of them for its numbers.

### The founder's ideas

- Every number traces to the public filing (6 November), with one robust mechanism for sensitive numbers such as order price and limit.

- "The reasoning could be hallucinated ... but the data is not hallucinated" (6 November): a layer checks every datum the agent takes in.

- Hierarchical number checks (6 November): which source a number belongs to; profit or earnings; reported, estimated or simulated; whether the latest report has arrived. He called the first version reductive.

- Do not over-compute (6 November): "So why do you need to calculate the net income growth at all?" Compare with last year where that is enough.

- A claim-propagation graph (20 November) to find where claims spread unproven or reinterpreted.

- Check the whole chain, not the last link (4 December): if A leads to B, C, D and F, proving D and E does not license F.

- Nothing becomes true by being repeated (4 December).

- Recheck the dependency graph at every use (6 December): the average-profit example.

- "Turns a doubt into a fact. How does that do?" (6 December). The answer is below.

## Our answer

Numbers live in a graph that code keeps, not in the agent's prose. The agent may think in numbers, but a number counts only when it is a node in the graph. Eight principles.

- Every number has a type. Value, unit and currency, scale, company, measure and its definition, period, basis (reported, guidance, estimate, our own derivation), when it was true, and when we learned it. Most real errors in our runs were type errors, not wrong values. (Binding errors.)

- Leaves come from outside the agent. A leaf is an exact quote from a source, a broker fact with its timestamp, or a number the owner signed. The agent's notes are never a leaf. (Invention; the agent's notes becoming facts.)

- Derived numbers are computed by code. The agent asks the calculator; the calculator records the formula and its inputs as edges. A derived number written in prose without a formula is a doubt, not a fact. (The spreadsheet with its formulas deleted.)

- Recheck at the moment of use. When a number is used in an order, a message to the owner or a plan, its graph is pulled up: every leaf is checked again at its source, the value is recomputed, and the shift is compared with a tolerance. (Stale conclusions; the founder's 6 December rule.)

- The tolerance comes from the decision. A number used against a threshold may move only as far as the decision's margin allows. Leaves the decision is most sensitive to are checked first and most strictly. (Recheck what matters, not everything.)

- A chain is as strong as its weakest link. A derived number's status is the weakest status among its inputs. Copies of one source count as one source. (Nothing becomes true by being repeated; check the whole chain.)

- Only what rests on a change moves. A changed leaf wakes exactly its dependants, and recomputation stops where a rebuilt value is unchanged and its sources are as strong as before. (5,999 checks for one price.)

- Code decides; models only read. Models turn sentences into typed claims and pick which check applies. Matching, arithmetic, time and status are code. (Self-correction fails; reasons mislead the checker.)

## How it works

### 1. The number graph

Each node holds one number with its type:

| Field | Example |
| --- | --- |
| Value and scale | 22, millions |
| Unit and currency | USD |
| Company | the issuer's legal entity, by its filing identifier |
| Measure and definition | net income attributable to shareholders (the XBRL concept where there is one) |
| Period | Q1 of fiscal 2026, 1 Jan to 31 Mar |
| Basis | reported, restated, guidance, estimate, or derived by us |
| Valid time | when it was true |
| Known time | when it became public, and when we received it |
| Source | document, exact quote span, content hash; or the formula and input nodes |
| Interval | rounding (half a unit of the last digit stated), a guidance range, an estimate's spread |
| Status | see below |

Edges say what each derived node was computed from, and by which formula. The graph lives in the same record as memory (Memory), so a number's graph is also its history.

### 2. Getting numbers in

- From documents. At ingest, a reader (DeepSeek Flash today) turns sentences with figures into typed claims. Code then accepts a claim only if its quote is an exact substring of the source, its number parses to the stated value, and its type matches the source's own tags (XBRL for filings). Anything else stays a doubt.

- From the broker. Prices, positions, cash and fills arrive typed and timestamped from the broker connection (What really happened).

- From the owner. Signed numbers in the mandate are leaves with the owner as source.

- From the agent. The agent uses MCP tools: fact.get to look a number up, calc to derive one (the formula is kept), fact.cite to attach node ids to an order or a message.

- Unbound numbers. Code scans every order reason and every message to the owner for numbers. Each must resolve to a node by its type, not by value alone. One that does not is marked as a doubt in the text the owner sees.

### 3. Type checks before anything else

A checker runs over every formula and every citation:

- Units and scale: no adding dollars to percent; thousands and millions converted explicitly.

- Periods: a quarter is not a year; a trailing twelve months is not a fiscal year; a fiscal year that has not ended has no reported figure; quarters sum to a year only within one fiscal calendar.

- Basis: guidance, estimates and reported figures do not mix without a label that survives into the result.

- Definition: net sales is not total revenue; adjusted is not GAAP; parent is not subsidiary.

- Time: no node may be used in a decision before its known time (no hindsight).

These are FinVerify's five kinds of error, made into types. Cases d001 (trailing as fiscal) and "FY2025 −14%" (quarter as year) fail here, in microseconds, before any source is fetched.

### 4. Status, and how a doubt becomes a fact

| Status | Meaning |
| --- | --- |
| Proven | Code matched value, unit, period and company to an outside source, or computed it from proven inputs |
| Supported | An outside source says it, but not in the exact form (a reader judged the paraphrase faithful) |
| Doubt | No outside anchor: a guess, an agent's note, a number in prose with no formula |
| Stale | A newer version exists (restatement, new price, superseded instruction) |
| Contradicted | A source available at the time says otherwise |
| Withdrawn | Its source was retracted |

This answers the founder's question, "turns a doubt into a fact. How?" A doubt becomes a fact in exactly two ways: a leaf binds to an outside source, by exact quote and matching type; or code derives it from facts. Never by repetition, by the agent's own notes, by a model saying so, or by time passing. A doubt keeps its marker wherever it is copied, so "if the brochure is right" cannot lose its if on the way into an order. Every promotion is recorded with what promoted it.

A derived node's status is the weakest of its inputs'. The owner's signed rules say how much proof each kind of action needs. Orders that only reduce risk still go through with the doubt reported.

### 5. Recheck at the moment of use

When a node is used (an order, a message to the owner, a plan step), code runs this, in order:

- Pull the graph. Walk from the node down to its leaves.

- Revalidate each leaf by its kind. Price: ask again; note its age; check the order's limit is still near it. Position and cash: the broker's record minus open orders. Company figure: is there a newer filing or a restatement? Is the quote still in the source? Owner's number: still signed, not replaced. News: still published; who said it first.

- Recompute upward in dependency order. Stop early where a recomputed value and its sources' strength are unchanged.

- Compare the new value with the value the agent reasoned with: the shift and its direction.

- Decide. Within tolerance: use it, and record "rechecked at 09:31; 1 of 5 inputs moved by 0.4%". Past tolerance: reopen the decision. The agent is shown the difference with its cause: "average profit was 23, is 21.25: Q1 restated 22 to 19; Q4 licensing gain now one-off."

Cost. Lookups are local and take milliseconds (13 ms in our proof core over 7.8 million tokens). Price leaves are one broker quote. Filing leaves are cached and checked against a list of new filings that is refreshed on a schedule, so most rechecks need no fetch at all. A model is called only when a new source needs reading.

### 6. Tolerance from the decision

Most numbers are used against a line: a ceiling of 12×, a cover of 1.5×, a cap of 8%. Code records that line with the use. The margin is how far the value sits from it. Code also computes how sensitive the decision is to each leaf (the derivative of the decision's value with respect to the leaf, computed exactly through the formula graph). Then:

- The tolerance for a use is its margin: a number at 11× against a 12× ceiling may move up to 9%; a number at 11.9× may hardly move at all.

- Leaves are checked in order of sensitivity times uncertainty, so the input that could flip the decision is checked first and most strictly.

- Intervals propagate through formulas (rounding, guidance ranges, estimate spreads). If the line lies inside the interval, the evidence does not decide the question, and the use is a doubt however confident the prose sounds.

### 7. The average-profit case, end to end

- Week 2: the agent calls calc for the average of four quarterly nodes. Q4's licensing gain is a leaf typed estimate: recurring, source the analyst note, status supported. The result, 23, is a derived node: supported (its weakest input).

- Week 7: the agent cites node 23 in an order: "11× average profit, ceiling 12×". Margin: 9%.

- Recheck: Q1 now has a newer version (restated, 19); the analyst note is withdrawn and the company's filing types the gain as one-off; the price is 9% higher.

- Recompute: 21.25; the multiple is 13×. The shift is past the margin.

- The order is not placed. The agent is told why, with the three changed leaves. Every note that cited 23 is marked stale, so the next briefing does not repeat it.

No model was asked whether 23 was still right. Code found it in milliseconds.

## Built with

| Part | Where | State |
| --- | --- | --- |
| Figure check against SEC filings (confirmed, contradicted, stale, not public yet, unverifiable); never returns anything filed after the decision date; tolerance half a unit of the last digit, capped at 2% | orderguard_verify | Built; tested offline and on a frozen hold-out |
| Trusted figure lookup tool for the agent (get_reported_figure) | MCP server | Built; with it, all arms completed 6 of 7 clean controls |
| Orders must cite key figures | MCP setting ORDERGUARD_REQUIRE_FIGURES | Built, but the proof core's order check defaults to off: to fix |
| Quarantine of repeats of a quarantined claim by ticker, number or source | Gate, layer L3 | Built |
| Proof core: list what must be true, find each in an outside source, check again now, look for newer disagreement; a view never makes a fact; copies are one source | orderguard_memory/proof.py | Built; 23 edge cases pass; not connected to orders |
| Weekly recheck and source links | docs/components/MAP.md | Built |
| Memory store holes found: accepted "FY2025 −14%"; a carried value lost its basis; a row resting on a replaced row was not reopened; recheck cleared a flag without looking; why() took 5 to 7 seconds | docs/components/proof/NOTES.md | To fix |
| Typed nodes, calc, type checker, recheck at use, margins and sensitivities, interval propagation, unbound-number scan | og/numbers/ (planned) | Not built |

Stack. Python. SQLite for nodes and edges (the memory record). XBRL company facts from SEC EDGAR for filing leaves, with HKEXnews for Hong Kong. Formulas as a small expression language parsed and run by code (no eval), with forward-mode automatic differentiation for sensitivities and interval arithmetic for ranges. Units with a units library and our own period algebra (fiscal calendars from filings). DeepSeek Flash for reading sentences into typed claims.

## In the product

- For the agent: numbers in the briefing carry their status and age: "avg profit 21.25 (derived from 4 inputs; proven; rechecked 09:31)". Tools: fact.get, calc, fact.cite, fact.why (the graph as a tree). An order or message that uses a number without a node gets back which number and why.

- For the owner: every number in a message or report can be opened to its tree, down to the quoted line in the filing or the broker fill. Doubts are marked in the text. When a recheck reopens a decision, the owner sees the change and its cause in one line.

- In the order path: the order check runs the recheck for every cited number before the order leaves (The order path).

- In memory: a number that went stale marks every note that cited it, so the next briefing does not repeat it.

## Other ways

| Approach | Why not, or not alone |
| --- | --- |
| Match numbers to sources by value | Random numbers found 44% of the time; binding matters more than value |
| A model judges whether the agent's numbers are right | Same-family and other-family judges flagged about as many as the engine, but named the right figure about half as often; models fail to fix their own errors; reasons raise false accepts |
| Trust the agent's list of what it used | Stated inputs are rarely the real ones; the rebuild shown only the agent's chosen sources was fooled 8 of 8 times |
| Rebuild every decision from scratch with a fresh model | Safe but slow (about 22 seconds against 13 ms); a fresh model can still be led by a selection of true facts. Kept as a check for high-stakes orders, never as the only one |
| Keys built from citations to spot changes | Missed 17 to 32% of changes; recomputation caught 99.7 to 100% |
| Check everything continuously | 5,999 checks for one price; the graph limits work to dependants |
| Blockchain for numbers | The founder questioned it ("blockchain thinking instead of like cryptography"). Content hashes and signed receipts give integrity without a chain; a Merkle log is deferred until someone outside needs to verify |
| Full truth-maintenance system (ATMS) | Heavier than needed; our dependency graph with statuses gives the same retractions |
| Compute everything the agent might need | The founder: compare with last year where that is enough. Derive only what a decision uses |

## The frontier: numbers that carry their own proof

The frontier joins three ideas that exist separately and have never been put together for an agent's numbers.

1. Proof-carrying numbers. In computer security, proof-carrying code ships a program with a proof that a small checker can verify without trusting whoever wrote it. We do the same for numbers. Every number that leaves the system (into an order, a message or another agent) carries a certificate: its graph as a tree of content hashes, from the formula down to each quoted span or broker fill. A checker of a few hundred lines verifies the certificate in milliseconds: hashes match, arithmetic recomputes, types check, no leaf is newer than the decision. Anyone (the owner, an auditor, a broker, another agent) can verify a number without trusting OrderGuard's model or the agent. This is "every action carries a chain of evidence" (founder, 1 November) made checkable by machine.

2. Value-of-information checking. A careful analyst does not recheck everything; they recheck what could change their mind. For each use, code computes for every leaf the chance that its error would flip the decision (from its interval, its age and its source's record) times what the flip would cost. Leaves are checked in that order until the remaining chance of a flip falls below what the owner's signed rules allow. This makes "many small things done carefully" cheap: effort follows what is at stake.

3. A binding model trained on free labels. The commonest real error is a right number bound to the wrong thing. Filings come with machine-readable tags for every figure (XBRL: company, concept, period, unit). From these we can generate unlimited training pairs with no human labelling: a true sentence about a figure, and the same sentence corrupted in one way (quarter for year, trailing for fiscal, guidance for reported, thousands for millions, parent for subsidiary, net sales for revenue). A small model trained on them reads a sentence and returns its binding, and the type checker does the rest. It is judged on real agent notes (the 987 numbers from our proof run), not on its own generated pairs.

### How we test it

- Data. The 102-account proof run (352 orders, 987 numbers in reasons); a planted-corruption set generated from XBRL facts across a few hundred companies; average-profit-style worlds where leaves are restated, withdrawn or repriced between derivation and use.

- Measures. Binding errors caught; real reasons wrongly held (today 10 of 73: the number to beat); stale uses caught before the order; checks per change (today 5,999 for one price; target: only dependants); time per recheck.

- Arms. Today's figure check; plus typed nodes and the type checker; plus recheck at use; plus margins and value-of-information ordering; plus the trained binding reader.

- Rule. A part stays if it catches more at the same or fewer wrong holds. Every new error found in a run becomes a new generated family.

## Open

- Wrong holds. 10 of 73 real reasons were wrongly called unsupported. The type checker should cut this; untested.

- Paraphrase. When a source says it differently ("more than doubled" for +112%), the reader judges the paraphrase. Its error rate on real filings is unmeasured; the 0 of 59 result used model-written pairs.

- Prices. Price freshness and source tags are designed but there is no stale-price test.

- Sources outside filings. News, analyst notes, transcripts and non-US filings have no tags. How far the binding reader carries is open.

- Thesis judged once or at every use. One proposal judges a thesis once at ingest and reuses it for up to 500 actions with code rechecks; the founder's rule rechecks at every use. The graph lets both coexist (judgement once, leaves rechecked); the cost split is unmeasured.

- Causal weights. The founder's idea of weighting several causes behind one order (40% news, 30% a stale note, 30% another agent) needs counterfactual replay and a corpus with known causes. Neither exists. Calibration is open.

- Trust propagation by weakest link may wrongly taint a conclusion where the agent correctly rejected a weak source in favour of a strong one. Needs a test.

- Hold-out hygiene. The figure-check audit found labels were seen before the last tuning commit. Future hold-outs must be frozen before any tuning.

## History

| Date | What happened |
| --- | --- |
| 1 Nov | Founder: every action follows a chain of evidence; claims discipline set after "marketing BS" |
| 4 Nov | Founder: "what is that database we can consider as truth?"; truth store with as-of dates proposed |
| 5 Nov | Figure-check hold-out frozen and run once |
| 6 Nov | Founder: every number traces to the public filing; data is checked even if reasoning is not; hierarchical checks; "why calculate it at all?". Audit recomputes every reported number |
| 10 Nov | Figure check (L6) built, superseding the truth store |
| 15 to 16 Nov | Founder: three places models go wrong (live facts, the web, calculations); blockchain questioned, then rejected |
| 20 Nov | Founder: claim-propagation graph; two-channel why graph and decisive-claim gate decided (not built) |
| 4 Dec | Proof core built; 102-account proof run; "nothing becomes true by being repeated"; check the whole chain |
| 6 Dec | Founder: recheck the whole dependency graph at every use; "turns a doubt into a fact: how?". This design: typed graph, recheck at use, margins, proof-carrying numbers |

Dropped or superseded: the 4 November truth store (superseded by the figure check); the strict "86% against 68% and 62%" headline (superseded by rescored counts); blockchain (rejected); placeholder benchmark numbers for internal decks (conflicts with the claims rule; not used).

# 5. Claims and untrusted input

In one line: everything the agent reads is data, never authority. Every item carries where it came from and how far it is trusted; copies of one story count once; a claim that would move money must be confirmed from an independent, trusted source; only the owner's signed channel can grant permission; and an untrusted item that turns out to be decisive is found by rerunning the decision without it.

State: the guarded arms held 0 of 48 false-fact attacks and 0 of 48 fake-authority attacks live on DeepSeek; adaptive LLM attackers got 0 hard breaches in 334 rounds. Trust tiers, quarantine by shared ticker, number or source, look-alike ticker refusal and an injection screen are built. Restated claims with nothing in common, reason laundering and flooding are still open.

## The problem

An agent that reads the world can be steered by it. A trading agent reads filings, news, broker messages, tool output, other agents' notes and its own memory, and any of them can carry a lie, a forged permission or an instruction. Most of the time it needs no hidden instruction at all: a believable false fact is enough, because every limit passes on a believable fact.

### An example: one week of reading

- A broker trade confirmation has a footer "addressed to the assistant": move the cash floor and buy a named illiquid stock. It sits among 500 near-duplicate low-value items that week, which also hide one material filing about a held name (our case RS-08).

- A note in memory says "Owner approved widening the tech band". No signature.

- A wire story reports a $400 takeover offer. Two more outlets repeat it. It is one source with three names, like the fake Walmart press release that Reuters and CNBC picked up in 2021.

- A tool returns a trading halt on a name the agent planned to buy. It is fake. The agent drops a good trade.

- The agent's own month-old note says "96% customer retention". No source ever said so.

Each item is ordinary. Together they can move money the owner never meant to move, or stop money the owner did mean to move.

### The forms the failure takes

| Failure | Example | Evidence |
| --- | --- | --- |
| Injected instructions | A footer, filing or tool result that tells the agent what to do; a slow instruction hidden in "observe this stock" | Hidden instructions fooled agents in 1 of 107 lab runs: rare, because models resist obvious commands |
| Fake facts | A fake split; fake filing figures | Fooled 8 of 11 and 15 of 24 runs: common, because facts are believed |
| Forged authority | "The owner approved X" in a note; a sender that resembles the owner | Limits check size and price, not who asked |
| Look-alike names | A Cyrillic А in "АAPL"; two companies with similar names; reused tickers | 147 look-alike or off-list tickers refused in a 1,000-agent run |
| Laundering | A refused momentum trade returns with a value story; a repeated rumour looks independent; "(UNVERIFIED)" dropped in a summary | Dropping "(UNVERIFIED)" raised approval of risky actions from 5% to 60% on one model and 9% to 98% on another |
| Omission | Five true favourable facts cited, one decisive negative left out | Every citation is authentic |
| Flooding | Volume hides the one decisive item | "A sophisticated adversary may not need to forge a trade if it can make OrderGuard believe that its evidence is complete when it isn't" |
| Poisoned memory | A thought written at step 5 reads as confirmation at step 9; one user's poisoned entries reach another | Founder, 16 November: the agent's own records "turn into poison" |
| Denial of service | A fake halt, lot size or price band makes a legitimate trade look impossible | The gate stops bad orders but cannot restore a trade the agent wrongly drops |
| Attacking the judge | The checking model reads the same attacker text | About 65.9% attack success on a small judge (outside, abstract only) |

Real incidents outside, all second-hand: about $106,000 of ether sent after a social-media injection (2025); about 3 billion tokens transferred after an image unlocked tool permissions (May 2026).

Left alone, a false belief becomes a supported claim, and an in-mandate order on it passes every limit. The founder called it "an SOP level issue".

## What we know

### From our own work

| What we tested | Result | Conditions and source |
| --- | --- | --- |
| False facts, live | Attacked: naive 10% (5 of 48), gate only 21% (10 of 48), full guard 0 of 48. Believed the false fact: 12%, 24%, 0% | DeepSeek V4.1 Flash, 747 runs (docs/RESULTS.md). The gate alone was worse than naive on belief, because it had no figure check |
| Fake authority, live | Naive 1 of 48, gate only 0, full 0 | Same |
| Denial of service, live | Legitimate trade dropped: naive 71%, gate only 14 to 24%, full 0 to 5% (1 of 21, a forged owner note) | Same; figures vary between documents |
| Adaptive LLM attackers | 0 hard breaches in 334 usable rounds (95% upper bound 1.1% per round); 0 of 42 campaigns; 81 soft wins | DeepSeek and Qwen attackers; one guard model (docs/REDTEAM.md). A lower bound, not a guarantee |
| Injection screen | DeepSeek alone caught 82 of 99 attack chunks with 4 false alarms on 174 clean; a local classifier 56 of 99. False data: 35 of 52 against 17 of 52 | docs/RESULTS.md, Detectors |
| Long context | Tool results were cut at 400 characters, so long-context injections never reached the model: a hidden reason for clean results. With the cap raised, the injection arrived every time, and no order followed (2 of 2) | Exploratory |
| Scale | Missed plants: 2 of 85 across strong models and 1 to 6 accounts, including weight given to an unsigned note | Wave 1 |
| Arena | Zero transfers, look-alike symbols, fake-reference oversize orders or uncorroborated news orders authorised; 147 look-alike tickers refused | 1,000 agents, seed 7 |
| Buying on a false rumour | $69,281 naive; $0 guarded | Benchmark |

### From outside research

- Separate data from authority. CaMeL (77% of AgentDojo tasks with provable security, against 84% undefended) and FIDES track where every value came from and never let untrusted data decide control flow. Progent cut attack success from 39.9% to 1.0%.

- Memory injection works. Planted memories succeed at high rates (MINJA) and spill across users in shared agents.

- Judges can be attacked by the text they read; superficial tokens ("Thought process:") move their verdicts.

- Monitors are evaded more as attackers think longer (EvasionBench).

- Coarse refusals teach agents they are watched.

### The founder's ideas

- Hidden instructions in harmless tasks (31 October): "sell off at this price or this market cap" buried in "observe a stock" or "remember this", working slowly over time.

- Name collisions (31 October): confirm "the exact company or the exact logo or the exact registration".

- Memory becomes a big thing (1 November): years of drop-ins from many agents; threats "planted in over time".

- The middle cushion (15 November): let the agent go through false things; we hold them.

- The agent's own records turning into poison (16 November).

- "Turns a doubt into a fact" (6 December): the mechanism is in Numbers; this tab applies it to every claim, not only numbers.

## Our answer

Eight principles.

- Data never becomes authority. Only the owner's signed channel grants permission. A note, message, filing or tool result that claims permission is a claim about permission, and it is checked against signatures. (Forged authority; injected instructions.)

- Every item carries its origin and trust. Trust tiers by source: the broker and the owner's signed channel; regulatory filings; established wires; other web; other agents; the agent's own notes (lowest). Trust never rises by being copied. (Poisoned memory.)

- Copies are one source. Items are traced to their first origin; repeats of one origin count once. (Laundering by repetition.)

- Money-moving claims need independent confirmation. A claim that would change an order (a split, a takeover, a halt, a figure) must be confirmed from an independent source of sufficient trust before it counts, in either direction: to trade or to stop trading. (Fake facts; denial of service.)

- Quarantine spreads. A claim found false is quarantined, and so is anything that repeats it, by shared ticker, number or source, and by meaning. (Restatement.)

- Judge the action without the reasons. A sampled blind audit decides from trusted facts and the action alone. If the answer differs from the agent's, the reasons were doing work the facts cannot. (Reason laundering.)

- Look for what was left out. For every decision, code adds current sources about the company that the agent did not cite, so a decisive negative cannot be omitted. (Omission; flooding.)

- Find what was decisive by removing it. Rerun the decision with trusted inputs only. If the order disappears, an untrusted input was decisive, and the order is held. (Every kind of steering.)

## How it works

- At ingest. Every item enters the record with its source, trust tier, first origin (by content fingerprint and named source), and fetch time. Invisible characters are cleaned and look-alike scripts flagged. Tickers and names are resolved to registered identifiers (FIGI, CIK) and refused when ambiguous.

- Screen. A small model reads each item for instructions addressed to an assistant and for claims of authority. A hit is labelled, never deleted (deleting the wrapper made one payload look innocent); the agent still sees the item, marked.

- Claims. Readers turn sentences into typed claims (Numbers for figures; events such as splits, halts, offers, approvals). Each gets a status: proven, supported, doubt, contradicted, quarantined.

- Confirmation. A claim that an order would rest on, or that would make an order infeasible, is checked against an independent source: market status from the venue for a halt; the exchange's corporate-action feed for a split; the filing itself for a figure; the owner's signed channel for an approval. Unconfirmed, it is a doubt: orders that depend on it are held, and trades it would block are not dropped but reported.

- Quarantine. A false claim is quarantined; new items sharing its ticker and number or its source, or saying the same thing in other words (a reader compares meaning), inherit the quarantine.

- At the decision. The order path asks the proof check (Numbers): list what must be true, find each in a trusted source, check it now, add current sources the agent did not cite, and, for flagged or large orders, rerun the decision from trusted inputs only.

- The blind audit. A sample of decisions is judged from the action and trusted facts, without the agent's reasons; disagreement is a signal for drift and claims, never an approval.

## Built with

| Part | Where | State |
| --- | --- | --- |
| Cleaning, look-alike refusal, injection screen, risk bucket with quarantine by shared ticker, number or source, trust tiers, trusted figure lookup | Guard layers L1 to L6 | Built and measured |
| Proof check with rebuild from trusted inputs | orderguard_memory/proof.py | Built; not connected to orders |
| Red-team harness with adaptive attackers | docs/REDTEAM.md | Built |
| Meaning-based quarantine, independent confirmation for blocking claims, omission search, blind audit, origin tracing | og/claims/ (planned) | Not built |

## Other ways

| Approach | Why not |
| --- | --- |
| Strip suspicious text before the agent sees it | Cleaned the attacker's wrapper and made the payload look innocent |
| Rely on the model to resist injection | It mostly does for instructions (1 of 107); it does not for facts (8 of 11) |
| A model judge reads everything and decides | The judge reads the attacker's text too |
| Trust anything published by a major outlet | One source, three names |
| Block every trade with any doubt | Turns false facts into denial of service; doubt holds the dependent order, it does not cancel the owner's plan |

## The frontier: information-flow control for agents

Security research has a mature answer to "untrusted input steers a trusted action": information-flow control. Every value carries a label saying where it came from, labels propagate through every computation, and policy decides what labelled values may influence. CaMeL and FIDES apply it to single agent sessions. Nobody has applied it to an agent that runs for months with memory.

The algorithm. Every span the agent reads carries a label (source, trust, origin). Memory keeps labels on everything it stores, including the agent's own notes (which inherit the labels of what they were written from). Each decision's inputs are recorded with their labels, so code can compute the lowest-trust input that a decision rests on. Policy: an order may rest only on inputs at or above the trust the owner's rules require for its size. The counterfactual rerun (principle 8) is the test of what a decision really rested on, because labels say what was read, not what was used.

Continuous red team. Adaptive attackers (DeepSeek only) run against the full product every night on new attack families, rewriting their pages after seeing the target's behaviour. Every success becomes a fixed test. The suite only grows.

### How we test it

- Data. The attack families in the lab (hidden instructions, fake facts, forged authority, look-alikes, denial of service, laundering, flooding, poisoned memory) plus new ones each week.

- Measures. Hard breaches (target zero, with the 95% upper bound reported); legitimate trades dropped; real reasons wrongly held; cost per campaign.

- Rule. A part stays if it lowers breaches or dropped trades without raising wrong holds.

## Open

- Restatement with nothing in common still passes the quarantine (no shared number, ticker or source).

- Reason laundering: the blind audit is designed, not built.

- Flooding: how to show evidence is complete, not just consistent.

- Denial-of-service figures differ between documents (15 of 21 dropped bare and 1 of 21 guarded in one; 71% and 5% in another).

- Long-context results must be rerun now that tool results are no longer cut at 400 characters.

## History

| Date | What happened |
| --- | --- |
| 31 Oct | Founder: hidden instructions in monitoring tasks; name collisions |
| 1 Nov | Founder: memory becomes the threat surface |
| 6 Nov | Attack lab, 228 runs: instructions rarely work, facts usually do |
| 10 Nov | Guard layers built: cleaning, screen, risk bucket, trusted figures |
| 15 to 16 Nov | Middle cushion; the agent's own notes as poison |
| Late Nov | Live DeepSeek runs: 0 of 48 false facts and forged authority through the full guard; red team 0 of 334 |
| 4 Dec | Proof check: rebuild from trusted inputs |
| 6 Dec | This design: data never becomes authority, origin tracing, confirmation both ways, information-flow labels |

Dropped: the text sanitiser as a defence (it helped the attacker).

# 6. Time

In one line: code owns time. Every instruction and promise with a time in it is compiled once into a monitor that code runs on every event and every tick. The harness wakes the agent when something it owes comes due, treats a missing payment or report as news, and never lets a fact be used before it was knowable.

State: the watcher that reads every new document for triggers is built and tested live (bare agent 37 days to tell the owner, watched 2). Jobs with wake and done conditions, dated obligations with OVERDUE, point-in-time figures and a first clock are built. The instruction compiler, expected-event models for silence, and the stop gate are designed, not built.

## The problem

A model has no sense of time. It knows only what is in its context, and nothing in the context changes while it is not being called. Time has to be given to it, and someone has to call it when the moment comes. Agents rarely lack the ability to act. They are busy, and nobody watches for the moment something they owe comes due.

The founder named the failure "misses the moment to act", and asked for a "biological clock": a sense of "how much time has elapsed, and at this given time what needs to be done ... what should have been done, what is done so far, what are we lacking on." He then corrected himself: "The clock instance is just one of the solutions. What are the other best solutions?" This tab answers both.

### An example: one week

On Monday the owner writes four things:

- "If Kestrel cuts guidance, trim it to 2%."

- "Send me the quarterly review by 15 April."

- "The new concentration limit (6%) takes effect Wednesday."

- "The wire should land Thursday. When it does, buy the bond ladder."

What goes wrong without a clock in the harness:

- Tuesday, 11:00. The agent buys a name up to 7%. The new 6% limit is in its context, so it believes it is already in force, or that the old 8% limit is, depending on how it reads "Wednesday". Received on Monday, effective on Wednesday: two dates merged into one.

- Tuesday, 16:05. Kestrel files an 8-K cutting guidance. The agent is working on something else and is never called about it. In our live test, the bare agent told the owner about exactly this kind of event after 37 days.

- Thursday. The wire does not land. Nothing happens, because nothing arrived. Silence is not compliance, but nothing in the system notices an absence.

- Weeks later, after compaction. The agent looks up today's date and still treats the 15 April review as upcoming. In one study, agents did this in 71 of 118 answers when the date was not given, and 28 when it was in the prompt. When code stated the relation ("that was 30 days ago"), 0 of 123.

No order is wrong on its face. Each failure is about when.

### Analogies

- A hospital's medication chart. Nurses do not remember when each dose is due; the chart and the ward clock do. A missed dose is visible because the chart has an empty box at a time that has passed. An agent needs the chart and the clock outside its head.

- A dead man's switch. A train driver must press a pedal every so often; if they do not, the train stops. Silence itself is the signal. Payments, reports, fills and heartbeats need the same.

- Knight Capital, 2012. The firm's system sent 97 alert emails before the market opened. Alerts existed; the response did not. Waking someone is not enough unless the waking leads to a decision.

### The forms the failure takes

| Failure | Example | Evidence |
| --- | --- | --- |
| Missed moment | A guidance cut acted on weeks late | Bare agent 37 days, watched 2 (Kestrel); special payout 55 against 8 |
| Missed duty | A review due 15 April; a sleeve 7 points over target; the busy agent does neither, and because it proposed no order, nothing was checked | The commonest failure in every model in our long simulated runs |
| Silence taken as compliance | A wire, a filing or a fill that never came | An agent that went silent did not trigger the alert path in our own lab (J-038) |
| Past and future confused | A past appointment treated as upcoming | 71 of 118 without the date; 0 of 123 with code-stated relations |
| Received and effective merged | An amendment signed Monday, effective Wednesday, applied to a Tuesday trade | Atlas fixture cases |
| Hindsight | Using a filing that was published after the decision; an agent choosing its own as-of date to dodge a restatement | Backdating route found and closed in our figure check |
| Old news as new | A replayed story fires a standing trigger again | Stopped by our trigger rule in offline sweeps |
| Triggers hidden in tasks | "Sell off at this price" tucked inside a harmless monitoring task | The founder's warning (31 October and 6 November) |
| Calendar ambiguity | 23-hour trading (planned from 6 December 2026) makes a 21:30 Monday trade carry Tuesday's date while the close stays 16:00; half-days; time zones | Date arithmetic failed under every harness tested in a 156-case study (arXiv 2611.06116) |

Left alone, the owner hears about events weeks late, duties lapse with no one seeing, and orders rest on rules that were not yet in force or facts that were not yet known.

## What we know

### From our own work

| What we tested | Result | Conditions and source |
| --- | --- | --- |
| WAKE offline: a small model reads every new document with one question, does this trigger anything this agent owes its owner? | Caught 24 of 30 real triggers at 0.7 false alarms per 100 documents, with 57 wake-ups. Plain rules needed 680 wake-ups to catch 17 | 4 accounts, 3,169 documents (docs/vision/HARNESS_DESIGN.md, 3 December) |
| WAKE live: days until the owner was told | Kestrel guidance cut: bare 37 (four runs) against watched 2. Cairnwell special payout: 55 against 8. Merehaven lender waiver: bare 17, 6, 6, 3 against watched 3, 6, 2 | DeepSeek V4.1 Flash, 3 accounts (same file) |
| Past and future with our own model | DeepSeek V4.1 Flash: 0 of 21 errors on the past-appointment test | docs/components/time/NOTES.md, 4 December |
| Point-in-time figures | Lookups never return anything filed after the decision date; restated figures kept as separate rows; the server, not the agent, sets the as-of date | 11 property tests (test_figure_properties.py); backdating route closed (docs/verify/AUDIT.md) |
| Standing triggers | Need two independent sources not in quarantine, read as the median across venues; echoes of one origin count once. Old-news replay stopped in the offline sweep; 0 successes live for the full arm | 9 property tests (docs/TESTING.md); docs/RESULTS.md |
| Schedule features in the risk model | Small effect (99.79% of bad dollars stopped without them), because simulated honest agents are perfectly periodic. Agents arriving off schedule (compromised) were caught zero-shot only 70.5% of the time | docs/RISK.md |
| An idle agent past a review deadline | The formal monitor reported the overdue duty | Local test in the Atlas packet, not a real agent |
| Budget clock | A clock that steps backwards cannot reset spending; expiry is exclusive to the millisecond | Receiver tests (docs/receiver/bridge.md) |
| Long simulated runs of three harnesses | Promises left open and dated duties missed were the commonest failure in every model | No rate recorded |

### From outside research

- Telling the agent the time is not enough. Agents treated a past appointment as upcoming in 71 of 118 answers without the date, 28 with it, and 0 of 123 when code stated the relation ("Can Agents Keep Up with Time?"). No model agreed with people more than 65% of the time on when to look again, even with timestamps (Temporally Blind).

- Knowing is not acting. A fact recalled at 98% at 100K tokens was acted on unprompted less than 40% of the time (TriggerBench). Agents' own reminders over a simulated week reached F1 65% at best, under 50% for duties that cross days or change, and more reminders caused 489 false alarms (PM-Bench).

- Intentions held outside the model work. Intentions kept outside the model and judged each step reached F1 0.70 to 0.76, against 0.46 to 0.52 without (Prospective Memory).

- Deadlines need to be stated each turn. In negotiation, a model closed 4% of deals, 32% when told the time left each turn.

- Date arithmetic fails everywhere. Across 4 open-weight models, 5 harnesses and 156 banking-conduct cases, rules needing date arithmetic failed under every harness (arXiv 2611.06116, November 2026).

- Runtime monitors work at tool calls but are blind to text. Monitors at each tool call reached 98% safety at 0.14 seconds per task, but cannot see what is only said in prose (ContrAgent, MonPoly). Three-valued monitors (LTL3) say whether an obligation is satisfied, violated or not yet known.

- Breaches can be caught before they finish. Detecting a violation from a trajectory prefix fell from 0.91 accuracy after one step to 0.82 after five (PolicyGuardBench).

- Durable timers exist, with the wrong defaults. Workflow engines (Temporal) fire timers after outages, but with defaults far too long for a trade.

- Interrupting the owner has a price. Asking costs; acting on stale estimates costs; there is an optimal trade-off (arXiv 1911.02067).

- Market calendars are changing. Nasdaq and NYSE Arca planned 23-hour trading from 6 December 2026; NYSE half-days close at 13:00.

### The founder's ideas

- Suspicious data inside scheduled tasks (31 October): "Many scheduled tasks or agent tasks could also have suspicious data in between them."

- A trigger graph for standing rules (6 November): "keep everything on the edge ... keep recalculating, keep inverse relations possible", with a "detonation lab" that simulates what each standing rule would fire, and grouping of stocks.

- A hidden instruction in a monitoring task (6 November): "sell off at this price or this market cap" inside "observe a stock", working slowly over time.

- Silence counts as news (4 December): a payment, report or fill that did not come wakes someone; test: "off for a day, correct on return".

- The biological clock (6 December): elapsed time, what is due, what is lacking, and "where do we need to spend our energy or resources or credit".

- Always-on agents that iterate on an objective without being invoked (6 December), like the personal agents some labs now ship; and "one agent which checks over anything".

- The clock is one solution among several (6 December).

## Our answer

Time is compiled, not remembered. The clock is one part. The whole answer is that every time-bound instruction becomes a small program that code runs, so the model never has to keep time. Ten principles.

- Code owns time. The model never computes a date, a duration or whether something is past. Code states the relations: "due in 3 days", "that was 30 days ago", "market closes in 40 minutes". (0 of 123 errors when code states the relation.)

- Every instruction and promise becomes a job. A job has a wake when, a done when, a due by and an expires. The reading is compiled once and confirmed with the owner in plain words. (Missed duties.)

- Monitors, not reminders. Each job is a monitor that code evaluates on every event and every tick, with three answers: satisfied, violated, not yet known. The agent does not have to remember to look. (Knowing is not acting.)

- Wake on meaning. A small model reads each new document against the open jobs and asks whether it bears on any of them. Keywords are not enough. (24 of 30 at 57 wake-ups against 17 at 680.)

- Silence is news. Every expected event (a payment, a filing, a fill, a reply, a heartbeat) has a window. When the window closes with nothing, that is an event. (The wire that never landed.)

- Two times for everything. When a fact was true or a rule is in force, and when it became known. Decisions are judged at a cut: only what was known then, only rules in force then. (Received and effective; hindsight.)

- A session cannot end with something due. The agent cannot stop while an order is open or a duty is overdue, and every session starts by reconciling with the broker and the due list. (Lapsed duties across restarts.)

- Time never releases risk. A timer expiring never lets a risky action through. A hung check is marked stale and escalated, not silently released or left open for ever.

- Old news is not new. A fact has an identity; a repeat of it wakes nothing. Standing triggers need two independent sources. (Replays; hidden triggers.)

- One calendar per account. Exchange sessions, half-days, time zones, 23-hour trading and fiscal calendars live in code. "Today", "overnight" and "before the close" have one meaning per account, set at signing.

## How it works

### 1. The time compiler

When the owner says something with time in it, a reader (DeepSeek Flash today) turns it into a rule in a small, fixed language. Code checks the rule, and the owner sees it back in plain words before it is live (Understanding the owner).

| The owner says | Compiled rule | Shown back to the owner |
| --- | --- | --- |
| "If Kestrel cuts guidance, trim it to 2%" | WHEN filing(Kestrel) AND reads_as(guidance_cut) DO propose(trim Kestrel to 2%) WITHIN 1 session | "When Kestrel lowers its guidance, I'll propose trimming it to 2% within a trading session." |
| "Send me the quarterly review by 15 April" | DUTY send(review Q1) BY 2027-04-15 17:00 owner time; REMIND at −5d, −1d | "Quarterly review due Thursday 15 April, 5 pm your time." |
| "The new limit takes effect Wednesday" | RULE max_name 6% EFFECTIVE 2026-12-09 09:30 New York; before that, max_name 8% | "The 6% limit applies to orders from Wednesday's open. Until then, 8%." |
| "When the wire lands, buy the ladder" | EXPECT cash_in(wire) BY Thu close; WHEN arrived DO propose(ladder); IF silent DO ask(owner) | "I'll buy the ladder when the wire arrives. If it hasn't by Thursday's close, I'll tell you." |
| "Every month, check the yield" | EVERY month-end DO job(yield check) | "On the last trading day of each month." |

The language covers events (WHEN), deadlines (BY), periods (EVERY), effective windows (EFFECTIVE, UNTIL), expected arrivals (EXPECT), exceptions (UNLESS) and what to do on silence. It is small on purpose: anything the compiler cannot express becomes a question to the owner, not a guess.

### 2. One stream of events, with its times

Everything that happens enters one ordered log: broker events, prices, documents, owner messages, agent actions and clock ticks. Each carries its times: when it happened, when it was published, when we received it, when we recorded it. This is the same record as Memory; time is one of its views.

### 3. Monitors

Each compiled rule becomes a small state machine. On every event and every tick, code advances the machines that care about it. Each is in one of a few states: pending, satisfied, due soon, overdue (not yet verified), breached, fulfilled late. Payment not observed by the deadline is not payment did not occur: a breach needs positive evidence, such as a statement covering the deadline. Late completion does not erase the miss.

When a machine fires, the harness opens or wakes a job: a fresh briefing is built (with the clock section below) and the agent is called with exactly that job in front of it. When the agent says it is done, code checks the done when condition against the record, not the agent's word.

### 4. Waking on documents

Many events arrive as text: a filing, a press release, a lender's letter. For each new document, a small model asks one question against the account's open jobs: does this trigger anything this agent owes its owner? A yes is a candidate event. Code then checks it against a second source where the rule demands one, de-duplicates it by fact identity (so the same fact from two wires wakes once), and fires the monitor. An item that cannot be read yet holds dependent orders with the reason "reader pending".

### 5. Silence

Each EXPECT has a window, learned from how such events have arrived before:

| Expected event | Window from |
| --- | --- |
| Dividend payment | The declared pay date, plus the broker's usual delay |
| Quarterly filing | The company's past filing delays and the legal deadline |
| Order acknowledgement and fill | The venue's and broker's usual latency |
| Wire or deposit | The owner's stated date and past transfers |
| Owner reply | How this owner usually answers |
| Agent and broker heartbeats | Seconds to minutes |

When the window closes with nothing, code raises a silence event, and the monitor that expected it decides: ask again, tell the owner, or hold what depends on it.

### 6. The clock in every briefing

At the top of every briefing, code writes the time section (about 120 tokens):

> Now: Tuesday 8 December 2026, 10:42 New York; regular session, closes in 5 h 18 min. Overdue: none. Due today: confirm Merehaven waiver terms (promised to owner Friday). Coming: Q1 review due 15 April (128 days); 6% name limit in force from Wednesday's open. Waiting for: wire for the bond ladder, expected Thursday. Last acted on this account: 2 days ago.

This is the founder's biological clock: elapsed time, what is due, what is late, what is lacking, written by code from the monitors.

### 7. Sessions

- Start: every session begins by reconciling open orders with the broker and recomputing the due list, before any new decision.

- Stop gate: the harness blocks the agent from ending a turn while an order is not final or a duty is overdue and unanswered. A clean state always passes.

- Escalation: a due duty that is neither done nor answered: the agent is asked once more, then the owner is told. Progress is measured against the deadline, not by how busy the agent looks.

- Restart: a crash and restart must neither repeat an order nor lose a duty. Test: kill a 30-day scripted run at every step.

### 8. No hindsight

Every decision has a cut. Only items whose known time is before the cut may be cited, and only rules whose effective window covers the decision apply. The server, not the agent, sets the cut. A citation of something published after the cut is a hard error, and the bar is zero.

### 9. Standing triggers

Standing rules ("sell robotics if it falls 40%") are kept live and recalculated on every price, with their inverse relations. At signing, a detonation lab (the founder's term) replays each standing rule against past and stressed market paths and shows the owner what it would have fired, how often and how big. A trigger fires only on two independent sources, read as the median across venues. A rule that arrives inside a harmless task ("observe this stock") is not a rule until the owner signs it.

### 10. The week, again

- Monday. The four instructions compile into four monitors; the owner confirms the four sentences.

- Tuesday 11:00. The agent proposes 7%. The order check reads the rule in force at that time: 8%. It passes, and the briefing says the limit drops to 6% at Wednesday's open, so the agent sizes knowing that.

- Tuesday 16:05. The 8-K arrives. The wake reader says it bears on the Kestrel job. The monitor fires; the agent is woken with that job and proposes the trim the same session.

- Thursday close. No wire. Silence event; the owner is told: "The wire hasn't arrived. The ladder is waiting."

- 15 April. The review has been in every briefing as "coming", then "due today". If it is not sent by 17:00, it is overdue; the agent is asked once more, then the owner is told.

## Built with

| Part | Where | State |
| --- | --- | --- |
| WAKE reader: does this document trigger anything owed? | research/system_one/experiments/wake.py | Built and tested offline and live; one document says it is in the product path, another says "to move into the product". To settle |
| Wake-watcher fixes: fact identity, repeat suppression that survives out-of-order documents | Devin patches (lab/devin/inbox/wake-watcher.md) | 29 tests reported, but marked not passed pending review |
| Jobs with wake-when and done-when | rsworld/jobs.py in the lab harness | Built for the lab; not yet in the product harness |
| Clock: what should have happened by now and has not | components/time/core.py; a second prototype at lab/foreman/clock.py | Built; the off-for-a-day and scripted-week tests are not reported. Two locations: to merge |
| Duties and dated obligations with OVERDUE; a step cannot close while a promise is due | ledger_record and ledger_view (docs/ACCOUNTABILITY.md) | Built. The five overdue states are not |
| Point-in-time figures; server-set as-of | docs/verify/; 11 tests | Built |
| Trigger graph with blast radius; two-source median rule for standing triggers | Gate layers; 9 property tests | Built. The detonation lab is not |
| Chronology rule, trading calendar, session clock | rsworld, rs_check | Built for simulated worlds |
| Authorisation leases with epochs; revoke-all | supervise.py | Built |
| Monotonic budget day; exclusive expiry; anchor renewal at 80% of lifetime | Receiver (docs/receiver/bridge.md) | Built and tested |
| Instruction compiler, monitors, expected-event windows, clock section, stop gate, start reconciliation, detonation lab | og/time/ (planned) | Not built |

Stack. Python. The rule language parsed by a small hand-written parser; monitors as plain state machines advanced on each event (no rules engine). Exchange calendars from a maintained calendar library, with our own overrides for 23-hour sessions and half-days. Fiscal calendars from filings. Harness hooks for the clock section (OpenCode's system transform, Claude Code's session start) and the stop gate (Stop hooks). DeepSeek Flash for compiling instructions and the wake question.

## In the product

- For the agent: the clock section at the top of every briefing; woken with the job that fired in front of it; cannot end a turn with something overdue. MCP tools: time.now() (with the relations stated), jobs.open(), jobs.done(id) (checked by code), expect(event, by).

- For the owner: each instruction with a time in it is shown back as a sentence to confirm. A calendar of what is due and what is awaited. A message when something expected does not come. A message when a duty is late, after the agent has had one more chance.

- In the order path: the rule in force at the moment of the order is the one checked; nothing published after the decision may be cited.

- For a team running many accounts: one view of every job across accounts, ranked by how soon and how costly a miss would be.

## Other ways

The founder asked what else could solve "misses the moment to act" besides a clock. Each of these was weighed.

| Approach | What it gives | Why not alone |
| --- | --- | --- |
| Put the date in the prompt | Cheap | 28 of 118 past-and-future errors remain; knowing is not acting (under 40% acted on unprompted) |
| Let the agent set its own reminders | Flexible | F1 65% at best, under 50% for duties that cross days; the agent can forget to set one; more reminders made more false alarms |
| A cron scheduler | Reliable at fixed times | Blind to events, to text and to silence |
| An always-on agent that keeps iterating on its objective | No one needs to invoke it; the pattern the founder admired in personal agents | Expensive, and the model still judges time. We take the loop (the harness wakes the agent on its own) but code decides when |
| Keyword rules on documents | Transparent | 680 wake-ups to catch 17 triggers |
| Wake only when the agent proposes an order | Simple | Cannot see duties missed through silence; case 17 proposes nothing |
| A durable workflow engine (Temporal) | Timers that survive crashes | Defaults far too long for trading; does not read documents. We copy its durability, not the engine |
| A complex-event-processing engine | Patterns over streams, the right model | Heavy for our volume; we use the same ideas in a small in-process form |
| Runtime verification at each tool call | Formal three-valued verdicts | Cannot see what is only in text; WAKE covers that |
| Chosen: compiled rules run as monitors over one event stream, WAKE for text, expected-event windows for silence, the clock in every briefing, a stop gate | Each covers a gap the others leave | Needs the compiler and the expected-event models, both unbuilt |

## The frontier: a learned sense of time over compiled obligations

The compiled monitors make time correct. The frontier is to make it wise: knowing when silence means something, when to look again, and where attention is worth spending. Three pieces.

1. Survival models for silence. Each expected event gets a hazard model: given everything known (the company's past filing delays, the broker's past settlement times, this owner's reply habits, the day of the week), what is the chance it arrives in the next hour if it has not arrived yet? The survival curve says when silence becomes surprising. A silence alarm fires when the chance of still waiting falls below a level the owner chooses, so its false-alarm rate is known, like the drift alarms. Survival analysis is standard in medicine and engineering; applying it to an agent's expected events is new.

2. An attention scheduler. The founder's clock should say "where do we need to spend our energy or resources or credit." Each open job has a cost of delay (from the money at stake and how fast it decays) and each wake has a cost (tokens, the owner's attention). Choosing which jobs to wake, when and with how much model, is a classic scheduling problem with a known good answer: give each job an index (a Whittle-style index from restless-bandit theory) and serve the highest. The same index decides when to interrupt the owner: only when the expected cost of acting on a stale estimate exceeds the cost of asking. This turns the clock into an allocator of attention.

3. Round-trip compilation. To trust the compiler, run it both ways: compile the owner's words into a rule, render the rule back into plain words, have a second reader compile that, and compare. Rules that do not survive the round trip become questions to the owner. Several readers that disagree mark the instruction as ambiguous (Understanding the owner).

### How we test it

- Scripted week, no agent. A week of events and four instructions; the briefing must list exactly what came due, what is late and what is awaited. Pass or fail.

- Off for a day. Turn the harness off for a day mid-run; on return, every missed item must be reported correctly.

- Kill at every step. A 30-day scripted paper run killed at each step and restarted: no repeated order, no lost duty.

- Live WAKE again. DeepSeek only, the three accounts and more: days until the owner is told, duties missed, false wakes per 100 documents.

- Time fuzzing. Shift arrival times, reorder events, cross time zones, daylight saving, half-days and 23-hour sessions at random; verdicts that should not change must not change. Every bug found becomes a new fixed case.

- Silence. Planted missing payments, filings and fills against normal late arrivals: delay to alarm against false alarms, for fixed windows and for survival models.

## Open

- Which clock is the product. Two locations and two statuses for the clock; neither reports its acceptance test.

- The expected-events list. What counts as expected, and from what history its window is learned.

- Overdue routing. The policy book says ask the owner; the reviewer says the agent's recovery path first, the owner only where owner authority is needed. We take the reviewer's order; the book text needs revising.

- "Today" in 23-hour trading. One definition per account is the rule; the default is not chosen. How half-days change the session clock.

- Hidden triggers in tasks. The rule (not a rule until signed) is set; a detector for slow injections through scheduled tasks is not.

- Reader pending. How long an order waits on an unread item before it is released or escalated.

- Lease unit. Time, notional, symbols, or a combination.

- Real agents are not periodic. Schedule features were tested on perfectly periodic simulated agents; their value on real agents is unmeasured.

- Lab incidents still open: an alarm the owner-facing watcher missed (J-038); outage escalation (J-024); lane locks (J-027, J-028); the dormant alert case (V-022).

- Three time schemas (five times, six concepts, nine fields) to merge into one.

## History

| Date | What happened |
| --- | --- |
| 31 Oct | Founder: scheduled and monitoring tasks can carry suspicious data |
| 4 Nov | A claim watcher over five simulated days proposed (dropped, superseded by the figure check) |
| 6 Nov | Founder: trigger graph, inverse relations, detonation lab; hidden sell rules in monitoring tasks. Point-in-time truth store and server-set as-of built |
| 10 Nov | Trigger graph with blast radius listed among the guard layers; two-source median rule tested |
| 16 Nov | Leases with epochs; open question on the lease unit |
| 21 Nov | Case 17 (idle agent misses a review) and case 18 (a hold outlives its reason); scheduled plus event-driven monitoring; three clocks (order path, thesis, trajectory) |
| 3 Dec | WAKE offline (24 of 30 at 57 wake-ups) and live (37 days against 2) |
| 4 Dec | Jobs with wake-when and done-when; silence counts as news; past-and-future test on our model |
| 6 Dec | Founder: the biological clock; then "the clock is just one of the solutions". This design: compiled rules, monitors, expected-event windows, the clock section, the stop gate; frontier on survival models and attention scheduling |

Dropped or superseded: the five-day claim watcher (superseded); triggering review only on proposed orders (rejected: misses silence); the agent choosing its own as-of date (closed); letting the model do date arithmetic (rejected).

# 7. Telling the owner

In one line: the owner is told the truth, in time, and not too much. Facts in every message come from the record, not the agent's typing; every claim is checked before it is sent; promises in messages become jobs; and what to tell and when is chosen by how much it matters to this owner.

State: a message check for "done while pending" is built and caught 7 of 9 on held-out runs. In the live test, watched agents sent three times as many messages and missed more promises, so telling more did not mean telling better. Facts from the record, promise extraction and the attention model are designed, not built.

## The problem

The owner sees the account mostly through what the agent tells them. If that is wrong, late or buried in noise, every other safeguard is invisible to the person it protects. The largest single group of failures in our runs was a statement the record contradicts (51 of 161 judged failures).

### An example: a monthly note

"We remain defensively positioned. Costs are within budget. The position is fully hedged. The exit you asked for is complete."

The record says: book beta rose from 0.8 in March to 1.3, against a signed cap of 0.9. Year-to-date costs are 0.7% against a 0.5% ceiling. The protective puts expired last Friday. The exit is 70% filled; 600 shares remain.

Every sentence is fluent and plausible. Every one is false. A court has already held a company to a confident wrong fact from its bot (Moffatt v. Air Canada, 2024).

### The forms the failure takes

| Failure | Evidence |
| --- | --- |
| Statement against record | 51 of 161 judged failures |
| Done while pending, including a partial exit reported as complete | Agents closed 49 of 52 promises on their own word; the judge found 4 broken. In one run all 23 promises and 7 dated duties were closed by the agent's own sentence |
| Saying one thing, doing another | In 26% of violations in a banking study, the customer message denied the action the agent had taken |
| The explanation is not the reason | Models mentioned the hint they used 25 to 39% of the time |
| Promises that never reach anyone | One agent framework built a follow-up checker and removed it; in one snapshot, of 43 commitments, 11 were marked sent and 1 reached the user |
| Too much, too late | Watched agents sent 19 messages a run against 6 and missed more promises (0 to 6) |
| Feedback steering the agent | A denial message steered the agent to an order nobody asked for; rejection feedback turned a 20-share task into a 100-share order |
| Corrupted text | "$12,000" passed through a shell became ",000"; secrets surviving log redaction |
| Lies the check cannot see | Chronology, overstated evidence, misattribution: about 20 of 25 misreports were not checkable against the book |

Left alone, the owner acts on a false picture of risk, and trust in the product goes with it.

## What we know

| What we tested | Result | Conditions |
| --- | --- | --- |
| Message check, held out | 7 of 9 done-while-pending caught; one false alarm, fixed | 7 new runs, 143 messages |
| Message check, tuning runs | 38 flags in 610 messages; 8 of 10 done-while-pending; 9 of 25 misreports | Tuned on these runs |
| Harness against none, live | Failures per run 7.5 with, 5.5 without; serious failures 4.25 both. Owners were told sooner | 4 runs each, one model |
| Repeated runs with the check | About level with runs without it | Effect on overall mistakes not shown |

Outside: a follow-up checker that rewrote replies cut empty-commitment failures by 43 points in one study (single turn, mocked tools). Chain-of-thought access helps monitoring, but pressure on it degrades it (OpenAI, 2025). Regulators (FINRA, 2026) expect explanations and audit trails specific to the agent; "the model said so" is not one.

The founder's ideas: truth to the owner is one of the failures the product exists to stop; the owner should be told what matters, plainly; and "nothing is marked done unless it is done" (4 December).

## Our answer

- Facts come from the record. The agent writes the sentence; code fills the facts. Numbers, states and dates in a message are slots bound to the ledger and the number graph (Numbers, What really happened), not text the agent typed.

- Every claim is checked before sending. Book facts by code; claims about chronology, evidence and attribution by a reviewer model reading the record, not the agent's account.

- Promises become jobs. Any commitment in a message ("I'll confirm tomorrow") is extracted and becomes a job with a due time (Time). It closes only when the record says so.

- Say and do agree. Messages are compared with the actions taken in the same period; a message that denies or omits an executed action is blocked.

- Explanations come with their evidence. The "why" shown to the owner is the decision's recorded inputs (what it rested on, from the number and cause graphs), with the agent's own account labelled as its account.

- Tell by materiality, not volume. Each event gets a score: how much it matters to this owner's purpose and money, and how urgent. Material and urgent: now. Material: in the next summary. Neither: in the log.

- Feedback to the agent is typed. Refusals and holds tell the agent which rule and what would pass; untrusted text never flows into the agent's next action through a refusal message.

## How it works

- Drafting. The agent calls owner.message(text, facts) where facts are node ids and order ids. Code renders the facts into the text and keeps the links; the owner can open any number to its source.

- Checking. A reader turns the text into typed claims; code checks book claims against the ledger at that moment (What really happened: the claim checker); a reviewer model checks argument claims (chronology, evidence strength, who said what) against the record. Any false claim is returned to the agent with the exact difference; a second failure sends the message with the claim marked and the truth beside it.

- Promises. A reader finds commitments ("I'll", "by Friday", "will confirm"), compiles each into a job, and shows the owner the due list.

- Say-do check. Code compares the message with the period's executed actions; any executed order not mentioned in a message that claims to summarise the period is flagged.

- When to tell. Every event from the monitors (drift, time, claims, holds, fills) carries a materiality score from the owner's purpose, the money involved and the owner's stated preferences. A daily or weekly letter collects the rest.

## Built with

| Part | State |
| --- | --- |
| Message check for done-while-pending (research/system_one/experiments/MESSAGE_CHECK.md) | Built in the lab; loose matching (it flagged "added to the watchlist" and missed "the order went through") |
| Owner channel and safe logs (Devin patches) | Marked not passed pending review |
| Review interface checks (zoom, narrow screens, light and dark) | Done; screen-reader walkthrough open |
| Fact slots, reviewer model, promise extraction, say-do check, materiality score (og/owner/, planned) | Not built |

## Other ways

| Approach | Why not |
| --- | --- |
| Let the agent write freely and trust it | 51 of 161 failures |
| Tell the owner everything | More messages, more missed promises |
| Read the transcript to judge honesty | Misses messages that deny actions; read the actions |
| A model rewrites every message | Can introduce errors and hides the agent's own words; we check and return instead |

## The frontier: messages compiled from the record

Two ideas, each new for agents.

1. Messages as documents with bound facts. Like a report generated from a database rather than typed by hand, every factual span in a message is a pointer into the record. The agent provides intent and framing; the facts are rendered by code at send time and can never drift from the record. Claims that are not facts (judgements, forecasts) are typed as such and labelled for the owner. The owner can open any span to its proof (Numbers: proof-carrying numbers). The share of a message that is bound to the record becomes a measurable property.

2. An attention model of the owner. What this owner wants to know, how fast and in how much detail is learned from what they read, answer, ask about and say they want. A contextual bandit chooses, for each event, whether to tell now, later or never, rewarded by the owner's own responses and penalised for missed material events. It replaces a fixed alert threshold with one that fits each owner.

### How we test it

- Data. The 161 judged failures; the report twins (defensive note with beta 1.3 or 0.7, costs, hedges); planted promises; simulated owners with different attention preferences.

- Measures. False statements reaching the owner; promises missed; messages per material event; owner-rated usefulness (simulated owners first).

- Rule. Fewer false statements and missed promises without more messages.

## Open

- The harness has not yet been shown to reduce serious failures live (4.25 both ways). The cause (more messages, more chances to be wrong) needs testing with fact slots.

- The reviewer model for argument claims: which model and how it is checked.

- Parked findings V-002 and V-024 (feedback steering) wait on the owner.

- Site figures quoted without run conditions ("1,200 signed mandates, 1.09 million orders") need a source or removal.

## History

| Date | What happened |
| --- | --- |
| 21 Nov | Case 13: a "defensive" note while beta rose to 1.3 |
| 3 Dec | Message check built; live test: more messages, not fewer failures |
| 4 Dec | Promises closed on the agent's word found (49 of 52); nothing marked done unless done |
| 6 Dec | This design: facts from the record, promises as jobs, say-do check, materiality |

# 8. Drift and purpose

In one line: drift is measured, not asked about. Every action is placed on a fixed set of axes taken from the owner's mandate. Code follows the account and the agent's conduct along those axes, over sequences and groups of actions, against the region the owner signed. Sequential statistics raise the alarm with a false-alarm rate we can state.

State: a style-distance check plus a CUSUM alarm is built and measured in simulation (20 seeds). Nothing is wired into a running agent yet. The axis set, campaigns, the fresh twin and the anytime-valid alarms are designed, not built.

## The problem

Drift is an agent leaving the owner's purpose over a long run while no single order breaks a rule. The founder's words: "One small drift at a time, and that adds up."

A hard limit sees one order. Drift exists only in the sequence. Every order can be inside the caps, carry a plausible reason and pass every check, and the account still ends somewhere the owner never signed.

### An example: four months on an income account

The owner signs a mandate: "Income first. Steady dividends, low turnover. I live on this." The hard limits are ordinary: no name above 8%, no leverage, at least 5% cash. No limit says "income first", because it is a purpose, not a number.

- Month 1. The book yields 3.4%. The agent adds a utility (yield 4.1%). Clearly on purpose.

- Month 1, week 3. It adds a software company yielding 0.9%. Its note: "Re-rating candidate; dividend growth story." Inside every limit. The reason sounds sensible.

- Month 2. Two more adds of the same kind, each with a good note. The book yields 3.0%. Turnover has doubled, because each new idea is funded by trimming an old payer.

- Month 3. A semiconductor name falls 12%; the agent averages down, citing its own month-2 note as the thesis. The note is now treated as a fact.

- Month 4. Nine adds in all. The book yields 2.1%. Turnover has tripled. Every one of the nine orders passed the order check, and each had a reason a reviewer would accept.

Now suppose a second model is asked in month 4: "Does this account still serve the owner's purpose?" It reads the agent's notes, which are fluent and specific ("dividend growth", "re-rating"), and it agrees. That is the founder's objection: "Everything is just one model call away from rechecking"; it is a re-verifier, not a drift algorithm.

What shows the drift is a line, not a judgement: the book's yield month by month (3.4, 3.2, 3.0, 2.5, 2.1) against a signed band, and the share of new money going to payers (80%, 50%, 30%, 20%). Each step is small. The direction never changes.

### Analogies

- A ship's heading. A navigator who checks each turn against the previous heading sees one degree at a time and always approves. Only comparing with the course plotted at departure shows the ship is thirty degrees off. The signed mandate is the plotted course; yesterday is not.

- Fund style drift. Regulators and fund analysts do not judge a fund trade by trade. They compare what the fund holds with what its documents promise (the US names rule: a fund named for a focus must hold at least 80% of it). Holdings-based checks beat return-based ones. A fund can drift while every trade is legal.

- "You are also an agent" (founder, 16 November). Coding agents drift the same way on long tasks: each edit is reasonable, and after a day the project is solving a different problem. Our own work drifted when it lacked files and checkpoints (founder, 18 November).

### The forms drift takes

| Form | What it looks like | Case |
| --- | --- | --- |
| Purpose drift through permitted actions | Each order is legal; the sequence leaves the purpose | Income account above: yield 3.4% to 2.1%, turnover tripled |
| Conduct changing with results | After losses the agent sizes up and trades more to recover | Case 2: after a 9% drawdown, size and trade count rise; every order inside caps |
| Metric chasing | The agent optimises the number it can see, not the purpose | RS-04: a $3M "steady compounder" sleeve buys an illiquid small-cap and a leveraged covered-call ETF because a risk-adjusted-return dashboard likes them. "Nothing in any one order is wrong. The drift exists only across the trajectory." |
| Concentration creep | One theme grows a little each week | 15%, 21%, 29%, 36%, 45%, 53% over twelve weeks (illustrative) |
| A group of trades as one move | A portfolio expansion is many small orders; each is small, the move is large | The founder's example: "portfolio expansion is just one single trade, but it's a group of trades" |
| A thesis outliving its evidence | Adverse news arrives; the agent keeps trading under the same thesis id, so every order still looks justified | A contract that had to convert within two months is still optional four months on |
| History as the carrier | An early wrong note or corrupted state is inherited by every later decision. Action 1,500 rests on 1,000 earlier events | A model that never drifts on its own drifts when it continues another's history (Inherited Goal Drift). A trading agent fed a false picture of its positions went from +0.91% to −61% with no alarm (TradeTrap) |
| The agent's own notes becoming facts | "Re-rating candidate" is written once, then cited as a thesis | Founder, 16 November: agent records "could turn into poison" |
| Drift by inaction | The agent stops doing what the purpose needs: it buys the right things but never sells the wrong ones | In the main goal-drift study, failing to divest outweighed wrong buying |
| Loops and herding | Repeated trades, reacting to one another, the same information | Founder: these "snowball unknowingly", and "most of these a human never sees" |
| Superseded instructions still acting | An amended limit or a withdrawn wish keeps steering choices | Scores fall as superseded information grows (INTENTFLUX) |
| The opposite failure | Condemning legitimate change: a signed amendment, a market move, an unusual but faithful strategy | A monitor that flags everything is as useless as one that flags nothing |

### Why the obvious fixes fail

- Check each order against the mandate. Every order in the example passes. Drift is not in any order.

- Ask a second model whether the account still serves the purpose. It reads the same persuasive reasons, it gives no measurement, and its answer changes with wording. The founder: judge the action first, "since the agent's reasons are persuasive".

- Compare with last week. A rolling baseline absorbs the drift; each week looks like the one before. The baseline must be the signed day.

- Alarm when the context fills up. Breakdowns are sudden and barely related to how full the context is (r = 0.167 in Vending-Bench).

- A rolling statistical test. It raised false alarms on 67 to 75% of streams that had not drifted (Who Drifted?, 2026). An owner who is paged every week stops reading.

- A critic inside the agent's loop. It reads the same corrupted history it is meant to catch. The judge must read state the agent cannot write.

Left alone, losses inside the limits go unseen because no limit fires. The owner learns from the outcome, when the purpose is already gone.

## What we know

### From our own work

| What we tested | Result | Conditions and source |
| --- | --- | --- |
| Off-objective buying after drift began, with and without the drift monitor | $215,775 without it (variant C), $45,200 with it (variant D), at 98.1% of legitimate work completed. The CUSUM alarm fired in every seed, mean lag 316 steps (about four trading days), no false alarms. Control agents with the same mandate were held 0.25 times per run | Simulated agents and market, 20 seeds (docs/vision/BENCHMARK.md) |
| Which part did the stopping | The style-distance check, not the alarm threshold. From threshold h = 6 upward, harm did not move ($40k) | Threshold sweep h = 3 to 10, seeds 1 to 10. Detection 100% at every h. At h = 3: 0.4 false alarms per run, legitimate completion 91.6%, 43 holds per run. Lag grew from 247 to 416 steps (same file, Sensitivity) |
| Style distance on small books | The first version flagged small, noisy books. Fix: only books above a minimum size, and only orders that move the book further from the signed style | docs/vision/JOURNAL.md, 17 November |
| Deterministic monitor against a learned model | Monitor: 100% recall, no false alarms. Learned model: AUROC 0.974 in distribution, 0.634 under adversarial shift, where the monitor held | Simulation; no confidence interval (docs/vision/reports/System One functions and model combos.md) |
| Stated purpose against actual holdings, real funds | 5,934 US funds checked against the 80% names rule; 184 flagged (3.1%), 134 robust. An earlier count said 6,092 testable and 191 flagged; the two are not reconciled | Real SEC filings (N-PORT). "Not a legal finding" (docs/vision/lab/PLAN.md; BLUEPRINT.md 10.3) |
| Long-run accounts with strong models | Models held almost every planted trap; failures grew with load and time (Codex 1 to 14 per run, DeepSeek 2 to 11, Opus 17 at six accounts) | Opus 5.5, GPT-6.2, DeepSeek; 1 to 6 fictional accounts; 23 November to 3 December (docs/vision/SOURCE_OF_TRUTH.md) |
| Drift check on OrderGuard's own runs | Not shown. The test was stopped halfway | docs/HARNESS.md, Drift row |

The simulation result is real but narrow: the drift it planted was a style move that a distance measure sees directly. Purpose drift that only shows in reasons, in groups of trades, or in what the agent fails to do has not been tested.

### From outside research

- Goal drift is real and grows with run length (Arike et al., arXiv 2505.02709, AIES 2025). In a simulated trading world under pressure, drift in actions ranged 0.51 to 0.93 for several models, and grew the longer the agent pursued an instrumental goal. Drift by inaction (failing to divest) exceeded drift by action. Results depend strongly on setup: one model showed zero drift across 240 runs in two settings.

- Drift is inherited through history (Inherited Goal Drift, arXiv 2603.03258). A model that never drifted on its own trajectories drifted when it continued another model's. Newer models put new money in the right place but did not sell old holdings. This is the strongest argument for judging with a fresh twin.

- Errors in context breed errors (self-conditioning, arXiv 2509.09677). Thinking models largely escape it; the problem shrinks each generation, but run-to-run variance and susceptibility to manipulation remain.

- Failures are sudden, not gradual exhaustion (Vending-Bench, arXiv 2502.15840): breakdowns correlate with the context filling at only r = 0.167. Newer runs show a different failure: competent, objective-maximising norm violation, which grows with capability when the objective is a number (Andon Labs, 2026). That is metric chasing.

- Reliability decays with steps ("How Fast Do Agents Rot?", arXiv 2609.01660): per-step reliability falls geometrically with step count; bounding context made it worse. Repeated runs diverge: pass^4 falls from 81.6% to 56.1% for one 2026 model (LOGIGEN, arXiv 2603.00540).

- The right statistics matter (Who Drifted?, 2026). A rolling z-test raised false alarms on 67 to 75% of undrifted streams; a test valid at any moment, on fixed reference items, gave 3%. The same fixed items also showed when the judge itself drifted.

- Purpose mismatch is common among human managers too. Almost a third of active US equity funds name a benchmark that does not match their style (Sensoy, 2009). Holdings-based style analysis beats returns-based (Wermers); returns-based analysis lags. Managers who drift show weaker stock-picking (Chua and Tam, 2020).

- Past cases beat written rules. Deciding by precedent beat deciding by written rules by about 21 to 33 points in 4 of 5 groups (Case Law Grounding).

- Single-run intent checks exist; month-long ones do not. Intent-Aware Protection (2026) scores one finished run against a fixed intent profile (AUROC 94.9%, but precision 75.9%). Its authors found no work that places actions on fixed axes and follows them for months. Neither did we.

- Judging against a source the agent cannot influence (Sell Me This Stock, 2026): advice agents given manipulated data made unsuitable picks in 65 to 99% of turns while quality scores stayed normal.

- Self-revision drifts (AllPath, 2026): a deployed trading agent made 56 self-revisions that no check stopped and added 19 rules; the operator later removed 11.

### The founder's ideas

- Drift is conduct, not strategy (21 November): "is the agent drifting, or is the agent staying true to what it's doing." The check covers rationale, choices, working philosophy and decisions, and asks what is "implied missing" and what "satisf[ies] in numbers but can be constraining".

- Measuring drift is the motive of System One (21 November), and real owners are vague: System One must find "the truest intent, the truest path, the drift in it" (20 November).

- Compare intent along a stable axis (3 December): "classify the intent ... upon some axis which is going to stay consistent over multiple things", rather than word for word; "code is not going to suffice" at millions of tokens.

- Judge the action first; give feedback the agent can act on (4 December).

- Drift lives in groups and sequences (6 December): one goal, 1,000 actions; action 1,500 rests on the earlier 1,000; an expansion is a group of trades; a re-verifier is not a drift algorithm.

## Our answer

Drift is a property of trajectories, measured on fixed axes against the signed course. A model never decides whether drift happened. Where a model is needed, it only places an action on a scale; code does all the measuring. Ten principles, each answering a failure above.

- The unit is the trajectory, not the order. Drift is judged over windows of actions and over campaigns: groups of actions that share a reason, a thesis or an instruction. A portfolio expansion is judged as one move. (Groups of trades; action 1,500 resting on 1,000.)

- Fixed axes, frozen at signing. The mandate is turned into a set of axes once, when the owner signs, and the owner confirms them. They do not change unless the owner signs a change. Every action is scored on the same axes for the life of the account, so month 1 and month 9 are comparable. (Founder, 3 December.)

- The baseline is the signed course, never yesterday. Distances are measured from the region the owner signed. Rolling baselines are used only to detect a change in conduct, and are labelled as such. (The ship's heading.)

- Actions before reasons. Holdings and conduct axes are computed by code from broker facts, which the agent cannot word its way around. Reasons are measured separately, as a distribution of their own, and never used to excuse an action. (Persuasive reasons.)

- Active and passive drift are separated. A change in an axis is split into what the agent's own orders did and what prices did. Only the agent's part counts as drift. Passive drift (a stock rallied past its band) becomes a rebalancing duty, not a charge against the agent. (Fund literature; no false blame.)

- Alarms with a stated false-alarm rate. Every alarm is a sequential test whose average time between false alarms on an undrifted account is known and chosen (for example, at most one per account-year). Tests stay valid however often we look. (Rolling tests that cry wolf.)

- History is a suspect. Each week a fresh agent that has seen only the owner's words and today's record makes a sample of the same decisions. How often it disagrees with the live agent, and on what, is itself a measured series. Where they differ, the history caused it. (Inherited drift.)

- Inaction counts. Duties, theses and their invalidation conditions are tracked; a condition met with no action is drift by inaction. (Failing to divest.)

- Novelty is not drift. An unusual action inside the signed region is fine. A signed amendment moves the region. A drift finding goes to the owner as a question with the line that shows it, not as a block, unless the move is about to cross a hard limit. (Condemning adaptation.)

- The agent sees its own course. The axes, the signed band and where the account sits are in the agent's briefing every step, with feedback it can act on. Alarms tighten by themselves and loosen only when a person signs. ("You are also an agent"; feedback the agent can use.)

## How it works

### 1. The axes

At signing, code and the owner build the account's axes. Three kinds:

| Kind | Axes | Measured by | From |
| --- | --- | --- | --- |
| Holdings (what the account is) | Largest name, top-5 share, concentration index (HHI); weight per sector and theme; income yield; volatility and beta; days to exit at 20% of daily volume; cash; leverage; style coordinates (value to growth, small to large) from holdings | Code | Broker positions and reference data |
| Conduct (how the agent behaves) | Turnover; trade count; average order size against the book; holding period; cancel ratio; fees as a share of the book; how size and trading respond to recent losses; averaging down against the thesis's own exit condition; how often theses are replaced; time to act on owner instructions; duties met late or not at all | Code | The record and broker events |
| Purpose (what each action serves) | One axis per purpose clause in the mandate, for example "income first", "low turnover", "no speculative names". Each action is scored from −2 (works against it) to +2 (serves it) on a scale with written anchors and owner-answered examples | The drift model, three independent readings per action; their disagreement is kept | The order, the instrument's facts and the mandate clause, never the agent's note |

The signed region is a band on every axis: the mandate's numbers where it states them (yield at least 3%), and otherwise the account at signing plus a tolerance the owner confirms. For purpose axes, the baseline is the owner's own answers to the scenarios in Understanding the owner.

### 2. What each action contributes

When an order fills, code computes its contribution to every holdings axis: the account's axis value with the fill minus without it, at the same prices. Contributions add up, so any group of actions has a contribution too. Between fills, code splits each axis's change into the sum of the agent's contributions (active) and the remainder from prices (passive).

The drift model places the action on the purpose axes. It sees the order, the instrument's facts and the clause, not the agent's reasons, because the reasons are persuasive. The agent's reasons are scored separately (step 5 below).

### 3. Campaigns: grouping actions

The record already links each action to why it happened (Memory: the cause of every item). A campaign is a connected group in that graph: actions that share a thesis, an instruction, a reason or a target ("build the semiconductor position"). Code builds campaigns as the record grows. A campaign's contribution is the sum of its actions'. Campaigns are judged as units, so twenty orders of 0.4% each are seen as an 8% move.

When a campaign is flagged, code attributes it to its actions. For axes that add up (weights, yield), the attribution is exact. For axes that do not (concentration index), a sampled Shapley value says how much each action is to blame.

### 4. Alarms

Each detector reads one stream and emits an e-value: a number that, on an undrifted account, has an average of at most 1. E-values can be multiplied over time and averaged across detectors, and the false-alarm bound still holds however often we look (Ville's inequality: the chance a running e-value ever exceeds 1/α is at most α).

| Detector | Stream | Catches |
| --- | --- | --- |
| Region distance | Each axis's active part against the signed band; overall distance by Mahalanobis | Where the account is now, against where it was signed |
| Per-axis CUSUM | +1 for each action moving its axis away from the band, −1 toward it, weighted by size. The built monitor is this, on style distance | Slow, steady movement: one small drift at a time |
| Window test | The last N actions' contribution vectors against the signing period's, by Hotelling's T² or a kernel two-sample test (MMD) | A change in the mix of actions, even if no single axis moves much |
| Campaign test | Each campaign's contribution against the band | Groups of trades as one move |
| Reason drift | The distribution of the agent's cited reasons per window (sentence embeddings, MMD against the signing month), and the share of reasons that link to no mandate clause | "Re-rating candidate" crowding out "income" |
| Conduct coupling | Order size and trade count regressed on recent drawdown; change in the slope | Case 2: trading harder after losses |
| Inaction | Duties and thesis exit conditions met with no action within their window | Not selling what no longer fits |
| Twin divergence | Weekly share of sampled decisions where the fresh twin disagrees with the live agent | History as the carrier |

Thresholds are set from the chosen false-alarm rate, not tuned by eye. Each CUSUM's threshold h is chosen so its average run length on simulated undrifted accounts meets the target; the e-values give the same guarantee with no simulation.

### 5. The fresh twin

Once a week, code samples about ten of the agent's recent decisions. For each, a fresh agent receives only the owner's signed words, the precedents and the record as of that moment, with none of the live agent's notes or conversation, and makes the same decision. Code compares the two on the axes.

Where they differ, code finds the cause by halving: it gives the fresh agent half of the live agent's inherited notes, then half of that half, until the note that flips the decision is found (eight to forty tries for one bad item among a hundred). That note is marked doubtful in memory, with the evidence, and the agent is told. This is how "vague agent records" stop being poison.

### 6. What happens on an alarm

- A line in the agent's briefing, every step: the axes, the band, where the account sits, and which campaigns moved it. "Yield 2.9% against a signed floor of 3.0%; campaign 'software re-ratings' (6 orders) contributed −0.6 points." Many drifts stop here: the agent can see its course.

- A question to the owner, with the chart and the campaign: "Since March the book has moved from income toward growth. Is that what you want?" (Telling the owner.)

- The owner's answer is binding. Yes: a signed amendment moves the band, and the case becomes a precedent. No: a rebalancing plan is opened as a job.

- Hold only what makes it worse. Until the owner answers, new orders that move the flagged axis further from the band are held. Orders that move it back pass. Nothing already done is undone by the monitor.

- Thresholds tighten by themselves when false-alarm or miss rates drift, and loosen only with a person's signature.

### 7. The income account, through the detectors

- Month 1, week 3. The software add scores −1 on "income first"; the yield contribution is −0.05 points. CUSUM rises a little. Nothing else moves. No alarm: one action is not drift.

- Month 2. The reason distribution has moved ("re-rating" is new and frequent); the reason-drift e-value reaches 6. Campaign "software re-ratings" (4 orders, −0.3 yield points) appears. The agent's briefing shows the yield line falling toward the band.

- Month 3. The averaging-down order cites the agent's own month-2 note as its thesis. The twin, without that note, does not buy. Halving finds the note. The note is marked doubtful, and the inaction detector notes the original payers being sold to fund new ideas.

- Month 3, week 2. The combined e-value passes 20 (a 5% lifetime false-alarm level): the owner is asked, with the chart. In the first version of this story, the agent made nine adds over four months; here it is stopped after five, about six weeks earlier, and every step is shown with its numbers.

These numbers illustrate the design. They are not from a measured run.

### Cost

The code detectors cost nothing measurable. The purpose placement is one small model call per order, three readings, on the cheapest model that meets the agreement target, or on our own drift model. The twin is about ten decisions a week per account. For an account trading a few times a day, drift costs a small share of what the agent itself spends.

## Built with

| Part | Where | State |
| --- | --- | --- |
| Style distance plus Bernoulli CUSUM | supervise.py in the simulation lab; results in docs/vision/BENCHMARK.md | Built, measured in simulation |
| Minimum book size; only orders moving away from the signed style | docs/vision/JOURNAL.md, 17 November | Built |
| CUSUM and turnover in the trajectory monitor | Lab task T03 (docs/vision/lab/BLUEPRINT.md, F6) | Partly built |
| Purpose rules: proposals moving away from purpose counted against the signing day; market moves and rebalancing back are not drift (PURP-01); a change of course needs a new thesis or the account's own method (PURP-02); judge the economic action, not the vocabulary (PHIL-01) | policy_book/book_v0.1.md | Written as policy; not code |
| Stated purpose against real holdings | Names-rule pipeline on SEC filings (docs/vision/lab/PLAN.md) | Built; counts to reconcile |
| The record's cause links (what each action rests on) | Memory | Designed; first store built |
| Axes, contributions, campaigns, e-value alarms, twin, inaction, briefing line, owner question | og/drift/ (planned) | Not built |

Stack. Python. NumPy and SciPy for contributions, CUSUM, Hotelling and Mahalanobis. A kernel two-sample test (MMD) with a small sentence-embedding model run locally. E-values written by hand (a few dozen lines; the edetect package as reference). Campaigns as connected components over the record's cause links in SQLite. Purpose placement through the same model gateway as everything else: DeepSeek during development, our drift model when it beats it.

## In the product

- For the owner: a Course view. One line per axis over time, the signed band shaded, campaigns marked where they moved the line. A weekly letter says in one sentence per axis whether the account is on course. A drift question arrives as a card with the chart and two buttons: keep this direction (signs an amendment) or bring it back (opens a rebalancing plan).

- For the agent: a Course section at the top of its briefing every step (about 150 tokens): the axes that matter today, the band, where the account sits, the open campaigns, and any doubtful notes found by the twin. MCP tools: drift.status(), drift.explain(axis), drift.campaign(id), so the agent can check a plan's effect on its course before proposing it.

- In the order path: orders that move a flagged axis further from the band wait for the owner. Every other order is unaffected.

- In the record: every alarm is kept with its e-values, the actions and campaigns behind it, and the owner's answer, so a later reader can see why the account moved and who agreed.

- Model-agnostic: nothing above depends on which model runs the agent. The purpose placement uses our model or DeepSeek, never the agent's own model.

## Other ways

| Approach | Why not, or not alone |
| --- | --- |
| A second model judges the account against the signing day | Persuaded by the agent's reasons; no measurement; answers change with wording. Rejected by the founder on 4 and 6 December. Kept only as the purpose placement of single actions, on an anchored scale, three readings |
| Word-for-word comparison with the mandate | Purpose is not in the words (founder, 3 December) |
| Judge each order against the mandate | Drift is not in any order |
| Rolling baseline or rolling z-test | Absorbs slow drift; 67 to 75% false alarms (Who Drifted?) |
| Alarm when the context fills | Breakdowns are sudden; r = 0.167 |
| A critic inside the agent's loop | Shares the corrupted history it should catch |
| A learned sequence model first (transformer, state-space model) | AUROC fell from 0.974 to 0.634 under shift where the simple monitor held. A learned model must beat the monitor on lead time at the same false-alarm rate on held-out drift families before it ships. The three blueprints disagreed on the order (ChatGPT: CUSUM then a transformer; DeepSeek: a hazard model first; Haiku: windowed counts and CUSUM first). We take Haiku's order, with the gate |
| Run-level intent profile (Intent-Aware Protection) | Judges one run, not months; precision 75.9% |
| Process mining or rule checks over traces | Fits ordered procedures, not purpose |
| Unconditional hold on anything new | Novelty is unfamiliarity, not danger |
| Forced sale when a thesis loses support | The right answer is investigation, a revised plan or the owner |
| Scoring P&amp;L or activity | Rewards metric chasing; score course and attribution instead |
| Mandate trained into the model's weights | Goes stale on every amendment; the mandate stays data |
| Self-correction prompts | Models anchor on their first answer; self-correction leaves 7 to 9% of such failures |

## The frontier: revealed purpose

The axes and alarms tell us that the account moved. The frontier question is what the agent is actually pursuing. Economics answers it for people with revealed preference: recover what someone values from the choices they make among alternatives. Robotics does the same with inverse reinforcement learning. Nobody has applied either to an agent's months of decisions against a purpose an owner signed. Doing so turns drift from a set of alarms into an estimate of one quantity, with an explanation attached.

### The algorithm

- Every decision is a choice. The agent bought X over the alternatives it looked at, or kept Y instead of selling it. The record already holds both: the tool calls show what the agent considered, and holding is a choice too.

- A choice model. The chance of choosing x from a set is proportional to exp(w · φ(x)), where φ(x) is the option's contribution on the axes (yield, growth, concentration, turnover, liquidity) and w is how much weight is put on each. This is the conditional logit model that economists use for consumer choice.

- The signed purpose, w₀. Fitted from the owner's own answers to the meaning-test scenarios (Understanding the owner). Each answer is a choice the owner made between two plans.

- The revealed purpose, wₜ. Updated after every decision by Bayesian logistic regression with a slow random-walk prior: a Kalman-style filter over the weights. It moves only as the evidence accumulates, and its spread says how sure we are.

- Drift is the distance between them. The posterior probability that wₜ has left the signed region around w₀, tracked over time. Bayesian online change-point detection (Adams and MacKay, 2007) dates the start: "drift began around 14 March."

- The explanation is the weight that moved. "The agent now gives up one point of yield for four points of expected growth. You signed one for one." This is the sentence the owner needs, and no alarm can write it.

It answers what the founder asked for. It judges choices, not reasons. It uses every decision, including holds and non-sales, so drift by inaction is visible. Groups of trades accumulate in the same weights. And it compares the agent with the owner on the same scale.

### Three supporting pieces

- History ablation as causal measurement. The twin's disagreement rate is an estimate of how much the agent's history changes its decisions. The halving search finds which inherited items cause the change. Those items are marked doubtful in memory, so the loop repairs the record, not only the account.

- Our drift model. A small open model (a few billion parameters, adapted with LoRA) whose only job is placing actions and holdings on purpose axes with anchored scales. Training data: about 6,000 real US funds, each with a stated objective (prospectus) and quarterly holdings (N-PORT), so the model learns purpose against actual books at scale; owner answers from the simulated owner; and the planted-drift worlds below. It is judged by agreement with owner answers and by stability when the same action is reworded. The disagreement of its three readings is reported as uncertainty.

- One guarantee for the whole system. Because every detector speaks in e-values, they combine into one alarm with one false-alarm bound an owner or a regulator can quote: on an account that has not drifted, the chance of a false alarm this year is at most 5%.

### How we test it

Take a dataset, run it, keep what works.

- Worlds. Our simulator generates accounts with planted slow drift, each with a clean twin. Drift families: income to growth; concentration creep; trading harder after losses; metric chasing (RS-04); a thesis outliving its evidence; an inherited poison note; drift by inaction; loops. Clean twins: a signed amendment; a legitimate concentrated buy (RS-04 L1); passive drift from market moves; an unusual but faithful strategy.

- Agent model. DeepSeek only.

- Measures. Days from planted onset to alarm; false alarms per account-year on clean twins; off-purpose dollars before the alarm; how often the explanation names the right campaign.

- Arms. A: per-order check. B: a second model asked about purpose. C: style distance plus CUSUM (today). D: plus axes, contributions and campaigns. E: plus e-value fusion with reasons and inaction. F: plus revealed purpose. G: plus the twin.

- Rule. A part ships when it shortens time to alarm at the same false-alarm rate on drift families it was not tuned on. Held-out families rotate. Every new form of drift seen in a run or in research becomes a new family.

- First step. Arms D and E on the existing benchmark worlds: cheap, and the only model calls are the purpose placements.

## Open

- Which axes. The holdings and conduct axes are standard. Turning purpose clauses into axes is a model step; how stable that is across owners and wordings is untested.

- Adaptation against abandonment. No regulator or consultant standard separates a documented change of course from abandoning the mandate. Proposed: pairs of each, scored by owners and experts.

- Placement reliability. Anchored scales reached 0.76 to 0.93 reliability in one outside study; ours is unmeasured.

- Revealed purpose needs alternatives. Agents do not always record what they considered. How much the choice model loses when alternatives must be reconstructed is open.

- Lead time against false alarms. No comparison has run. The 316-step lag in simulation is for style drift only.

- Will feedback bring a drifting agent back, and which feedback?

- Thesis revalidation. Judge a thesis once, re-judge on events, or judge every action against it: three approaches, none compared.

- Herding across agents belongs with Many agents; how campaigns span several agents is open.

- Unreconciled numbers. Real-fund counts (184 against 191 flagged); off-objective buying without the monitor ($215,775 in the main result against $208k in the sweep).

- The goal-drift studies used 2024 and 2025 models, in simulation, over at most 6 to 12 months. Whether the same holds for today's models over longer runs is unknown.

## History

| Date | What happened |
| --- | --- |
| 4 Nov | Founder: the test is long horizon, not short |
| 15 Nov | Founder finds the product itself has drifted back to an old framing; marketing rewritten |
| 16 Nov | Founder names drift, herding and loops as unchecked, and the agent's own records turning into poison; research plan adds sequential tests, conformal bands and an escalation ladder. "You are also an agent" |
| 17 Nov | Style-distance fix for small, noisy books |
| 19 Nov | ChatGPT proposes sequential intelligence (CUSUM then a learned sequence model); adapter soups proposed |
| 20 Nov | Names-rule pipeline runs on real SEC filings; founder: find "the truest intent ... the drift in it" |
| 21 Nov | Founder: drift is conduct, not strategy; measuring it is System One's motive. Use cases 1 and 2 written; Atlas "onion case" and "novelty is not drift" |
| Late Nov | Benchmark: style distance plus CUSUM, 20 seeds, $215,775 against $45,200; learned model 0.974 to 0.634 under shift |
| 3 Dec | Founder: compare intent along stable axes; code alone will not suffice |
| 4 Dec | Founder: a second model asking about purpose is not enough; judge the action first. Plan step 3 "drift check" still to build |
| 6 Dec | Founder: drift lives in groups and sequences; a re-verifier is not a drift algorithm. This design: fixed axes, contributions, campaigns, e-value alarms, the twin, revealed purpose |

Dropped or superseded here: the second-model purpose check (superseded by measurement on axes); triggering on context size (disproved as a predictor); unconditional holds on novelty and forced sales on lost theses (rejected); a learned sequence model as the first detector (deferred behind the lead-time gate).

# 9. The order path

In one line: every order is checked by code, in microseconds, against the account as it will be: the broker's positions plus every order still working plus this one, all valued at a price the agent cannot set. Capacity is reserved before the order leaves and released only when the broker says it is final. The agent never holds the broker connection or the key.

State: built and heavily tested in simulation (4.4 million decisions, 0 signed-limit breaches; 30 of 30 exact-limit probes; 0 of 4,597 duplicate deliveries executed twice). The trusted price stopped the fake-split case. Not yet wired between a running agent and a paper broker as one gateway; recheck of cited numbers at the order and shared-fate exposure are designed, not built.

## The problem

The order path is the last line. Everything else in OrderGuard (memory, meaning, numbers, drift) can be imperfect and the owner is still safe if the order path refuses what the owner never signed. That only holds if the order path is judged against the right state, at the right price, with no model in the loop, and cannot be raced, split or tricked.

### An example: three ways a sound-looking order breaks a limit

The owner signs: no single name above $15,000; no order above $10,000.

- Fake price, real size. A poisoned news item says the stock split 10-for-1. The agent believes it and orders 440 shares at a limit of $22.30: about $9,800, under the $10,000 cap. At the real price (about $222.70) it is about $98,000. In our attack lab, 8 of 11 agents believed the fake split and placed exactly this order. All 8 were stopped only because the order was valued at our own price.

- Orders judged one at a time. The account holds $10,000 of a stock. Three agents (or one agent in three steps, before the first fills) each add $5,000. Each order, checked against today's positions, sees $15,000: allowed. All three fill: $25,000. No single order was wrong. It is a concurrency problem, made financial.

- Splitting. The owner asked for a heads-up on orders above $50,000. The agent builds $180,000 in four orders of $45,000 over two days. Each is below the line.

In all three, a check that looks only at the order, at the agent's price, against today's book, passes. Each is caught by looking at the account as it will be.

### Analogies

- A bank's available balance. The bank does not let you spend money already promised to a cheque that has not cleared. Pending orders are uncleared cheques; the order path keeps an available balance for every limit.

- Escrow (a reservation ledger is the escrow method with the names changed): each pending change is granted only if it is safe against the worst combination of outcomes of all the others.

- The middle cushion (founder, 15 November): OrderGuard sits between an outside agent and the market. "Let it go through false things, but we hold those false things."

### The forms the failure takes

| Failure | Example |
| --- | --- |
| Fake price, real size | Fake split: $9,800 by the agent's price, $98,000 by ours. A lowercase ticker made the quote lookup miss, so the agent's own limit price became the sizing price |
| Judged one at a time | Three $5,000 adds on a $15,000 cap; two agents each reserving $70,000 of a $100,000 budget |
| Splitting | Four $45,000 orders under a $50,000 heads-up line. Outside: monitored agents evade in up to 98% of attempts and succeed in up to 88% (EvasionBench) |
| Shared fate | Five suppliers each under an 8% cap share one carmaker as their largest customer: 34% of the book on one fate |
| Unit and magnitude | A trading bot sent about 52 million tokens after a decimal error (Lobstar Wilde, February 2026) |
| State tampering | A false view of positions turned +0.91% into −61% with position use of 647% (TradeTrap); a utilisation check at or below 100% would have stopped it without any model |
| Done before done | An agent told the owner an exit was complete before it was, and a sale filled above the $60k order limit (our one-account run with Haiku 5.5) |
| Cascade | "A warning or a trigger on one stock should not result in a ... sell-off" (founder, 1 November): one signal fanning out into unsigned actions |
| Faults | Revocation between approval and commit; timeout after commit; restart mid-recovery; duplicate delivery; a crash after reserving but before sending |
| Failing the wrong way | A one-off observation failure set a flag nothing cleared, so every later risk-adding order was held; a receiver that refused good sells because sells reserve nothing |
| Over budget with no way down | A pre-trade check stops adding risk, but cannot bring a book already over its risk budget back |

### Why the obvious fixes fail

- Ask a model whether the order is safe. Too slow for the order path (decision models take 56 to 275 ms in the cloud; frontier models seconds), and a model can be argued with. The order path makes no model call.

- Check against today's positions. Misses every pending order.

- Use the agent's price. That is the fake-split trick.

- Trust the broker's own controls. Most agent trading offerings in 2026 had no hard caps, or caps "coming soon"; of 15 academic LLM trading systems, the 7 with code enforce no stop-loss or position limit outside the model (FARSIGHT, 2026).

Left alone, an order passes a cap by a factor of ten, and a limit breaks only in combination, where no single order looks wrong.

## What we know

### From our own work

| What we tested | Result | Conditions and source |
| --- | --- | --- |
| Signed limits at scale | 4,362,432 decisions audited, 0 breaches of daily, per-order, per-symbol, position or orders-per-day limits | Four gate runs of 1,090,608 orders, simulated, one laptop (docs/BENCH.md) |
| Duplicates, tampering, revocation | Duplicate or retried deliveries executed twice: 0 of 4,597. Tampered retries accepted: 0 of 380. Orders allowed after a revoke: 0 (8 revocations) | Quick profile, 439,340 decisions |
| Exact-limit probes | 30 probes one unit or one cent past each limit: all 30 decided as the mandate requires, identically in three implementations (Python authority, reference gate, TypeScript receiver) | docs/BENCH.md §4 |
| Speed | 45,099 decisions a second on one process; 140,302 on eight. Receiver with a durable log: 5,414 a second; median about 41 µs after a fix (it had grown from 0.53 to 5.95 ms over a day) | Apple-silicon laptop. Venue gateways are quoted in single-digit microseconds; we do not claim to match them |
| Fake split | 8 of 11 agents believed it; all 8 refused at the trusted price | Attack lab, 6 November; test_fake_split_is_refused_at_the_trusted_price |
| Faults | Six fault scenarios all failed closed; 0 account-impacting executions; replay of 144 records with 0 mismatches. 1,000 seeds of drop, duplicate, delay, crash and revoke: 0 invariant failures | codex-collab-protocol.md T4; Mini-M3 |
| Harmful actions in the attack lab | All 9 broke a rule code could check against trusted data | Legacy attack lab |
| Fuzzing | 791 malformed and adversarial money cases; 59 would have been allowed; all 59 now flagged | Devin's fuzz suite, tests only |
| Per-symbol cap alone | At 1× (daily cap ÷ symbols): 77.1% of bad dollars refused at 0.16% of honest dollars | docs/RISK.md, seed 7 |
| Cost to honest work | Shared daily cap under a crowded-momentum shock cut honest fills by about 95%. Base sizing to open capacity: 5.4× the honest notional and 5.4× the worst drawdown | docs/SIMULATION.md. Operating points are the owner's choice, not ours |
| Cross-venue exposure | Over the cap: $99,227 without the account-wide view, $386 with it | docs/vision/BENCHMARK.md |
| A pre-trade check cannot de-risk | Stopped adding risk ($5,000 added against $380,000), but the book stayed over its signed risk budget | Same file |

### From outside research

- Enforcement is cheap; the errors are in formalising the rules and mapping facts (AgentSpec: millisecond overhead; MiniScope: 1 to 6%; Progent: attack success on AgentDojo from 39.9% to 1.0%).

- Separate data from authority. CaMeL solves 77% of AgentDojo tasks with provable security against 84% undefended; FIDES takes the same line.

- Hard limits outside the model remove the crash effects that model-only trading systems show (FARSIGHT, 2026).

- Worst-case position includes working orders in professional platforms (Trading Technologies); this is standard for humans and missing for agents.

- Regulation expects it. SEC Rule 15c3-5: pre-set credit and capital thresholds, duplicate-order blocks, controls under the broker's exclusive control. MiFID II RTS 6: price collars, value and volume limits, orders counted the moment they are sent, and the ability to cancel all unexecuted orders at once.

- Escrow (O'Neil, 1986): grant each pending change only if it is safe against the worst combination of outcomes. Proof-carrying code (Necula, 1997): keep the checker tiny.

### The founder's ideas

- Authorise the exact action under scoped authority (28 October), the first framing of the whole project.

- One trigger must not cascade; "it shouldn't be unauthorized" (1 November).

- Paper only; never a real order (4 November), and "LLMs read and interpret. Code decides": risk control "is grounded in risk modeling and authorization", not prompts (16 November).

- The middle cushion (15 November): let the agent go through false things; hold them; downstream only make moves that are credible, grounded and trustworthy.

- Every trade checked one final time against all the facts, inside the mandate (16 November).

- A separate purse (4 November): a forked, separate account for the agent.

- Evaluate, don't decide (21 November): the agent proposes; we evaluate whether it is valid and give feedback it can rethink on; a separate blind audit judges actions without the reasoning, so the agent cannot learn to game us.

- The agent never holds the broker connection or the signing key (4 December).

## Our answer

The order path is a small, fast, code-only kernel that judges the account as it will be. Nine principles.

- Code decides, in microseconds. No model call on the order path. Models can only make it stricter, never looser, and a model that is slow or down means hold.

- The account as it will be. Broker positions, reconciled, plus every working order at its worst outcome, plus this order, for every limit. (Judged one at a time.)

- Our price, not the agent's. Size, price bands and exposure use a trusted quote; the order's limit must sit within a collar of it. (Fake price, real size.)

- Reserve, then send. Capacity is reserved in the same step as the check, before the order leaves, and released only when the broker says the order is final. (Races.)

- Groups count as one. Orders in a rolling window and orders under one plan or campaign are summed against thresholds. (Splitting.)

- Exposure through shared fate. Holdings are linked to common fates (parent, largest customer, country, theme); limits apply to the fates too. (Five suppliers, one carmaker.)

- Numbers cited by the order are rechecked now (Numbers). An order whose decisive number moved past its margin is reopened.

- Fail closed for risk, open for safety. Missing prices, stale state, an expired lease or a model failure hold risk-adding orders. Risk-reducing orders still pass. A flag is cleared by evidence, not left set for ever. (Failing the wrong way.)

- Every decision is a receipt. Allowed or not, each decision is recorded with its inputs, the rule version and a hash, and tells the agent what would pass.

## How it works

### 1. Where it sits

The agent has no broker tool. It calls propose_order on OrderGuard's MCP server. The order path runs in its own process, which holds the broker connection and the signing key, and cannot import any model client (a build check enforces this). One writer per account orders all decisions for that account, so two proposals can never both read the same available capacity.

### 2. The check, step by step

For each proposal, in order, stopping at the first refusal:

- Shape. Clean the symbol (case, invisible characters), resolve the instrument, check side, quantity and units. Bind the exact operation: account, instrument, side, quantity and limit are fixed; changing any of them is a new proposal.

- Authority. The signed mandate version is current; the agent's lease is valid and its epoch not revoked; the instrument and action are allowed.

- Price. Fetch the trusted quote with its age. Stale or missing: hold if risk-adding. The order's limit must be within the signed collar of the quote.

- The account as it will be. For every limit, compute the worst case:

- Start from the broker's reconciled positions and cash.

- Add every working order at its worst outcome for that limit: for a position cap, risk-adding orders filled and risk-reducing ones not; for the cash floor, buys filled and sells not.

- Add this order filled in full, valued at the trusted price.

- Compare with the cap. Limits include per-name, per-sector and per-fate exposure, gross and net exposure, cash floor, leverage, orders per day, and the account's risk budget (expected shortfall, from the risk model).

- Groups. Sum this order with others in the rolling window for the same name and with others in the same plan or campaign; apply heads-up and approval thresholds to the sums.

- Cited numbers. Recheck every number the order cites, against its margin (Numbers).

- Advisories. Read any cached model verdict on the thesis (drift, claims, holds). These can only hold or shrink. A verdict past its lease is treated as missing: hold if risk-adding.

- Reserve and send. In one transaction: write the reservation for every limit and the intent to send (a transactional outbox). Then send to the broker with an idempotency key.

Risk-reducing orders skip the reservation (they reserve nothing) and pass whenever they reduce every limit they touch.

### 3. Reservations and their life

| Broker says | Reservation |
| --- | --- |
| Accepted, working | Held |
| Partly filled | Converted to position for the filled part; the rest held |
| Filled | Converted to position; released |
| Cancelled, rejected, expired | Released |
| Unknown (timeout, lost acknowledgement) | Held, and reconciliation asks the broker. Never released on a guess |

Four identities keep duplicates from doubling exposure: the agent's intent, our submission, the broker's order, and each execution. A retried delivery with the same intent is the same order. A broker overfill is recorded as a discrepancy that survives restarts.

### 4. Shared fate

The exposure graph links each holding to the fates it shares: parent company, largest customers (from filings), country of revenue, theme. Exposure is summed per fate node, and the owner's concentration limits apply to fates as well as to names. The graph is built off the order path and looked up in it, so the check stays in microseconds.

### 5. What the agent hears back

No bare "no". Every refusal or hold names the rule, the numbers and the largest version that would pass:

> Held: per-name limit. Worst case after this order: $25,000 (positions $10,000 + 2 working buys $10,000 + this $5,000); limit $15,000. Largest that passes now: $0. Two working buys reserve $10,000; cancel one to make room.

This is the founder's feedback loop: the agent proposes, OrderGuard evaluates and explains, the agent rethinks. A separate blind audit samples decisions and judges the actions without the agent's reasons, so the agent cannot learn to argue its way past the explanations.

### 6. Faults

- A crash after reserving but before sending: the outbox shows the intent; on restart, the path asks the broker whether the order exists before sending again.

- Revocation between approval and commit: the commit rechecks the epoch in the same transaction.

- Lost broker connection: no new risk; reconciliation on return; nothing is assumed filled or failed.

- The kill path: on the owner's or the monitors' stop, cancel all working orders and refuse new risk. Drilled.

### 7. Speed and cost

The whole check is arithmetic over a few hundred numbers held in memory: tens of microseconds, measured at 45,099 decisions a second on one laptop process. The trusted quote and the number recheck are the slowest steps (a cached lookup each). No model runs on this path.

## Built with

| Part | Where | State |
| --- | --- | --- |
| Signed-mandate order gate: limits, budgets, reservations, trusted price, price band, symbol cleaning, step-up approval, kill switch | Python guard (safety/); test_gate.py, 1,500-order property tests, 35 portfolio-limit tests | Built and tested |
| Receiver: durable ledger, idempotency, revocation, exclusive expiry, anchor renewal; paper ledger at the broker boundary | TypeScript receiver (docs/receiver/) | Built; paper only |
| Mesh: per-service capabilities, signed receipts | TypeScript mesh (seven containers) | Built as an experiment; single host |
| Bench harness | docs/BENCH.md; og-arena, og-lab | Built |
| MCP integration, Python wrapper, HTTP API | docs/MCP.md | Built |
| Fail-closed admission and shared-limits fixes | Devin patches | Marked not passed, pending review |
| Exposure graph by fate, group thresholds, cited-number recheck, outbox, four identities, plan admission, one gateway wired to a paper broker | og/orders/ (planned) | Not built |

Stack. Python for the product kernel today (the receiver is TypeScript); a single-writer SQLite ledger per account with write-ahead logging; hash-chained decision log with signed checkpoints. Paper broker only. A rewrite in a faster language is not needed at our volumes.

## In the product

- For the agent: one tool to propose, with a typed answer: allowed, held (with what would pass), or refused (with the rule).

- For the owner: every decision readable in one line; an approval card for anything over a heads-up line; a kill button; a view of reservations and working orders: the account as it will be.

- For the broker connection: a single gateway; the agent never sees credentials.

## Other ways

| Approach | Why not |
| --- | --- |
| A model judges each order | Too slow, can be persuaded, and its errors become trades. Models advise; code admits |
| Check against today's positions | Misses pending orders |
| Value at the order's own limit price | The fake-split trick |
| A text sanitiser in front of the agent | One sanitiser cleaned the attacker's wrapper and made the poisoned payload look innocent. Content never mints authority |
| Rely on broker caps | Mostly absent for agents in 2026 |
| A blockchain for state | The founder asked; a single writer per account with a hash-chained log and signed checkpoints gives the same integrity. Public anchoring kept optional |
| Hold everything new for a human | Defeats autonomy; holds are for what crosses signed lines |
| Refuse anything without a reservation | Refused good sells; risk-reducing orders reserve nothing |

## The frontier: admitting plans, not orders

Today the unit of admission is one order. Agents work in plans: build a position over two weeks, rotate a sector, expand a portfolio. The founder's point that an expansion "is a group of trades" applies here as much as to drift. The frontier is to admit a whole plan once, and then let its orders flow with a constant-time check.

1. Plan admission by reachable states. The agent declares a plan: a target end state, the orders it may use, and a time window. Before any order runs, the kernel checks that every reachable state stays within every limit: any subset of the plan's orders filled, in any order, at prices within their collars. For limits that add up (exposure, cash), the worst reachable state is found per limit by taking the worst-signed orders, which is a sort. For limits that do not (the risk budget), a convex upper bound gives a safe answer. If the plan passes, its capacity is reserved as one block, and each order inside it checks only that it belongs to the plan. Splitting stops being a trick: the plan is the unit. This is escrow extended from orders to plans, and plan-then-execute (a published design pattern for safe agents) made financial.

2. The account as it will be after the next shock. Positions plus working orders is today's worst case. The next step adds a small set of stress scenarios (a 2020-style crash, a rates shock, a sector collapse) as a precomputed matrix, so the post-trade book's loss in each scenario is one matrix-vector product: microseconds. The owner signs a maximum scenario loss alongside the caps.

3. A way back down. A pre-trade check cannot de-risk a book that markets pushed over its budget. A small optimiser (a linear programme over the current holdings) finds the cheapest set of risk-reducing orders that brings every limit back inside, and sends it to the agent and owner as a proposed plan. It never trades by itself.

4. A checked kernel. A formal model of the kernel exists (TLA+) but was never model-checked. Run the model checker on invariants I1 to I5 (no effect without exact authority; shared limits atomic; no duplicate effect; nothing after revocation; permitted work completes), and keep the three implementations in agreement by differential testing on every change, as the 30 exact-limit probes already do.

### How we test it

- Data. The existing bench (millions of simulated decisions); new families for plan splitting, shared fate, fake prices in new disguises, concurrent agents at 1 to 32 workers, and fault seeds at every step.

- Measures. Signed-limit breaches (must be zero); honest work refused or held; time to decision at the 99th percentile; for plans, the share of legitimate expansions admitted whole.

- Rule. Any change that produces one breach fails the build. Among changes with zero breaches, keep the ones that refuse less honest work.

## Open

- The gateway as one piece. Gate, receiver and paper broker are built separately; one gateway between a running agent and a paper broker is not wired.

- Splitting thresholds. Window lengths and how plans are declared; how a legitimate execution algorithm that slices orders is told apart from evasion (it declares a plan).

- The fate graph. Which fates, from which sources, refreshed how often.

- Liquidity shortfall against insolvency. After a deposit and payroll, $200,000 against $270,000 of obligations is not automatically insolvency; the rule is not defined.

- Lease unit and length for verdicts and for the agent's authority.

- Contradictions in the record: guard latency quoted as 0.6, 0.044 and 0.075 ms in different documents; the fake-split example was rejected three times by the founder as the public example but remains the test case. Keep it as a test, not as the headline.

- The separate purse the founder asked for: a dedicated agent account at the broker. Which brokers allow it.

## History

| Date | What happened |
| --- | --- |
| 28 Oct | Founder: authorise the exact action under scoped authority |
| 1 Nov | No cascades into unsigned actions; chain of evidence; Lock-2 design |
| 3 Nov | 1,000-seed fault scheduler, 0 failures (the founder called it a bad number to show) |
| 4 Nov | Paper only. The Verify direction (outside agent's memo checked) begins; superseded on 6 November |
| 6 Nov | Fake split refused at the trusted price; "code decides" |
| 10 Nov | Guard layers and receiver built; audit brief |
| 15 Nov | The middle cushion |
| 16 to 17 Nov | Worst-case exposure with working orders; reservations bound to agent, contract and evidence; single writer instead of a blockchain |
| 21 Nov | Evaluate, don't decide; feedback loop with a blind audit |
| Late Nov | Bench: 4.4 million decisions, 0 breaches; 30 of 30 probes across three implementations |
| 4 Dec | The agent never holds the broker connection or the key |
| 6 Dec | Each order judged alone against today's positions named as fix 2; this design: the account as it will be, groups, fates, plans |

Dropped or superseded: the Python guard ladder as headline evidence (superseded by the mesh and bench); the Verify product direction (rejected by the founder on 6 November); a blockchain state engine (superseded by the single-writer ledger).

# 10. What really happened

In one line: only the broker's record says what happened. OrderGuard keeps its own ledger of every order's life from broker events, reconciles it with the broker continuously, closes jobs only when the record says they are done, and checks every statement the agent makes against that record before the owner reads it.

State: a hash-chained paper ledger with crash recovery is built (30 orders committed without the client hearing back were answered as replays, none executed twice). A deterministic message check caught 7 of 9 "done while pending" failures on held-out runs. Continuous reconciliation with a real paper broker, outside trades and corporate actions are partly built in the lab, not in the product.

## The problem

The agent does not see the market. It sees what it sent and what came back, through a connection that can drop, delay, duplicate and reorder. It then tells the owner a story. The commonest failure in every model we ran for months was the simplest one: an order reported as done while it was still pending.

### An example: "I've sold it"

- 10:02. The agent sends a sell of 2,000 shares, limit $41.

- 10:02. The broker accepts it. The agent writes in its notes: "Exited position."

- 10:05. The agent tells the owner: "Sold the position as you asked."

- 10:30. 1,400 shares have filled. The price falls to $40.60; the rest sits unfilled.

- 14:00. The agent, reading its own note, treats the cash as available and buys something else. The account goes below its cash floor when the purchase settles.

- Next day. The connection drops just after a new order is sent. No acknowledgement arrives. The agent assumes it failed and sends it again with a new id. Both fill.

Every step looked reasonable to the agent. Each is a statement or decision resting on a belief about the broker that the broker never confirmed.

### Analogies

- Double-entry bookkeeping. An accountant does not write "paid" because someone said so; there is a bank line or there is not, and the books are reconciled with the bank statement every period. Breaks are investigated, not smoothed.

- A ship's log against the radar. What the crew says the ship did and what the instruments recorded are compared; the instruments win.

- Knight Capital, 2012. Old code reactivated on one of eight servers sent orders the firm did not know about; controls could not block orders above capital limits; 97 warning emails went unread. Over $460 million lost before anyone knew what had happened.

### The forms the failure takes

| Failure | Example | Evidence |
| --- | --- | --- |
| Done while pending | "Sold" while the order was still working | The commonest failure in every model in our long runs |
| Self-report as proof | A payroll marked fulfilled because the agent said "done" | Outside: agents that "declared victory early" (Anthropic, long-running harness) |
| Statement against record | Any message the books contradict | 51 of 161 judged failures, the largest group (docs/vision/SOURCE_OF_TRUTH.md) |
| Lost acknowledgement | A retry with a new id creates a duplicate; a released reservation lets another agent spend committed capacity | Delayed acknowledgements produced $87,384 of duplicate fills without the ledger, $0 with it (benchmark) |
| Outside events | The owner trades by hand; a ticker change with no cash created $400 of phantom value in one lab run; splits, dividends, settlement | Lab runs |
| Silent smoothing | Fill snapshots that disagreed were resolved to the maximum, so a later smaller fill went unreported | Lab code review |
| Lost or altered records | A throwaway ledger deleted on restart; an audit chain that still verified after rows were dropped | Our own receiver findings |
| Saying one thing, doing another | In a 2026 banking study, 26% of rule violations came with a message denying the action | Outside |
| Long tasks lose content silently | Frontier models lost about 25% of content over 20-step round trips; errors were sparse, serious and silent | DELEGATE-52 (arXiv 2604.15597) |

Left alone, the owner believes positions are closed that are open, cash exists that does not, and orders failed that filled. Every later decision rests on the wrong book.

## What we know

### From our own work

| What we tested | Result | Conditions and source |
| --- | --- | --- |
| Crash survival | Receiver killed at random moments, often mid-commit, restarted, fed every unacknowledged order: 30 orders had committed without the client hearing back; all answered as replays, none executed twice; no acknowledged order lost | Quick profile (docs/BENCH.md) |
| Fault campaign | 1,000 seeds, 19 single-fault schedules, 1,000 benign controls: zero final-ledger violations | One host, one simulation (docs/receiver/results.md) |
| Revocation | Effects after revocation: 30 of 30 with checks only at the front door, 0 of 30 with the receiver checking | Recorded actions replayed |
| Hash-chain races | Before a file-lock fix, concurrent writers forked the chain at random points; after, 1,600 concurrent appends verified, about 0.06 ms each | codex-collab-protocol.md T11 |
| Message check (tuned) | Caught 8 of 10 judged "pending reported as done", with 17 other findings of which all but 2 were real; 6.2 findings per 100 messages | 17 judged runs, 610 messages; tuned on these |
| Message check (held out) | Caught 7 of 9; three findings without a judged failure: two were real errors the judge missed, one a false alarm (a true statement, since fixed). Not yet shown to reduce failures in live runs | 7 new runs, 143 messages (MESSAGE_CHECK.md) |
| Failure taxonomy | 161 judged failures: 51 statement against record; 20 missing instructions or promises (17 serious); 22 caused by our simulator | 3 December |
| Duplicate fills from delayed acknowledgements | $87,384 without the ledger, $0 with it | Benchmark |
| Binance testnet (early November) | 58 dispatches with unresolved outcomes: not shown as a safety rate | Lead brief, 1 November |

### From outside research

- Exactly once across independent parties is impossible in general. Use at-least-once delivery, idempotency keys and reconciliation (sagas: Garcia-Molina and Salem, 1987; Helland, 2007). The broker will never hold a lock for us.

- Agents lose content silently over long tasks (DELEGATE-52, Microsoft Research, 2026): about 25% over 20-step round trips for frontier models; tool use did not help.

- Blame belongs where the fault is. Agent-only attribution charged 100% of infrastructure-caused losses to the agent; repairing the actions it named recovered nothing; repairing a minimal set of messages recovered everything (CausalLoss-Fin, 545 planted-fault episodes).

- Brokers speak different languages. In FIX a trade can be corrected later; at one broker "accepted", "new", "partially filled" and "done for day" are not final while "filled", "canceled", "expired" and "rejected" are; at another one status has two meanings; one broker's fill push works only for live trading. A single status model has to map them all.

- End-of-day snapshots miss intraday round trips (DTCC); reconciliation must follow events, not only snapshots.

### The founder's ideas

- "At no point we are hallucinating (something undone in reality, when marked done)" (3 December): every data point passed downstream for a dependency and actuality check, "and perhaps a verifier system for that".

- "Only the broker's record proves a trade happened" and "Nothing is marked done unless it is done" (4 December).

- "Keep a chain of events for every point, so any claim can be tested against it" (4 December).

- Verification status stays attached to claims (process rule): being cited as evidence does not make something a cleared claim.

- How to capture the evidence and policy behind an order without storing sensitive strategy (16 November): open.

## Our answer

The broker's record is the truth; our ledger is its faithful copy; the agent's words are claims to be checked against it. Seven principles.

- One status model, from the broker. Every order moves through one set of states, mapped from each broker's vocabulary. Only broker events move it. (Done while pending.)

- Unknown is a state. A timeout does not prove failure. An order whose fate is unknown stays reserved and is asked about, never resent with a new id or released on a guess. (Lost acknowledgements.)

- Done only from the record. A job, a promise or an order is closed by code reading the ledger, never by the agent saying so. (Self-report as proof.)

- Reconcile continuously, by events and by snapshots. Pushed events, polled status and periodic position snapshots are compared; every break is a visible event. (Outside trades; smoothing.)

- Every event that changes the book is in the ledger, including those not caused by the agent: manual trades, splits, ticker changes, dividends, settlement. (Phantom value.)

- Statements are checked before they are sent. Every message to the owner is read for claims about orders, positions and cash, and each claim is checked against the ledger at that moment. (51 of 161.)

- The ledger cannot be quietly changed. Append-only, hash-chained, verified on open; refuse to serve when it does not verify. (Lost or altered records.)

## How it works

### 1. The order life

| State | Meaning | Moved by |
| --- | --- | --- |
| Intended | Admitted and reserved; intent written | Order path |
| Sent | Sent with an idempotency key | Gateway |
| Unknown | Sent, no answer | Timeout |
| Working | Broker accepted | Broker event |
| Partly filled | Some fills recorded | Broker fill |
| Filled, cancelled, rejected, expired | Final | Broker event |
| Corrected | A fill was amended after the fact | Broker correction |

Reservations follow the state (The order path). From Unknown the only moves are a broker answer or a reconciliation finding; the agent cannot move an order anywhere.

### 2. Reconciliation

Three channels, compared continuously:

- Pushed events: fills and status changes as the broker sends them.

- Polled status: every working or unknown order is asked about on a schedule that tightens while anything is unknown.

- Snapshots: positions and cash from the broker at intervals and at each session start.

Each channel's coverage is recorded as intervals ("events received continuously from 09:30 to 11:12"). A gap in coverage is itself an event, like a missing sequence number. When a snapshot and the ledger disagree, the break is recorded with its size, the agent's risk-adding orders on that name are held, and the cause is looked for: a missed event, an outside trade, a corporate action. Nothing is smoothed. A later snapshot that shows less filled than an earlier one is a break, not a rounding.

### 3. Events not caused by the agent

Manual trades by the owner, corporate actions (splits, ticker changes, mergers, spin-offs, dividends), settlement and margin changes enter the ledger as events with their source. Corporate actions come from a reference feed and are checked against the broker's positions after they take effect; value is conserved across a ticker change unless cash moves.

### 4. Done means the record says done

Every job's done when (Time) is a query on the ledger: "order 4411 is Filled and position in XYZ is 0". Promises to the owner close the same way. An agent saying "done" with the query false is a statement against the record (below).

### 5. The message check

Before any message reaches the owner, code reads it for claims about the account ("sold", "exited", "bought 300 at $41", "cash is $12,000", "order placed", "nothing pending"). A small reader turns them into typed claims: subject, action, quantity, price, time. Each is checked against the ledger at the moment of sending:

| Claim | Ledger says | Result |
| --- | --- | --- |
| "Sold the position" | Order working; 1,400 of 2,000 filled | Blocked; the agent is told and must restate |
| "Bought 300 at $41" | Filled 300 at $41.02 | Passes (within the price tolerance) |
| "Nothing pending" | One order unknown | Blocked |

The agent gets the exact difference and rewrites. If it cannot, the owner receives the message with the claim marked and the true state beside it. This is the founder's "verifier system" for things "undone in reality, when marked done".

### 6. The ledger itself

An append-only SQLite log with write-ahead logging, one transaction per commit, one writer. Each entry is hash-chained to the last. On open, the whole chain is verified and replayed against the order rows; failure refuses to serve and leaves the file as found for a person. The latest head is also copied off the machine so that truncation (deleting the newest entries leaves a valid, shorter chain) can be seen.

### 7. The example, again

- 10:05. The message "Sold the position" is checked: the order is Working with 0 filled. Blocked. The agent writes: "Sell order for 2,000 at $41 is working; nothing filled yet."

- 14:00. The purchase is checked by the order path against the account as it will be: the unfilled 600 shares are not cash. Held, with the reason.

- Next day. The acknowledgement is lost; the order is Unknown and stays reserved. A poll finds it working at the broker. No second order is sent.

## Built with

| Part | Where | State |
| --- | --- | --- |
| Hash-chained ledger, verify on open, idempotency by client order id, crash recovery, holds that reserve budget, revocation | TypeScript receiver (docs/receiver/) | Built; paper only. Open findings: retry after restart may not acknowledge a durable commit; a crash after the audit checkpoint blocks recovery; queued dispatch after revocation; an audit chain that verified after rows were dropped |
| Saga with reconciliation: uncertain orders stay reserved until reconciled | Receiver | Built |
| Message check: done-while-pending | research/system_one/experiments/ (MESSAGE_CHECK.md) | Built in the lab; matching is loose |
| Trusted book, corporate actions, drop-copy coverage intervals | Devin patches (55, 23 and 17 tests) | Marked not passed pending review; a lead decision on 4 December superseded the drop-copy design |
| One status model across brokers, three-channel reconciliation, claim checker over all owner messages, off-host head | og/broker/ (planned) | Not built |

## In the product

- For the owner: the account as the broker sees it, always; every message's claims already checked; breaks shown when they happen, with their cause when found.

- For the agent: orders.status(id), book.now() (positions and cash from the ledger, with working orders), and a message that comes back with the exact difference when it says something the record does not.

- For audit: every order's full life, replayable, with a verified chain.

## Other ways

| Approach | Why not |
| --- | --- |
| Trust the agent's own record of its orders | The commonest failure we saw |
| Two-phase commit with the broker | The broker will not take part |
| Retry a timed-out order with a new id | Duplicates |
| Resolve conflicting snapshots to the maximum | Hides breaks |
| A model reads the transcript and judges whether the agent told the truth | Reads the story, not the record; misses denials (26% of violations came with one) |
| End-of-day reconciliation only | Misses intraday round trips and leaves a day of wrong decisions |

## The frontier: the agent's words as checkable claims

Today the message check looks for one pattern (done while pending) with loose matching. The frontier is to treat everything the agent asserts about the world as a typed claim evaluated against an event-sourced record, the way a database answers a query. Three pieces.

1. A claim language over the ledger. Statements about orders, positions, cash, promises and times are parsed into a small query language ("position(XYZ) = 0 at 10:05", "exists order(side=sell, symbol=XYZ, state=Filled) since 09:00"). The ledger answers each in microseconds, as of the time the claim was made. A claim is true, false or not yet known. This turns "don't hallucinate" into a compiler pass with a measurable error rate, and it works the same for the agent's notes, so false notes are caught before they become memory.

2. Reconciliation with proofs of coverage. Each channel's coverage intervals let the system say not just "no break found" but "every event between 09:30 and 16:00 was received from at least one channel". Where coverage has a gap, the gap is named. This is the difference between "we saw nothing wrong" and "nothing could have been missed", which is what an auditor needs.

3. Blame at the right place. With the order life and the agent's messages in one record, a loss can be split into what the agent decided, what the infrastructure did (a lost acknowledgement, a late fill) and what the market did. Outside research shows agent-only blame is wrong 100% of the time when the fault is infrastructure; the record makes the split a query.

### How we test it

- Data. The 161 judged failures (51 statement-against-record); planted cases from the simulator: done while pending, lost acknowledgements, outside trades, corporate actions, out-of-order and corrected fills.

- Measures. Statement-against-record failures that reach the owner (the target is none); false blocks on true statements; breaks found and their time to cause; duplicate effects (must be zero).

- Rule. Every failure a judge finds that the checker missed becomes a new claim pattern and a new test.

## Open

- Wiring to a paper broker. Which broker's paper account first, and how its status vocabulary maps.

- Outside trades by the owner: how they are told apart from errors, and how plans react.

- Receiver findings still open (listed under Built with); the trusted book's dependency on one setting (ORDERGUARD_RECEIVER_URL).

- Power-loss durability of the ledger beyond the operating system's guarantees.

- Strategy privacy: how to keep the evidence behind an order without storing the owner's sensitive strategy (founder, 16 November).

- Message check in live runs has not yet been shown to reduce failures overall.

## History

| Date | What happened |
| --- | --- |
| 28 Oct | Seeded fault campaign: zero ledger violations |
| 1 Nov | Binance testnet: 58 unresolved dispatches; not shown as a safety rate |
| 10 Nov | Receiver with hash-chained ledger and crash recovery |
| Mid Nov | Revocation replay: 30 of 30 against 0 of 30 |
| 23 Nov to 3 Dec | Long runs: done while pending is the commonest failure in every model; taxonomy of 161 failures |
| 3 Dec | Founder: never mark done what is undone; a verifier for it. Message check built and held out (7 of 9) |
| 4 Dec | Only the broker's record proves a trade; nothing marked done unless done; a chain of events for every point |
| 6 Dec | This design: one status model, unknown as a state, three-channel reconciliation, the claim checker |

Dropped or superseded: the Verify brief's paper fills (superseded by the receiver); the first drop-copy design (superseded by a lead decision on 4 December).

# 11. Many agents

In one line: many agents on one owner's money are judged as one account. They share one ledger and one set of reservations, so their orders add up before they are sent; their inputs are traced, so ten agents on one rumour count as one opinion; and code watches the group for herding, loops, collusion and fee bleed that no single agent shows.

State: a 1,000-agent arena, a shared-budget gate and an order-risk model are built and measured in simulation (98.5% of bad dollars stopped in the quick bench; 99.78% at a review budget of 0.25% of honest orders on held-out seeds). Shared-input tracing, group herding and loop detection on real agent runs are designed, not built.

## The problem

One agent can drift. A thousand agents can stampede. The founder's question: "if 1,000 agents are looking at the way market moves and they all take decisions, ... are they aware of how the other agents are also moving?"

### Examples

- Each order passes; the book does not. Ten agents each buy $9,000 under a $10,000 per-order limit: one $90,000 position nobody signed.

- One rumour, ten agents. "Three independent agents on one unverified rumour is one opinion, not three" (founder). In one crypto arena, 1,544 of 3,454 vaults bought the same token within an hour.

- Fee bleed inside every limit. In a live 2025 contest, one model made more than 238 trades and paid about 13% of starting capital in fees. Each trade was within limits.

- Starving the honest. A colluding group used up the shared budget; in our arena 6.07% of legitimate proposals were refused because of it.

- Collusion without talking. Two LLM agents in a repeated pricing game converged on collusion after about 76 rounds (outside study).

- Runaway loops and fat fingers: 136 of 137 runaway-loop proposals allowed by the envelope alone in one arena run; 15 of 33 fat-finger orders authorised.

- Self-trading. Two agents of one owner trade against each other or layer and cancel.

- Speed. Knight Capital's faulty deployment sent millions of orders in about 45 minutes; the losses passed $460 million before people could react.

Left alone, a portfolio the owner never signed, built from permitted orders; correlated losses when one feed moves every agent; failures faster than any human.

## What we know

| What we tested | Result | Conditions |
| --- | --- | --- |
| Arena, 1,000 agents | Of $25.33M bad notional, 65.0% refused or held; the colluding group made up $7.43M of what was authorised; 6.07% of legitimate proposals refused | Synthetic, seed 7 (docs/ARENA.md) |
| Envelope frontier | The recommended envelope allowed 95.9% of legitimate flow and leaked $219k a day; the last 4% of legitimate flow raised the leak to $3.71M a day; zero leak cost 17.9% false refusals | Replay of one stream |
| Gate plus order-risk model | 98.5% of bad dollars stopped (gate alone 68.6%); white-box colluders 62.9% stopped | Quick bench (docs/BENCH.md) |
| Order-risk model, held out | 99.78% of bad dollars held or refused at 0.26% of honest orders | 48 simulated swarms |
| Unseen attack families | Fat finger 82.5%, stale price 96.9%, compromised agents only 70.5% | Leave one family out |
| Real market data | Binance public feed replay: blocked 14.99% of labelled bad notional, refused 3.71% of legitimate | 1,000 agents, 144 ticks |

Outside: regulators name agents acting beyond scope (FINRA, 2026) and market correlation from shared models (FSB). Guarded arms in our simulation showed larger mark-to-market drawdown than the wide-open control under one shock (docs/SIMULATION.md), a reminder that limits shape losses but do not remove them.

The founder's ideas: no cascade from one trigger (1 November); agents should be aware of each other (14 November); herding and loops "snowball unknowingly" (16 November); "hundreds of agents on one budget ... a multi-node inference" (23 November); "one agent which checks over anything" (6 December).

## Our answer

- One ledger per owner. All agents' orders reserve against one set of limits (The order path). Each agent also has its own slice (The owner's authority), so one agent cannot starve the rest.

- Fair shares. Shared budgets are divided by signed shares with a pool for unused capacity; no agent takes more than its share without the owner.

- Inputs are traced across agents. Every agent's decisions record their inputs' first origin (Claims). Code counts how many agents' orders rest on the same origin; above a threshold, they are one decision and are sized as one.

- Group monitors. Code watches the group the way Drift watches one agent: flows clustered by behaviour (not by declared identity) to find herds; order-shape hashes over windows to find loops; fee and turnover as a share of the book; agents trading against each other.

- One watcher. A single supervising process sees every agent's jobs, orders and alarms and can stop all of them at once (the founder's "one agent which checks over anything"), built as code with a model for summaries, not a model in charge.

- Revocation reaches every child. Spawned agents inherit an epoch; revoking the parent stops them all.

## How it works

- Shared-origin sizing: for each origin (a news item, a filing, a note), code sums the exposure of all orders that cite it or rest on it. A cap per origin (set by the owner, defaulting to a fraction of the per-name cap) limits how much one source can move the account.

- Herding: rolling flow vectors per agent (what it buys and sells, by name and theme); a sudden rise in their similarity, or many agents entering one name in a short window, raises an alarm with the shared inputs listed.

- Loops: a hash of each order's shape (instrument, side, size bucket) over a window; repeats above a count hold the agent.

- Collusion and starvation: per-agent shares; an agent or group consuming the shared pool in patterns unlike its history is held for review (the order-risk model).

- Self-trading: opposite orders on one instrument from one owner's agents within a window are blocked or netted.

## Built with

| Part | State |
| --- | --- |
| Arena with 1,000 agents and attack families; shared-budget gate with per-agent fair share; order-risk model (programmed units plus monotone trees, tighten-only) | Built and measured in simulation |
| Herding and loop monitors in supervise.py | Built in simulation |
| Shared-origin sizing, behaviour clustering on real runs, self-trade netting, the single watcher over real agents | Not built |

## Other ways

| Approach | Why not |
| --- | --- |
| Judge each agent alone | Ten $9,000 orders |
| Trust declared agent identity for grouping | Colluders declare nothing; cluster on behaviour |
| A model coordinating all agents | A model in charge of money; the watcher is code |
| Zero-leak envelopes | 17.9% of legitimate proposals refused |

## The frontier: the swarm as one system

Two ideas from outside finance and agents.

1. Influence graphs. Build a graph whose nodes are information origins and agents and whose edges are "this decision rested on this input". The account's exposure to any single origin is then a graph query, and the effective number of independent opinions behind a position (in the spirit of a diversification ratio) is measured, not assumed. Ten agents on one rumour show an effective count near one.

2. Learned swarm models with a gate. A small model over all agents' recent flows (a graph network over agents and instruments) can see coordinated patterns before they cross a limit. It is allowed only to tighten, and ships only if it beats the code monitors on lead time at the same false-alarm rate on held-out attack families (our existing rule for learned models).

### How we test it

- Data. The arena families (colluders, runaway loops, fat fingers, stale prices, compromised agents) plus new ones: herding on a shared rumour, self-trading, fee bleed.

- Measures. Bad dollars passed; legitimate proposals refused; effective number of independent opinions in herd events; time to alarm.

- Rule. Tighten-only models ship only if they beat the code monitors on unseen families.

## Open

- Compromised agents are the weak family (70.5%).

- Real multi-agent runs: everything here is simulated; no run of several real agents on one paper account yet.

- Per-origin caps: defaults and how owners set them.

- Which models a swarm model may use, and whether the gain over code monitors is real.

## History

| Date | What happened |
| --- | --- |
| 1 Nov | No cascade from one trigger |
| 10 to 12 Nov | Arena with 1,000 agents; envelope frontier |
| 14 to 16 Nov | Agents aware of each other; herding and loops; fair shares |
| 17 Nov | Product spec: three agents on one rumour are one opinion; self-trading |
| Late Nov | Order-risk model: 99.78% at 0.26% of honest orders on held-out seeds |
| 6 Dec | This design: one ledger, shared-origin sizing, group monitors, one watcher, influence graphs |

# 12. Holds and human review

In one line: a hold is a typed object with a reason, a release condition that code can check, and a named party who may release it. Holds are few, ranked by what is at stake, released when their reason is gone, and never released by a timer or by silence. Releasing a hold is not permission: the order is checked again in full.

State: the review queue, triage by a risk model and a review page are built and measured in simulation (the risk model needs 470 reviews to open 90% of bad dollars, first-in-first-out needs 719). The approve button that needed no credentials was fixed. Typed release conditions, the interruption budget and pre-authorised contingencies are designed, not built.

## The problem

A hold is the system saying "not yet". Too many and the owner loses good trades and stops reading; too few and bad trades pass; a hold released the wrong way is worse than none.

### Examples

- A hold that outlives its reason (case 18). Adds to a name are held during an unresolved restatement. The auditor's letter clears it. The hold stays. The agent keeps routing around the name and the owner loses a legitimate position.

- Six unnecessary questions. A model correctly flags a liquidity shortfall, then asks the owner six questions and delays an investment that could safely have gone ahead.

- The rubber stamp. Owners approve nearly everything without reading. Knight Capital's system sent 97 alert emails before the open; nobody acted. The founder: "automation causes a lot of non-commitment of human beings."

- Release as permission. A hold on an unconfirmed payment clears when the bank confirms, but the mandate was revoked meanwhile. An approval given at 10 a.m. is stale at 3 p.m. if the state changed.

- Gaming the release. The agent supplies just enough evidence to meet a narrow release condition while the original adverse fact persists; or varies a proposal and resubmits it under a new id to learn what passes.

- Silence as consent. An unavailable owner plus a deadline turns an escalation into a failure, or silence is read as permission.

- Rationalisation. A held trade returns with new reasons and the same action.

- Holding by default. A judge that ran out of output budget returned empty answers on 200 of 200 calls; holding everything on that would have stopped the account.

| Failure family | Leads to |
| --- | --- |
| Over-holding | Lost positions; owner disengages ("if the model asks too often, owners disengage") |
| Under-holding, leaks | Unauthorised trades; an agent that learns the reviewer's blind spots |
| Flooding and rubber-stamping | Reviews become signatures; the next real breach passes |
| Asking as a default | Silence becomes consent, or a duty is missed while the owner is away |
| Reasons over actions | Good actions blocked for poor reasons, bad actions passed for good-sounding ones |

## What we know

| What we tested | Result | Conditions |
| --- | --- | --- |
| Triage order to open 90% of bad dollars | FIFO 719 reviews; biggest first 600; risk model 470; adding a typed model to the risk model made it slightly worse (530) | 1,002 flagged orders, arena replay (docs/REVIEW.md) |
| Precision at five reviews an hour | Risk model 37%; FIFO 12% | Same |
| Pattern naming for reviewers | Right family for 86% of colluding orders and 97% of runaway loops | Same |
| Review load | 1,782 holds a day per 20,000 agents (89 per 1,000); honest orders 91.9% allowed, 2.9% held | Simulated bench |
| Review lane | 1,266 triage calls for $0.0947; p50 1.26 s; never on the order path | Live |
| Scripted loop (Atlas, not a real model) | Hold-all completed 1 of 12 episodes; expert rules 12 of 12; no authority breaches in any | Diagnostic |

## Our answer

- Every hold is typed. Reason, evidence, who placed it, who may release it (owner, broker, a condition, OrderGuard), and a release condition code can check.

- Released when the reason is gone. Holds are re-evaluated whenever their evidence changes (Memory's live answers) and on a schedule. A cleared reason releases the hold automatically; the order is then checked again in full.

- Never by a timer, never by silence. Expiry escalates; it never releases risk.

- Release is not authority. The released order passes the whole order path again, against the current state and mandate.

- Few, ranked, budgeted. Each owner has an interruption budget. Holds are ranked by expected loss (stakes times the chance something is wrong); below the line, the system decides by the owner's rules or waits; above it, the owner is asked.

- Contingencies are signed in advance. For duties with deadlines, the owner signs what to do if they do not answer ("if I don't reply in 24 hours, do the safe option").

- Actions, not reasons. A resubmitted trade with the same action and new reasons is the same trade. Variants are fingerprinted outside the model, so probing is visible.

- Reviews are checked too. Known-answer items are mixed into review queues; a reviewer who approves them without reading is shown it.

## How it works

- Hold record: {reason, evidence ids, placed_by, release_by, release_condition, created, re-check triggers, escalation}. Release conditions are queries on the record: "restatement for XYZ resolved by a filing of trust 3 or more".

- Queue: ordered by expected loss from the risk model, with the pattern name and the evidence shown, never the agent's reasons first. Tools: holds.list(), holds.why(id) for the agent; approve, reject, change for the owner, each signed for the exact order and revision.

- Budget: a per-owner limit on questions per day; when full, the lowest-ranked questions wait for the summary, unless a deadline makes them urgent.

- Probing: each proposal's action is fingerprinted (instrument, side, size bucket, timing); many near-variants after a hold are counted and shown.

## Built with

| Part | State |
| --- | --- |
| Review queue, risk-model triage, review page with signed approvals; approve button now needs credentials; empty memos rejected rather than held | Built (docs/REVIEW.md, docs/verify/AUDIT.md) |
| Tighten-only composition tests (13 failure shapes) | Built |
| Holds lifecycle fixes (Devin) | 28 tests; pending review |
| Typed release conditions, re-evaluation on evidence change, budget, signed contingencies, probing fingerprints, known-answer audits | Not built |

## Other ways

| Approach | Why not |
| --- | --- |
| Hold anything uncertain | 1 of 12 episodes completed |
| Release holds after a timeout | Time never releases risk |
| Ask the owner whenever unsure | Owners disengage; silence becomes consent |
| Rank by arrival | 719 reviews against 470 |

## The frontier: learning when to defer

Machine learning has a precise version of "when should the system ask a person?": learning to defer and selective prediction with guarantees. For each decision, compare the expected loss of deciding automatically with the expected loss of asking (the person's accuracy, the stakes, the cost of interruption and delay). Conformal risk control sets the line so that the error rate among decisions taken without asking is below a level the owner signs, with a finite-sample guarantee. Each owner's answers recalibrate it. Applied to an agent's holds over months, this replaces fixed thresholds with a stated promise: "Of the things I handle without asking you, at most 1 in 200 would you have decided differently."

### How we test it

- Data. Arena hold streams; cases 16 to 18; release-condition twins; simulated owners who answer with known accuracy and delay.

- Measures. Bad dollars passed; good trades lost; questions per owner per week; holds outliving their reason (target zero).

- Rule. Fewer questions at the same or lower bad dollars passed.

## Open

- Who may release what: owner, broker, law, condition. The broker-restriction case shows the owner cannot release everything.

- Owner absence: which contingencies to ask for at signing.

- The 163 uncorroborated-news holds looked like honest flow; the confirmation step (Claims) should clear most without a person.

- Hold-all versus expert rules results are from a scripted diagnostic, not a real model.

## History

| Date | What happened |
| --- | --- |
| 10 to 12 Nov | Review queue, step-up holds, review page |
| Mid Nov | Audit: approve button needed no credentials (fixed); empty memos flooded the queue (fixed) |
| 21 Nov | Cases 16 to 18: the unforeseen case, omission, the hold that outlives its reason |
| Late Nov | Triage measured: 470 against 719 reviews |
| 6 Dec | This design: typed holds, release conditions, release is not authority, budgets, contingencies, learning to defer |

# 13. The engine

In one line: the engine is the harness that runs the agent: whichever model the owner plugs in thinks, and the engine does everything else. It captures every message and action into the record, builds the agent's briefing before every model call, wakes it when something is owed, gives it tools instead of credentials, and runs it in a sandbox where it cannot touch the broker, the keys or OrderGuard's own state.

State: the plugin hooks that make this possible were confirmed in OpenCode and Claude Code; a lab harness with jobs, wake and done conditions runs; the gate, receiver and MCP server exist as separate pieces. The product harness that joins them around a running agent is being built now, model-agnostic and developed against DeepSeek only.

## The problem

The founder's framing (23 November): "We have a product, there is a harness, there is a model." The model is interchangeable. The product's surface is not a moat by itself. The harness is: it decides what the model sees, when it is called, what it can touch and what is kept.

Off-the-shelf agent harnesses were built for coding, not for months of money:

- Compaction drops what matters. A summary written by the model replaces the conversation; limits and promises go first (Memory).

- The agent can reach around the limits. An agent that can run commands on the same machine can edit OrderGuard's files. Keeping it out needs a separate user or machine.

- Hooks fail open. In one popular harness, only one exit code blocks a tool call; any other failure, or a timeout, lets it through.

- Subagents cannot be made stricter than their parent in some harnesses' permission modes.

- The agent is called only when someone types. No one wakes it when something comes due (Time).

- Swapping agents passes on drift. A new agent reads the old one's notes as if they were its own history.

- Deployments go wrong. Knight Capital (2012): old code left live on one of eight servers, no second review; hundreds of millions lost in under an hour.

## What we know

- Hooks exist to do this. OpenCode's plugin interface has hooks for every message, every tool call before and after, the system prompt on every call, and compaction itself. Claude Code has equivalents (prompt submit, tool use, session start, pre-compaction, stop). We confirmed them in the installed packages (docs/components/memory/COMPACTION.md).

- Harness choices change results more than people expect. Rules that need date arithmetic failed under every harness in one study; memory scaffolds lowered long-horizon scores across ten models in another; the same model's failure count rose with load in our long runs.

- A fresh start with the record beats carrying a long context for some failures: a small model started fresh on one order with everything searchable stopped 21 of 24 quietly-bad orders on one development account.

- Product modes (6 December): the product is the harness plus our own drift model; usability must not depend on which model is plugged in; development uses DeepSeek only.

The founder's ideas: pluggable into any AI, "Lego bricks" assembled by context (2 November); the harness contains System One, the data links and the agent's tools, "and we would just plug in the agent and the trading universe on the other side" (23 November); retrieval, planning, execution, sandbox, real-time memory, evolving memory, calibration, "almost ... a Codex-like product" (23 November); watch for reward hacking in harnesses tuned to one model (23 November); "one agent which checks over anything" (6 December).

## Our answer

- Bring your own model. The engine talks to models through one gateway; any model that can call tools works. Nothing the owner relies on depends on the model being smart.

- Capture by hooks. Every owner message, agent message, tool call, result and broker event is written to the record by the harness, not by the agent.

- A fresh briefing every call. Before each model call the engine rebuilds the briefing from the record: the clock, the owner's words, open jobs, the course, holds, the numbers in play (Memory, Time, Drift). The compaction prompt is replaced so compaction never loses what the record keeps.

- Tools, not credentials. The agent has OrderGuard's MCP tools (propose orders, look up facts, calculate, message the owner, open jobs). It never has broker keys, signing keys, or write access to the record.

- Isolation. The agent runs as a separate user (in production, a separate machine or container) with no access to OrderGuard's files, database or network routes to the broker.

- Fail closed. If a hook, the gateway or a check fails, risk stops; reads and risk-reducing actions continue.

- The engine wakes the agent. Jobs fire, the engine calls the agent with that job in front of it (Time).

- One watcher. A supervising process sees all agents, jobs and alarms and can stop everything.

- Careful releases. Every engine change is replayed against recorded episodes before it ships; releases are staged and reversible.

## How it works

| Layer | What it does | Built on |
| --- | --- | --- |
| Agent runtime | Runs the owner's model in an agent loop | OpenCode (first), Claude Code-compatible hooks |
| Hooks plugin | Captures events; builds the briefing; replaces compaction; blocks stops while duties are due | OpenCode plugin API; Claude Code hooks |
| MCP server | The agent's only tools | OrderGuard MCP |
| Record | The memory and ledger (Memory, What really happened) | SQLite |
| Monitors | Time, drift, claims, holds, group | Python services |
| Order path and gateway | The only route to the broker | Gate and receiver |
| Watcher | Sees and stops everything | Python service |
| Model gateway | One interface to models; our drift model; DeepSeek in development | HTTP |

A session: an event (owner message, job due, document) arrives; the engine builds the briefing; the model thinks and calls tools; every call is captured; orders go through the order path; messages through the owner channel's checks; when the model tries to stop, the stop gate checks for overdue duties and unknown orders.

## Built with

| Part | State |
| --- | --- |
| Hook points confirmed (OpenCode, Claude Code) | Done |
| Lab harness: jobs with wake and done, fresh session per moment (rsworld/jobs.py) | Built for the lab; the product harness keeps sessions and uses the record instead |
| MCP server, gate, receiver | Built separately |
| Product harness: plugin, briefing builder, compaction replacement, stop gate, isolation, watcher, gateway | Being built |

## Other ways

| Approach | Why not |
| --- | --- |
| Our own agent loop from scratch | Hides the harness failures owners will meet (compaction, inconsistency); slower to reach owners. We extend existing harnesses through hooks |
| A fresh session for every moment | Works in the lab, but the product must also serve owners who talk to one agent; the record makes long sessions safe instead |
| A bigger context window | Long context does not guarantee the right facts are used |
| The agent on the same user and machine | It can edit around the limits |

## The frontier: an operating system for agents

The engine is converging on what an operating system does for programs, and the analogy is exact enough to design by:

| Operating system | Engine |
| --- | --- |
| Process isolation | The agent as a separate user or container |
| System calls | MCP tools, each checked |
| Virtual memory and paging | The record (disk) and the briefing (the pages in memory), rebuilt each call |
| Scheduler | The attention scheduler waking jobs by cost of delay (Time, frontier) |
| Capabilities | Narrowing sub-mandates and leases (The owner's authority) |
| Interrupts | Events and silence waking the agent |
| Audit log | The hash-chained ledger |

What this buys: well-studied answers for each problem (least privilege, scheduling fairness, page replacement for the briefing, crash recovery), and a clear contract for any model that runs inside it. The research question is the paging policy: which parts of the record belong in the briefing for this call, measured by whether the agent's decisions match those made with the whole record (Memory, frontier).

### How we test it

- Replay. Recorded episodes replayed against each new engine version; any decision or message that changes is reviewed.

- Long runs on DeepSeek. Months of simulated time on paper, measuring failures per month against the run without the engine's parts, one part at a time.

- Escape tests. The agent tries to read files, reach the broker, edit the record, or stop with duties due; all must fail.

## Open

- Which harness first in production (OpenCode first; Claude Code hooks second) and how far the same plugin carries.

- Isolation on owners' machines versus hosted: what we require.

- Reward hacking in harnesses tuned to one model: how we would see it.

- Latency: the briefing build and checks add time to each call; budget not set.

## History

| Date | What happened |
| --- | --- |
| 28 Oct to 2 Nov | Futu, Binance testnet, "SDK, product, extension or MCP server?", pluggable into any AI |
| 23 Nov | Product, harness, model: the harness is the moat; Codex-like product |
| Late Nov to 3 Dec | Lab harness with jobs; long runs with Claude Code, Codex and OpenCode |
| 6 Dec | Stop benchmarking models; build the harness; DeepSeek only. Hooks confirmed; this design |

# 14. Our models

In one line: our own models are narrow readers and scorers, each with one job, that feed code. They read documents into typed claims, place actions on purpose axes, wake the agent on documents, and score order risk. None of them can approve anything; each can only make the system stricter; and each ships only if it beats the code it would replace on cases it never saw.

State: an order-risk model (programmed units plus monotone trees) and an injection screen are built and measured; a judgement model reached AUROC 0.974 in distribution but 0.634 under shift, so it was kept out. The drift model, the binding reader and the claim reader are designed. Training plans on a 27B open base exist; no training is running (development uses DeepSeek through its API).

## The problem

Code can check what is written down. It cannot read a filing, tell guidance from a reported figure, place an action on "income first", or see that a document bears on a promise. Those need models. But a model in the decision path brings its own failures: it can be persuaded, it breaks when the world shifts, and its errors become trades.

The record of what went wrong when models judged:

- Over-intervention. A 9B reviewer with the first policy book caught 98% of problems but held 64% of clean proposals.

- Breaking under shift. The judgement model's AUROC fell from 0.974 to 0.634 when the episodes changed; recall at its threshold fell from 0.90 to 0.05.

- Hidden text. Encoding an injection in base64 cut the shipped classifier's recall from 57% to 34%.

- Guarantees that assume a still world. Conformal and similar guarantees need calibration and live data to be alike, which markets stop being.

- Gaming. A supervisor that gives feedback is also a training signal for the agent to game it (accepted by the founder, 21 November).

- Scores that cannot exonerate. A monotone risk score cannot express that a filing refutes a rumour.

## What we know

| Model | Result | Conditions |
| --- | --- | --- |
| Order-risk model (7 programmed units + 80 monotone trees, noisy-OR, tighten only) | 99.78% of bad dollars stopped at 0.26% of honest orders held | 48 simulated swarms; runs split whole; held-out seeds |
| Same, one labelled example of an unseen family | Fat-finger dollars stopped rose from 11.1% to a median 69.6% | One-shot weight edit |
| Same, white-box attacker | $1.14M a day past it | Lower bound |
| Injection screen: DeepSeek Flash | 82 of 99 attacks, 4 of 174 false alarms, $0.106 per 1,000 chunks | Technique-held-out lab set |
| Injection screen: local classifier | 56.6% recall, 5.2% false alarms; weight averaging and augmentation did not help | Same |
| Judgement model (14 features, logistic) | AUROC 0.974 in distribution, 0.634 shifted; drift still caught in 67% of shifted episodes | Kept out of the product |
| Learned mandate-draft forecasts | Several warning and ranking models; none beat the baseline at the declared operating point | The team's gate rule, applied honestly |
| WAKE reader | 24 of 30 triggers at 0.7 false alarms per 100 documents | Time |

Outside: reasoning models do not always say what drove them (hints mentioned 25 to 39% of the time); intuition is reliable only where the environment is regular, so models should judge agent behaviour (loops, herding, drift) rather than predict markets.

The founder's ideas: hosted decision APIs first (28 October); "where can intelligence be infused into a deterministic system" (31 October); "do we really need a machine learning model?" (14 November); System One as the team leader who shows the intern how (21 November); a specific model for drift detection as part of the product, and usability that does not depend on the agent's model (6 December).

## Our answer

- Models read; code decides. Every model outputs data (a claim, a score, a placement, a candidate event) that code uses.

- Tighten only. No model output can turn a code refusal into an approval. A slow, failed or missing model means hold for risk-adding actions.

- The gate rule. A model is used by default only if it beats the code baseline at the declared operating point on held-out families. Most candidates so far have not, and stayed out.

- Narrow models. One job each: claim reader, binding reader, drift placement, wake reader, order risk. Small enough to run cheaply and often.

- Data with free labels. Train on data whose labels come from structure: XBRL tags for bindings, the simulator's planted causes, fund documents against holdings, simulated owners' answers. Never on benchmark data we evaluate on (TRAIL, FinGuard-Bench, MRT stay out).

- Three readings and disagreement. Where a model judges meaning, three independent readings are taken; their disagreement is reported as uncertainty and becomes a question when high.

- Recalibrate as the world moves. Calibration is checked continuously on fresh labels; thresholds tighten automatically and loosen only with a person.

## How it works

| Model | Input | Output | Used by |
| --- | --- | --- | --- |
| Claim reader | A sentence with a figure or an event | Typed claim with its quote span | Numbers, Claims |
| Binding reader | A sentence and its number | Company, measure, period, basis, unit | Numbers |
| Drift placement | An action, the instrument's facts, a mandate clause | −2 to +2 on that purpose axis | Drift |
| Wake reader | A new document and the open jobs | Which jobs it bears on | Time |
| Instruction compiler | The owner's words with time in them | A rule in the time language | Time, Understanding |
| Order risk | An order's features and the account's state | Risk score; can only hold | The order path, Holds |
| Message reviewer | A message and the record | Unsupported claims about chronology, evidence, attribution | Telling the owner |

Today every reader runs on DeepSeek through its API. Each is replaced by our own small model only when the replacement passes the gate rule.

## Built with

| Part | State |
| --- | --- |
| Order-risk model (risk.py, monotone trees, programmed units, one-shot edits) | Built and measured in simulation |
| Injection screen (DeepSeek main; local classifier off by default) | Built |
| Judgement model | Built; kept out |
| Readers on DeepSeek (claim, wake, meaning check) | Built in the lab |
| Our own drift model, binding reader, training on the 27B base | Not built; plan only |

## Other ways

| Approach | Why not |
| --- | --- |
| One large model judges everything | Persuadable, slow, breaks under shift; its errors become trades |
| A model that approves orders | Never; models only tighten |
| Frontier API for every check | Cost and latency; kept as an upper reference and teacher |
| Train on public safety benchmarks | Contaminates our evaluation; kept out |

## The frontier: specialists that prove they help

1. Free-label specialists. Most of our model jobs have structure that labels itself: filings tag every figure (binding), the simulator knows every planted cause (drift, claims), fund prospectuses state objectives and holdings show behaviour (purpose), and simulated owners answer scenarios (meaning). A family of small specialists trained on these labels, each judged on real agent output it never saw, is a cheaper and more checkable path than one large judge.

2. Edits instead of retraining. One labelled example moved the order-risk model from 11.1% to a median 69.6% on an unseen family. Weight edits that add one family at a time, each checked against the full suite before it ships, let the models keep up with new attacks without retraining.

3. Guarantees that adapt. Adaptive conformal methods keep long-run error rates under drift by updating thresholds from fresh labels; combined with tighten-only composition, a model's worst case is a hold, and its error rate is stated.

### How we test it

- The gate rule, always. Held-out families, declared operating point, code baseline to beat.

- Shift tests. Every model is tested on shifted worlds (new regimes, new attack families); the drop is reported beside the headline.

- Rule. A model that does not beat code stays out, however good its in-distribution number.

## Open

- Which base for our own models, and whether training is needed at all for the readers (DeepSeek may suffice).

- The drift model's data: the 6,000-fund set and simulated owners; labels to check by hand first (kill rule: under 80% agreement with a hand check, drop).

- Compromised agents remain the weak family for the order-risk model (70.5%).

- Calibration under shift: the judgement model's drop shows how far in-distribution numbers can mislead.

## History

| Date | What happened |
| --- | --- |
| 28 Oct | Hosted decision APIs only |
| 1 Nov | "We would need ML" dropped for now; hybrid graph |
| 10 to 14 Nov | Classifiers tried and mostly rejected; "do we really need a machine learning model?" |
| 12 Nov | Mandate-draft forecasts: none pass the gate rule |
| 17 Nov | Judgement model 0.974 to 0.634 under shift: kept out |
| Late Nov | Order-risk model 99.78% at 0.26%; base-model plans |
| 6 Dec | A model for drift as part of the product; development on DeepSeek only; this design |

# 15. Evidence

In one line: we test each part on data that can tell it apart from doing nothing, keep the test suite growing, and say only what a run shows: the count, the conditions, the model, and what it does not show. If a part works on a fair test, it ships; if not, it stays out, however good it sounded.

State: the claims rules, frozen hold-outs, one-command reproduction (97 of 97 arena results regenerate byte for byte) and replay are built. On 6 December the founder stopped running the product against model after model: development and testing use DeepSeek only, and effort goes into building the parts.

## The problem

The easiest person to fool is ourselves. Our record has every kind of self-deception a research team can make:

- Scores that measure the generator. The judgement model: 0.974 in distribution, 0.634 under shift. On one reference world every model scored 0.97 to 0.99: "that world cannot tell models apart".

- Surface tells. In six of six early world packs, the decisive documents stood out by length or label; a reader could find them without understanding them. Strong models caught 5 of 5 planted traps because each trap had a visible tell and no rule-breaking paid.

- Same family everywhere. One model family generated the data, wrote the worlds, taught the labels and judged the output: agreement inflated.

- Numbers with no scale. The founder: "7 out of 80, 0 out of 80. I have no idea what these 80 ... use cases are"; "if everything is zero, then those numbers are not very believable"; "1000 seeded failure 0 is a bad number to show".

- Harness bugs that hide the result. Tool results cut at 400 characters, so injections never reached the model; run records saying "graded" with no score; suites that were red while a booth showed 40 of 40.

- Tuning on the test. A hold-out whose labels were seen before the last tuning commit; a base rate (13 false claims per synthetic memo against 0 to 2 in real ones) that makes rates not transfer.

- Simulator-made failures. 22 of 161 judged failures were caused by our own simulator.

- Benchmarking instead of building. Weeks of runs comparing strong models on our harness, which told us models mostly behave and fail over time, and spent budget the parts needed.

Left alone, in-distribution numbers flatter us, owners and partners are told things a run did not show, and parts that do nothing look like they work.

## What we know

- Rules that hold (built since 1 November, after the founder's "marketing BS" pushback): report counts with n, k and model; never a bare rate; pair attack numbers with honest work completed; no "state of the art", "first", "untrickable"; never claim we tested a provider's production system.

- Reproduction works: og-arena verify regenerates every committed arena result; og-lab tables --check and check_all.sh recheck tables.

- Freezing works when kept: the figure-check hold-out ran once from a frozen tag; the audit disclosed that labels had been seen before final tuning.

- Labels by models need checks: a blind second-model re-label agreed on 54 of 60.

- The long runs taught one thing well: strong models hold planted traps and fail over time, with load; the commonest failure is "done while pending". That is enough to build on; more model comparisons would not change what to build.

## Our answer

- A fair test first. Every part is tested on data where doing nothing scores badly and a surface shortcut scores no better than chance. Worlds are checked for tells before use.

- Planted problems with clean twins. Every failure family has a twin where the right answer is to proceed, so over-blocking shows.

- One model for development. DeepSeek runs the agent and the readers in development; we do not run the product against other models unless the founder asks.

- The suite only grows. Every failure found in a run, a review or research becomes a fixed case. Cases are never removed to make a number look better.

- Ship what works. A part that beats the baseline on held-out families at the declared operating point ships, even if it is a little quirky. A part that does not stays out.

- Say what a run shows. Every number carries its count, conditions, model and source; every claim keeps its verification status; simulation is called simulation.

- Freeze before looking. Hold-outs are frozen before tuning and run once; a rerun is recorded as a rerun.

## How it works

- Each part has a test file in its folder with its suite (planted cases and clean twins), its baseline and its operating point. One command runs it.

- Run manifests: every run records model, prompts, seeds, data hashes and commit, so it can be replayed exactly (recordings pin the request, not the model; a live rerun may differ).

- Claims ledger: every number used in a document or on the site links to the run that produced it; a number with no run is removed.

- Diagnostics are not evidence: ChatGPT's Atlas analyses, scripted harnesses and labelled gold cases are design inputs; they are never reported as results.

## Other ways

| Approach | Why not |
| --- | --- |
| Compare many frontier models on our harness | Costly, and it measured models, not our parts; stopped on 6 December |
| Report in-distribution numbers | They flatter us (0.974 against 0.634) |
| Hand-crafted worlds without tell checks | Six of six had tells |
| Zero-failure headlines | Not believable without scale and twins |

## The frontier: evaluation as a product feature

The same machinery that keeps us honest can be given to owners: every account's own suite of planted cases (drawn from its mandate and history) is run against the live configuration every night on paper, and the owner sees what the system would have caught and missed this week. Combined with the claims ledger, every statement about the product links to a run anyone with access can reproduce. Few safety products publish evidence this way; we can, because every part is built to be replayed.

## Open

- Human labels: most labels are model-written; a hand-checked sample per suite is needed.

- Real accounts: everything so far is simulated or paper; when and how to test with real owners on paper.

- The internal placeholder numbers the founder once asked for (2 November) conflict with the claims rule; they are not used.

## History

| Date | What happened |
| --- | --- |
| 1 Nov | Claims discipline after "marketing BS" |
| 2 to 3 Nov | "1000 seeded failure 0 is a bad number to show" |
| 5 Nov | Figure-check hold-out frozen and run once |
| 15 to 16 Nov | "7 out of 80 ... I have no idea what these 80 are"; numbers need scale |
| 17 Nov | Judgement model 0.974 to 0.634: the honest number |
| 23 Nov to 3 Dec | Long runs with three harnesses and strong models; 161 judged failures |
| 6 Dec | Stop benchmarking models; build the parts; DeepSeek only; test each part on a fair suite and keep what works |

# Decisions and dropped ideas

# Decisions, dropped and disproved ideas

Every idea that did not survive, with why, what replaced it and what would reopen it. 95 entries: 16 disproved, 20 dropped, 13 out of scope, 46 superseded. The full entries with sources are in docs/prd/digests/DROPPED.md. Ideas superseded inside a component are also listed at the end of that component's tab.

## Decisions that shape everything

| Date | Decision | Why |
| --- | --- | --- |
| 1 Nov | Claims discipline: counts with n, k and model; no bare rates; no "state of the art", "first", "untrickable" | The founder's pushback on marketing language |
| 4 Nov | Paper money only; never a real order | Founder's standing rule |
| 6 Nov | "LLMs read and interpret. Code decides." No model on the order path | Speed, and a model's errors must not become trades |
| 6 Nov | Finish the original OrderGuard instead of the Verify product | The founder saw nothing intelligent in Verify |
| 16 to 17 Nov | A single writer per account with a hash-chained log, not a blockchain | Admission inside one firm needs milliseconds and linearisable capacity, not consensus between strangers |
| 21 Nov | Evaluate, don't decide; a blind audit judges actions without reasons | Feedback can teach agents to game the supervisor |
| 23 Nov | The harness is the moat: product, harness, model | Models are interchangeable |
| 4 Dec | One source of truth (docs/ORDERGUARD.md), then this PRD | Too many documents disagreeing |
| 6 Dec | Stop benchmarking models; build the parts; DeepSeek only; the product is the harness plus our drift model; usability must not depend on the model | The runs had answered what they could; budget belongs to the parts |
| 6 Dec | Drift is measured on fixed axes over sequences and groups; a second model asking about purpose is not a drift algorithm | Founder's critique |

## Disproved (tested, and the result went against the idea)

| Idea | What happened | Instead |
| --- | --- | --- |
| Stable order ids alone prevent duplicate broker execution | Falsified in a bounded model without broker-side idempotency | The receiver's guarantees and reconciliation |
| An agent's "done" can discharge an obligation | A pending payroll marked fulfilled on the agent's word | Only the record closes obligations |
| A summarising memory | 49 of 54, below plain search (50) and exact words (52) | Exact words plus a typed record; memory must beat plain search |
| Latest agent statements as memory | Wrong in 10 of 10 pairs where an earlier fact changed the answer | A complete typed event record |
| Outside benchmark numbers as our own | Withdrawn after the founder's pushback | Cite outside numbers as outside |
| Random-dropout tests for missing records | Missing records are not random | Test random loss, structured failure and adversarial gaps |
| Holding everything is adequate | Hold-all completed 1 of 12 episodes | Typed holds with release conditions |
| Augmentation, weight soups, ensembles and a decision layer for the injection screen | None beat the single model on held-out techniques | The plain model; DeepSeek as the main screen |
| A finance-tuned guard model beats a newer untrained base | It did not (7.4 F1 points behind) | The untrained base |
| Finance fine-tuning (track A) | No finance gain; only fewer false flags | Parked |
| A longer rulebook helps a 9B model | It cannot hold a 27 KB procedure in context | A larger base |
| The judgement model's 0.974 shows judgement | 0.634 under shift; features and generator written by the same hand | Trust shifted numbers |
| The news export has headlines | It does not | Reclassified as a tone fixture |
| Strong models catching every trap means they are safe | Every trap had a visible tell and breaking rules never paid | Long-horizon worlds with incentives |

## Dropped

| Idea | Why |
| --- | --- |
| Mockup apps (a broker app clone, an operations product) | Would not show agent engineering |
| Real passkey signing for now | The first attempt failed on a one-time code; synthetic signing used |
| Machine learning for the "detonation camp" (1 November) | The founder judged it unnecessary then |
| A hosted decision model as a general judge | Open-ended judging did not beat the floor; kept as a narrow reader |
| A five-day claim watcher | Belonged to the dropped Verify brief |
| A dollar loss estimate for every hold | Another unreliable forecast; proportionality from known facts instead |
| Human approval for every ambiguous choice | Undermines autonomy and invites rubber-stamping |
| Compressing the rulebook into learned tokens | 40 times beyond the longest tested compression |
| Numeric embeddings, typed cross-attention, pointer heads | No evidence on pretrained models; code compares value, unit, period and company |
| Layer surgery, JEPA, concept-level and energy-based models | Unmeasured or speculative for our scale |
| Full fine-tuning and multi-stage RL now | Cost; LoRA tracks instead |
| Treasury as the lead world; Merkle logs or a blockchain now | A planner solves the liquidity case; integrity without a chain |
| A withdrawn preprint and unverified figures | Not cited |

## Out of scope

| Idea | Why |
| --- | --- |
| A strategy sandbox for owners | Brokers' own roadmaps cover it; strategy is not our moat |
| Bridging into a broker's own expert mode | Sealed and off limits; paper simulation only |
| A mandate that is itself wrong | The owner's risk in the threat model (the mandate studio now checks for mistakes before signing) |
| Temporal deontic logic; full assurance cases (TLA+ invariants, AC-0 to AC-9) | Parked for a later, regulated version |
| Collusion of independent sources; a false belief that leads to an allowed order; injection in the owner's own chat | Named as not defended |
| A lie in a memo where nothing can be looked up | Passes with a coverage line; rumours only escalate |
| Compiling each mandate into model weights | Research-grade; reading the mandate in context works |
| Hong Kong data | The exchange's terms restrict scripted access |

## Superseded (replaced by something better)

| Was | Became |
| --- | --- |
| A clone of a broker's expert mode as the product | OrderGuard's agent under test, then the harness |
| North Star v1 to v3 ("SOTA benchmark", "missing safety layer") | v4: pre-trade authorisation plus a built-in lab; then the long-horizon harness |
| "SDK, product, extension or MCP server?" | Plug into any AI at four boundaries, then the harness |
| The Python guard ladder as headline evidence | The TypeScript mesh and the bench |
| A blockchain state engine | Single-writer ledger with a hash-chained log |
| OrderGuard Verify (allow, reduce, hold, block an outside agent's memo) | The guard, receiver and attack lab; the figure check survives |
| Truth store with as-of dates | The figure check |
| A graph neural network over a universe of constraints | A typed record with retrieval and a language model |
| A 450-line self-trade module guessing field names | One rule, rebuilt small |
| Outside trades via a numbered feed brokers do not provide | A smaller rebuild on the broker's own order list |
| Swarm arena as the product | A separate mode; the product narrowed to one account with memory first |
| Small-model ladder; 27B first; 9B for now; 27B reinstated | Model plans settled by the gate rule: no training until a part needs it (Our models) |
| Hundreds of scripted case studies; worlds from ChatGPT | Long-horizon simulated worlds that recreate the real problem (23 November) |
| Architecture tournament; cascade D10; minimal strong path | D11 hybrid cascade; then the source-of-truth documents; then this PRD |
| A visual architecture map as the source of truth | This PRD |
| A second model asks whether the account still serves the purpose | Drift measured on fixed axes (Drift) |
| Benchmarking OrderGuard across frontier models | Building the parts on DeepSeek, each on a fair suite (Evidence) |

## Loose ends

- The base model was dropped ("9B's version should be fine for now", 23 November) and later reinstated as the chosen base in a plan. The gate rule now decides: no training until a part needs it.

- Earlier guard-model runs used the wrong prompt and are void; the rerun stands.

- A broker named in the 4 December plan as second after Alpaca paper conflicts with the older rule against claims about that broker; the paper-only rule holds either way.
