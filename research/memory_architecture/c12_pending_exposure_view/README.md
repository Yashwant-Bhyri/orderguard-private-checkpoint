# Two requests fit separately; together they do not

For the shared paper book, Amber's 50 USD reservation has **no acknowledgment**, and Blue's distinct acknowledged order holds another 40 USD. The read-only card shows **90 USD pending** against a fixture comparison cap of 100 USD. Each agent asks in a what-if about an extra 10 USD. Considering each agent in isolation shows just 60 and 50 USD. Even adding either request alone to the true shared pending gives 100 USD, but both would take it to **110 USD**. That is a review finding, not an accepted booking, denial or live-cap breach.

Run from here:

```sh
../../../.venv/bin/python -B view.py
../../../.venv/bin/python -B view.py --scope independent --json
../../../.venv/bin/python -B check.py
```

[Shared card](shared.json) • [Independent card](independent.json) • [Replay controls](controls.json). The other book's 25 USD order intentionally has the same raw order ID and client key as Amber's; the separate enrolled stream/incarnation keeps it separate. Eight shared deliveries represent six immutable local events and two distinct native order/reservation pairs: repeat delivery of the reservation and the missing-ACK transition changes nothing. Losing the underlying original, or seeing conflicting versions at the same source sequence, is **not** deduplication. It makes the shared total unavailable without suppressing the independent book.

**Existing mechanism, not a simulated admission result.** Inputs are an explicitly authored [fictional event tape](observations.json) and separately pinned [finite scope roster and native head](enrollment.json). The adapter calls existing [native state](../../../python/orderguard_autonomy/state.py) `verify_log`, `replay`, `working_orders` and `WorkingOrder.remaining`; `Lifecycle.UNCERTAIN` remains working. It uses the original `(stream incarnation, order_id)`, validates the idempotency-key mapping and the one retained `Reservation.reservation_id`, `order_id`, `domain` and `notional_usd`. It never reinvents exposure by taking price × quantity. The native [pending position bounds](../../../python/orderguard_autonomy/admission.py) are also displayed in shares, not summed into dollars. The state fold operates in local RAM; no live ledger, escrow allocator, API or admission method is called. Test subprocesses were network- and write-denied.

**Do not spend the difference.** The scope roster, exact snapshot cut, demo parent allocation and point-in-time comparison threshold come from the named fixture, not from native signatures or an authoritative live risk service. Unmapped, foreign-currency, daily-turnover, partial/carrying-position or ambiguous-reservation data cannot silently become comparable. Partial fills are expressly unsupported here: original reserved dollars are not necessarily the current residual exposure. Multiple competing writers, allocations to children, other resource/risk constraints, signed or complete live enrollment, and revalidation at commit are **not** modeled. This does not replace native escrow, show real free capital, or enforce an atomic cap. No money action follows.

For a separately controlled fixture, `view.py --enrollment ... --trusted-enrollment-sha256 ... --observations ... --scope ...` consumes the same read-only shape. Pin the enrollment out of band and use immutable native event occurrences, not agent assertions as a trusted source. This implementation expects one enumerable event stream per declared scope and integral USD; unsupported mappings produce no numeric answer.
