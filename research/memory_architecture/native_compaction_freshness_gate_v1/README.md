# May this paper session resume?

A paper session remembered “Covenant confirmation pending.” Seven simulated ticks later that note still matched the currently enrolled source. A fresh OpenCode process could use it as a **tool result**. After the enrolled source changed to “Covenant confirmation received,” the original note was still a perfectly valid historical record. It was no longer valid as context for this *current* review. The caller withheld the session before starting OpenCode; it did not silently replay the old wording or send the new note.

| Attempt on the stored A session | Actual outcome |
|---|---|
| Tick 107, A head 25 still current, 512-byte allowance | One new OpenCode process; its first and only ordinary adapter request included the exact 289-byte source record in tool role. System contained fixed no-action control, not the source. |
| Tick 108, requested book B | Wrong book. No OpenCode launch; no adapter request. |
| Tick 109, only 256 bytes available | Entire record held, not clipped. No OpenCode launch; no adapter request. |
| Tick 114, original enrollment expired, replacement not yet current | No fresh binding. No OpenCode launch; no adapter request. |
| Tick 121, A head 26 independently enrolled | New native read returned the replacement. The stored head and bytes mismatched; withheld. No OpenCode launch; no adapter request. |

The same path admitted the positive and withheld controls. Each hold compared the actual adapter receipt stream and effective stored session SQLite image before/after. The old source remained readable at its old exact cut after rejection. The replacement was never passed to a model or any model-interface callback. The two head pins and fake external clock are supplied by the bounded research controller: they do **not** attest independent ownership, platform clock trust, stream completeness or live requests. The non-concurrent local proof does not close a check-to-use race. A caller bypassing this experimental gate can still resume stale context.

Run from the repository root on the Mac:

    .venv/bin/python -B research/memory_architecture/native_compaction_freshness_gate_v1/observe.py

The first synthetic checkout/SQLite export is reused without modification; [build_source.py](build_source.py) deterministically derives the second by appending one fictional notice to a private copy using the actual native Memory API. [gate.py](gate.py) selects the pinned epoch and enforces the one-session rule without building another native harness. The installed OpenCode defaults and actual user sessions were untouched; OS networking was denied, the only adapter was a file-local deterministic responder and only one synthetic file was made readable to the agent's single tool. See [before-contract](contract.md) and [the observed result](witness.json), SHA-256 `0660bf03c1a25c4ef4f7836f09ebaf6ce260bbd4134caac0983b8dc6d7e73fdf`. Process IDs and native session IDs will vary on rerun.
