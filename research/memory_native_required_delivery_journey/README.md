# Native required-context admission and recipient reread

This disposable run follows one known dependent worker. Its original 25-load decision is stored in one real OpenCode session. A source-backed correction invalidates that basis, the existing scoped inbox durably queues one redacted notice, and the adapter offers exactly that notice to the enrolled native session with `delivery: queue` and `resume: false`.

The pinned OpenCode host emits a real `session.next.prompt.admitted` event. An actual server process restart retains the same event, and exact retry produces no duplicate or inbox acknowledgement. An explicit resume sets `resume: true` against the same native input; OpenCode emits `session.next.prompted` and the V2 API exposes the exact user message. **The neutral OpenCode CLI resume did not receive that V2-projected cue.** Neither admission nor promotion is a recipient callback. The fixture explicitly redelivers the exact verified, redacted admitted text to the same session via `opencode run`; only then does the deterministic recipient receive the cue and issue a genuinely new MCP call.

The new call returns no current proof because the old required closure is stale. Acknowledging the notice changes its durable delivery state but permits no proof: another native read still withholds it. Only a source-backed rebind and publish produces the exact 15-load proof. The original 25-load archive remains byte-identical. Four distinct MCP results are checked at the native stored call, the deterministic recipient callback, and the scoped source contract. A fifth CLI process is the neutral negative, with no fresh MCP read.

Run from the assembled checkout on macOS with the prior native fixture's pinned OpenCode 1.18.18 binary (`/opt/homebrew/bin/opencode`) and Python with the local MCP dependency:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_native_required_delivery_journey.runner > "$out"
cmp research/memory_native_required_delivery_journey/observed.json "$out"
```

The isolated server and adapter may use only the selected local loopback port. CLI calls deny network access. No remote provider, real data, authority, default changes, production dispatch, or model-comprehension claims. The explicit CLI fallback is a local fixture handoff, not proof that OpenCode V2 automatically executes queued agent work.
