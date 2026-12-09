# OrderGuard founder checkpoints

**Operating agreement, 9 December 2026.** This adds the founder's visibility and two-lane request to the 20-point operating brief. Do not make Yash reconstruct status from terminal logs or worker chat.

## What to tell Yash

- Every significant session has a plain-language opening and close: **working now**, **waiting (and on what)**, or **done for this round (and what wakes next)**. Only use “working now” when work is actually running. A scheduled return is not a running agent.
- At a checkpoint, report **which lanes and how many people/agents are active**, what each is trying to learn, the one result that changed the decision, and what's unproven. Use one short sentence per lane. Do not list file names, hashes, metric trivia or all handoff chatter unless it helps him decide or he asks.
- Bring genuine founder choices forward with a recommendation and stakes: a product/utility tradeoff, risk appetite, needed access, budget, scope change, or a blocker waiting on him. Always state whether action is required; say “nothing needed from you” when true. Verify independently and propose options before asking. Have Yash's ideas appear as hypotheses with evidence, not be silently forgotten nor be accepted just because he proposed them.
- Send a closing update when work stops, a genuine status transition occurs, or a decision is needed. Keep a bounded daily checkpoint during this phase even if the state is “waiting”, deduplicated against a recent equivalent update. No hourly noise and no claim of background activity between wakes. On a confirmed Mac outage, don't repeatedly ask him to reconnect if independent research can still proceed.
- Keep the tone product-first: what got safer, more useful, or less brittle; then one supporting count or observation to make it credible. Prototype/fixture, actual harness, and production relevance remain separate. The full repo docs and run receipts are evidence, not required founder reading.

## Parallel work, without premature release

1. **Memory** remains the lead component. Five GPT‑6.2 Astra xhigh roles: research, first principles, architecture, scale tests, lead. Their first milestone is a reviewed small Memory contract that can show whether historical evidence, current evidence, and what was actually presented are distinct. Further tests and builders are gated, not abandoned.
2. **Pending-order risk and paper receiver** opens alongside Memory with its own Astra xhigh lead and independent test design reviewer. Product question: can two agents spend the same room, and when is an uncertain or partially filled paper order safe to release? Can investigate, simulate and regression-test on frozen test contracts; cannot integrate a live path or treat uncertified Memory as truth.
3. Open a third component only if reversible independent work and reviewer capacity justify it; evidence corrections and reopening is next. Do not stall Memory to staff all five simultaneously. Keep the five build priorities and downstream acceptance gates. A short queue of high-value jobs can be more useful than chasing an arbitrary number of live agents.

## Decision intake

Capture the founder's future exploration ideas in the operating brief or relevant component deck with their source and date; weight them as priorities for testing, not code facts. Record whether each leads to a prototype, a re-test with a better baseline, or a justified rejection. Preserve the documented founder override at the correct scope without widening unrelated permissions.
