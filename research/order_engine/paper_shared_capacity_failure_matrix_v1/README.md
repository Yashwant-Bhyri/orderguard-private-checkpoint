# Does the paper parent budget stay correct when the straight path breaks?

This parcel reads evidence. It neither writes an economic ledger nor starts a parallel receiver. [The four expectations](EXPECTATIONS.md) were frozen before the opt-in integration's results. They complement the [main contention witness](../paper_shared_capacity_acceptance_v1/): one group of sibling proposals bidding for the same capacity is not evidence about rollback, duplicate delivery or stale-epoch handling.

```sh
D=research/order_engine/paper_shared_capacity_failure_matrix_v1
python3 -B -m unittest discover -s "$D" -v       # reporting logic controls, not product evidence
python3 -B "$D/matrix.py"                       # no enrolled observation => 0/4 measured, exit 2
python3 -B "$D/matrix.py" receipt.json --sha256 <independently-recorded-digest>
```

A recorder or reviewer enrolls the scoped native capture(s) out of band, then submits a normalized evidence packet with schema `og.paper-pool-failure-observations/1` and `expectations_sha256`. Each included case supplies its enrolled capture digest and charges from the same physical native state before and after. `before`/`after` contain the independent `owner_binding`, `pool_binding`, `mandate_binding` digests; `orders` is the subject child original count, `parent_cents` is pool usage, and `child_cents` the matching slice usage. For the separate-owner arm the subject is Q, with P as `other_before`/`other_after`. Source admission and scope enrollment are human/independent-observer responsibilities; this comparator cannot establish the provenance of arbitrary JSON by reading a supplied hash.

Conditional statuses are `pass`, `fail` and `not_measured`. Exit 0 requires all four covered; exit 1 means at least one actual contradiction; exit 2 includes incomplete/invalid evidence. Whole-run cross-host safety, outside authority, network reachability, fills or owner notification are not being tested here. Callback faults before the intended gate, serial “duplicate” replays, already-existing rows in the separate pool and a missing row labeled “denied” earn no credit.

## Result against the native opt-in R5 commit

[Stable-run evidence](stable.json) SHA-256 `3e8beaad1e98bf495ae01526956598f4a1e4209583f623f018f99f834225fb67`. **4/4** on a fresh disposable SQLite file with R5's real `PaperLedgerStore.commit`; all native processes ran under macOS network denial. The runner checks the implementation hashes both before and after the campaign. [First run](actual.json), SHA `9f27036c22fc2e0bf9d53431977b3c9b38697c71733cae5a1fa8bca4640a091a`, produced the same outcomes before the adapter received an additive return-metadata change; use the stable run for this handoff.

| Control | Observed, in USD cents |
|---|---|
| Failure after tentative insertion | The real insertion-audit callback threw before COMMIT. Parent Q stayed **500**, child stayed **0**, with **0** economic rows for that child. A recorded intake intent is allowed to survive; it is not a debit. Both charge amounts are derived from the same SQLite economic row, not separately writable balances. |
| Concurrent identical original | Two distinct native worker processes with separate open store connections reached the eligible precommit rendezvous on the same signed request. R5 returned one `inserted` and one `replay`. Exactly one matching physical order charged **6,000**: parent P **2,000 → 8,000**. The public return does not contain a native order ID; both returns are joined to the exact single row by their common intent, not represented as two independently returned IDs. This is distinct from the separate two-*different*-original winner race. |
| New request with stale-named epoch | A validly signed toy request named `Q-previous`; enrolled epoch was `Q-1`. The adapter explicitly reported `ineligible_epoch` **before native commit**. Q stayed **500**, child **0**. This is rejection of a mismatched epoch, not observed live rotation from a formerly valid epoch. |
| Separate owner succeeds | The newly submitted Q order charged **6,500**; Q **500 → 7,000**, one child row. P remained **8,000**, one red row charged **6,000**, before and after the Q operation. |

Replay the frozen evidence, no writes or new simulator:
```sh
D=research/order_engine/paper_shared_capacity_failure_matrix_v1
.venv/bin/python -B "$D/matrix.py" "$D/stable.json" --sha256 3e8beaad1e98bf495ae01526956598f4a1e4209583f623f018f99f834225fb67
```
To independently create a **fresh synthetic** run, `.venv/bin/python -B "$D/run_controls.py"` calls the existing [builder's fixture](../paper_shared_capacity_v1/fixture.cjs); the wrapper only supplies a duplicate rendezvous and collects observed returns plus independent read-only cuts. No earlier database is reused or modified. Use the checkout's Python 3.12 virtual environment; the macOS system Python 3.9 SQLite client could not open this R5 database read-only and produced no result. New dummy enrollment identities/digests will differ. No raw keys, per-account credentials, real financial resources or outbound messages are used.
