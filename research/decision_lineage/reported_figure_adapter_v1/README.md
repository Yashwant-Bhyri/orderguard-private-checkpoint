# An actual reported annual figure is not a planning run rate

The existing repository's [TruthStore](../../../python/orderguard_verify/finance/truth_store.py) returns **AAPL FY2024 reported revenue of USD 391,035,000,000** as known on the **filing date 2024-11-01**, for the fiscal year ended 2024-09-28. The same read on 2024-10-31 returns no visible row, not zero. This is a result from the pinned local [truth store](../../../data/verify/truth.db), **not** independent verification of the filing. The existing deterministic [figure check](../../../python/orderguard_verify/finance/verifier.py) confirmed the number against that same stored row; no second-source credit.

**C07 reuse.** Return this bridge's typed fact directly: subject ticker and accession-derived CIK; measure `recognized_fiscal_year_revenue`; FY label, annual duration and inclusive fiscal end; original unit USD and an exact major-unit integer *for this supported stored REAL*; public-day cutoff; original-ingestion source-record digest; 10-K form, XBRL tag and [accession index](https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/0000320193-24-000123-index.htm). The bridge pins the source snapshot independently. “Original filing” is the native note, and 1 is the number of visible stored value versions, not a universal revision. The ingest deduplicates later filings repeating the same value. Ambiguous same-day versions are refused; digit precision lost upstream is never reconstructed.

Not supplied: fiscal start, intraday accepted-at, local ingestion/as-known time, an authenticated supersedes relation or auditor assurance. The [filing manifest](../../../data/verify/native/filings_manifest.json) independently locates the matching accession and records an HTML digest; its associated plain-text file is **not present** in this checkout. A text file, even if later supplied, would not be validated by a hash of original HTML. No HTML or original company-fact record was fetched. The row's source hash covers a normalized input XBRL record in the [ingester](../../../python/orderguard_verify/finance/edgar.py), **not** the filing PDF/HTML or a quote. Raw source span deliberately remains null.

**Unlike terms are refused.** An explicitly synthetic AAPL annualized planning value with the exact same USD number is rejected *before* numerical comparison as a different measure, not relabeled a reported annual filing. A second control consumes the [other worker's actual planning CLI](../nonorder_plan_v1/review.py); its fictional Lantern Works rate and separate FY2024 filing both read $1.20m but only the former is a rate. We don't implement the month-times-twelve operator here.

From this directory, run:

```sh
../../../.venv/bin/python -B adapter.py --as-known 2024-11-01
../../../.venv/bin/python -B adapter.py --as-known 2024-10-31
../../../.venv/bin/python -B check.py
```

[Machine output](result.json) reproduced in new write- and network-denied processes. The native constructor performs schema DDL; we open only the pinned closed SQLite URI (`mode=ro&immutable=1`, `query_only`), initialize its connection/lock, then call **unmodified** public `TruthStore.versions` and `verify`. No refresh, source request, account, investment decision or external action. Supported scope is this evaluated annual tag, filing and closed store; not a generic filing parser.
