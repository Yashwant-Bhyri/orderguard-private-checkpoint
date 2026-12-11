# Offline review: cold-start and failure runbook

**STOP: cold start is not authorized.** This runbook documents the [single-review candidate at 3030210c](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7621174951). It is for one pre-enrolled fictional pending review, offline and read-only. The [failure mapper was independently reviewed and integrated at f31da8fc](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7620843813); the single-review candidate has inert author tests only. Neither result authorizes the cold start.

## Before a future approved run

1. **Obtain the launch packet from Profile 4 (P4) via Issue #1.** It must name the exact cleared launcher commit and interpreter, the isolated macOS host and its accountable owner, permitted disposable input and scratch paths, approved invocation and attempt budget, and the independent operator/reviewer with fixture custody. No packet, scope or approval: stop. A Mac that passes prerequisite checks is not an approved host.
2. **Use the existing offline setup.** Required: macOS, Python 3.11+ with MCP discoverable in the approved interpreter, the existing sandbox executable, and the exact reviewed OpenCode binary, SHA-256 `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`. The [read-only preflight](../offline_operator_host/README.md) lists missing prerequisites; even `PREREQUISITES_PRESENT` carries `execution_authorized: false`. It does not test sandbox enforcement or confirm a usable fixture. Do not install, fetch, sign in, or switch providers to make a run work.
3. **Select the one job in the independently sealed plan.** Use the plan path and SHA-256 supplied separately by the fixture custodian, not values recalculated from an offered file to make it pass. Confirm the selected fictional scope, generation, review/job/notice and fresh invocation against that seal. The custodian must bind the exact writer and publication sequence **and** head, pointer/frontier and enrollment digests, independent stage/receipt pins, and expected safe output. The [P1 fixture manifest](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7620421719) is a source reference, not fresh enrollment. Do not browse for other jobs, re-use saved stage bytes, or run the historical two-arm acceptance launcher.
4. **Only after explicit clearance**, use the exact future command in the launch packet. The command shape at this paper pin is shown for comparison, **not to run at 3030210c**:

       python -B -m research.offline_operator_wire.runner --offline-synthetic --plan PLAN --plan-sha256 PIN

   `PLAN` and `PIN` are placeholders supplied for that specific approved invocation. Do not use this example to generate a plan. No retries, ACKs, or actions are part of this runbook.

## Read one result, not an exit code in isolation

The approved launcher must bind a fresh callback, actual child output and observed child exit to this invocation before exposing a result. Read the approved public result alone; never paste raw stdout/stderr, internal paths, IDs, traces, or exception text into the operator view or Issue #1. The launcher exit and the recipient child's exit are different: a validated refusal has child exit 2 and launcher exit 0; a launch failure exits 2 at the launcher. The earlier stock pickup also exits 0 for valid JSON across dispositions. A wrapper refusal without an observed child is not a validated recipient refusal.

| Validated public result | What the operator does |
| --- | --- |
| **Pending · verified current evidence.** | Read only the displayed commit sequence, effective tick and two exact quotes: source or revision first, reviewed decision second. Each quote has its own UTF-8 byte range `[start,end)`, with the end excluded. The review remains pending; the result cannot authorize action. |
| **Pending · current evidence unavailable.** | Leave the review pending. No current cut, quotes, values, or fallback. Do not infer publication lag from that message alone. |
| **Evidence withheld.** | Stop. No inference about job existence, scope, or why it was withheld. Do not look up a different job or use history. |

The public output tag `kind: evidence` also occurs on refusal and is not verification. An actual operator client must render accepted evidence as literal text without markup or linkification and replace or clear the previous card on unavailable, withheld or failure. If the sink cannot preserve exact text and ranges safely, do not show the evidence. No such client is proven by the JSON candidate.

## Fixed launch failures

| Public code | Exact public message |
| --- | --- |
| `OFFLINE_HOST_UNSUPPORTED` | This host cannot run the offline review. Use the approved offline setup. |
| `OFFLINE_LAUNCH_TIMED_OUT` | The offline review timed out. Contact the workflow owner. |
| `OFFLINE_CHILD_NO_VALIDATED_RESULT` | The offline review ended without a validated result. Contact the workflow owner. |
| `OFFLINE_LAUNCH_FAILED` | The offline review did not complete. Contact the workflow owner. |

None indicates whether the review or evidence was pending, available or withheld. At this candidate pin, the no-validated-result wording can also cover a missing or unbound child receipt; the message is not proof the child ran or exited. Only an observed timeout earns the timeout wording; an unknown operational failure stays generic. Never turn either into “current evidence unavailable,” which requires a valid application result.

## Stop, clean up, hand off

- After the one approved invocation, or on any failure, stop. Leave the fictional job and protected inputs unchanged. Do not restart the workflow, unlock a sandbox, change defaults, issue an ACK, or try alternate input. Check teardown against the approved packet: only named process instances and approved disposable scratch may be cleaned. The candidate removes its own in-run temporary directory on ordinary context unwind; this is not proof of exceptional teardown. If the child, cleanup or scratch ownership is uncertain, leave it alone and notify the host owner.
- For missing prerequisites or teardown: contact **P4 host_adapter and the named isolated-host owner**. For missing approval, ambiguous enrollment, invalid result or a public launch failure: contact **P4, the workflow owner, via Issue #1**, and for enrollment let the named fixture custodian verify the exact seal. Report UTC, candidate commit and only the fixed public status/code/message, plus whether to stop or whether teardown is unconfirmed. Do not publish private diagnostics. P4's **host_adapter** reviews this runbook against source; a separate independent cold-start reviewer is appointed in the approved packet.
- **Cold-start gate remains closed** until P4 pins same-invocation raw child stdout and observed exit, the exact enrolled C4 descendant and unchanged C3 pointer for the lag case, a foreign control actually reaching the child (not wrapper text), the literal display/clear behavior, and the scoped owner/fixture/reviewer and execution approval. P1 timing and empty-search witness capture are separate and not prerequisites for drafting this guide. Native receiving approval, trusted current record, catalog/publication identity, pilot custody, paper #13 and defaults remain separate.

Source boundaries: [launcher](../offline_operator_wire/runner.py), [terminal projection](../offline_operator_wire/terminal.py), [fixed public copy](../offline_operator_failure/failure.py), [P2 display allowlist](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7620582648) and [P2 render-surface review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7621091799).
