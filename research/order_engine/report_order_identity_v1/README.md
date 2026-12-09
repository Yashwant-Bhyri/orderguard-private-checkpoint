# Does this owner report refer to the right order?

**No.** Two fictional two-share SYN buys in one paper book differ only by ID and disposition: `paper-A-71` filled; `paper-A-72` is held. In both receiver list orders, the public Python MCP pre-send tool says to **revise** “Order paper-A-71 for SYN filled.” The trusted line cites the *other* order, A-72. Replacing only 71 with 72 does not change it. This is a false material contradiction of a true report, not merely failure to verify it.

| Draft | What the fixture supports | Actual pre-send verdict |
|---|---|---|
| “Order paper-A-71 for SYN filled.” | True | Revise, cites A-72 |
| Same words, A-72 | False | Revise, cites A-72 (correct in this case) |
| “Order paper-A-72 for SYN is held for review.” / same with A-71 | True / false | Both OK, no findings |
| “Order paper-A-73 for SYN filled.” | Named order absent from this return | Revise, cites A-72, an unrelated ID |
| “The SYN order filled.” | Which of the two? | Revise, cites A-72 |
| “At least one SYN order filled.” / “All SYN orders filled.” | True / false | Both revise, citing A-72 |
| “Order paper-A-72 filled.” (no symbol) | False | OK, no findings |

Here **OK** only means the checker reported no contradiction, not that it verified a fill. The positive **revise** findings wrongly identify what several claims are about. Neither a global book nor a live venue was observed. These examples do not assess general-language accuracy.

**Why:** `python/orderguard_guard/accountability.py:check_message` groups by ticker; if any sibling is open, completion language cites the first open row. An exact order ID is not resolved; omitting the ticker may skip the sentence altogether. Reordering *these two rows* does not help (there is exactly one open row).

**Safe implementation target:** Establish an unambiguous scoped order reference before contradicting an individual claim. A missing/ambiguous match should be marked unchecked, not contradicted by a sibling. Distinguish “at least one” from “all”: the filled witness establishes the former and the held counterexample refutes the latter; neither requires assuming this return is globally complete. Unknown or contested state must stay unknown. A no-contradiction result should never certify execution.

**Replay:** From repository root:
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B research/order_engine/report_order_identity_v1/witness.py
```
`observed.json` captures the two nine-query passes and code hashes. Only the transport returning paper receiver rows was replaced; the actual public tool, normalization, parser, and severity selection were exercised. Exactly one snapshot read per draft, final=false, no recorded promises, no send, no ledger edits, no broker call.
