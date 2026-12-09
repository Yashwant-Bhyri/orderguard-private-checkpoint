# A completed status read is not proof the order failed

**Actual consumer:** the shipped JS MCP [`order_status` tool](../../../packages/mcp-server/bin/orderguard-mcp.js) calls `client.orderStatus(order_id)`. The first-party [quickstart](../../../examples/quickstart/run.mjs) also reads the benign order by ID and copies `status.status` into an overall passing result without checking whether that particular read succeeded semantically. That quickstart does perform other independent checks; its overall pass is **not evidence that the final status read confirmed the order**. We inspected, but did not run, the submitting quickstart.

**Two cases return exactly the same public response:** a valid empty `orders: []` snapshot and an object with the `orders` field missing both yielded `{orderId, status:"not_found"}`. On a matched row lacking a status, the returned JSON lost the status field entirely. On a failed GET, the SDK threw `OrderGuardUnavailable` with `outcomeUnknown:false`. That flag describes the **GET** (it did not send a trade), not the outcome of an earlier order. No tested client returned “rejected” or an explicit numeric zero: **those would be wrong consumer interpretations**, not observed SDK outputs.

**One usable migration** for a UI, agent tool result or quickstart (full runnable helper in [migration.mjs](migration.mjs)):

```js
const view = await readForOperator(id => sdk.orderStatus(id), originalOrderId);
if (view.read === "unverified") {
  return { state: "needs_reconciliation", orderId: view.orderId, reason: view.reason };
}
return { state: "paper_snapshot_reports", status: view.observedStatus,
         filledQuantity: view.observedFilledQuantity }; // null means not represented
```

Do not mark an order rejected, calculate zero exposure/cash or resubmit on an unavailable/empty lookup. Retain the original order identity; if that identity is missing, hold the question open rather than issue a new proposal as a lookup. The **known-state control** (paper snapshot explicitly reported `filled` and `filledQuantity:2`) kept the reported two units. Another row reported `accepted` without a filled amount: we preserved that status and left the quantity null. This reader has no write capability. A positive snapshot reports local paper state only: the public projection does not return source completeness, independent audit attestation, venue settlement, or an authorization to act.

**Where the Python contract differs.** Python’s [`ReceiverPaperBroker.positions()/cash()`](../../../python/orderguard_guard/broker.py) raise `SnapshotUnavailable(code)` rather than invent a numeric total. Its unknown submission is a separate `OutcomeUnconfirmed`; the [MCP presenter](../../../python/orderguard_mcp/core.py) emits `submitted:null` and the original key for reconciliation. A Python caller must handle that exception and variant explicitly rather than using `except: return 0`, a truthy/falsey `submitted`, or a new ID. The JS clients tested here do **not** call those Python methods or raise their exceptions. The project search of non-test `python/`, `packages/` and `examples/` found the Python router consumer in MCP but no first-party presentation caller directly supplying its cash/positions totals; other `broker` protocols in the tree are not evidence of such a caller.

**Replay:** `node witness.mjs` here, using installed Node only. [Observed JSON](observed.json) is byte-reproducible. Both unmodified distributed clients ([SDK](../../../packages/sdk/src/index.js), [MCP client copy](../../../packages/mcp-server/src/client.js)) read six injected fixtures each. Each case allowed one GET to the in-memory transport, no real HTTP request/service, no proposal, no order/venue data or credentials. A separate missing-ID control made no read. The MCP stdio service and browser UI were not started, and the suggested migration has not been installed into the public product. Future versioned API improvement: distinguish missing/malformed snapshot from no observed match, and expose provenance/coverage for callers that need more than local reported state.
