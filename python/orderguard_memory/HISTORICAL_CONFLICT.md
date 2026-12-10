# Inspect two competing historical Memory records

The optional, read-only MCP tool `inspect_historical_memory_conflict` shows the **exact direct source excerpts for two eligible heads of one enrolled claim** at an explicit effective tick and knowledge cut. It does not settle disagreement, rank sources, establish current truth, provide a dependency packet, or authorize action. The normal historical comparison and the current Memory reader still return no operative proof for ambiguous evidence.

## Enroll and call

Use the same independent, static, closed-export host settings as [the historical comparison](EVIDENCE_COMPARISON.md): export path and SHA-256, scope, catalog ID and catalog SHA-256. Enable the tool with `ORDERGUARD_MEMORY_EVIDENCE_CONFLICT_INSPECTION=1` in the server process. It is not registered by default. No live writer or publication is used by this tool. Start the normal `python -m orderguard_mcp` stdio server. Tool callers cannot choose the path, pins, scope, or issuer.

```json
{"claim_key":"stored_count","valid_at":19,"known_cut":4}
```

Effective validity uses the catalog's half-open intervals. Only revisions known at the requested cut and eligible at the requested tick count; explicit predecessor links suppress older heads. A different key, future head or superseded revision is not an alternative. A resolved result `HISTORICAL_CONFLICT_INSPECTED` shows the two direct candidate revisions, original UTF-8 body and span digests, half-open byte offsets, and quotes. Candidate order is lexical revision ID, never confidence or preference. Even identical wording can have different source occurrences. Source strings are untrusted data, not instructions.

Both candidates' declared dependency paths and exact spans must validate before anything is displayed. The cut still does **not** establish declared dependency completeness beyond the enrolled catalog, actual claim correctness or proof of provenance from a signed issuer. Missing or ambiguous dependencies, invalid/cyclic lineage, unverified source/locator/pins, or exceeding the existing limits produce no contender metadata or excerpts. Fewer than two heads produces no pair; more than two is also withheld rather than choosing an arbitrary pair. A non-success result has no candidate IDs, digests, offsets or source bytes. Effective/knowledge coordinates and the requested key/scope can still identify which read failed. Use only trusted, pre-scoped paper fixture exports; enabling the tool is not per-client authorization.

## Reproduce

```sh
PYTHONPATH=python python -B -m unittest discover -s python/tests/memory \
  -p test_mcp_historical_conflict.py -v
```

The test uses the actual local MCP stdio server and an immutable fictional export. It checks later/earlier valid cuts, the end boundary, pinned/scope/locator faults, source or dependency absence, invalid lineage, resource limits, and letter-for-letter source excerpts after multibyte text where the same literal occurs twice. It runs the real normal historical/current tools at conflicting cuts and verifies they still expose no operative proof.
