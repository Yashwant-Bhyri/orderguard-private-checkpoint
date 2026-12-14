# Path 1 dispatch loop

The orchestrator owns ready work, dependencies, handoffs and reviewer assignment. The lead controls actual invocations and Git publication. Workers build or verify one bounded piece; independent tasks can run together, but overlapping writers and self-review are refused. Completion notices trigger another pass when received; the 30-minute continuation rechecks in case no notice was handled. Neither is a guarantee that every slot is continuously busy.

The [dispatch skill](SKILL.md) explains the procedure. The [queue](queue.json) records assignments, active blocks and evidence; the public [crew board](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1) shows last observed state. The planner does not itself call an agent or update Git. The running coordinator provides the verified roster, invokes eligible work through the runtime and persists a pinned reservation before dispatch and the accepted start afterward. A reservation survives an interruption without automatically launching again. A stale/unknown role or an active task with an inconclusive handoff is reconciled before any retry. Keep an idempotent work key (lane, task, role, candidate/base SHA) in the checkpoint. No hosted agent API, new service, secrets or CI trigger were added.

Local rule verification:
```sh
python -B -m unittest discover -s worker-notes/dispatch -p test_decide.py -v
```

The tests cover independent dispatch, write collision, evidence-gated non-author review, missing/ambiguous worker state and unrelated work when one job is blocked. They are decision tests, not evidence that a specific worker was invoked. Actual handoffs are recorded separately in the queue and GitHub crew board.

## Public precedents

- [OpenAI Agent orchestration](https://openai.github.io/openai-agents-python/multi_agent/): use code for predictable orchestration, parallelize independent steps, use an evaluator/revision loop for the uncertain work.
- [OpenAI multi-agent guide](https://developers.openai.com/api/docs/guides/responses-multi-agent): use bounded roles, actual status, and a root that coordinates and synthesizes. The documented hosted API is a precedent, not the execution route used here.
- [OpenAI's public skill-creator](https://github.com/openai/skills/blob/main/skills/.system/skill-creator/SKILL.md) and [iterative Codex workflow](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex): put repeatable checks in runnable scripts, keep the guide short, and close each phase with evidence and a handoff.

## First live pass and next product gate

The orchestrator checked the longer-history handoff and the pinned operator-briefing candidate, requested the two eligible starts, and left native compaction blocked. On the first real roster input the planner returned only `operator-briefing-review` and `held-review-evidence-probe`. Both assignments were issued and both roles were observed active. Running the planner again on that updated roster returned no dispatch and left `held-review-probe-review` waiting on the builder. This records actual starts, not just the planned queue. The reviewer then found raw terminal controls in malformed argument diagnostics; re-running the gate selected exactly one scoped fix, and the original worker was invoked and observed active. The reservation and exact-review-pin rules were added after this first pass and exercised in regression tests.

The held-review probe must bind an exact scoped review/order/action identity, preserve the hold and reservation state, and distinguish lag/no proof, exact recovered proof, and an unrelated positive control. Historical proof explains past evidence only. A held or published Memory receipt may not infer a fill, settlement, release or permission. A research composition of two actual local tools is not a persisted native RMS hook; if that hook is missing, keep it explicit and work the independently useful seam.

The bigger trajectory remains exact evidence and safe recovery in a representative integrated paper workflow (MVP gate), then independent scale/load/fault work and production depth. Completing one probe does not mark either gate passed.
