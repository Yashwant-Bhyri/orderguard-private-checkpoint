# What supports the quoted cost of this print run?

The bridge opens an independently pinned **fictional single-book Memory image**, takes the visible row for a named job, and invokes the real public `orderguard_memory.explain_cell` for two mandatory operands: planned copies (enrolled planner) and US cents per copy (enrolled print-shop source). Only native exact-source cards with positive exactly representable integer values and eligible roles are accepted. It preserves the attesting row, source sequence/hash, field, half-open UTF-8 interval, bytes hash and text in each operand. The currently displayed row source and inheritance mode remain distinct from that origin.

A single pure operation multiplies copies by quoted unit price. The existing `research/decision_lineage/shared_receipt_v1/binding.py` builds and reopens the content-bound receipt. Fresh native reconstruction at the requested scope and cut additionally checks the identities of the economic operands, not just their arithmetic. Evidence for amount/quantity remains distinct from the desk's more recent edit of the schedule.

| Fictional job / native seen cut | Estimate | What actually supports the rate |
|---|---:|---|
| Alpha, March 5 | $150.00 | 120 copies × 125¢ in initial quote (inherited in the calendar amendment) |
| Alpha, March 7 | $150.00 | New quote independently restated 125¢; a subsequent amendment inherited that different origin |
| Alpha, March 8 | $192.00 | Corrected price of 160¢. Quantity still traces to the original planning brief. |
| Beta, the same three cuts | $150.00 throughout | Independent quote and calculation node ID stayed unchanged. Historical envelopes include the requested cut and need not share an ID. |

The verifier accepted, arithmetically, a fully content-bound receipt for March 7 that used the older, numerically identical 125¢ source. The source-grounded cache display **refused** that receipt. The matching March 7 receipt reopened successfully in a fresh process. An independently enrolled legacy image lacking field origins returned a typed refusal and no derived value. This checks source-version identity, not primitive hash consistency alone.

Run from this directory:
```sh
../../../.venv/bin/python -B bridge.py Alpha --day 7 --cached fixture/cache-alpha-day7.json
../../../.venv/bin/python -B bridge.py Alpha --day 8
../../../.venv/bin/python -B bridge.py Alpha --day 7 --image legacy
../../../.venv/bin/python -B verify.py
```

`observed.json` contains outputs and identities. `seed.py` authored only the enclosed synthetic Memory fixture and refuses to overwrite it. The verified path used network/write-denied processes, native SQLite and the existing shared verifier; it never allocates money or alters an order. One fixed locally enrolled database image, same job/currency semantics and pinned role mapping. Subject is a conditional print estimate before tax/fees, not an actual invoice, an agreement to purchase, or proof of a real supplier. The native seen cutoff is not a certified business-effective date or an authenticated publication time.
