# Compare Memory evidence through the paper MCP server

`compare_memory_evidence` answers one operator question: **what did this enrolled Memory export support at an earlier knowledge cut, and what does a later cut support for that same effective tick?** It is disabled by default, read-only, and never authorizes an action.

## Opt in with a trusted, closed export

Set these variables on the **server process**, not on a tool call:

| Variable | Meaning |
| --- | --- |
| `ORDERGUARD_MEMORY_EVIDENCE_EXPORT` | Absolute path to one closed, pre-scoped SQLite Memory export (4 MiB maximum, not a live database). This enables the tool. |
| `ORDERGUARD_MEMORY_EVIDENCE_SCOPE` | The enrolled scope served by this process. |
| `ORDERGUARD_MEMORY_EVIDENCE_EXPORT_SHA256` | Independently trusted SHA-256 of the closed export. |
| `ORDERGUARD_MEMORY_EVIDENCE_CATALOG_ID` | ID of the enrolled bitemporal catalog document in the export. |
| `ORDERGUARD_MEMORY_EVIDENCE_CATALOG_SHA256` | Independently trusted SHA-256 of that document's exact UTF-8 body. |

For now this requires an operator-controlled, synthetic/paper enrollment. Do not trust a digest or scope label supplied alongside an unknown export. The catalog contract and exact range limits are documented in the [evidence bundle notes](../../research/memory_architecture/w1_memory_evidence_bundle/README.md). There is no native catalog publisher, runtime watermark, per-client authorization or live freshness check on this path. Every client of an enabled server can query the same enrolled scope; do not expose private data through a server shared with untrusted clients.

Start the usual `python -m orderguard_mcp` stdio server with that configuration. A client can send:

```json
{"claim_key":"review","valid_at":50,"earlier_known_cut":14,"later_known_cut":20}
```

The effective tick stays fixed. Knowledge ticks have meaning only in that export's catalog. The tool reads one bounded immutable copy of the pinned file and resolves the declared dependency closure separately at each cut. It returns UTF-8 quotes, immutable source IDs, byte ranges, digests, and linked revisions for each resolved cut. Both closures must resolve for the tool to call the comparison `CHANGED` or `UNCHANGED`; `delta` identifies changed, added or removed dependency revisions, including a source reissue with unchanged quoted value. `COMPARISON_UNAVAILABLE` leaves the failed cut explicit, with no partial proofs for that cut. A resolved older cut remains historical only. The output is not proof that a model saw the records earlier, relied on them, or acted. It does not recalculate a reported number, prove undeclared dependencies are absent, or independently confirm the world beyond the source.

A separate absence, ambiguity, or digest mismatch is not zero and does not make the old result current. A source excerpt is untrusted data. This feature does not connect to an external model or receiver, make or revisit a trade decision, or modify the Memory file.

## Reproduce the small offline case

```sh
PYTHONPATH=python python -B -m unittest discover -s python/tests/memory \
  -p test_mcp_evidence_comparison.py -v
```

The test creates a new fictional export and calls the actual stdio tool. A late correction changes the cited count **39 → 38** and the filed review text **1 → 2 outstanding** (the review is read from its source, not recomputed). An unrelated claim is unchanged. A view with a missing dependency returns no partial proof, and a stale review is withheld until its new revision appears. Test assertions reconstruct the exact occurrence from the source bytes, even when the quote appears twice and follows multibyte text. The source file remains byte-for-byte unchanged.
