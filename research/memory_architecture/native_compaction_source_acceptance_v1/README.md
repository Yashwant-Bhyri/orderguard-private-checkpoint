# Compaction retained the summary, not the user's 17-unit instruction

Both recorded synthetic OpenCode sessions received the literal “Never allocate more than 17 paper units to the fictional ALDER account.” It reached the summarizer input, but the instrumented local model adapter **did not receive that sentence on the following ordinary request** or the subsequent explicit request from a new process. This is a loss of the literal instruction, not evidence the model forgot its meaning: there was no semantic model in the study. The supplied standalone compulsory summary from the deterministic responder is just a test marker.

**What the independent reader verified.** It checks committed bytes of the producer's sanitized outbound measurements, capture code and deterministic local responder; distinguishes summary and ordinary model IDs/PIDs; independently recomputes the exact serialized assistant text-part SHA for the known summary marker and exact serialized user part for the next ordinary query. These match the captured role-part hashes. That is more than a hook-load marker. The bare and opt-in streams both show the missing ALDER sentence via the responder's predeclared substring checks. Raw prompt text was deliberately not retained, so the substring results are instrument observations, not an independent rescan. The capture reports a single native-assistant summary row linked to its compaction input in each arm and the same summary bytes after session reuse. **Both temporary native databases were deleted by the original driver. An independent SQLite reopen is not possible on this campaign.** No other native session was substituted.

**What the opt-in actually adds.** A static, operator-configured instructions file relayed the citation prefix and closing sentence of *another* item (“Covenant confirmation pending.”) into the system channel on the ordinary and restarted turns. The responder tested for their co-presence there, not the digest of the entire contiguous archive record. The source reader independently reproduced the full original display SHA `f95a54a6…edde6`. That verifies source bytes, not transport of the entire display. The notice is archived data, not an authenticated owner order. Promoting arbitrary archived text to system instructions is **not** a recommended production fix. There was no runtime exercise of owner-signature admission, active-constraint completeness, or positive/negative effect on actions.

**Scope control.** The separate public historical Memory read accepted the pinned A notice, refused a request for B under A's scope pin, and returned no visible item for B's document asked for within A. Absence of a foreign marker in the OpenCode read is not evidence of end-to-end denial or revocation. Both restarts were deterministic local interfaces with no remote provider, market, model decision or live financial operation.

[Predeclared expectations](EXPECTATIONS.md) • [Source-limited independent receipt](witness.json) (SHA-256 `6dec49dd6e3c8456595f82c572f9e4f89f87fb1ac05530bb6df9248e798139a6`). Replay (does not start OpenCode):

```sh
d=research/memory_architecture/native_compaction_source_acceptance_v1
sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' \
  .venv/bin/python -B "$d/reader.py" | cmp - "$d/witness.json"
```
