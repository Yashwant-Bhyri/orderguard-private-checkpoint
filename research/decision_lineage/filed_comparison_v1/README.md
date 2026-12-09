# One reported-figure comparison through the shared receipt reader

**What does the operator see?** On the 2024-11-01 filing-day cutoff, the pinned local source shows AAPL FY2024 reported revenue of **USD 391,035,000,000** and FY2023 of **USD 383,285,000,000**. The magnitude of their difference is **USD 7,750,000,000**, an increase. It is not either year's total, a growth rate, a per-week comparison, or a forward run rate.

| Actual stored operands | Accession | Period end | Stored public day |
|---|---|---|---|
| FY2024; USD 391,035,000,000 | 0000320193-24-000123 | 2024-09-28 | 2024-11-01 |
| FY2023; USD 383,285,000,000 | 0000320193-23-000106 | 2023-09-30 | 2023-11-03 |

**Use the cache, not just the calculator.** From this directory, run:

```sh
../../../.venv/bin/python -B compare.py show cache.json
../../../.venv/bin/python -B compare.py make --as-known 2024-11-01
../../../.venv/bin/python -B check.py
```

`show` reopens the [persisted cache](cache.json) using the existing [shared builder/reader](../shared_receipt_v1/binding.py). The first lookup uses the existing [C07 adapter](../reported_figure_adapter_v1/adapter.py); the second calls the same native read-only `TruthStore.versions` for the immediately prior FY, binding both to the same CIK, ticker, tagged GAAP revenue measure, FY duration, filing form and USD whole-dollar unit. Read actual operative versions at the declared day. No new generic receipt checker. The only new arithmetic is a domain-specific absolute integer difference. `show` additionally reopens the original pinned rows and reproduces the receipt: a set of mutually consistent cache hashes can still refer to completely different source bytes. [Returned receipt and exact operand IDs](displayed.json).

**Checks:** [Six contrary CLI calls](controls.json) refused a stale operand under its old ID, an equal-number annualized-rate operand under its own honest ID, a completely re-keyed and mathematically valid cache with an altered source number, requests to show the difference as a reported FY total or as a run rate, and an Oct 31 attempt before the later filing was public. Refusals return no number. Operator subprocesses ran with writes and networking denied.

This comparison enrolls two as-reported annual fiscal totals, not equal-length calendar periods. Fiscal starts and duration in weeks are not exposed by the source reader; no normalized period, intraday known time, unrounded pre-ingestion value, audit opinion or raw filing spans are implied. Accessions trace to locally pinned 10-K-derived records; no SEC verification or freshness beyond this snapshot. No trade or money action.
