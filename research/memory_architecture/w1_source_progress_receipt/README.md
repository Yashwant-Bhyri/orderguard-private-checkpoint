# Did Operations send confirmation, or have we not caught up?

A fictional reviewer asks whether Operations marked ticket A confirmed. Row 7 is a status note on A; row 6 confirms **B**, not A. Both matter: a fresh-looking update is not a confirmation, and a different ticket's confirmation is not A's. The reader checks a separately pinned, finite source catalog before it can report a scoped negative.

| Capture at the same declared cut (through row 7) | Highest row present | Contiguous through | May report no confirmation for A? |
|---|---:|---:|---|
| All seven rows | 7 | 7 | Yes, **in this closed export only**. |
| Row 7 hasn't arrived | 6 | 6 | Unknown. |
| Row 7 arrived but row 5 is absent | 7 | 4 | Unknown. The number on the newest row is not proof of continuous progress. |

The tricky counterexample is the last one: **exactly the same latest row and zero observed matching rows** as the complete capture, but a different defensible answer. For ticket B there *is* positive evidence at row 6 even in the gapped capture; the reader returns that evidence without upgrading coverage. “Match observed” does not mean latest, only, authorized, or settled.

## Replay

From this directory, Python 3 standard library only, no commands touch external systems:

```sh
python3 -B progress.py
python3 -B progress.py --case hole
python3 -B progress.py --case hole --ticket B
python3 -B -m unittest -v
```

`fixture/frontier.json` pins the seven expected physical line hashes in append order independently of the three observations in `fixture/{full,short,hole}.jsonl`. The fixture reader has the expected manifest digest hardcoded, not obtained from the capture. The cutoff and observation timestamps are synthetic **source times**; no local ingestion wall time is asserted. The proof records source/scope and cut, contiguous and highest-present sequence, SHA-256 of both manifest and capture, missing positions, matching positions, and byte ranges into the exact observed export (half-open, LF included). `advance` returns a new capture/receipt without changing the old bytes; late interior backfill cannot be disguised as an append. A recovered hole needs a separately captured replay/version, not a revised historical claim. A tampered row, wrong pin, wrong clock, reordered or duplicated row is a rejected input, not a negative.

## Integration contract (coverage, not interpretation)

`check_coverage(manifest_bytes, expected_pin, *, source, clock_id, envelope_scope, cutoff_seq, cutoff_label, observed)` verifies *only* continuity of a caller's separately enrolled envelope stream. `observed` yields increasing `(physical_seq, exact_envelope_bytes)`. Use the original stream clock. If multiple books share an ingress sequence, do **not** renumber a filtered book as a contiguous source. Enroll all safe header envelopes first, using scoped or opaque commitments for other books, then select the relevant book in the semantic reader. A complete index only certifies bytes at this envelope layer; a missing underlying body must still prevent a semantic negative if it could be material. No record contains an executable action.

Manifest: canonical compact sorted-key JSON plus LF; exact keys are `format` (`og.source-frontier.envelopes.v1`), `source`, `clock_id`, `envelope_scope`, `first_seq` (1), `through_seq`, `cutoff_label` (logical cut or explicitly represented UTC), and contiguous `rows` of `seq` and `sha256`. Supply the required pin independently; computing it from the observed spool defeats this control. The helper does not infer event semantics, trust in the catalog, time from sequence, global coverage, publication, receipt at a venue, entitlement, or economic effect. This bounded paper exercise is not a production ingestion service and does not show that a real source publishes or faithfully enrolls every event.
