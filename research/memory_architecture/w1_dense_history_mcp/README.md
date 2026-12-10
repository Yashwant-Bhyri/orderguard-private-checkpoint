# Dense-history calibration over real local MCP

This is **one new tier**: 48 synthetic occurrences per day for 181 days, **8,688 raw occurrences**, across separate north (4,362) and south (4,326) scopes. Adding separate enrollment, day seals and previously planted declarations results in 9,191 actual Memory rows (4,618 north and 4,573 south). The generator, oracle and baseline/index runner in [the earlier tier probe](../w1_longer_history_selection/README.md) are unchanged and byte-pinned. This wrapper uses their existing functions directly instead of executing or modifying earlier tiers.

## Correctness gate

Both arms separately verify the same native, hash-chained scoped writer; the scan filters its materialized rows and the warmed SQLite side index resolves the same whole declared revision/dependency closure. Publication, existing output limits, and actual Python MCP stdio paths are unchanged. The original 21-case oracle and catalog byte digests must match before any trials. Per scope, complete primary MCP response bodies, ordered exact proof spans, abstention behavior and byte-pinned exports must match between arms **and** between warm-up and the measured trial. This includes current and historical calls, independent south evidence, the north missing sign-off and denial of a foreign-scope claim. A separate negative control removes an index declaration in the actual **dense** south writer's derived map; the previous harness must reject that live stdio result against the unchanged frozen oracle.

There are **42 primary + 8 auxiliary** calls in the measured phase, and the same in warm-up. The independent negative control is untimed and not included in these totals. The warm-up runs scan then index; the measured sample reverses order. The checked-in witness reports separate writer verification, selection, closed publication, stdio startup, each primary MCP call, full elapsed and index setup/ingest. The selected exports are about 108 KiB (north) and 92 KiB (south), not an export of all writer rows; the deployed 4 MiB closed-export and 128-revision caps are not increased.

## What the timing supports

Each scope/arm has **one** recorded pipeline sample, not a distribution. Times below are milliseconds from the saved invocation; the MCP column is the median of the two kinds of primary calls within that one pipeline.

| Scope / arm | Writer verify | Selection | Publish | Stdio startup | MCP historical / current | End-to-end |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| North scan | 23.349 | 3.972 | 2.262 | 584.004 | 3.399 / 3.457 | 820.926 |
| North index | 26.196 | 0.307 | 2.557 | 652.560 | 3.279 / 3.388 | 861.434 |
| South scan | 30.040 | 4.998 | 2.900 | 607.440 | 8.650 / 4.578 | 801.805 |
| South index | 25.776 | 0.485 | 1.915 | 648.201 | 9.284 / 3.359 | 832.281 |

The scan baseline loads all source rows/bodies; an optimized streaming/SQL-filtered scan is not tested. The warmed index touches fewer rows and saves milliseconds in isolated selection, while independent full-chain verification and local process startup/teardown remain costs. Do not infer a net product speedup, a percentile/SLO, safe authenticated indexes, mixed load, concurrent publishers, or 90k/900k readiness from this run. No product defaults changed.

## Reproduce offline

From the repository root with Python 3.11+, the existing pinned runtime dependencies, Linux x86_64 and local `libseccomp.so.2`:

```sh
PYTHONPATH=python python -B \
  research/memory_architecture/w1_dense_history_mcp/probe.py \
  --report /tmp/og-path1-dense-mcp-observed.json
```

This starts only disposable local processes and SQLite stores. The wrapper allowlists its environment, initializes a Linux seccomp filter denying non-Unix socket/socketpair creation and `io_uring_setup`, then tests IPv4/IPv6/Netlink denial and local Unix IPC in the parent and a fresh exec. The real MCP subprocesses inherit the filter and use stdio; no socket descriptors are inherited at preflight. Failure to install or test the filter aborts before running the fixture. The pinned runner uses replay mode and no receiver configuration. No downloads, provider/model calls, live data or economic changes are involved.

Compare the **fixture pins, frontier/export hashes, per-case full MCP payload digests, statuses and omission control** in the [recorded witness](observed.json); timings and checkout revision are not expected to be byte-identical. The snapshot proofs are scoped to this fictional history, not proof of production service performance, external data coverage, current real-world authority or model behavior.
