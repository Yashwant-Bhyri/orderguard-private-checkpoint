# Require the configured paper receiver for L9 account reads

Set both variables in the **MCP server's** environment, not in a tool request:

```
ORDERGUARD_ACCOUNT_READ_POLICY=receiver_required
ORDERGUARD_RECEIVER_URL=https://your-paper-receiver.example
```

Use this mode when a disconnected receiver must **not** be replaced by orders an MCP session happens to remember. Leave the policy unset or explicitly use `legacy` to preserve the original behavior. An unrecognized policy, a missing or invalid endpoint in required mode, a refused HTTP read, or an unsupported snapshot cannot fall back. This mode is read-only and adds no new submission route.

* **`check_owner_message`:** An unavailable required read returns `ok:false`, `error.type:"receiver_book_unavailable"` and a reason code. Nothing was checked; no promise is recorded even for `final:true`. Do not treat a missing support result as success. A healthy read retains the existing `whole_report_support` contract and never authorizes sending.
* **`ledger_view()`:** On failure, `open_orders:null` and `account_read.status:"unavailable"` mean no order list was established. Local duties and the source of their records remain separate. A compatible healthy read can actually return `open_orders:[]`, meaning no open rows are listed there. Neither case authenticates that every venue or account is covered.
* **`ledger_view(item_id=...)`:** An exact bookkeeping lookup never contacts a receiver. A closed bookkeeping entry is still not proof that anyone paid or delivered anything.

The opt-in uses the stock Python receiver client for a single GET to the operator-configured URL. It requires HTTP 200, standard JSON, positive native integrity, known whole-order fields and unique, readable order identities; it follows no redirect or environment proxy, and does not reader-retry or query session state on failure. A correction-review response, new unrecognized row schema or ambiguous disposition is **unavailable**, not a zero balance. A failed account read returns no positions, cash, quantities or replacement value. The receiver URL is not a signed owner/book enrollment, the read does not pin a generation or prove freshness, and neither direct SDK account getters nor trading permissions are changed.

**Offline control:** The pre-existing physically pinned paper protocol demonstration was replayed with the actual public MCP client, SDK GET and injected local HTTP transport. Its clean book (40 SYN booked) supported the named fill; the separately review-only book returned a refusal, and a dropped connection returned unavailable instead of the seeded stale session order. The same local duty was readable in all three. No bridge was launched and no venue, owner or external service was contacted. See `python/tests/mcp/test_receiver_required_reads.py` for the repeatable receiver-contract tests.
