# W1 runtime preflight packet

**Date:** 2026-12-09 (Asia/Shanghai). **Worktree:** `/Users/yash/Orderguard/orderguard-bud-memory`, branch `bud/memory-research`. **Scope:** M-HOOK-01, M-HOOK-02 contract-only fallback, then M-FIXTURE-01 because the real hook path was blocked. All files, runtime state, logs and generated test artifacts are confined to this new folder. No product files, active receipt/assessor paths, W1 scale sources, original checkout, credentials, live data, provider, broker, order, installation, commit or push were used.

## Job outcomes

| Job | State | Verified result | Next eligible ID |
|---|---|---|---|
| M-HOOK-01 | **Blocked** | OpenCode 1.18.18 binary and hash confirmed. A local plugin-config probe under strict no-egress stalled before plugin initialization or any hook/compaction observation; process was terminated. | M-HOOK-02 contract-only fallback |
| M-HOOK-02 | **Complete (contract only)** | Three-artifact capture requirements saved. No actual capture was claimed. | M-FIXTURE-01 |
| M-FIXTURE-01 | **Complete (fixture-only check)** | Existing synthetic fixture hash stable; the as-known input binds to two ordered IDs. Reordered evidence and a false observed-runtime label are rejected. | None in this packet; M-ATTACH-01 remains gated |

No worker remains active. The packet took place in a short bounded local window; earliest runtime artifact timestamp is 2026-12-09T14:50:07Z. Exact finish time is recorded in `job_state.json` after final verification.

## M-HOOK-01 — installed runtime preflight

### Binary and entry-point discovery

- `command -v opencode` → `/opt/homebrew/bin/opencode`.
- `opencode --version` → `1.18.18`.
- `shasum -a 256 "$(command -v opencode)"` → `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`.
- The tracked local Memory spec names `experimental.chat.system.transform` as the intended per-model-call hook and an `event` hook for the compaction event. The installed CLI help confirms `opencode run`, but its session command exposes only list/delete; no local force-compaction command is documented in that help.
- A minimal import-free local plugin was placed in `runtime_probe/project/.opencode/plugins/`; it would record only plugin load, hook names and system-part count. It does not write prompt or account contents.

### Confinement and observed blocker

Runtime commands used `/usr/bin/sandbox-exec` with `(deny network*)`, `(deny file-write*)`, and a write exception only for `runtime_probe/`. The child environment was rebuilt with `env -i`, a task-local HOME/XDG/TMPDIR, `OPENCODE_DISABLE_AUTOUPDATE=1`, `OPENCODE_DISABLE_MODELS_FETCH=1`, and `OPENCODE_DISABLE_DEFAULT_PLUGINS=1`; no API/provider variables were present. No model request or provider was started.

`opencode debug config` without a local plugin completed and showed `plugin: []`. After adding the local module to the project plugin list, the same no-egress command had not exited after 10 seconds. The process was sent SIGTERM. The scratch log shows project/config path resolution only; the plugin marker file was not created, and no hook or compaction event was seen. No package-manager or install command was run by us, and no dependency tree appeared in scratch. The exact internal reason for the stall is unknown; a blocked plugin resolution cannot be distinguished from another startup wait from this log alone. We did not retry, relax confinement, or try a provider fallback. After confirming the process had exited, the generated scratch lock directory was removed; the database and log are retained for review.

One earlier sandbox command derived the writable root from the empty project's working directory and was denied with `EPERM` before writing anything. The corrected profile used the explicit `runtime_probe/` path. The bounded plugin-config attempt remains the substantive blocker.

Therefore M-HOOK-01 is **blocked**, not passed. Installed binary/version are confirmed; local hook loading, compaction entry, actual summary persistence, and the actual next request are not.

Exact no-egress runtime command shape (working directory was `runtime_probe/project`; paths resolve inside this folder):

```text
TASK_RUN_DIR=/Users/yash/Orderguard/orderguard-bud-memory/research/memory_architecture/w1_runtime_preflight/runtime_probe
TASK_SANDBOX_PROFILE='(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath "/Users/yash/Orderguard/orderguard-bud-memory/research/memory_architecture/w1_runtime_preflight/runtime_probe"))'
/usr/bin/sandbox-exec -p "$TASK_SANDBOX_PROFILE" /usr/bin/env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME="$TASK_RUN_DIR/home" XDG_CONFIG_HOME="$TASK_RUN_DIR/xdg" XDG_DATA_HOME="$TASK_RUN_DIR/data" XDG_CACHE_HOME="$TASK_RUN_DIR/cache" OPENCODE_CONFIG_DIR="$TASK_RUN_DIR/config" OPENCODE_DISABLE_AUTOUPDATE=1 OPENCODE_DISABLE_MODELS_FETCH=1 OPENCODE_DISABLE_DEFAULT_PLUGINS=1 TMPDIR="$TASK_RUN_DIR/tmp" TZ=UTC /opt/homebrew/bin/opencode debug config
```

