# What has actually changed in this fork

Measured Dec 10 at 01:47 Shenzhen (Dec 9 at 17:47 UTC). Comparison: the local working tree, including new non-ignored source files, against start commit `28714a04`. This is a development delta, not release status, shipped value, or a count of code authored by one worker.

| Scope | Files | Added lines | Removed lines |
|---|---:|---:|---:|
| Product implementation | 31 | 2,207 | 133 |
| Product test code | 23 | 1,388 | 25 |

The implementation scope covers source files in Python product modules, receiver, packages, web assets and supporting scripts; test paths and filenames count separately. Research scripts, simulation fixtures, generated outputs, docs, raw logs, weights and binary assets are not counted as product code. Runtime token usage for direct Astra workers was not available in this check.

**Fresh check:** 199 targeted Python tests and 3 JS tests passed with networking denied. This is one deduplicated execution, not a total of the individual workers' overlapping reports or a whole-product test.

Python selection: `python/tests/memory` and the unconfirmed broker, recorded simulator fill, unavailable snapshot, unconfirmed submit, closure, report identity/evidence, documented need, model attribution, scope coverage and trade historical-read test files. Use the existing matching local dependency environment, `pytest -q -p no:cacheprovider`, and deny networking at process launch. JS selection: the two SDK/MCP `order-status-read.test.js` files via `node --test`, also network-denied.

## Reproducible outcomes

- [Actual paper journey](../../research/order_engine/paper_public_journey_v1/observed.json): one local fake-transport submission, reply lost, state unavailable until the same simulator was readable, then one original-key fill. No retry, no owner delivery, no native venue claim. The caller did not persist intent before sending in that test.
- [Memory regression](../../python/tests/memory/test_evolve_source_conflict.py): an already-started schema trial must not erase source tracking enabled afterward. Native proof recording applies to new filings. Existing ambiguous legacy cells stay unlocated.
- [Private checkpoint](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/e9e49adc8422803ebe8428c9b8d6dac74e43bfc3): selected actual implementations, tests and operator evidence are inspectable. This measurement occurred after that commit; newer work is local until the next checkpoint.

**Not verified:** restart-safe caller handoff with a live receiver, live trading, or System One's seven-case long-horizon benchmark. A paper replay or green focused test cannot establish any of those.
