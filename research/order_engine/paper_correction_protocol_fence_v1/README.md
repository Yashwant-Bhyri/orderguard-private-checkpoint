# Read the original and the proposed change without publishing an old portfolio total

A paper receiver recorded 16 units on one order. Its enrolled reporting source later proposed 15; it **did not book a correction**. Under this opt-in review policy, an old client that can't distinguish those facts gets no current portfolio projection. The newer representation can show both facts, with their provenance, but not positions, cash or available capacity. The underlying two-order L8 book still records 19 units; this reader changed none of them.

From the checkout root (Mac; uses the existing Python environment and already installed Node/tsx):

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
 .venv/bin/python -B research/order_engine/paper_correction_protocol_fence_v1/run.py
```

Add `--json` for the actual SDK values, structured MCP tool error, negative control and HTTP bodies. [Captured output](observed.json) SHA-256: `0c9aaded145dd488a75b0ecf6aa745ec16dd5229fd11a3cb85702a4fbfdbfafd`.

### What the boundary does

[Mount](fence.py) is an in-process HTTP read boundary, not a server listening on a port. One trusted installer selects the closed source for **one** already-scoped caller. The request cannot choose a tenant, ledger, file, review role, cutoff, or account. The [source adapter](closed_source.cjs) verifies the physical image, ledger generation, mandate, native integrity and **exact** native head. The affected path additionally runs the [original and shadow verifier](../paper_correction_shadow_v1/verify.cjs) using independent fixture pins for the custodian, role, and [exact later shadow head](../paper_correction_shadow_v1/observed/review-custody.json). A genuine, earlier signed prefix supplied against that later pin returns unavailable, no amounts or IDs. The unaffected control uses a different physical native ledger/mandate enrolled as ordinary legacy-only. This does not claim that two siblings in one book, or participants in a common risk pool, are independent.

| GET /snapshot | Result on affected book | Clean isolated legacy-only book |
|---|---|---|
| Default, */*, or application/json | HTTP 409 JSON: current projection unavailable, **no orders member, balances, identifiers, or fabricated integrity failure** | HTTP 200, real native L8 snapshot |
| Exact Accept: application/vnd.orderguard.paper-correction-review+json;version=1 | HTTP 200, historical facts only: named original 16, absolute proposal 15, source receipts, exact native/shadow heads, no booking or authority | 406: this scoped installation offers no review representation |
| Unrecognized media version | 406, no data | 406, no data |

All responses specify `Vary: Accept` and `Cache-Control: private, no-store`; no health, order submission, or mutation endpoints are implemented. The media version selects representation, **not authentication or permission**. This closed prototype does not implement current-user authentication, server provisioning, live source progress or deployment. Its entire fact population is bounded to an installed immutable cut, not continuously current evidence.

### Evidence from the real consumers

* On the affected book, the actual [ReceiverPaperBroker](../../../python/orderguard_guard/broker.py) raised `SnapshotUnavailable("missing_order_list")` independently for positions and cash. The actual MCP [check_owner_message](../../../python/orderguard_mcp/core.py) returned `ok: false`, “The receiver snapshot has no readable order list; owner claims cannot be checked.” Its API categorizes this as `invalid_input`, **not** a precise, typed correction diagnosis. The existing [Python Receiver](../../../python/orderguard_guard/receiver_client.py) passes a 4xx JSON object through; it is the deliberately absent list, not just the HTTP status, that causes these examined clients to withhold numbers. Never serve the old rows alongside this marker or an empty list pretending the book is empty.
* Exactly the same client calls on a separately bound physical book preserved the genuine 40 SYN, paper cash $99,600 on a stipulated $100,000 starting balance, and the supported **named paper fill**. No claim about settlement or buying power. The control does not come from filtering one order out of the affected book.
* MCP's fallback was deliberately populated with an old session observation. **A delivered 409** did not read it. A **genuine dropped connection** did: the internal MCP projection showed 16 SYN from the session; the public report explicitly withheld whole-report support, while the broker raised `receiver_read_failed`. Four normal GET calls versus twelve attempts with the receiver's default read retries. The session fixture was deliberately seeded; no economic operation created it here.
* The [previous incident](../paper_correction_booking_plan_v1/observed.json) remains the unchanged failure control: a top-level flag on an otherwise ordinary snapshot left both readers reporting 19. No additional flag, proposal, source report, or change in this reader books 15.

**Rollout limit:** this proves a refusal path for *these two checked-in Python readers when they receive the boundary response*. Raw `Receiver.snapshot()` exposes the returned JSON; software calling `.get("orders", [])` can still invent zero. Old caches, direct SQLite users, other SDKs, no receiver URL, a genuine disconnect, live tenant isolation and mutable cut rotation are not covered. Do not promote this to a general booking safety gate. A future current-account consumer must explicitly carry “unavailable” through session/transport failure, negotiate a known representation, and bind authorized scope and a fresh cut before publishing a current number. Until then: serve this as bounded evidence review, keep booking and capacity release disabled.
