# Which shared budget can OrderGuard actually enforce?

**Measured:** the native receiver enforces one mandate's daily cap on its one SQLite ledger. **Not measured:** an authoritative pool for the same owner's two distinct mandate ledgers. **Separate implementation:** R5 can charge a common key atomically when requests are actually bound to that same key. Do not conflate any of these boundaries.

- [Native ReceiverCore](../../../receiver/core/receiver-core.ts) binds the file to one mandate ID on open; a different mandate gets `bound_elsewhere`. Its commit checks the local day total, then inserts under that same DB transaction. Replayed proposals do not become new spending. Reused three [existing tests](../../../receiver/test/ledger.test.ts) unchanged: daily cap after reopen; different mandate cannot share that file; simultaneous distinct orders plus duplicate delivery stay under one local cap. All three passed offline. This is not a two-independent-mandate capacity transaction.
- [R5 PaperLedgerStore.commit](../../../receiver/r5/paper-ledger-store.ts) has a real `BEGIN IMMEDIATE` guard: sum uncancelled paper-order minor units for the given budget key **and currency**, check the limit, and insert in that same DB transaction. However, the [delegated-mandate evaluation route](../../../receiver/r5/execution-mesh.ts) builds `synthetic-evaluation:<date>:<mandateId>`; the demo account/date namespace and other campaigns use other keys. The R5 mechanism is not missing. What is **not shown** on this reviewed route is an authoritative mapping of two separate signed child mandates to one parent pool **plus both child and parent checks charged atomically**. Source inspection only for R5; no R5 service/campaign started.
- The [single-ledger capacity reader](../paper_capacity_invariants_v1/check.mjs) can audit its local chain but cannot turn detached local balances into a cross-ledger atomic admission. Adding a read of another ledger before commit creates a stale-read window.

## Deterministic acceptance oracle, not a second receiver

[Fixture](fixture.json): a declared paper pool begins charged 2,000 of 10,000 USD cents. Red wants 6,000 and blue 5,500 under **different** otherwise admissible mandates attached to the same pool. Each fits, together they require 13,500. Exactly one must be charged, either order of arrival is allowed, closing at 8,000 or 7,500. A legitimately separate owner/account begins at 500 of 8,000 and requests 6,500 of the same instrument; it should end at 7,000 independently. These are declared synthetic constraints, not account balances, signed authority or reported trades.

[Read-only oracle](oracle.py) requires each original's explicit, scoped decision plus opening/closing accounting for each declared pool, day and currency. It rejects a false safety win where both siblings are denied or the unrelated account is blocked, catches both individually approved siblings exceeding their joint cap, and marks a missing sibling **not measured**, never “denied”. This validates proposed evidence, not the authenticity or completeness of an outside issuer. Passing oracle self-tests means only that these expectations work; with no real product capture the public CLI returns **not measured** (exit 2). This finite fixture deliberately excludes cancellations, releases, settlement and mixed currencies.

## Next implementation seam

Add an authenticated **parent pool identifier and epoch** to the mandate/grant and trusted policy-budget-key derivation, not an arbitrary agent string or the owner display name. In the authoritative paper commit transaction, check and charge both mandate-slice and parent-pool caps in integer minor units tied to account, currency, accounting day and epoch; enforce original-request idempotency in that same transaction. If child orders must live in separate local DBs, establish one authoritative reservation writer or journal with a fencing/idempotency protocol first. Summing two post-hoc files or decrementing an independent counter after the order is unsafe. Then run the three-original fixture as a real contention test and export per-original decision receipts plus per-pool before/after frontiers; leave every unreconciled winner or missing source unknown. No product implementation or cross-mandate behavior is claimed here.

### Reproduce (Mac; installed modules only, no network)

```sh
D=research/order_engine/paper_shared_capacity_eval_v1
NODE_PATH="$PWD/../orderguard/node_modules" TSX_DISABLE_CACHE=1 \
  /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' \
  node --no-warnings --test --test-name-pattern='a ledger belongs to one mandate|concurrent proposals racing the daily budget|idempotency and the daily budget survive' "$D/run_native_controls.cjs"
python3 -B -m unittest discover -s "$D" -v
python3 -B "$D/oracle.py"    # no independent cross-mandate observation -> 2
```
