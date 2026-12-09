# Which number in my saved estimate needs revising?

**Alpha's estimate rises by $42; Beta's separate $150 estimate does not change.** Read the earlier and revised quotes side by side rather than replacing the old report. The unit is US cents, the quantity is planned copies, and the result is a conditional estimate before tax and fees.

| Native source comparison | What the operator learns |
|---|---|
| March 7 → 8: Alpha's 120 planned copies; unit quote 125¢ → 160¢ | $150 → $192. Only the price operand's proof changes. The separately archived March 7 receipt still successfully renders $150 at its own cut. Trying to use that old receipt as the March 8 one returns no value. |
| March 5 → 7: Alpha's quote is renewed at exactly 125¢ | $150 → $150, **fresh evidence**. The source occurrence/attesting row and operand ID changed despite identical words and span hash. A receipt rebuilt with the old source and new date passes arithmetic but not the ordinary source-grounding read. |
| March 7 → 8: Beta, independently sourced | $150 → $150, **same evidence**. Both operand IDs and its downstream calculation node are unchanged. The enclosing read receipt can still change because it records the requested date. |

## Use

From the repository root, with the existing local dependencies:

```sh
D=research/decision_lineage/paper_proof_revision_readback_v1
.venv/bin/python -B "$D/compare.py" Alpha --before 7 --after 8
.venv/bin/python -B "$D/compare.py" Alpha --before 5 --after 7
.venv/bin/python -B "$D/compare.py" Beta --before 7 --after 8
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B "$D/check.py"
```

The comparison uses the existing public cell-explanation and shared-receipt path, not a second arithmetic implementation. It returns both cuts, amounts, changed operand versions and half-open UTF-8 spans, plus stable sibling IDs. It reopens the real previously saved Alpha March 7 receipt and separately pins its archived fixture report; all other dated reads are explicitly historical reconstructions from the same closed native Memory image. The verifier independently slices the original UTF-8 fields from SQLite, reopens the archived calculation before and after checking the correction, and confirms the saved receipt and fixture report did not change. This does **not** establish that anyone previously sent the reconstructed display to an owner, that a real supplier signed a quote, or that an invoice was issued. The day denotes native knowledge time, not the business-effective date of a contract.

[Observed result](observed.json) SHA-256: `2f4dc43f5bd56d9be222d8b3a7745233e81cfce4a2ef573e3c003be5e16ded4c`. Applies to the enrolled fictional print-planning scope, jobs and cuts; not a general financial reporting or immutable delivery service.
