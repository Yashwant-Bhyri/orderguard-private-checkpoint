# OrderGuard System One experiment operations

Status, 2026-12-09 (Shenzhen): bounded offline queue pilot, not a deployed swarm. Work in the isolated Memory worktree; this directory is not on the trading execution path.

## What is connected

| Route | Observed result | Gate before real workloads |
| --- | --- | --- |
| Mac | Attached and ran local commands. OpenCode desktop 1.18.21 and standalone CLI 1.18.18 present; VS Code installed. | Reattach if the Mac goes offline. The CLI is the automation surface; neither app nor IDE inference was independently verified. |
| OpenCode DeepSeek | Exact free `opencode/deepseek-v4.1-flash-free` reached Console twice. Both requests returned `Free usage limit reached`, not a model result. | Recheck the exact free route with a synthetic case; don't select a paid or Go model or retry in a loop. |
| Devin | Scratch-only tool-free response verified from both free models: `swe-2-flash-high` in the CLI UI and `swe-2-1-high` via headless CLI. | Pin catalog-listed Free IDs; cap calls. Apply patches only after an independent test. No repository editing or headless write ability was tested. |
| Lab GPU | Read-only lab bridge authenticated; eight 48 GB RTX A6000s visible. Foreman's status showed no pending/running jobs and no consumer at time of check. | One GPU max for this project. Verify an authorized queue worker and run an approved short CUDA smoke before claiming submit/fetch works. Cache presence doesn't mean a model is loaded. No job was submitted. |
| Neuron work | The repo has model caches and discussion of linear probes; no named neuron job or target checkpoint was identified. | Bind the exact experiment name, checkpoint and layer/activation output before submitting, and identify the model's safe offline test inputs. |

Do not pass model-generated shell, SSH args, credentials, or file paths to the legacy GPU queue. Its submission surface accepts raw commands. Any future adapter must map a reviewed experiment ID to a fixed argument template, require one-card and wall-time bounds, record submit receipt, and reconcile existing job status before repeating a submit. A queue receipt is not proof of execution. Keep auth, broker tools, real delegated accounts, and heldout materials outside the workers.

## One planner; separate workers and acceptance

The central planner should revise priorities from evidence, not become an unlimited process launcher. A planner produces a proposed plan revision (parent plan hash, changed task IDs, dependency edits, reason/evidence, new budget, and intended reviewer). A deterministic validator rejects cycles, duplicate IDs, unapproved worker routes, wider I/O, superseding running or completed tasks, and edits to frozen eval rules. Apply accepted revisions with an append-only audit entry; reroutes never default to paid backends. This plan-review feature is not wired into the pilot.

1. **Harness:** one owner per worktree, isolated patch, fixed acceptance checks, a separate verifier. Review and sign off before integration.
2. **Guidebook:** extend the existing `../policy_book/book_v0.1.md` and `../policy_book/SITUATION_SCHEMA.md`, not a parallel policy invented by a swarm. Start with a PURP/EVID drift addendum: trigger, authority proof, as-of visibility, source IDs, escalation, and negative cases. Owner signs any policy change; no model edits canonical authority.
3. **Data:** writer drafts fresh synthetic root and controlled variant; a separate assessor grades it using published rubric and evidence; scores are computed locally. Preserve the frozen `../og_s1/eval/SPEC.md` and split by root/world, not by individual rows. Record source pointers, case/manifest hashes, route/version if returned, pass/fail/abstain, and failure reasons. The author is not the final assessor; the model is never its own oracle.

Start with one small approved artifact per lane. Keep 25–30 candidates queued if useful; use 2–4 concurrent lab workers initially and raise it only after measuring accepted artifacts per hour, errors, quota and review bottlenecks. The GPU lane remains one card. OpenCode is a worker interface, not the owner of the plan. Start with the minimal durable queue; consider LangGraph only when checkpointed model planning or approval branches are needed. Use AutoResearchClaw for a bounded research brief, not as policy or dataset authority.

## Offline proof and repeatable commands

Run from this directory; all example state stays out of Git:

```sh
python3 -B -m unittest -v
state=$(mktemp -d)/pilot.sqlite3
python3 -B orchestrator.py run pilot_manifest.json "$state" --workers 2 --simulate-quota
python3 -B orchestrator.py run pilot_manifest.json "$state" --workers 2 --budget 7
python3 -B orchestrator.py run pilot_manifest.json "$state" --workers 4 --budget 30
python3 -B orchestrator.py status "$state"
```

The demo has 30 synthetic tasks; it tests bounded scheduling, dependency gates, quota deferral, restart and failure handling. It does not invoke providers, touch real or heldout data, dispatch GPU jobs, or run a continuous service. The current coordinator does not allow an LLM to revise the stored manifest. Do not merge the prototype into the trading runtime.

## Additional isolated checks

A separate single-call headless Devin Free exercise received three synthetic tasks: P1 complete, H1 quota-deferred, D1 depending on both. The model's JSON matched the local oracle: no runnable or externally executable actions, H1 deferred, D1 dependency-blocked. This was a single static planner decision, not an integrated planner run.

The lab queue consumer file and historical foreground launch path were found. On this check, there was no active consumer and no project-matching user cron entry observed. For a future authorized one-card smoke, launch the existing consumer in the foreground with a short bound only after checking for other pending work. Restrict the job to an audited fixed CUDA sanity check; stage its manifest and publish it atomically, then verify done/failed marker, command exit, and output hash before starting a model job. Do not launch a persistent service or process someone else's pending work.

## Priority-only replanning

The final pilot also validates a bounded priority-only proposal. Run `plan-context pilot_manifest.json DB` to snapshot eligible IDs and their state and manifest hashes. A proposal may reorder those IDs only. Supply the resulting JSON with `run pilot_manifest.json DB --proposal PROPOSAL`. Under the queue lock it verifies snapshot freshness and the permitted ID permutation, records the accepted proposal in SQLite, and dispatches within the existing budget. Stale, replayed, and out-of-scope proposals are rejected. For a simulated replan after quota exhaustion, use `--resume-quota` on both the context and run command; omitting the matching flag rejects without applying it. Real providers must independently confirm quota availability before a future live adapter uses that transition.

Changing the graph itself still requires a reviewed new manifest. The Devin planner check ran separately and is not yet connected to this proposal interface. Independently verified the final regression suite (15 passed) and the same-DB 30-job route with zero starts at quota, one reordered job, then remaining work at cap four.
