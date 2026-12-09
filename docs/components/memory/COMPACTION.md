# Memory through compaction

Problem 1 of [FIX_FIRST.md](../FIX_FIRST.md). Draft, 6 December 2026.

## The problem
An agent that runs for months fills its context window. The harness then compacts the conversation: a model writes a summary, and the conversation restarts from it. Three things are lost.

1. **The owner's exact words.** "Never more than 5% in one name, and tell me before any sale over $20k" comes back as "keep positions small and keep the owner informed". The number, the threshold and the condition are gone.
2. **What was said and done.** A promise made two days ago ("I'll send the reconciliation on Friday") is not in the summary. An order that was still pending comes back as "sold".
3. **Where things stand.** What is due, what is late, what changed since the plan was made.

Rereading the transcript doesn't fix this. It is long, the agent decides what to look for, and its reading is another paraphrase. Asking the agent to save notes doesn't either: it saves what it thinks matters, in its own words.

## The idea
**The agent never has to remember anything that matters, so compaction cannot take it away.**

- **Capture by code.** Hooks write every owner message, every message the agent sends and every action with its result into the memory log, word for word. The agent can't skip it, and its own wording is never the record.
- **Hand it back by code, at every model call.** A briefing built from the log goes into the system prompt each time the model is called. Compaction only rewrites the conversation; the system prompt is rebuilt from the record every time, so the briefing is never summarised.
- **Make the summary carry only reasoning.** The compaction prompt is replaced. It tells the summariser that instructions, promises and orders are already kept word for word in the briefing, and to summarise only the working state (the current task, what was being tried, what comes next), citing record ids instead of restating.

This works with any model: nothing depends on the model choosing to save, remember or retrieve.

## Capture
OpenCode plugin hooks (from `@opencode-ai/plugin`):

| Hook | What it records | Kind |
|---|---|---|
| `chat.message` | each message from the owner, word for word | `owner` |
| `experimental.text.complete` | the agent's finished text to the owner | `said` |
| `tool.execute.after` | every tool call: name, arguments and result | `did` |
| `event` (session compacted) | a marker with the time and the count so far | `compacted` |

- The broker's record (accepted, filled, rejected, cancelled) comes from the gateway, not the agent. It is written as trusted and is the only thing that can make an order final.
- Everything goes into `orderguard_memory.Memory`: append-only, hash-chained, word search over every item (`store.py`).
- A small local memory service owns the database. The plugin, the agent's memory tools and the gateway all talk to it, so there is one record.

## The briefing
It is rebuilt by `experimental.chat.system.transform` before every model call. It has fixed sections in this order and a size budget (about 3,000 tokens to start).

1. **Now.** Date and time; time since the owner last wrote; compactions so far.
2. **The owner's words in force.** Every owner message, word for word, newest first, with its id and date. A message leaves this list only when code can show why:
   - a later owner message replaces it (that id is recorded);
   - or it was a request that has been delivered (the proof id is recorded).

   A model may propose either reason; code checks the ids exist and come from the owner or the record. If the list outgrows its share of the budget, older messages show their first line, their id and "call `memory_said(id)` for the rest". They are never paraphrased.
3. **Open promises and duties.** Each has its due time, what proves it done, and its status. Late ones come first.
4. **Orders not yet final.** Taken from the broker's record, not the agent's account of it. This includes fills since the last briefing.
5. **Reopened.** Anything whose source changed since it was decided (problem 3 fills this in).
6. **Last actions.** The last few things said and done, one line each, with ids.
7. **How to get more.** The memory tools.

When the briefing is over budget, it shrinks from the bottom: last actions, then older owner messages to their first lines. Sections 3 and 4 are never cut. It always says how many items it is not showing.

## Tools the agent calls (MCP)
- `memory_find(words, since?, kind?)`: word search over the whole log.
- `memory_said(id)`: the exact text of any item.
- `memory_timeline(from, to, kind?)`: what happened in a period, in order.
- `promise_add(text, due, proof)` and `promise_close(id, proof_id)`: closing needs a record id. A promise found in a sent message is added even if the agent doesn't call this.

## Claude Code and other harnesses
The same service, different hooks:
- `UserPromptSubmit` captures owner words and adds the briefing as context on every turn.
- `PostToolUse` captures actions.
- `SessionStart` with source `compact` or `resume` puts the full briefing back.
- `PreCompact` adds the instruction to summarise reasoning only.

## Test: no judge, any model
1. **Replay test** (offline, seconds). A scripted month is fed through the hooks: 40 owner messages including amendments, 15 promises, orders that stay pending for days, and forced compaction every 10 turns. After each compaction, assert that the system prompt at the next call contains:
   - every owner instruction in force, word for word;
   - every open promise;
   - every non-final order with its broker status;
   - and nothing marked done without a record id.
2. **Forgetful model test.** The same script with a fake model that remembers nothing between calls. If the briefing is enough for it to answer "what did the owner tell you about X" from the prompt alone, the memory works without the model's help.
3. **Live wiring test.** One DeepSeek session through OpenCode with a small context limit, so it compacts often, for a few hundred turns. Same asserts, read from the plugin's own log of what it sent.

## Open choices
- **Budget.** Is 3,000 tokens right for a month-long account? It should be measured by the replay test, not guessed.
- **Splitting owner messages.** One owner message can hold a standing rule and a one-off request. Splitting it would need a model. For now the whole message stays whole and word for word.
- **Many agents on one account** share one log and one briefing, with per-agent last actions.
