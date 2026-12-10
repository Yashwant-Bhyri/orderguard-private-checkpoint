# One native host: archive 25 → current unavailable → verified 15

This is a read-only, synthetic demonstration of the **actual OpenCode → stock Memory MCP → System One operator transcript → OpenCode** path. It reuses the [existing byte-verified System One reader](../joined_evidence_contract/operator_review/) and its prior, lag and corrected envelope pins. No model is scoring evidence. No receiver, order entry, hosted provider, or product default is involved.

| What happened in the same persisted host session | Native call | Newly acknowledged transcript row |
|---|---|---|
| Open with original publication and writer cut 3 | Fresh Memory read | Archived appendix and root both say 25 widgets |
| Commit two corrections on the same active writer; reopen without calling a tool | None; original result still visible in the callback | None |
| Reopen and ask; writer now at cut 5, publication still at cut 3 | Fresh Memory read: PUBLICATION_LAG | UNAVAILABLE, no partial spans. Earlier archived row stays unchanged |
| Atomically publish corrected export, writer still at cut 5; reopen and ask | Fresh Memory read | Two exact source spans now say 15 widgets; both earlier rows stay unchanged |

**Why this is a joined observation rather than juxtaposed tests.** Each new request receives a fresh invocation identifier. The file-local deterministic provider asks OpenCode to call the stock read and only dispatches the matching new tool-role result, never a historical message. While that callback is running it sends the actual result text to a separate local Python process on stdin. The consumer uses #14's exporter and transcript reader against independent fixture enrollment, exact source occurrence boundaries, and the three pre-established packet hashes. Its latest validated display goes back into the native CLI reply. The harness independently inspects OpenCode's own persisted session parts, checks tool name, arguments and call ID, and hashes the completed native result bytes against the separate consumer's stdin receipt. The no-call stage checks no receipt is created, not just that a control message was printed.

The original writer is updated through stock Memory.add; a later publication cannot silently change earlier transcript entries. A duplicate quote in each synthetic source is intentional: the inherited consumer must verify the precise occurrence. Two complete fixture enrollments are built in disposable storage, without making direct MCP reads; actual observed tool DTOs come only from the native host's three calls. The stage ordering, absence of future display rows and immutable archive prefix are observed, **not** secrecy of the synthetic records from a malicious process.

## Reproduce (no installation)

From this candidate checkout, using the existing project Python with MCP and a clean, separate Memory producer checkout at **80679d7093396f7fce59cd3620a67a65b6cbbb63**:

    python -B research/joined_opencode_memory/run.py --memory-repo /absolute/path/to/pinned-path-1 > /tmp/joined-host.json
    diff -u research/joined_opencode_memory/observed.json /tmp/joined-host.json

Requires the already-installed macOS OpenCode 1.18.18 binary at the pinned SHA-256 in observed.json, macOS sandbox-exec, and compatible local MCP dependencies. As in Path 1's [native host probe](../memory_architecture/native_compaction_next_request_v1/), every native host and its MCP/reader children run with network denied, writes confined to a temporary experiment directory, empty synthetic HOME/XDG state, default plugins disabled, no credentials passed and a local provider-interface stub. A real loopback connect control must return EPERM. No live daemon or local model is needed. The trusted outer fixture builder and Git checks are local and do not request network resources. Full fixture DTOs, tickets, native DB, prompts and per-invocation receipts are temporary and not published; observed.json contains the stable synthetic aggregate.

The restart-only path above uses four real native CLI processes. Neither path tests a permanent/default host extension, real model comprehension, owner identity, a live business workflow, a crash-safe evidence journal, or economic authority. The transcript records the last verified read at its explicit cut, not wall-clock truth.


## Reopen after native compaction

    python -B research/joined_opencode_memory/run.py --compact --memory-repo /absolute/path/to/pinned-path-1 > /tmp/compacted-host.json
    diff -u research/joined_opencode_memory/compacted_observed.json /tmp/compacted-host.json

This optional path compresses the **same session after the verified 25 display**, before the writer commits the correction. A long synthetic turn pushes the pinned runtime over the local adapter's reported context budget (whitespace tokens, not a production tokenizer). OpenCode itself creates a compaction marker, calls its compaction agent and persists the linked summary. The deterministic summarizer retains the recognized, already-rendered 25 display explicitly as archival, not current. The runner checks the native summary's original parent and text, and that the ordinary callback actually receives it.

In the observed run, after restart the old tool part still existed in the native session DB, but **zero old tool results appeared in that no-read callback**. The marked summary containing 25 did appear. No new transcript observation was emitted. It was still present before both subsequent native reads: the first returned publication lag and no evidence; after publication the next returned two verified spans with 15. Neither read changed the archived transcript or persisted summary. This is a causal check of the joined synthetic *delivery path*, not evidence that a model will abstain based on summary wording. The three transcript rows, their packet hashes, and the actual output-bytes-to-stdin comparisons are unchanged from the uncompressed case. Five native processes, one session, three new stock Memory reads, one native compaction.
