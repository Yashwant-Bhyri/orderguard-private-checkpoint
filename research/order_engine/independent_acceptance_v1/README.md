# Does an unknown acknowledgment result in a second order?

**No, in this paper replay.** The actual standalone native reader was invoked on the same book, client key, mandate and original 40-unit intent. It found a locally held request, not a venue acknowledgment or fill. There was no second submission. The exercise checked a closed native fixture and a separate fictional execution register; there was no operative broker connection or trade.

## What a user can now tell

| Evidence available | Corrected, independently observed output |
|---|---|
| Only the fictional order register accepted 40 | No fill report has arrived **in this tape**. Zero *observed* execution units; executed and remaining quantity unknown. |
| Fixture execution E1=20 and E2=19 | 39 units evidenced; the final unit isn't confirmed working, cancelled, or settled. A second delivery of E1 still leaves 39. |
| Cancellation requested, then the fixture order register confirms 1 cancelled | The request alone leaves the unit unresolved. Only the added confirmation yields 39 evidenced executions and one cancelled. |
| A new source occurrence revises E2 from 19 to 18 | Now 38 evidenced executions, one explicitly cancelled and one unresolved. The earlier 39 and its original occurrence remain readable. |
| A later occurrence reuses E1 with a different quantity | No current execution total. The prior 38 is labeled historical, not booked as the new truth. |

For all these cuts, actual venue execution and settlement remain unverified. Source presence and native reserved cents do not prove fills or settlement. “Unclassified” need not mean “working.”

## The defect independent acceptance found

The first machine result said **0 executed and 40 unfilled** on an acceptance alone even though its human explanation was more careful. We saved [the first output](initial-admission-only.json) and reported it before the builder changed its implementation. [The corrected output](corrected-admission-only.json) separately records zero observed, unknown actual execution, no execution report, and no calculated remaining quantity. This was a machine-contract fix, not a new financial capability.

## Reproduce and inspect

From this directory on the original Mac, `python3 -B check.py` runs the public CLI in nine fresh processes using the macOS sandbox to deny all file writes and networking to the process tree. The checker does not import the candidate. It compares history across adjacent cuts, independently decodes every byte range against the pinned fixture tape, checks quantities and identities, and compares the frozen native DB before and after. [Result](current-check.json) · [predeclared transcript](PREDECLARED.md) (sha256 7dfc1c94…; frozen before looking at the candidate) · [native field limits and SQL witness](NATIVE_BOUNDARY.md).

For the separate unknown-ACK call observation: `python3 -B observe_cli.py ack-read-observation.json ../../memory_architecture/w1_paper_order_lifecycle/inspect_order.py --case unknown-ack --json`. The [captured invocation](ack-read-observation.json) names exactly one Node child, the actual shadow **read** CLI on the digest-pinned database, the scoped original action in stdin, and one targeted Python SQLite SELECT on a separately opened immutable/read-only connection. The instrumenter observes the Python process, not all possible OS calls; the separately sandboxed run and unchanged native database supply the independent no-egress/no-mutation controls. One logical reconciliation has multiple physical reads; it is not one SQL query for the whole native process.

Verified candidate `inspect_order.py` sha256 `a7af9f7a8a09ad961d5ad15af170863e4cc725aaee97b74f0c81e468bbf2a5cc`. [Native witness before](NATIVE_WITNESS_BEFORE.json) and [after](NATIVE_WITNESS_AFTER.json) match byte-for-byte: exactly one locally held 40-unit order and one native held event. The order register, partial executions, cancel, correction, and lost ACK were typed synthetic source events, not a live fault or venue-reported outcomes. No outside confirmation, restart recovery, actual external dispatch, authority, or native partial-fill support was tested here.
