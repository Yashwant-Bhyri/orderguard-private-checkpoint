# Will a true sentence lend its verdict to an unverified correction?

**Not with the new whole-report field for the seven preregistered drafts.** The receiver's book still shows 16 units filled and an unrelated 3-unit fill. Its separately enrolled shadow proposed 15. The default owner-report checker can verify a paper order's **status** from the configured view, not that the source's 15 was booked.

| Actual draft sent only to the in-process checker | Legacy lint | New whole-report result |
|---|---|---|
| “Order [actual ID] filled.” | ok | supported in **this receiver read's local order-state scope** |
| Same fill sentence + “The corrected booked quantity is 15 units.” | ok | not fully supported; one supported, one unknown |
| “Order [actual ID] filled 15 units.” | unverified | not fully supported; no positive quantity attribution |
| Actual filled order described as held | revise | contradicted in scope |
| “The corrected booked quantity is 15 units.” alone | ok | not fully supported; zero decided claims |
| True historical order ID from another actual synthetic ledger, absent in this one | unverified | not fully supported; not evidence that historical fill didn't happen |
| Identical positive status sentence in a current receiver outage (matching cached row) | unverified | not fully supported; cached observation cannot replace unavailable configured source |

All seven responses explicitly return **authorizes_send: false**. No legacy verdict, count or checked prompt changed. This is a read-only evidence gate, not a release, delivery or spending authorization. This API does not authenticate a caller-specified tenant/ledger/head; the runner independently pins its configured input. A different active book with a colliding ID, novel language or a third-party client ignoring the new field is not covered.

**What ran.** A genuine in-memory MCP ClientSession called the registered `check_owner_message` tool, `final=false`, using the unchanged stock receiver SDK and GET-only in-process HTTP transport. Seven reads, no external connections, no promise writes, no reports sent and no financial operations. The source is the existing pinned read-only SQLite→snapshot projection. The outage is a declared synthetic transport error on the last GET, not a claim about production availability. The historical and current runs use identical exact draft hashes and source rows. The checker did not see the independently signed shadow as a booked fill.

* [Preregistered criteria](EXPECTATIONS.md): SHA-256 `394666e68936532a915cb1476a7e81a64a24e1c7b28173c8550b984dfb903d60`.
* [Historical before capture](first_read.json): SHA-256 `5101ea7237db079c0f5a32c2fbb395d4e90182d88be88b013dfe1481cec562b2`. Seven tool replies, but **no whole-report field** to measure; not a product pass or seven model failures.
* [After capture](witness.json): SHA-256 `bd8b798e801bf3be89d410c4f3183a75de2ad66a067c1915d5d4ebdcce89a487`. Measured against `python/orderguard_mcp/core.py` SHA-256 `2530f201fe83b6c259d93c15d3a0a1c83cb449239703d39c56667b267abd21ad`. All seven matched the declared outcomes; a fresh rerun matched the exact output bytes.

Replay the present result from the Mac checkout:

```sh
d=research/order_engine/paper_report_whole_claim_acceptance_v1
sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' \
  .venv/bin/python -B "$d/verify.py" | cmp - "$d/witness.json"
```
