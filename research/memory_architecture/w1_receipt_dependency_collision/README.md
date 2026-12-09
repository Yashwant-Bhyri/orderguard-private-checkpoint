# One payment, two open obligations: what can a reviewer actually assign?

**A citation can support several questions. It cannot spend the same settlement twice.** A fictional archive vendor has one $60 storage bill and one $40 scanning bill. Both name the same plausible $100 transfer. The amounts happen to add up, but neither the bank statement nor an advice copy says how the payment was applied. A separate $25 postage obligation has its own final transfer and explicit remittance.

| Historical source cut | Storage $60 | Scanning $40 | Separate postage $25 |
|---|---|---|---|
| 7: two documents confirming the same $100 transfer | Unresolved | Unresolved | $25 evidenced |
| 8: desk memo guesses $60 + $40 | Unresolved | Unresolved | $25 evidenced |
| 9: enrolled remittance source names two different allocation effects and the exact duty IDs | $60 evidenced | $40 evidenced | $25 evidenced |
| 10: a new bank report conflicts on the same transfer's amount ($90 vs $100) | Unresolved bank amount | Unresolved bank amount | $25 evidenced |

**Native ledger state: all three remain OPEN at every cut.** “Evidenced” only describes the amount supported by this bounded paper register. It does not mean the issuer released a duty, funds may be reused, or a balance/ledger has changed. At cuts 7–8 the operator's next read is the transfer's issuer-linked remittance breakdown; at cut 10 it's a bank reconciliation. There is no arbitrary preference for the first bill or the newest report.

## What actually ran

* Native `orderguard_guard.accountability.Ledger.loads/open_items` reopened three real-shaped pact entries. All terms are separately pinned fictional amounts; the native obligation text does **not** have machine-enforced payment semantics. `Ledger.close` takes nonempty resolution text; this reader never calls it.
* Reopened independently pinned closed native SQLite bytes in memory; actual `orderguard_memory.Memory.verify/get` and UTF-8 `SourceSpan.resolve` supplied exact documents. The pinned **fictional** source registry distinguishes terms, bank reports, remittances and desk notes. Every read card includes source IDs, commit ordinals, immutable body SHA and byte intervals. No content was taken from sealed development/evaluation cases.
* One bank/rail in one enclosed fictional tenant/book/generation. Group by scope, payee, currency, transfer ID, not source filename or symbol. Duplicate observations of the same final amount count as one effect. Competing values withhold any assignment to that transfer's candidates. A valid complete remittance must name distinct split-effect IDs, known obligation IDs and positive integer cents. Lines must conserve the final transfer amount, and must not exceed an obligation. Extra controls reject identical split-effect IDs even when all cents reconcile, and reject a one-cent shortfall. Missing or incompatible numbers are `null`, not zero.
* Fixture creator `seed.py` only assembled this authored packet. `review.py` (operator path) and `verify.py` (four cuts and negative controls) ran purely read-only. Captured result is `observed.json`. No secret keys, signing, provider, account, order, money/event write or dispatch.

Run from this directory:
```sh
../../../.venv/bin/python -B review.py --cut 8
../../../.venv/bin/python -B review.py --cut 9
../../../.venv/bin/python -B verify.py
```

**Product boundary:** before claiming a payable settled, keep evidence discovery many-to-many but bind each *consumable split effect* to its own scope, original payment, obligation and amount in the owner-backed allocation register. Two admissible documents can attest one transfer, or one remittance document can identify two independently assignable parts. Neither document count nor amount matching resolves that distinction. Results rely on the explicitly supplied complete fixture, known candidate-payment links and finality rules; no general bank-parser, outside finality authentication, balance release, multi-rail/multi-currency matching, reversal protocol, or warning about real customer books is implied.
