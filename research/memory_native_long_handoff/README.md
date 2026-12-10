# Long source-backed Memory, through one native OpenCode session

This offline integration joins the source-owned Memory intake and Decision Memory route from draft #17, the enrolled read-only MCP server, and the pinned native OpenCode compaction procedure from draft #15. **The live OpenCode callback uses the actual MCP result**. It is not a juxtaposition of an older OpenCode receipt and a separate synthetic outcome.

| Native phase | East committed cut | An actually delivered fresh result |
|---|---:|---|
| Initial CLI | 483 | Verified 25, hypothetical plan can remain |
| Native compaction | 483 | None; runtime writes a summary linked to the real compaction marker |
| Resume after a quiet correction, no tool call | 484 | None; archived 25 in the retained summary is not treated as current |
| Resume while the reader publication is behind | 484 | Unavailable, publication lag |
| Publish, with the decision still on its old prerequisite | 484 | Unavailable, superseded dependency |
| Rebind and publish | 485 | Verified 15, revise the hypothetical plan |
| Publish the explicit withdrawal | 486 | Unavailable, withdrawn claim |

Seven real CLI processes reopen one persisted OpenCode session; there are five fresh MCP calls. The tool receives no model-selected scope, time, root or evidence parameters. The controller precomputes a fixed synthetic publication enrollment, then advances a separate active writer and atomically stages the publication pointer. A tool result must have its own new call ID, be in the tool role at the callback, and hash to the exact bytes the recipient read at stdin. That result must match the separately prepared fixture bytes. The recipient separately receives trusted local coordinates, archive/current receipt pins and the historical resume capsule; it checks the earlier basis, current proof and effect on the fictional plan using #17's predeclared expectations. Both archived packets reopen byte for byte after withdrawal; the east archive does not reopen through the west scope.

The 640 initial source documents and 2,800 instrumented SQLite lookups (2,394 east, 406 west) use the same source writer and timeline. **The 2,800 lookups are replay traffic, not native MCP calls or a model transcript.** The one OpenCode compaction is genuine: the runtime persists a marker and linked summary, the deterministic no-network summarizer sees the actual earlier display, and the resumed runtime provides that archive back to the ordinary callback. Separately modeled local capsules carry observation-prefix hashes, and the replacement can carry remembered 15 after withdrawal without establishing 15 as current. No provider/model inference, throughput, issuer-signature, personal-data, approval or action evidence is claimed. The fixtures' host owns both reference and delivery; this is not independent organizational custody or a production release.

## Reproduce

Use a checkout containing this directory and the companion enrolled server at `research/memory_native_tool/server.py`. The inherited #17 store and the `native_compaction_next_request_v1` helper must be present. Use the preinstalled macOS OpenCode 1.18.18 at the SHA-256 recorded in `observed.json`, and an existing compatible Python environment with MCP already installed. Do not install a provider, fetch a model or substitute an unpinned host.

```sh
out=$(mktemp)
python3 -B research/memory_native_long_handoff/runner.py > "$out"
cmp research/memory_native_long_handoff/observed.json "$out"
```

The actual native subprocess tree is sandboxed to a disposable home/project with network and out-of-directory writes denied; an actual loopback syscall is required to return EPERM. The trusted outer fixture builder also performs no network calls. Native session data and raw callback receipts are disposable; `observed.json` is the scrubbed reproducible output. No default, writable runtime/receiver path, or existing branch is changed by this probe.
