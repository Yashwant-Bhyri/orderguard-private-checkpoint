# Long Memory handoff: what changed, and can a new worker see the difference?

This offline development journey exercises the local producer intake and #16 Decision Memory Store together. Two fictional desks have 640 source documents (480 east, 160 west) and 646 committed source, decision and amendment occurrences. Across seven checkpoints the runner makes and records **2,800 actual, instrumented SQLite occurrence lookups** against the loaded corpus (2,394 east, 406 west). This is replayed local tool workload, not 2,800 native MCP calls or model actions. Each checkpoint launches a fresh receiving Python process. Three logical workers receive separate canonical packets over subprocess stdin. The two modeled compaction handoffs preserve the observation prefixes at 400 and 2,400 lookups. They do not simulate those observations being understood by a model.

The acceptance comparison uses `expected.json`, authored separately from the routing and rendering code. It checks three distinct observable outputs at each checkpoint: **the earlier basis** (including the unchanged night-courier condition); **the current proof or explicit reason for withholding**; and **the effect on a fictional plan for 20 parcels**. No part of this workflow decides or executes an action.

| Checkpoint | East committed cut | Current answer | Hypothetical plan |
|---|---:|---|---|
| Original | 483 | Exact 25, with condition | Keep |
| Archived 25 sent as current | 484 | Reject mismatched known cut | Wait |
| Quiet correction not yet published | 484 | Unavailable, publication lag | Wait |
| Correction published, root still relies on old revision | 484 | Unavailable, stale prerequisite | Wait |
| Archived 25 relabeled to the correct cut and rehashed | 485 | Reject mismatched independently supplied current receipt | Wait |
| Fresh rebind | 485 | Exact 15, with unchanged condition | Revise |
| Explicit withdrawal, new worker remembers the historical 15 | 486 | Unavailable, withdrawal | Wait |

The Store opens both historical packets byte for byte after the withdrawal; a foreign scope cannot reopen the east receipt. The source-backed current route uses producer-owned scope/revision/withdrawal/prerequisite metadata. For the recipient, cut, scope and expected current and archive digests arrive separately via local fixture enrollment rather than the candidate stdin packet. It verifies the byte digest for what crossed stdin, records its response digest, and never substitutes the modeled summary for current proof. A local harness controls both channels; this is not source signature, issuer authentication, transport hardening or an independent authorization claim. The publication pointer is itself a modeled harness checkpoint; it is not proof of durable or distributed publication.

## Reproduce

The journey requires a checkout containing the producer-intake companion commits `b62bb373` and `9250c7e9` (or their identical squashed tree changes) plus this directory. It intentionally does not fall back to a test-only intake. Use compatible stock Python (3.11+, SQLite, no packages). On the pinned macOS host:

```sh
out=$(mktemp)
sandbox-exec -p '(version 1) (allow default) (deny network*)' \
    python3 -B research/memory_long_handoff/runner.py > "$out"
cmp research/memory_long_handoff/observed.json "$out"
```

The resolved current packets were 1,497 and 1,503 canonical UTF-8 bytes under a 2,048-byte fixture cap; the whole combined archive/current/summary envelope is counted separately. The modeled compaction in this journey does not replace [the native OpenCode compaction proof in draft #15](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/pull/15), which uses a small separate stock host fixture and deterministic adapter. Nothing here establishes real-model comprehension, native long-session throughput, hidden holdout quality, full permission isolation, concurrent-writer scale, or defaults.
