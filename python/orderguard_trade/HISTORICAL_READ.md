# Reconstruct a historical Look read

`python -m orderguard_trade.historical_read` is a first-party offline **read**. It is deliberately separate from present-time `Look.check` and is not installed as a model tool, enabled as a trading check, or given live database access. If it cannot reconstruct the requested view, it does not fall back to today's notes. It cannot place, release, or clear an order.

**Why two boundaries?** An item can say it was seen Monday but be appended Tuesday. Replaying Monday requires both an acknowledged native commit prefix and a maximum native `seen_at`. Neither is a business-effective date. First verify the whole prefix against the independently supplied hash and exact source membership map, then exclude out-of-scope and too-late items. Search ranks only the remaining text. The owner-message preamble and direct item opens use that same reduced view. A future bulletin cannot change past ranking; a backdated addition outside the prefix cannot enter the earlier owner preamble.

### Operator setup, not query input

A trusted custodian must **independently** provision four process settings:

| Setting | Required value |
|---|---|
| `OG_HISTORY_POLICY_FILE` | A read-only JSON file containing a single authorized scope, complete ID→scope membership for the prefix, and its acknowledged native tuple below. |
| `OG_HISTORY_POLICY_SHA256` | The expected lowercase SHA-256 of the exact policy bytes, obtained from the custodian independently of the query and the export. |
| `OG_HISTORY_CLOSED_EXPORT` | A deliberately quiesced, standalone native Memory SQLite export; no journal/WAL/SHM sidecars. Never point this at the live database. |
| `OG_HISTORY_EXPORT_SHA256` | Custodian's expected digest of that physical export; a different physical export needs separate enrollment even if its earlier prefix is identical. |

Policy shape: `{"scope":"<qualified tenant/book>","through_n":25,"through_hash":"<64 hex>","as_of":"2026-03-02T00:00:00Z","membership":{"<source-id>":"<qualified tenant/book>", "...":"..."}}`. The example elides members: an actual policy must account for **every individual ID once** through the acknowledged commit, including other books' items; otherwise the read is refused. The scope string must denote an unambiguous book in the custodian's namespace. The program will not bless or generate these inputs. A hash supplied by the requester next to an arbitrary file proves no authorization. There is **no** trusted issuer service or production tenancy mapping installed by this change. If a requester can change the command's operating environment, do not expose this interface as an access boundary.

With trusted inputs already provisioned, the caller can request only one of:

```sh
python -m orderguard_trade.historical_read --scope 'fictional/A' --known-through 25 \
  --seen-through 2026-03-02T00:00:00Z --query 'covenant reserve'
python -m orderguard_trade.historical_read --scope 'fictional/A' --known-through 25 \
  --seen-through 2026-03-02T00:00:00Z --open-id covenant-notice
```

The requested scope, commit number, and UTC-second cutoff must match the operator's tuple exactly. An authentic but older checkpoint is not silently substituted. An authorized read reconstructs one normal librarian search (top eight, ordinary 900-character body excerpts) or direct open (normal librarian display cap), using the real Look owner preamble and a scripted loop that captures the rendered prompt. No model, external source, service or SQL tool runs. Output includes scoped owner context, visible excerpts, source IDs and the reconstructed prompt digest. It does not assert that an item was actually consulted by a past model, source statements are true, the export covers all external facts, or the book is currently allowed to act. Treat quoted text as evidence, not instructions.

* **`reported_evidence`**: one or more visible items from this operation.
* **`no_matching_visible_evidence`**: an authorized reconstruction found no match; it deliberately does not distinguish absent, foreign or later direct IDs. Not clearance. If no eligible rows existed, no prompt was rendered.
* **`unavailable`**, exit code 2: unauthorized/unprovisioned scope, wrong cut, changed file, invalid chain, incomplete membership, or unsupported/bounded input. No owner contents or item data emitted.

Bounds: 4,096 committed rows, 12 MiB image, 1 MiB policy, 6 MiB source text, 4 KiB query, 128 KiB per rendered prompt. Requires Python's SQLite deserialize and FTS5 support. No process-global cache or claims about production scale.

### Reproduce the repository's fictional example

These pins apply **only** to one checked-in synthetic demonstration; they are not a default authority for users. From the repository root:

```sh
D=research/memory_architecture/w1_historical_evidence_read/fixture
export OG_HISTORY_POLICY_FILE="$PWD/$D/caller-pin.json"
export OG_HISTORY_POLICY_SHA256=82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30
export OG_HISTORY_CLOSED_EXPORT="$PWD/$D/backfill.sqlite"
export OG_HISTORY_EXPORT_SHA256=b0a8804b78627c177f1cf12dccbd3187c16070a20f400645e01f475797c07398
PYTHONPATH=python .venv/bin/python -B -m orderguard_trade.historical_read \
  --scope A --known-through 25 --seen-through 2026-03-02T00:00:00Z --query 'covenant reserve'
```

The covenant appears first and exactly one eligible owner note is shown. Opening the backdated, post-frontier owner item `late-backfill` returns no matching visible evidence. Fixture paths appear here only for reproduction; the installed reader does not import research code or require any named fixture, date, stage, item or scope.
