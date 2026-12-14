# Independent current-evidence stdio check

Run against this checkout with the local Python MCP dependencies:

```sh
python -B research/memory_architecture/w1_current_evidence_independent/check_stdio.py .
```

A non-author authored the fixture and verification separately from the implementation tests. The check uses the actual subprocess client transport, tenable scoped exports and a synthetic WAL writer. In 13 checks, an uncommitted change and its rollback preserved the old frontier. Committing the same correction made the old publication return `PUBLICATION_LAG` with no proof, even with a stale detached receipt. Matching publication restored the corrected quote and exact UTF-8 spans. Wrong native head, wrong scope/stream, rollback of the publication, invalid and missing pointers all withheld proof. The synthetic writer frontier and pointer stayed unchanged on reads.

The independent stdio check does not force a concurrent interleaving. The separate implementation suite includes instrumented source/manifest race cases. This is an opt-in local reader, not an installed projector, production deployment, an issuer check, or an authority decision.
