# M-HOOK-02 — real-runtime capture contract (unverified)

**State:** contract deliverable complete; runtime capture blocked by M-HOOK-01. This file is a test plan, not evidence of a hook, model call, compaction, persisted summary, or successful Memory injection.

## Required separate artifacts

1. **Summarizer input:** exact request bytes or a lossless captured manifest at the actual outbound boundary for the compaction summarizer. Record session ID, compaction/request ID, message sequence, runtime/plugin versions, body hash, and whether this was only prepared or actually transmitted. Do not substitute the proposed prompt or an application log assembled before the adapter boundary.
2. **Persisted summary:** exact summary bytes read back from OpenCode's persisted session state after the compaction has completed, with session/compaction/message IDs, stored byte hash, and proof that the value survives closing and reopening the process. A callback argument or in-memory variable is not persistence evidence.
3. **First ordinary request after compaction:** exact next non-summarizer request observed at the runtime's outbound boundary, separately labeled and correlated to the same session and post-compaction sequence. Record its exact system/message bytes or lossless manifest, request ID, and hash. Do not use the summarizer request, a render-only briefing, or a later exported transcript as a substitute.

## Acceptance labels

- A real runtime capture requires all three artifacts and a plugin/hook observation produced by the pinned executable. Persisted summary and next ordinary request must be separate records.
- If a test-only local transport is needed, it may return deterministic synthetic bytes only. Report that as runtime mechanics against a local stub, never as a model/provider or semantic-quality pass.
- No credentials, remote provider, install, external connection, tool permission, or real account/order data. Keep the fixture empty except for the synthetic probe. All tools remain denied.
- Missing callback, uncertain boundary, absent persistence readback, or missing next ordinary request means `BLOCKED/UNVERIFIED`; do not create a fake compaction event or infer one from CLI exit status.

## Current result

No artifact in this contract was captured. The local no-egress OpenCode plugin-config probe stalled before a plugin marker or hook event. Any future retry needs a reviewed, already-local path that can execute the actual hook and compaction routine without relaxing the network or tool-denial boundary.
