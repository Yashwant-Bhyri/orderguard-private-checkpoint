# The deadline passed while the receiver was unavailable. What should move?

**The review stays on the agenda. The order outcome stays unknown.** In this paper case the receiver originally showed a 60-unit request held. Two duties were due on February 3: (B1) look up the exact original execution, and (B2) notify the owner. On the next day's first check, the real MCP agenda still listed B1 as **one day overdue**, both duties were open, and current `open_orders` was **null**, not empty. No one sent a notice.

After reconnecting, a genuine signed execution for a different 40-unit order was not enough to close either duty. Reading the **right** signed local 60-unit execution completed the lookup. B1 was marked closed in the *disposable bookkeeping ledger only*. B2 stayed open. Replaying the same receipt caused no second change. This is a specific lookup-completion rule, not an automatic discharge rule for all obligations.

**Run the human-readable handoff** (from the checkout root; already-installed dependencies):

```sh
D=research/order_engine/paper_due_after_receiver_gap_v1
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)' \
 .venv/bin/python -B "$D/journey.py"
```

`--json` gives each phase and actual MCP agenda fields. `--capture-json` also includes the exact original before/after bytes as UTF-8 strings. Repeating the command creates and removes a fresh private OS-temporary bookkeeping directory; the sealed receiver files are opened **read-only/immutable**. No default home, real order, approval, portfolio, provider, network, or owner-message writer is used.

### What is connected

1. [Public MCP bookkeeping](../../../python/orderguard_mcp/core.py): actual `ledger_record`, `ledger_view()`, `ledger_view("B1"/"B2")`, and `ledger_close`. Each step runs in a fresh Python interpreter against the same private fixture ledger. The native ledger's date rules calculate the time remaining/overdue from an explicitly injected UTC calendar date. No production daemon, alert dispatch or automatic wake was run. Each check is a simulated invocation.
2. **Receiver outage is a real error at a mock-only GET transport.** The public `receiver_required` read policy (not the legacy fallback) sees a connection error and reports account state unavailable without obscuring local duties. Restored completed GETs carry stock projections from the [first-party native snapshot](../../../receiver/core/receiver-core.ts), but summaries and a missing entry in the open-order list **cannot complete this duty**.
3. [Source-specific recovery](source.cjs) reads a real earlier HELD image and later, same-generation image with the genuine simulated approval. It uses [the first-party original-execution verifier](../../../receiver/core/paper-execution-original.ts) with independently enrolled scope, source public key and exact native head. Reopens the same signed material ID, not just the ticker or a naked order key. Source files are the retained [L8 original-only campaign](../paper_corrective_lifecycle_v1/ORIGINAL_RECEIPTS.md). No new orders or approvals are generated.
4. **Explicit fixture binding, not guessed from prose:** the two new B1/B2 duty rows and their intents are authored for this example. In this private single-owner cohort, B1 is enrolled for this native generation, original order/client/action digest, units, source and local approved-original event; B2 requires owner delivery, which the receiver cannot establish. The [join](journey.py) checks the pinned whole bookkeeping image on reopen and exact open B1 fields, compares the verified original to the scoped requirement, and closes only B1 once if they match. The write is merely discovery/review bookkeeping; the artifact deliberately does not write a financial ledger or equate free-text closure with independent performance. No cross-store transaction, persisted general-purpose binding, concurrent reviewer claim, no-rollback guarantee, real notification or restart wake service is implied.

**Three clocks, three claims.** Native seq 2 is the earlier physical image, with the target HELD. Seq 3 records the owner-approved simulated original. The native receipt's reported simulation time is February 2, 2030 12:00 UTC. The example reviewer first has access to the exact matching signed receipt on February 4 at 10:05 UTC. These intervening access dates/check calls were supplied by the scenario; they are not native event dates. We cannot say the order filled *during* the outage or on the recovery date. The February 3 deadline is a date-only bookkeeping obligation, not an exchange cutoff or economic default.

**Audit without replay:** [captured public reads](observed.json), [initial actual MCP bytes](before.accountability.json) and [final MCP bytes](after.accountability.json). The separate owner-delivery row is unchanged. Parent-level receipt, notification, cash movement and settlement are unproven; the public item read's `independent_fulfillment.status` correctly remains `not_established_by_this_read`.

**Next product decision:** before exposing automatic closure, give a review subscription its own durable scope/generation, typed completion predicate and same-owner atomic compare-and-close against its last-seen item/source revision. A clock wake or late read should only enqueue review, not act as proof. Until that contract exists, keep this an operator-facing, disposable single-owner handoff.
