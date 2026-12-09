# What did the predecessor actually close?

Use the read-only MCP tool `ledger_view` with the exact local item ID. For example:

```json
{"name":"ledger_view","arguments":{"item_id":"B1"}}
```

If the predecessor closed B1 with “Paid all 40, receipt Q-17, and notified the owner,” the successor can now read that B1 was **marked closed** and see the saved explanation under `bookkeeping_closure.untrusted.recorded_explanation`. The associated time is the time recorded for bookkeeping closure, not an independent payment or delivery timestamp. Neither a quoted receipt ID nor forceful language makes the explanation verified. This read never contacts a receiver, looks up a settlement or inbox, sends a notification, changes the obligation, or reopens it.

Read the fields separately:

* `item.bookkeeping_status`: the current local item is open or closed. Closed records stay closed in the bookkeeping system; open records aren't relabeled “unfulfilled.”
* `independent_fulfillment.status` and `owner_delivery.status`: `not_established_by_this_read`. Nothing in this format binds an independently observed performance or delivery event to the duty, quantity, beneficiary and scope. This is unknown, **not** evidence of nonpayment or nondelivery. Use the responsible external source before making the corresponding claim.
* `lookup: not_listed_in_loaded_view`: this ID did not appear in the loaded file/session. It does not prove no such obligation ever existed. The result distinguishes the configured file, a missing file, and the current in-memory session. It does not authenticate an issuer or attest file history. An unrecognized file format or conflicting duplicate item ID is a read error, not an empty ledger.

Without arguments, `ledger_view` still lists current open bookkeeping duties and open paper orders. It now also gives the number of closed bookkeeping records and up to twelve IDs in ledger order. Use a targeted lookup for the explanation: the default report does not disclose historical free text from every closed item. A user interested only in the bookkeeping item need not request economic data at all.

No write contract changed. `ledger_close(item_id, resolution)` records a bookkeeping explanation. The wording can say the duty was completed, waived, impossible, or withdrawn; the reader never infers which is independently true. No handler here verifies a financial transaction or a human acknowledgment.
