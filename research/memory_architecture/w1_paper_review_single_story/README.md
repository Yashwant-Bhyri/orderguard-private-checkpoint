# Can the reviewer close O1’s $600 reconciliation ticket?

From the Bud checkout, run:

```sh
python3 -B research/memory_architecture/w1_paper_review_single_story/review.py
```

[Read the result](clean-story.txt). Both readers inspect the **same fictional tenant T, book A, request O1**. The actual local native ledger attests an original $600 hold and a later local cancellation. That fact alone does **not** attest that operations matched their ticket. The first exact Memory note says they had not matched it. At the same effective tick, a later correction identifies and matches that precise paper record. The reviewer recommends closing the **internal ticket only**. No ticket was mutated; no new order, reserve, cancellation, release, or owner notice occurs.

**Try a control that changes the answer:** add `--missing-correction`. The native ledger, catalog and intended correction are the same; the corrected Memory source is missing in this fixture. The reviewer asks operations for the missing record and recommends keeping the ticket open, rather than treating a catalog pointer or the cancelled order as proof of the match. [Read that result](missing-story.txt).

**Inspect the evidence:** add `--json` for the scoped immutable source and span hashes, byte offsets, order incarnation, action digest, native creation event hash and current observed native head. Optional `--reviewer-note PATH` accepts a small JSON file containing just `{"suggestion":"..."}` for a later shadow reviewer. It is displayed **after** the deterministic recommendation and never supplies authority or changes the verdict. No System One model or network call is implied.

**What's actually connected:** `review.py` invokes the actual native paper shadow JS/TS CLI and existing Python Memory evidence-reader witness. The fixture case manifest is pinned by digest in this demo. For every returned Memory quote the reviewer checks the literal source, scoped identity and embedded case binding; that binding matches the actual native request ID, native economic order ID, action digest, original event hash and closed snapshot head. This is an explicitly authored fixture linkage, **not** proof of a common production commit authority, issuer identity, owner delivery, or a writable ticket workflow. Paper state is read from the sealed native ledger today, not falsely reconstructed at historical Memory knowledge cuts. The correction example supports the **same effective tick / different knowledge cuts only**. It does not represent shifted effective periods.

The sealed SQLite Memory artifacts and fixture metadata are in [fixture/](fixture/), with [build_fixture.py](build_fixture.py) for generation in a *new* location. The existing synthetic paper ledger is read in place, never initialized or opened for write. The standard command uses the existing .venv and local Node runtime; no install, sign-in, new native fixture transaction or agent subscription.
