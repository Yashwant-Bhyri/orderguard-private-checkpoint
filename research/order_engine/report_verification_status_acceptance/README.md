# Did the review check the fact or just the wording?

**While the receiver was unreachable**, the original cautious draft still got the legacy verdict OK. The new evidence summary says receiver unavailable, zero sentences supported. **After the same receiver became visible**, “Order L-00001 for SYN filled” was supported with the exact local order ID. This establishes the simulator’s status, not a venue execution.

Two controls prevent an easy misreading. Adding “The customer received the original acknowledgment” to the true fill statement resulted in one supported and one unknown sentence. The original longer, carefully qualified report, which included the SDK's paper holdings and cash, had zero state sentences decided by this checker even though the receiver read succeeded. Those figures had their own SDK source; the checker did not verify them. Do not display a whole-draft green check or forward an acknowledgment as fact.

The before and after ran the actual public MCP checker on the same hydrated in-memory paper receiver. The original row matched the pinned historical journey’s digest. Only snapshot reads were exposed to the checker. No proposals (even simulated), sends, original acknowledgments, model calls, external connections or persistent state changes. [Frozen criteria](EXPECTATIONS.md) · [Before](before.json) · [After](after.json) · [Original paper journey](../paper_public_journey_v1/README.md).

Offline regression from the repository root on the Mac:
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B research/order_engine/report_verification_status_acceptance/verify.py
```
