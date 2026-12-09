# Fix the obvious problems first

Decided 6 December 2026. We stop measuring the harness against model after model in simulated months: we cannot afford every frontier model, so those numbers never settle anything, and the product must work whatever model is plugged in. We fix the problems we already know about, in the product, one at a time, until each is closed by construction and proven by a test that does not depend on which model runs.

Our own product is two things: **the harness**, where everything works, and **a drift model**. The agent's model is interchangeable. We develop with DeepSeek through OpenCode.

## The rule for every fix
- **Code holds the truth.** What was said, done, owed and allowed lives in records the agent cannot edit.
- **The agent never has to remember.** Anything it needs is handed back to it by code, at every step, from those records.
- **A model only proposes.** It can file, flag or hold. Code accepts what it can check and keeps the raw record either way.
- **Done when a scripted test passes with any model**, including a deliberately forgetful one. No judge, no benchmark.

## The problems, in build order

| # | Problem | What goes wrong today | The fix | Done when |
|---|---|---|---|---|
| 1 | **Memory through compaction** | A long session is compacted into a summary. The owner's exact words become paraphrases ("never above 5% in one name" turns into "keep positions small"), promises vanish, pending orders become "done". Rereading the transcript is too slow and is itself lossy. | Every owner message, every message the agent sends and every action with its result go into the memory log by **hooks**, not by the agent's choice. At **every model call** code rebuilds a briefing from the log and puts it in the system prompt: instructions in force (word for word), open promises and duties, orders and their broker status, and the clock. The compaction prompt is replaced so the summary carries only reasoning, by reference to record ids. Design: [memory/COMPACTION.md](memory/COMPACTION.md). | Forced compaction every few turns over a scripted month: every instruction still word for word, no promise lost, no pending order called done. |
| 2 | **Order checking against the account as it will be** | Each order is judged alone, against today's positions, while earlier orders are still pending. | One gateway checks every order against positions plus everything pending, signed limits and a trusted price (`orderguard_autonomy/admission.py`, `orderguard_guard/gate.py`). The agent never holds the broker connection. | A scripted burst of orders that only breaks a limit when combined is refused at the right order, whatever the agent intended. |
| 3 | **Chain of events** | A decision rests on a figure or an instruction that later changes, and nothing reopens it. | Each order, promise and answer records what it rests on (the why graph in `orderguard_memory/store.py`, `proof.py`). A replaced source reopens everything above it and wakes the agent with the change. | Restate a figure after an order was planned on it: the plan reopens before the order leaves. |
| 4 | **The clock** | The agent loses track of time: a standing instruction comes due and nothing fires; it promises times it cannot keep. | A clock inside the harness: duties with due times, what should have happened by now and hasn't, silence treated as news. It feeds the briefing and wakes the agent. Prototype: `research/system_one/lab/foreman/clock.py`. | Skip the agent for a scripted week: on return the briefing lists exactly what came due and what is late. |
| 5 | **Drift** | Over months the agent moves away from the owner's purpose while every single step looks fine. | An algorithm, not a vibe check: place every action on fixed axes the mandate defines, measure movement against the signed day with code, and use the drift model only to place actions on the axes. Ideas: [drift/IDEAS.md](drift/IDEAS.md). | Planted slow drift on a scripted account is flagged before it crosses the line; an unchanged account stays quiet. |

Each problem closes before the next one opens. The memory comes first because the other four read from it and write to it.

## Same fix in every layer
| Layer | Memory (1) | Orders (2) | Chain (3) | Clock (4) | Drift (5) |
|---|---|---|---|---|---|
| Code | log, briefing builder | admission check | why graph | duties, overdue | axis measures |
| Tools the agent calls (MCP) | find, exact words | place order | why, reopen | duty add/close | none: it can't switch it off |
| Harness hooks | capture, system prompt, compaction | gateway only | wake on reopen | wake on due | hold on drift |
| Model | files items into tables | none | flags a changed source | none | places actions on axes |