With plugin configuration absent this exited and printed `plugin: []`. With `project/opencode.json` containing `"plugin": ["./.opencode/plugins/memory-preflight.mjs"]`, this command was still running after the tool's 10-second wait; it was terminated. `opencode session --help` listed only session list/delete; `opencode run --help` exposed message/model flags but no direct force-compaction subcommand. Those help results do not rule out an internal compaction API.

### M-HOOK-02 contract-only result

Per queue fallback, [M_HOOK_02_CAPTURE_CONTRACT.md](M_HOOK_02_CAPTURE_CONTRACT.md) defines separate evidence for (1) the real summarizer request, (2) summary bytes read back after persistence/reopen, and (3) the first ordinary post-compaction request captured at its outbound boundary. It specifies correlation IDs and hashes and explicitly forbids using render logs or a synthetic event as evidence. The contract is complete; runtime capture is still blocked/unverified.

## M-FIXTURE-01 — disjoint read-only replay binding

The active W1 receipt/assessor and scale-fixture source paths were excluded. The selected existing non-protected fixture is `research/memory_architecture/test_experiment.py::time_records`, which produces three synthetic, ordered `Record` rows. The checker does not change that fixture or its grader. The contract hashes all three rows, then derives the known prefix for `PAPER-ACCOUNT-01` at `2026-02-06T00:00:00Z`: `["fact-old", "fact-late-correction"]`. `fact-future-effective` was recorded after that cut and is excluded. The query's effective time is `2026-02-03T23:59:59Z`.

The JSON labels its intended hook input `PREPARED_NOT_TRANSMITTED`. The negative control reverses the two source IDs; a second negative attempts to call the prepared envelope observed runtime input. Both are rejected. This checks fixture order and prevents a false exposure claim; it does not prove OpenCode transmitted these IDs. The fixture is generated by the existing test helper on each run, not a separately retained runtime tape, and the digest is a local stability pin rather than an independent oracle.

### Exact commands and results

Binary metadata:

```text
command -v opencode
opencode --version
shasum -a 256 "$(command -v opencode)"
```

Result: `/opt/homebrew/bin/opencode`; **1.18.18**; SHA-256 `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`.

Offline regression including unchanged `test_experiment.py` and the new binding tests:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python:research/memory_architecture:research/memory_architecture/w1_runtime_preflight uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q research/memory_architecture/test_experiment.py research/memory_architecture/w1_runtime_preflight/test_fixture_binding.py
```

Result: **11 passed in 0.26s**.

Read-only checker:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python:research/memory_architecture:research/memory_architecture/w1_runtime_preflight uv run --offline --no-project --with pytest --python 3.12 python research/memory_architecture/w1_runtime_preflight/check_fixture_binding.py
```

Result: `accepted=true`, pinned hash matched, exact visible source order was `fact-old`, `fact-late-correction`, input remained prepared-only, authority `NONE`.

Two command failures were corrected and are not passes: the first hash probe imported `time_records` from `experiment` instead of its actual home `test_experiment` (`ImportError`); after correcting that import, running the checker without cached pytest failed because `test_experiment.py` imports pytest. Re-running with `uv --offline --with pytest` produced the results above. No package installation was performed.

## Limits and next eligible work

- M-HOOK-01 remains blocked at local plugin startup under strict no-egress. Do not treat the plugin module, `debug config`, any mock, or this fixture mapping as a real hook/compaction pass.
- M-HOOK-02's three-capture contract is ready for review, but the three actual runtime artifacts are absent.
- M-FIXTURE-01 is a narrow deterministic source-ID binding check, not adapter capture, Memory product integration, independent grading, or proof the runtime used the prepared IDs.
- `M-ATTACH-01` is not eligible: independent M-PROOF-01 review and a successful real harness preflight are still gates. No release work is entered.
- No founder action is needed to close this packet. Next wake is an independent review or a demonstrably controlled pre-existing runtime/plugin path; do not install or relax network/tool confinement.
