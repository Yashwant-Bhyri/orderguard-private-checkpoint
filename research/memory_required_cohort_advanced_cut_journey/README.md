# Recover a partially written cohort after the publisher advances

The [independent freeze](PREREGISTRATION.md) fixes fresh print and binding books and four exact archived roles. Two sequential corrections on one published source create two distinct frontiers. The first correction's cohort was truly killed after the first inbox function returned following commit and close; there was no success stdout, and a fresh stock inbox read still matched the first exact pending event. The observer reused the reviewed post-commit probe without changing stock entry points, and this runner never retries the first cut.

| Phase | Direct dependency | Transitive dependency | Optional-only | Foreign book |
|---|---|---|---|---|
| After first cut is interrupted | First pending | Empty | Empty | Empty |
| Later commit, still published at first cut | First pending retained; observation unavailable | Empty; observation unavailable | Empty; observation unavailable | Empty; unchanged |
| Newest cut after publication | First + newest pending | Newest pending only | Empty | Empty |
| Fresh newest repeat and envelope-valid clock rewind | Same two stored IDs | Same one stored ID | Empty | Empty |

The two newest IDs differ; both are exact against independently reconstructed pins. The interrupted first ID is unchanged and still pending, and the transitive subscriber never receives a fabricated first-cut event. No ACK command ran. The rewind moved from observed tick 74 to tick 73 (still above archived tick 70); all four observations withheld and their files stayed identical.

**Lag distinction:** there were zero prefix scans and zero inbox record calls in the unavailable book. The healthy foreign book still executed its ordinary one same-cut SQLite transaction, including one replay UPDATE. There were no detected persistent bytes, identities or modification-time changes across the inboxes or observed publisher files; this is not a claim that the whole cohort executed zero write statements. The inspector captured statement families only, not SQL text, data or locators.

## Reproduce

On macOS with the repository fixture Python/MCP environment, after applying the journey to the published same-cut base:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_required_cohort_advanced_cut_journey.runner > "$out"
cmp "$out" research/memory_required_cohort_advanced_cut_journey/observed.json
```

The test used six actual stock cohort invocations (one killed at the first inbox and one audit-instrumented lag call) and 28 fresh stock inbox reads. Child network access is denied and write access is confined to the disposable fixture. The result covers local process loss **between** individual committed inbox operations at one small synthetic workload. It does not cover power loss, malicious rollback, durable tracking of every missed frontier, multi-inbox atomicity, external delivery, traffic scale, or activation.
