# One explicit ACK is not an inbox-wide ACK

[Non-author freeze](PREREGISTRATION.md) and [redacted exact row observations](observed.json). Two isolated fictional books and inbox roots use reversed subscriber order in the second fixture. Real source publications give the primary two valid pending notices on two cuts and the sibling one notice. All six actual IDs are independently reconstructed from the exact scoped subscription, archived receipt and selected frontier; output replaces the dynamic IDs with stable aliases only after verifying the wire rows.

1. While all three events were pending in each fixture, fresh stock ACK commands directed a valid-format unknown ID and the exact sibling ID to the primary's inbox. Both refused without changing either inbox file.
2. Explicit ACK for the primary's newest ID changed only that row. Its older notice and the sibling's notice remained pending. Same-ID ACK retry returned the exact acknowledged row without changing persistent bytes, metadata or either event set.
3. A fresh newest-cut cohort observation also reported acknowledged for the primary's latest event while its prior notice remained pending. **That reply is a current-cut event status, not an inbox-wide backlog status.** A caller that needs backlog state must list the actual inbox.

The runs used 8 stock cohort calls, 32 fresh stock inbox reads, and 8 exact ACK invocations, including the negatives and idempotent repeats. Sources/publications did not change during the ACK checks. No crash injection, publisher replay, live records, network access or external dispatch. This is local bookkeeping only, not downstream acknowledgement, model receipt, host acceptance, proof refresh or authority.

## Reproduce

From the assembled repo on macOS with fixture Python/MCP installed:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_required_exact_ack_journey.runner > "$out"
cmp "$out" research/memory_required_exact_ack_journey/observed.json
```
