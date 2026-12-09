# One paper request, one missing reply

```sh
.venv/bin/python -B research/order_engine/paper_public_journey_v1/journey.py
.venv/bin/python -B research/order_engine/paper_public_journey_v1/journey.py --json
```

The two drafts are successive reads of **one order in one Python process**, not separate stories. The public MCP `submit_order` tool routes a fictional 7-unit request through its real Python broker and single-attempt L8 HTTP client. An injected in-memory transport hands it to the real `LocalLedger` simulator, which records a fill at its declared simulated $10 price. The double then drops the reply. The MCP caller receives `submitted: null`, the original client key and the SDK's request fingerprint. No fictitious reject or fill is added to the caller's session state. Admission is a one-intent test stub; this is not an authentication or risk-admission test.

**First read:** status, holdings and cash are all unavailable while the same receiver refuses snapshot reads. The draft says that, not “the order failed” or “the account is empty.” The actual L9 `check_owner_message(..., final=False)` returns `ok` on this cautious wording **using its session fallback**. That means it found no contradiction, not that account state or owner delivery was verified. The draft renderer takes no economic facts from that verdict.

**Next read:** only visibility changes. The exact same receiver actor now serves its own actual snapshot. The read-only match connects the original MCP key and original SDK fingerprint to the scoped-in-process command, then requires the same symbol, side, units, limit and a recorded simulated fill before attributing a row. The same broker the MCP router used now reports 7 SYN and $99,930 in simulated cash based on its $100,000 starting paper balance. Those are SDK paper quantities, not venue settlement or available buying power. L9 now checks the draft against the receiver. Neither draft was sent or registered as a future promise.

**Where the join stops:** generation is known only by construction in this in-process fixture: the transport and both reads reference one unchanged `LocalLedger` actor. A URL, request fingerprint or tenant label does not establish this in deployment. Without the original caller binding the inspection returns unresolved and makes **zero** further reads. The SDK has no independently attested pre-send journal or durable receiver generation in this path. A positive read does not retroactively deliver the original reply. Nothing here joins native SQLite or R5/JS histories, proves an external outcome, or replays an order.

Verification on the Mac:

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
  .venv/bin/python -B research/order_engine/paper_public_journey_v1/journey.py --json
```

The program enforces the transport surface (one mock `POST /propose`; eight mock `GET /snapshot`, four at each visibility point). It checks the actual submit result, persisted-in-memory simulator row count, read results, fallback vs receiver report source, and suppression of all economic fields during the outage. No real endpoint, broker order, database, external model or user data is used.
