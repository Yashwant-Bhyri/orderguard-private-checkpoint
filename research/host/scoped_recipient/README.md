# From “the result was visible” to “this recipient consumed these bytes”

The [earlier correction witness](../current_after_compaction/README.md) showed that a reopened OpenCode session contains older and newer tool responses together. This experiment adds a decision **inside the local provider callback, before forwarding anything to a distinct fixture recipient**. It does not sanitize the OpenCode transcript itself.

A trusted synthetic host samples the committed writer head and original source bytes from an independent SQLite connection; it makes one fresh unpredictable request ID and carries scope, stream, claim, effective time, head, revision, source ID, byte count and expected SHA outside the host prompt. Only a new stock Memory MCP call issued in that invocation may match. The callback requires exactly one matching tool response, scope and head, a resolved non-authoritative result, and the exact full span of the expected source. The supported fixture has one claim, one proof, no dependencies. Unsupported shapes are withheld rather than clipped. This contract is an experiment, not an authorization or general dependency resolver.

The selector gives **only the quote bytes** to another local process via stdin. That process decodes the fictional carton count, writes an exclusive per-request receipt for the input digest/byte length/count, and echoes acknowledgment. The harness checks its receipt against the independent source and the native CLI's visible result. Copies of a quote elsewhere in the conversation do not qualify as this recipient's input.

| Native host step | New scoped result | Fixture recipient |
| --- | --- | --- |
| After genuine compaction, original book/tick | Exact original source | Decoded 8; receipt |
| Correction committed, resumed without a new read | No new call; old success still visible | Unknown; no receipt |
| Fresh read while publication lags | Explicit lag | Unknown; no receipt |
| Successful read, requested book does not match | Real stock result, fails independent book binding | Unknown; no receipt |
| Successful read, requested effective tick does not match | Real stock result, fails independent time binding | Unknown; no receipt |
| Correct book/tick/current publication | Exact corrected source, old response still in native history | Decoded 7; distinct receipt |

**Reproduce on a compatible macOS test host:** from the repo root with existing project Python dependencies and the pinned OpenCode binary, run `python -B research/host/scoped_recipient/run.py`. Run `node --test research/host/scoped_recipient/gate.test.mjs` for the small selector controls. The [scrubbed observation](observed.json) contains no raw prompts, session IDs, ephemeral ticket IDs or private records. Seven native process invocations use one disposable session with real compaction. Five stock MCP calls occur. Actual callback/recipient processes run beneath the original OS deny-network launcher. There are no provider calls, signing keys or broker operations. Missing prerequisites are blockers, not a fallback to a different runner.

**What is known:** receipt and deterministic decoding by this local consumer at the sampled frontier. No-receipt means **unknown** about downstream disposition, not “every possible recipient never got it.” We do not show model comprehension, owner acknowledgment, global wall-clock freshness, authenticated multi-tenant custody or durable exactly-once delivery. A stale result can still influence a different client or an unfiltered model. The in-process no-retry guard and exclusive bounded output are not a distributed transaction.
