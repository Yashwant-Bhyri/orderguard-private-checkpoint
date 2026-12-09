# A missing status became a trusted claim that seven shares were held

**Confirmed on the owner-report read path.** One make-believe receiver snapshot contained an explicitly typed control row (3 AAPL, explicitly filled) and another proposed buy of 7 MSFT with **no status**. The actual book reader changed the latter to `filled`, added 7 to the derived MSFT position, and the actual MCP owner-message checker returned this as a *trusted* reason to revise an exit statement: **“the book still holds 7 MSFT.”** Nothing in the supplied MSFT row established a fill. The real position is unknown, not proven zero.

| Same paper order ID, same quantity; only the second row's input status changes | “The MSFT order filled.” | “We no longer hold MSFT.” |
|---|---|---|
| **Absent** | `ok`, no findings | `revise`; trusted “the book still holds 7 MSFT” |
| Explicit `unknown` | `revise`, `fill_not_found`: the book has no filled order for MSFT | `ok`, no findings |
| Explicit `held` | `revise`, cites that exact held order ID | `ok`, no findings |
| Explicit `filled` | `ok`, no findings | `revise`; cites the 7-unit position |

These are independent variants, not four actual Futu/broker events. The typed 3-unit control and its owner-message result remained the same in every variant. The `ok` verdict is defined as *nothing checkable was contradicted*, not affirmative support, proof of absence, endorsement or communication to a person. The **positive unsupported factual claim** is the explicit `findings[].trusted` residual in the absent variant; the **missing warning** is on the fill claim. In the explicit unknown variant the code says there is no *recorded filled order* in its book. That is not evidence that no external execution occurred; the unresolved row should not disappear into a generic contradiction.

## Evidence boundary and reproduction

From this directory, with the existing project venv; nothing is installed:

```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' ../../../.venv/bin/python -B witness.py
```

[Saved observations](observed.json) contain actual typed orders after projection, derived positions and actual caller-visible findings. The harness substitutes only the snapshot transport, environment and clock; it calls the project's unmodified [MCP reader and owner checker](../../../python/orderguard_mcp/core.py) and [ACC checker](../../../python/orderguard_guard/accountability.py) in-process. Fixed dummy scope and stable order IDs keep the comparison meaningful; the adapter does not thereby attest scope, truth or completeness. `final=False` for every message check. Source marker was `receiver`, not session fallback, with four snapshot reads per arm. No MCP service, submit path, outside recipient, socket, credential, promise write or ledger mutation. This reports behavior on a deliberately incomplete fixture; it is **not** evidence today's native producer emitted any missing-status row.

**Recommended bounded fix.** Never default a missing, null, empty or unrecognized order status to a terminal state. Normalize only explicit supported statuses, retain unresolved orders by identity, and tag the dependent position as indeterminate when their side/quantity could affect it. Distinguish “no confirmed fill visible here” from “proved no fill,” and do not use an inferred residual to correct the owner. Surface “cannot verify for this ticker/order; obtain a typed scoped status” while leaving the unrelated typed control checkable. Add a regression covering both the tool’s trusted finding and its no-contradiction language; suppressing just the fabricated output string is insufficient.

## Fixed read path — independent before/after

The bounded fix is implemented in the read helper / owner-message tool, not in order submission. [The saved original observation](observed.json) is unchanged. [Current output](after.json) now returns `unverified` and `[{order_id: "paper-probe-A-2", ticker: "MSFT"}]` on both the fill claim and the supposed flat position. It produces neither an invented residual nor a false `fill_not_found` on the unrepresented status. For a known filled row, the original same-asset residual finding is preserved; the unrelated explicit AAPL claim remains checkable. When one of several rows for the *same* asset is unresolved, its confirmed rows stay in the order evidence but the net position is not asserted. A coverage note warns that `ok` means no contradiction, not proof. Ambiguous/aggregate coverage is conservative and does not record promises on the unverified branch.

Run `../../../.venv/bin/python -B -m unittest -v test_coverage.py` from this directory. Four regression groups cover missing/null/empty/unrecognized statuses, typed controls, multiple rows scoped to one asset, aggregate or unbound language, and malformed snapshot shapes. To reproduce the earlier result consult the frozen `observed.json`; invoking the witness now exercises the patched source. The free-text checker still recognizes only a bounded set of supported claims; it is not a proof of every sentence or of source completeness. The receiver-unavailable session fallback and the separate ledger-view presentation were not redesigned. No financial effects, external communication or deployed-server claim.
