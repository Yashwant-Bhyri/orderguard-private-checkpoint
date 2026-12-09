# Independent read of one shared paper-capacity owner

Read-only consumer of the opt-in R5 paper campaign. It never constructs a PaperLedgerStore, signs a grant, prepares an order or calls commit. The caller selects **one** independently enrolled pool. An operator who can read a full SQLite file is trusted; this output filter is not itself an access-control service.

1. Open the nominated database using read-only immutable SQLite, refuse live WAL/journal companions, check file digest before and after, run integrity check. Bind the externally supplied fixture signer (Ed25519), full enrollment, typed child grants and child-signed original request. Compare their domain-separated signatures, canonical hashes, owner/account, UTC day, currency, epoch and applied budget key to the persisted cap tables. These are newly enrolled **paper extension** mandates on the same R5 store, not two independent ReceiverCore ledgers, signed broker mandates or pre-existing R5 human-mandate registrations.
2. Join by original ID, full economic identifiers, intent/order hashes, quantity and integer price to already committed native `paper_orders`. Check true economic rows rather than the producer's reported total. Refuse orphan effects, scope/currency/day mismatch, cancellation, wrong amount, duplicated effects, wrong child or parent ceiling. No charge is inferred from an intake record. `cap_request` is a registered original, not a denial ledger.
3. Read authenticated opening/closing fixture files separately and verify opening charged originals survived, then reconcile change to explicit nominated originals. `include_returns=False` never labels a reason for absence. The optional return reader requires an independently pinned process return matching that same original/scope/amount and reconciles accepted/denied against the native rows. Returning a denial to the local caller does not establish a venue or owner notification. Even an entirely absent return cannot make an uncharged row a denial.
4. The product's atomic transaction and races are the builder and independent acceptance lane's evidence. This consumer doesn't claim that two processes reached a barrier merely because the closing charges look valid. A frozen single-host cut is not proof of globally available capital, a live reservation, a settled fill, or cross-host enforcement. No unsupported availability or resend authority is returned.

Before/after snapshots are a frozen local-custodian claim for this experiment. The source signer public key and file pins need independent distribution in any broader system; substituting the local custodian and its pins together defeats this trust boundary. For the existing R5 and single-native mandate ownership comparison, see `CONTRACT.md`.

## Actual run (USD cents)

| Scoped paper pool, UTC 2031-03-04 | Opening charge | New signed originals | Closing charge / ceiling |
|---|---:|---|---:|
| P only | 2,000 | Red requested 6,000 and has a native row. Blue requested 5,500; there is no matching native charge. | 8,000 / 10,000 |
| Q only | 500 | Green requested 6,500 and has its own native row. | 7,000 / 8,000 |

The physical reader also verified each P original fit **individually** under the signed order/child bounds and opening pool charge, but not jointly (2,000 + 6,000 + 5,500 > 10,000). This is a comparison on frozen values, not a new admission or proof of concurrency. Q's own transaction is not inferred from P's response. If requested, the separately pinned Blue local return proves `budget-exceeded`; physically uncharged alone cannot.

From repository root:

```sh
D=research/order_engine/paper_shared_capacity_readback_v1
.venv/bin/python -B "$D/cli.py" pool-P                 # physical, no per-call decision
.venv/bin/python -B "$D/cli.py" pool-P --with-returns  # separate scoped local-return evidence
.venv/bin/python -B "$D/cli.py" pool-Q
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' .venv/bin/python -B "$D/verify.py"
```

Inputs: builder's separately handed-off manifest SHA-256 `0fdf2a030dcf174575a31fb6eaa1bde3d716e63d5eecd2c878a9d893280907a6`, native R5 economic rows in the two physical images, signed custodian enrollment and per-mandate request envelopes in the intake table. No access to private signing material. Results: `pool-P-physical.json`, `pool-P-with-returns.json`, corresponding Q views and `controls.json`. Each view only contains its own enrolled requests. None is an authorization to show a caller its sibling's private terms. The confirmation controls rejected a valid but foreign Q reply for P and a mismatched manifest pin. No external fills, key management, live account, ordinary production enforcement or opportunity to release unused budget was tested here.
