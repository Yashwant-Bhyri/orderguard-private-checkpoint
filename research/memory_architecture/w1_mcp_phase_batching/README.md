# Phase-batched fresh versus capped retained MCP

The [preregistered design](DESIGN.md) is pinned at `b16adaba1a7838621cdfe7a888976c9fb3b21f66`; the unchanged runtime trees are checked against product/evidence base `1b4dac652a65702fbbe8c8deb0be805538a04744`. This is a new short, isolated synthetic comparison, not a repetition of the earlier fresh-per-read or dense jobs. The [prior fixture/stdio primitives](../w1_scoped_mcp_reuse/README.md) and [kernel offline fence](../w1_dense_history_mcp/README.md) are referenced by exact hash, not modified.

## Actual requests and process policy

Each arm creates new isolated north and south writers/publications. The target fixture performs these requests in the same order and with the same available publication state:

1. Original: current exact proof, then a foreign-only negative.
2. Writer-ahead: at first target readiness +2 s, current lag/null proof and unchanged pinned historical proof. At +3 s, ask again for current and require a second lag/null proof against the **same old manifest**.
3. Corrected publication, only after both lag results: exact corrected, unchanged historical, and a foreign-only negative.

The baseline batches each available phase in one actual stock MCP child and reaps it. There are three target children total; the two lag queries share a child because the publication state did not change. The capped arm admits no RPC at or past the original readiness +3 s or after eight admitted requests. At expiry, it closes and cleanly reaps its first target child, proves the actual PID/start-tick identity absent, and only then opens a new child with the *same* allowed scope and original historical pins. The first response after cutoff is deliberately asymmetric: baseline warm within its lag phase, capped arm actual reaping/replacement under the same request and old publication. Each capped target child receives four calls, so wall expiry (not the eighth-RPC boundary) is the exercised replacement trigger. Closing/reaping has the separately enforced seven-second spawn-to-reap budget, not a pass to serve expired reads.

Both arms independently read the other scope before/during/after using separate phase-fresh control children. These controls never bind to the target or alter its fixture. The committed WAL sequence/head and old/corrected manifests and exact UTF-8 excerpts/digests must match the separate oracle before parity is checked. Sockets are denied by the inherited Linux syscall filter except local Unix IPC. Every actual MCP child records kernel identity and inherited filter state; no receiver, model, provider, or network service participates.

## Frozen measurement and bounds

Two checked warm-up pairs followed by exactly **16 measured pairs** (eight in each arm order); warm-ups excluded from timing summaries. Each measured arm has 128 target RPCs and 48 separately measured control RPCs. Request-to-validated time includes startup or reaping where that work is required, whereas ready-to-validated RPC does not. End-to-end includes target startup and closing/replacement work; the timing ledger separately subtracts actual waits only until the common scheduled publication/request barriers, separately scoped controls, and fixture writes/verification. Scheduler lateness after a release remains charged. Initial fixture creation is separately reported. Ready-to-validated timings include independent proof/transport checks.

At observable readiness, each response and immediately before closing, the harness samples RSS and fd count and enforces 128 MiB/64 fds. Each scope has at most one child, with at most two children live during independent control overlap. The 40 KiB transport-layer fixture cap is the usual 32 KiB proof-bundle allowance plus 8 KiB for metadata and framing; individual span, proof count and quote byte bounds are independently enforced. Byte counts measure the actual returned UTF-8 text payload, excluding JSON-RPC framing; these samples are not whole-process peak guarantees. Both arms enforce a seven-second total spawn/reap limit and require clean exit, never treating a force-kill as success.

## Observed decision: keep fresh per phase

The saved run finished in **221.87 seconds** with all 2 warm-ups and all 16 measured pairs, zero correctness/expiry/resource faults, and the same logical receipts as smoke. The capped arm was faster end-to-end in **16/16** pairs (median paired useful-session gain **32.84%**), but **failed the frozen first-after-expiry guard**.

| Measured interval | Per-arm n | Phase fresh median / p90 / p95 / max (ms) | Capped median / p90 / p95 / max (ms) |
| --- | ---: | ---: | ---: |
| Whole useful target session | 16 | 2,327.944 / 2,738.270 / 2,889.119 / 2,889.119 | 1,583.617 / 1,934.790 / 1,950.762 / 1,950.762 |
| First episode request → validated | 16 | 630.165 / 761.316 / 788.993 / 788.993 | 603.125 / 794.755 / 798.808 / 798.808 |
| First episode post-ready RPC | 16 | 6.067 / 7.842 / 9.332 / 9.332 | 5.428 / 8.423 / 10.865 / 10.865 |
| First after cutoff request → validated | 16 | 6.656 / 19.484 / 35.743 / 35.743 | 792.190 / 945.230 / 959.880 / 959.880 |
| First after cutoff post-ready RPC | 16 | 4.996 / 11.728 / 22.546 / 22.546 | 4.054 / 4.743 / 7.069 / 7.069 |
| Warm in-phase RPC | 64 | 3.990 / 5.994 / 7.387 / 13.827 | 3.976 / 6.549 / 7.887 / 17.414 |

First episode guard passed. Immediately after cutoff, capped request→validated p90 regressed **925.746 ms** and max regressed **924.137 ms**, failing the frozen 10%/50 ms p90 and 100 ms max limits. The post-ready RPC max was 15.477 ms better; the failure came from real replacement availability, not the Memory read after readiness. The sampled bounds held: at most 56,828 KiB RSS, 6 fds and 2,062 text bytes per reply; capped target child spawn-to-reap max 4.030 s, under 7 s. “PASS” in the witness means the experiment completed and validated; optional retention **did not qualify**. The measured phase-fresh fallback itself returned correct lag and archival/current proof throughout. No threshold, product setting, or default changed.

## Reproduce

Linux x86_64 with local `libseccomp.so.2`, stock Python/MCP dependencies, and no downloads:

```sh
d=research/memory_architecture/w1_mcp_phase_batching
timeout --signal=TERM --kill-after=5s 295s env PYTHONPATH=python python -B \
  "$d/probe.py" --report /tmp/og-mcp-phase-batching-observed.json
```

Use `--smoke` for one separate correctness pair, not a performance claim. The full harness has a 285-second internal guard and the command caps the whole attempt at five minutes. [Observed evidence](observed.json) includes each trial, actual process/expiry receipts, independent proof digests, timings and exact frozen guard outcomes. Repeated process IDs/timings vary; logical receipts should match. This is evidence about one same-scope synthetic episode and two controls only, not a latency SLO, cross-user reuse, native authorization, production release, or default switch.
