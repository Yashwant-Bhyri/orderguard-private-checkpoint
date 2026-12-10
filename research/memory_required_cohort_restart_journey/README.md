# Recover a partially written required-context cohort

[Independently frozen fixture and acceptance checks](PREREGISTRATION.md). Fresh disposable rack and plinth books; no existing cohort, host runtime or paper state used. The four exact archived roles are direct, transitive, optional-only and same-key foreign-book. A single real published correction advances only the rack writer. All cohort/inbox behavior uses the stock modules at the pinned base.

The failure observer uses the Python profiler on the original inbox operation's return, after COMMIT and connection close. The first operation returned queued; the observer wrote one synchronization marker to stderr and did not resume the caller frame. Four new stock inbox processes observed exactly one pending, independently hashed event and three unchanged inboxes. The parent killed and reaped the child with real SIGKILL and no success stdout. The previously seen database bytes and event ID were still exact. No route subprocess was switched to a fake implementation.

| Stage | Direct required | Transitive required | Optional-only and foreign book |
|---|---|---|---|
| At and after the kill | Pending, one row | Empty | Empty |
| Fresh exact-cut observe | Same ID pending | Newly queued | Unchanged |
| Fresh repeat | Same ID pending | Same ID pending | Unchanged |
| Repeat after deliberate local ACK on first ID | Same ID acknowledged | Same ID pending | Unchanged |

The verifier independently reconstructed both distinct IDs from the pinned enrollments and exact frontier; no dynamic inode, fixture path, process ID or event hash is needed in the public receipt. It used 24 actual new read-only inbox processes, four complete stock cohort commands, one intercepted stock cohort and one explicit local ACK command. Observation and replay did not modify the synthetic publisher files or impart evidence reuse, action permissions, external delivery or model receipt.

## Reproduce

From the assembled repo on macOS with the established fixture Python/MCP environment:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_required_cohort_restart_journey.runner > "$out"
cmp "$out" research/memory_required_cohort_restart_journey/observed.json
```

No network, provider or daemon used. This is recovery from loss of one process **between** completed inbox operations with the source cut already published. It does not measure OS/power-loss durability, kill inside SQLite commit, large-cohort performance, or delivery beyond the local inbox.
