# Offline operator launch failures

`describe_failure(stage, reason)` is a pure mapping from an observed operational
failure to a fixed `LaunchFailure(code, message)`. The future launcher supplies
the exact `Stage` and `Reason` enum members after it observes the condition.
Names or values received as strings, arbitrary objects, and unsupported pairs
all return the same generic result. Never pass through stderr, paths, IDs,
exception messages or other diagnostic data. This mapper performs no I/O.

| Launcher observation | Public code |
| --- | --- |
| Preflight established the host is unsupported | `OFFLINE_HOST_UNSUPPORTED` |
| Execution timed out | `OFFLINE_LAUNCH_TIMED_OUT` |
| A child exited without a validated result | `OFFLINE_CHILD_NO_VALIDATED_RESULT` |
| Unknown or other launch failure | `OFFLINE_LAUNCH_FAILED` |

## Launcher integration boundary (P4; not implemented here)

An already validated application disposition bypasses this mapper and retains
its established presentation, including current evidence unavailable and
generic withheld. Do not classify by exit code alone: an exact validated
withheld result (recipient exit 2) is still an application disposition. When a
timeout or invalid/missing result prevents validation, show only the operational
failure. Do not infer a pending job, an evidence result, a successful
acknowledgment, or a retry from it. The mapper is not an authorization gate.

From the repository root, run only these inert unit tests:

```sh
python3 -B -m unittest -v research.offline_operator_failure.test_failure
```

The tests cover the fixed messages, unsupported pairs and untrusted input.
The bypass rule above is a design boundary, not evidence of wired behavior.
No real launcher, host, workflow, or previous suite is used.
