# Historical evidence replay through the actual paper review reader

**Concrete question:** If I replay what the paper reviewer could read last Monday, can a later bulletin suppress an earlier covenant notice? **Yes on the current reader; not in the bounded opt-in replay below.** This is an issue with the words actually shown to the reviewer, not just a difference between BM25 scores. The experiment does not measure a model or recover what a real reviewer actually answered.

## Production path examined, not modified

* `python/orderguard_trade/cli.py:124`: constructs `Look(Memory(home / "memory.db"), …)`.
* `python/orderguard_trade/look.py:46–57`: `Look.check` prepends a direct SQL read of the latest 40 owner messages **without the requested time** and calls `librarian.answer(..., iso(now), use_tables=False)`.
* `python/orderguard_memory/librarian.py:167–188`: renders the first 900 body characters from the top **8**, and opens individual items via `get`.
* `python/orderguard_memory/store.py:190–197`: the candidate rows have a `seen_at` filter, but BM25 sees the whole FTS table; the query has no commit frontier. The native `log` schema does not define a tenant/book. A file path, origin or ticker is not a tenancy proof. No claim that a deployed book actually mixes accounts.

The earlier research (BUD_RESEARCH_HISTORICAL_SEARCH_2026-12-06.md and `research/memory_architecture/experiment.py`) already established the statistical mechanism; this parcel adds the read path and its **separate owner preamble + direct-open gates**. Scope-filtering the search alone would leave future owner messages in the same prompt.

## Operation and result

From this directory:
```sh
../../../.venv/bin/python -B replay.py after --legacy
../../../.venv/bin/python -B replay.py after
../../../.venv/bin/python -B verify.py
```

`make_fixture.py` optionally rebuilds only the authored fixtures; the readers do not call it. `verify.py` ran with file writes and network denied. The fixture writer made 3 standalone native SQLite images. All three replays share the identical independent prefix pin at n=25, as_of=2026-03-02T00:00:00Z. The next image adds 65 later-dated fictional bulletins, the final image adds one post-frontier owner note bearing an old date.

| Rendered evidence | Current Look, first → later | Opt-in replay, all three |
|---|---|---|
| Covenant notice | #1 → absent from top eight | #1 |
| Rest of shortlist | 7 reserve notices → 8 | same seven, same order |
| Owner text | mixed fixture's book B + future timestamp; post-frontier backfill appears in third run | exactly book A's eligible note |
| Whole final prompt | differs | byte-identical, SHA-256 `fb49ae7d0d1b41fd9fb01fba7560ed73e1759a09af1baa713f4fc7d45c26db47` |

The exact probe uses the unchanged `Look.check` with an offline scripted callback that asks for the shortlist and halts after capturing the rendered prompt. No order created, no issuer/news call, no gateway, no model. Separately verified that a direct open cannot return the three ineligible owner messages. These are synthetic evidence labels, not a financial decision or strategy.

## Narrow migration seam

An opted-in historical read at a single cut can open `open_view(closed_native_image, external_prefix_pin, scope=book, as_of=canonical_utc)`. Pass the resulting view and an appropriately trusted reader to `Look` **with news disabled**; call only `check(..., now=the_same_UTC_in_seconds)`. See `replay.py:transcript`. For direct librarian use, disable SQL/tables. The interface intentionally does not support mutations, refresh, schema/table queries, a different timestamp, an unbounded store or a live transport. Unsupported must remain unsupported; never retry with globally filtered search and call it historical.

The external trusted pin links the authorized scope/date to (1) the native commit-number/hash frontier and (2) an **exhaustive source-ID → book** classification across that prefix. It must come from the consumer's independent trusted ownership mapping, not model input or the SQLite file under review. In this fixture a synthetic issuer supplies that map; no authentic end-user scope provider has been wired. Misclassified trusted pins are not detected independently. No pin → no scoped replay. The separate timestamp has the caller's native seen-at meaning (strict UTC seconds here), **not business effectiveness**; late-arriving backdated information is withheld by commit frontier. Recompute the actual native hash chain; filter scope and seen-at before constructing a physical FTS prefix. Reuse existing `PrefixIndex.add`, FTS schema and `_tokens`; retain native title/body weights and add binary ID tie-breaking. The same query-only projection serves the owner preamble and direct opens, not just search. At most 4096 commit rows, 12 MiB closed image, 6 MiB text. No scaling claim.

This is a **reconstructed candidate shortlist** for a declared historical prefix, not an exact past decision receipt or evidence that the selected sources were sufficient/correct. Preserve original ordered items, query/version and rendered evidence if that claim is needed. Other SQL-based librarian contexts, live refresh, concurrent snapshots, ACL authentication, provider behavior, completeness of the acknowledged stream and production migrations are out of scope.
