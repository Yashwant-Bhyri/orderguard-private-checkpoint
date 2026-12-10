# Frozen 181 × {1,4,12} fictional history fixture

This is the synthetic data and an independent query oracle, not a selection experiment, throughput run, performance result, load certification or release claim. Each tier stores exactly 1, 4 or 12 occurrences per synthetic day (181/724/2,172 across North and South), reserving defined slots for the same planted history. The remaining rows contain deterministic plausible but irrelevant warehouse notes; these rows are retained, **not declared eligible proof**. The catalog itself is a writer metadata row, not one of these occurrence counts.

| Tier | North stored occurrences | South stored occurrences |
|---|---:|---:|
| 1× | 88 | 93 |
| 4× | 357 | 367 |
| 12× | 1,086 | 1,086 |

There are exactly 64 declared unrelated claims per book genuinely eligible at effective day 70 and knowledge day 181 (128 across the two independently enrolled scopes). They overlap query vocabulary and plausible values and identify distinct unrelated racks. They cannot be pooled by a scoped reader; 128 unrelated claims **per book** plus target claims would exceed the existing 128-entry v1 catalog cap. Catalog sizes with targets are 74 North / 65 South. Never merge these books into one catalog. This corpus increases retained irrelevant background with tier; it does **not** increase the number of eligible catalog candidates by tier.

North’s declared count is originally 8, corrected to 7, and then 6 at the same effective interval. A separate revision later reattests 6 with identical quote bytes but a new immutable occurrence ID and different whole-source digest. The review references exact revisions and becomes stale at correction/re-attestation boundaries. A later review reference requires a declared sign-off occurrence intentionally absent from **every** export; the candidate never gets to infer it from the catalog. South has a same-key independent count and no North review. Unicode (e.g., `计数`, `ラック`, `核验`) and duplicate candidate and admitted substrings test actual UTF-8 source range binding.

## Reproduce and consume

```sh
repo="$(git rev-parse --show-toplevel)"
fixture="$repo/research/memory_architecture/w1_longer_history_selection/fixture"
a=$(mktemp -d); b=$(mktemp -d)
python -B "$fixture/make_fixture.py" "$a/generated"
python -B "$fixture/make_fixture.py" "$b/generated"
diff -qr "$a/generated" "$b/generated"
# Optional writer-only compatibility check; no selection or timing:
PYTHONPATH="$repo/python" python -B "$fixture/verify_writer_fit.py" "$a/generated"
```

- `oracle_plan.json` is the separate hand-authored oracle for 21 old/edge/new queries. It specifies statuses, unresolved dependency IDs and exact ordered source occurrence IDs. The fixture generator has no candidate selector. The oracle materializer uses the authored list and independent marker slicing to supply exact full UTF-8 ranges, whole-source and span digests, revision, quote, clocks, keyed dependencies and order. Failed queries expect no proofs.
- `catalogs.json`: one v1 pinned-catalog document per book. `occurrences-{1,4,12}x.jsonl`: append in (day, slot) order to a different SQLite file for each scope using Memory.add’s id/seen_at/kind/origin/title/body interface; pass occurrence scope as origin. Append only that scope’s catalog, then close it and pin the exported bytes and the exact serialized catalog body.
- `expected.json` and `manifest.json`: materialized proofs common to each tier and byte-level artifact hashes. If using the paired comparison tool, use later cut K with earlier K−1 and compare the later read to the frozen oracle; the oracle’s knowledge number is the synthetic day, **not** the append sequence. Known day 182 is intentionally beyond the admitted 181-day horizon.
- Verified physical writer fit in one local SQLite build. At 12× the two exports are 872,448 and 864,256 bytes, below the existing 4 MiB limit; catalog sizes are 26,464 and 23,131 bytes, below 128 KiB. That check measures file size only. It is not a capacity/latency claim.

No production ingest or mixer, independent held-out model evaluation, native compaction, receiver, actual inventory/economic action, or 90k/900k workloads. Do not call this 181 days of run time or the Memory certification workload.
