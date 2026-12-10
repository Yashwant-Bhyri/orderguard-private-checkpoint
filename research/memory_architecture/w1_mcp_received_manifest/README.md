# What crossed the MCP evidence boundary?

The Path 1 comparison actually delivered two exact archived spans and two corrected spans when the fictional probe and brief were available. With the corrected probe absent from a separately enrolled closed export, the same client still received bit-identical historical spans but received a gap with no later proofs. This is the MCP client's receipt, not model context.

| Fresh synthetic process | Source rows retained in its closed fixture | Earlier cut 14 | Later cut 20 |
|---|---:|---|---|
| Baseline | 5 | 2 spans / 18 UTF-8 bytes | 2 spans / 18 UTF-8 bytes |
| Same catalog; corrected probe source absent | 4 | 2 spans / 18 UTF-8 bytes, same manifest | `MISSING_EVIDENCE`, 0 spans / 0 quote bytes |

Fixed effective tick 50. Source byte ranges are half-open. For example, the received probe token changes from `sensor-1[20:23]` to `sensor-2[30:33]`; both documents contain repeated occurrences of the relevant numeral, so matching prose alone would not pass. Both proof sets include the brief's required dependency, not just its own span.

**How it was measured.** A bounded stdin/stdout JSON-RPC client starts the ordinary Python MCP subprocess with a disposable HOME, synthetic export pins, replay mode, no receiver, and no passed provider credentials. It hashes the actual response frame received from stdout (excluding trailing LF), then separately hashes UTF-8 bytes of the decoded MCP text block. It checks text JSON and structured data agree. For each received quote, it records its payload path, exact decoded bytes in base64, span digest and original scoped source coordinates. An independent read-only SQLite query confirms the catalog file pin and source bytes. Direct retrieval using the evidence library is separately run on the same captured bytes and compared to the receipt; it is **not** a trace of the server internals. “Retained rows” counts synthetic evidence sources in the closed fixture, not current/relevant candidates. It makes no native compaction, model-role, subsequent-request, judgment, issuer-authenticity, semantic selection, performance, network isolation, or authorization claim.

**Reproduce** using a Python interpreter with the repo's normal MCP dependencies available:

```sh
repo=/absolute/path/to/orderguard
d="$repo/research/memory_architecture/w1_mcp_received_manifest"
python -B "$d/test_observer.py" "$repo"
python -B "$d/observe_mcp.py" "$repo" > /tmp/orderguard-mcp-received.json
python -B "$d/observe_mcp.py" "$repo" | cmp - /tmp/orderguard-mcp-received.json
```

The prototype directory itself may be used as `d`. Repeatability was verified in the same environment; exact frame formatting/digests may differ across SDK versions, without changing proof content. The snapshot and catalogs are generated from the checked-in fictional witness fixture; the programs do not reuse historical runtime receipts or inspect a real account. The separate observer mutation tests reject a dropped dependency, duplicate proof, same literal at the wrong pinned occurrence, stale proof under a gap and duplicate JSON wire keys. Those mutations test the observer, not the runtime.

Path 1 thin slice and synthetic gate only. The next boundary would independently observe what leaves a runtime after compaction/restart, with an approved already-local no-egress runner; it cannot be inferred from the MCP receipt.
