# Which original document supports this table cell?

A bill still says **$680** after a later notice moved its due date. The notice is the row's source, but it may never have supplied the amount. Ask for the source of **the cell**, not just the row:

```python
from orderguard_memory import explain_cell

card = explain_cell(memory, row_id=2, column="amount", as_of="2027-02-02T00:00:00Z")
print(card["explanation"])  # "notice carried this value forward from invoice."
```

For a source tracked at filing time, the result names the document that supplied, changed or explicitly restated the value, and the original attesting row ID. When the exact quote was recorded, `span` contains the original document field (`title` or `body`), half-open UTF-8 byte offsets, quote and digests. For the example above that means **invoice**, even if the later notice happened to repeat “USD 680” elsewhere. If the amendment explicitly restated the amount instead, the reported supplier is **notice**.

The table librarian now offers the same read: `{"explain_cell":{"row_id":2,"column":"amount"}}`. Fetch a specific filed row ID (not an SQL aggregate) first. The source's text is evidence, not an instruction. A model can still ignore the result; this is a source-checking read, not enforcement of all generated citations. The search-only mode doesn't expose this tool. Existing `Memory.why(row_id)` keeps its original row/dependency format; do not treat its row source as a per-cell proof.

| Status | What to tell the reader |
|---|---|
| `exact_source` | The named filed source and exact original bytes agree with the recorded cell binding. |
| `source_known_no_exact_span` | The supplier is recorded. The quote was normalized or repeated without a selected occurrence; no exact location is available. |
| `legacy_origin_unknown` | This older cell did not record its supplier. Do not guess between a carried value and an explicit restatement, even if a document contains identical words. |
| `not_filed` / `unavailable` | No filed value or visible cell for that selector. |
| `unverifiable_binding` | The stored value, original attesting row or source evidence disagrees; no supplier or span is offered. |

Use this only with an already-authorized Memory database. A local read transaction keeps the lookup consistent; nothing is written or backfilled. Optional `as_of` filters visible rows using the native seen-time rule. Omit it to inspect the explicitly named version even after replacement. Neither is a filing-commit-time archive, business-effective-time assertion, signed source, or independent verification that a statement is true. The API checks local row/source/byte links rather than authenticating an entire database.
