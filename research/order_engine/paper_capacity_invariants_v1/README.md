# What did the receiver actually reserve when authority changed?

**In the retained revocation race, nothing.** The closed receiver has one native event (revoke at sequence 1), zero order rows, zero held before the revocation and zero after. It did **not** free $400 that had already been held. The specific caller's denial is not a per-order event in this database; to report it, use the separate caller/receiver reply evidence. An uncommitted or externally backdated policy correction is not a local economic event.

Native, scope-separated results for the campaign's simulated day **2030-02-02**:

| Exact closed source | Native held | Same-day simulated filled notional | Charge to this local daily limit |
|---|---:|---:|---:|
| Revocation before commit; book A | $0 | $0 | $0 |
| Clean control, same parent, **different native ledger ID** | $0 | $400 | $400 |
| Independent book B | $0 | $400 | $400 |

All three frozen native snapshots are independently reopened read-only and pinned to their own content and native head. The superficially identical held balances do not imply identical use of a daily limit. Do **not** add these cases, claim that one releases another's capacity, or read the unspent difference as cash, buying power, or permission. As a separate calibration, the earlier 40-unit HELD fixture shows $400 held and $400 charged, with zero filled notional.

## Reader contract

- `atCut(path, operatorPin, utcDay)`: checks no sidecar, a bounded regular closed SQLite artifact, pre/post SHA-256, native schema, verified economic rows/event chain, native parent identity and **exact** native head. Signed fixtures additionally bind `receiver_epoch` to the native policy's random ledger ID and revision. Tenant/book/denomination are independently enrolled local custody assertions, not authenticated multi-book membership. The older calibration fixture has no native policy ledger ID; it is clearly labeled as custodian-only.
- Separate replay reconstructs each original's local status once. A recorded HELD or simulated FILLED counts toward its recorded day's usage. Local approval changes held to filled without charging twice. Local cancellation removes only the eligible held amount; native revocation cancels existing held rows but leaves earlier simulated fills charged. A read derives amounts from recorded integer notional, **not** quantity times the submitter's limit price. Direct SQL on materialized order rows then independently recomputes the endpoint day usage and all-day outstanding holds.
- Historical checks refuse creation after a committed revoke, creation stamped with a stale/missing local revision on a natively versioned ledger, duplicate identities, negative/unsafe counts, malformed amount/row joins, and overshoot against the pinned parent ceiling even if the ending balance is zero. The signed campaign cases use one locally observed revision; synthetic cases exercise other transitions without representing real campaign observations.
- `compare(before, after, day)` additionally requires the same enrolled book/tenant/native incarnation/parent/unit and proves the earlier event head is part of the later verified chain. Foreign books/clean twins are not before-and-after versions. A head digest is not a clock or proof that an unseen outside instruction was effective. The two controls are deliberately refused as comparisons to the raced ledger.
- Native day attribution is from the **pinned order row**; its `day` is not independently present in the creation-event payload. Daily ceiling is the pinned receiver's persisted parent ceiling, not an independently signed historical budget per event. The reader cannot certify outside timestamps, authentic off-host origin, shared group membership, external fills, globally available capital, admission or a future result. It does not recompute portfolio exposure, generate an order or post a release.

## Run

From this directory, Node with native SQLite and TypeScript support as used by the receiver:

```sh
node selftest.mjs
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' node campaign_read.mjs
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' node baseline.mjs
```

`observed.json` contains the actual three closed-source results. `baseline.json` records the older held case. `selftest.mjs` uses integer-valued **in-memory** transition examples for cross-day holds, earlier local fills, retro corrections, and a temporary ceiling overshoot to test the arithmetic. Those synthetic examples are not new fills, native policy activations, acceptance cases, or custody records. No tests send to a paper venue, mutate a database or contact any service. Native definitions: `receiver/core/receiver-core.ts` (`totals`, `commit`, `revoke`, `activatePolicy`); `receiver/core/ledger-verify.ts` (`verifyLedgerDb`).
