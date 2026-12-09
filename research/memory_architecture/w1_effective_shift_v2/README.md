# V2: a correction that moves the start of validity

**Concrete effect:** after a warehouse meter’s fictional calibration record was corrected, the reviewer stopped treating earlier readings as covered. Historical review still shows the original certificate as it was known then. This reader never decides whether the meter actually worked; it establishes whether the named pinned certificate supports the requested tick.

| Effective tick | Known through | Actual result |
|---:|---:|---|
| 15 | 11 | Original source’s exact words: `valid ticks [10,40)`. |
| 15 | 12 | **NO_APPLICABLE_EVIDENCE.** The issuer explicitly withdrew all of [10,40) and replaced it with [20,40). No fallback and no old quote returned. |
| 20 / 30 | 12 / 14 | Corrected source’s exact words: `valid ticks [20,40)`. |
| 40 | 20 | No applicable evidence; interval ends are exclusive. |
| 15 | 21 | **COVERAGE_GAP**, not an assertion that nothing applies. The issuer covered knowledge cuts only through 20. |

[Machine results](observed/results.json) · [pinned closed Memory store](observed/closed-memory.sqlite) · [new standalone reader](../../../python/orderguard_memory/effective_catalog_v2.py).

## Contract and failure boundary

One externally trusted scope, one preselected **atomic** claim key, finite half-open valid intervals, ordered knowledge cuts, one independently pinned complete linear revision history. Each revision’s exact source pointer includes source occurrence, body SHA-256, UTF-8 byte bounds and span SHA-256. A correction must name its parent, restate its entire retracted interval and commit to the parent's full canonical revision specification (including its source pointer). The catalog commits to total revision count, terminal head specification and a closed knowledge watermark. This deliberately does not resolve partial overlays, multiple coequal sources, inferred supersession or a dependency graph. Nonempty dependencies are rejected; use v1 for its separately declared scope rather than silently dropping links.

At a requested knowledge cut the reader checks the chain that was known then and reopens the actual source bytes of every involved prior revision, using `Memory.get` and `SourceSpan.resolve`. Only the last visible revision may apply. If its valid interval excludes the requested tick, the result is **absence within this pinned single-key history only**, never lack of evidence across every possible source. A broken link yields `LINEAGE_INCOMPLETE`; two competing children yield `AMBIGUOUS_LINEAGE`; an asserted partial retraction yields `SUPERSESSION_MISMATCH`; missing predecessor source bytes yield `SOURCE_MISSING`. None can become an empty-but-known result.

The catalog issuer is responsible for the scope, metadata, truth of the complete-history declaration and correspondence between words and structured intervals. Reading immutable exact bytes does not validate that issuer, its signatures or semantic extraction. Bare legacy Memory cannot supply these guarantees. The result always has `authorizes_action:false` and `native_bitemporal_coverage:NOT_REPRESENTED`. No native APIs, v1 behavior, market data, external services or live state changed. Limits: 4 MiB closed SQLite snapshot, 64 KiB/document, 24 revisions, 2 KiB/quoted span; bounded query-only private SQLite reader. Never point at live/WAL files.

## Run

From this directory: `../../../.venv/bin/python -B run.py --out /tmp/og-v2-shift-new` (use a new folder). It creates an offline Memory fixture with the real append-only writer, verifies and closes it, then reopens persisted bytes. Expected results include the historical, removed-interval and corrected views, plus explicit negative controls. No provider, credentials or GPU.

Python: `resolve_effective_claim(snapshot_bytes, trusted_pin, "meter.calibration-window", valid_at=15, known_cut=12)`; `trusted_pin` is a `CatalogPin` from `orderguard_memory.evidence_bundle`. Use independent trusted pins in an application. [Pins adjacent to the demo](observed/pins.json) are reproducibility records, not a trust root. Sources are wholly fictional.
