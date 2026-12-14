# Fresh versus retained scope-bound Memory MCP

This implements the [predeclared design](DESIGN.md) unchanged against product base `9d4952fb3ef4c14412fc1a3aaaa204dad0d612b6`. It is a local synthetic benchmark, not a launch policy. Each arm has a newly created, isolated target and control fixture. Each uses the stock `python -B -m orderguard_mcp` over real stdio; no product default, model, provider, receiver, or external network is exercised.

## What ran

- Two checked warm-up pairs, then **12 measured pairs**, 6 fresh-first and 6 retained-first. In each arm seven target reads exercise original, WAL writer advance/publication lag, republished correction, static historical reopen and denial of the foreign-only key. One separately enrolled control read runs in each phase. The explicit restart closes the prior allowed sessions and launches a fresh external SDK client process and a new stock MCP child with **only the original target enrollment**; it repeats corrected, historical and foreign-only reads.
- The writer commits with actual `Memory.add` and WAL autocheckpoint disabled. A distinct read-only connection independently computes the exact committed chain/sequence. The finite fixture publisher fsyncs a closed export and atomically switches its manifest; the wrapper separately verifies the image, catalog digest and tags. Historical pins stay on the first immutable export throughout. The original and correction each repeat their Unicode literal after a multibyte prefix. The oracle uses byte lengths of the explicit prefix; the projector uses the last byte occurrence. Each response must pass its exact fixture expectation before parity is tested across arms and repetitions.
- Fresh arms have seven target children and three control children; retained arms have one per enrollment. One additional MCP child is launched by each external fresh restart client. The unmodified SDK's child-creation return is observed to capture actual PID, kernel start ticks and seccomp state. The wrapper checks the same PID/start event on every response, plus clean exit, no session rebinding and a distinct restart child. Visible evidence is byte-checked and no action authority is asserted.
- The previously reviewed [dense-fixture offline fence](../w1_dense_history_mcp/README.md) is reused against its exact pinned bytes. The runner checks the syscall fence before any fixture work, and confirms the kernel filter on each actual MCP child and in the external restart client. No provider keys or receiver URL are inherited. This does not install or simulate a native service.

## Timing and frozen decision

All durations use a monotonic nanosecond clock. Readiness includes the actual process launch, MCP initialization and tool listing. RPC includes awaiting the native tool and parsing its returned UTF-8 text; response byte counts exclude JSON-RPC framing. The useful target wall interval starts after fixture setup and includes target startup, all seven target calls (including historical lookup) and teardown, less independently measured control work, WAL/publication manipulation and the fixed deliberately held barrier. Source transitions, control measurements, barrier wait and the external clean restart are separately reported; no restart costs are credited to either arm. The fixed barrier is 20 ms plus scheduling jitter in each arm; it is not an MCP latency. Collected RSS/fd values are per-child observed samples, not process peak guarantees.

The measured **168 target, 72 control, and 72 restarted** RPCs are separate populations (28/12/12 warm-up RPCs). Fresh startup versus retained after readiness is not the same as cold startup versus warm RPC. The first call still entails startup in either arm. Empirical p95 is nearest rank and is not an SLO at this sample size. The predeclared criteria allow only optional research continuation, never a default or persistent multi-user session switch.

The saved run had **zero correctness failures**. Retained was faster in **12/12** pairs, with **84.0% median paired useful-session gain** (4.217 seconds median paired absolute saving). The observed gain was in avoiding repeated readiness/teardown, not eliminating the first launch.

| Measured interval | Per-arm n | Fresh median / p95 (ms) | Retained median / p95 (ms) |
| --- | ---: | ---: | ---: |
| First startup/readiness | 12 | 585.812 / 700.983 | 639.054 / 726.883 |
| First RPC after readiness | 12 | 5.142 / 9.303 | 5.686 / 40.076 |
| Post-initial RPC at readiness | 72 | 4.844 / 8.316 | 3.845 / 5.775 |
| Lag RPC | 12 | 3.855 / 6.476 | 3.830 / 6.810 |
| Whole useful target session | 12 | 5,037.722 / 5,898.799 | 824.103 / 899.405 |
| Separately measured clean external restart | 12 | 1,283.788 / 1,507.234 | 1,310.000 / 1,574.727 |

Lag p95 increased 0.334 ms (+5.16%), below both limits; post-initial p95 fell 2.541 ms. All restarts reproduced corrected/current and archived evidence and scope refusal. This clears the threshold for **optional further research only**. The saved invocation took about 165 seconds including both warm-up pairs and control/restart work. It does not compare reuse with a batch RPC design or quantify persistent-session operational risk.

See [observed.json](observed.json) for the frozen pass/guard calculation, paired results, response sizes, process/restart receipts and independently verified evidence/status hashes. A replay should match the logical evidence hashes, not actual process identifiers, timings or checkout SHA. Only a short, separately authorized scoped session could be assessed next; this benchmark says nothing about cross-user reuse, production duration, concurrency, semantic judgement, or operator release safety.

## Reproduce

From the checkout root with the existing Python/MCP dependencies, Linux x86_64, local `libseccomp.so.2` and no downloads:

```sh
PYTHONPATH=python python -B \
  research/memory_architecture/w1_scoped_mcp_reuse/probe.py \
  --report /tmp/og-scoped-mcp-reuse-observed.json
```

Use `--smoke` for one functional pair; it intentionally produces no decision statistics. The full command has a bounded timeout and does not publish any candidate state.
