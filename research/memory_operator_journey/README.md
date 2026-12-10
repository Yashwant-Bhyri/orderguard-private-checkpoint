# One local operator setup, start, restart, and repair

This development workflow drives the supported `research.memory_operator.cli` commands against two fictional, independently scoped books. It creates source records with the existing Intake; the local operator commands prepare the manifest, verify the exact pin, inspect health, publish, and start the actual MCP processes. No source package or runtime defaults are changed.

| Step | Operator sees | Actual tool evidence |
|---|---|---|
| `prepare` then `verify` | Stable locks and a verified layout pin; no writer/config changed and no pointer was published | None yet |
| Launch against the wrong independent layout pin | MCP refuses startup, exit 2, no stdout protocol data | No tool process admitted |
| Check a valid configured book before explicit publication | `PUBLICATION_UNAVAILABLE`, exit 3 | Not a readiness pass |
| Publish both books and start SDK stdio sessions | Target publication aligned | A exact 25, B exact 90 |
| Commit an A correction but leave the pointer behind | A `PUBLICATION_LAG`, exit 3 | A no packet, B exact 90 |
| Close both processes and start again against the same layout | No new permission or publication | A still no packet, B exact 90 |
| Explicitly publish A correction before updating the old decision binding | A `PUBLICATION_ALIGNED`, exit 0 | Stale prerequisite, no A excerpts |
| Rebind, then explicitly publish | A aligned | A exact 15, B unchanged |

`PUBLICATION_ALIGNED` is a metadata check, not a claim that the evidence exists, crossed an agent boundary, or may be used to authorize an action. The complete A archive (original and corrected) reopened byte-for-byte after repair, and a foreign archival receipt could not be opened through A. B's evidence and publication stayed byte-identical throughout. The receipt counts four successfully started real MCP processes and ten live scoped tool calls, plus a separately refused startup. Those counts are not a benchmark or a model-usage claim.

## Run

Use an assembled checkout containing the companion `research/memory_operator/cli.py` and existing #20 source, sharding and publication modules. On the approved macOS host, using the existing compatible MCP-enabled Python:

```sh
out=$(mktemp)
python3 -B -m research.memory_operator_journey.runner > "$out"
cmp research/memory_operator_journey/observed.json "$out"
```

Each actual subprocess is kernel network denied. Prepare and publish may write only to the disposable fixture directory; health, verify and MCP processes are denied writes. No model, keys, private documents, real orders, cross-host backup/migration, overnight supervision, production scope or latency promise is involved. Temporary absolute paths and machine-specific layout pins are not included in the reproducible receipt.
