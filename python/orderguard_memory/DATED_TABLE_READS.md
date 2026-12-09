# What table labels can a past question see?

For a dated table question, the librarian's first prompt lists **labels actually in use in the visible row versions**. A case marked `pending` on February 1 and updated to `resolved` on March 1 exposes `pending` to a February 5 question, not `resolved`. At the March 1 cutoff it exposes the new label, not the superseded one. The cutoff uses the same half-open native row visibility rule as the ordinary table projection: `known_from <= as_of`, and no end date or `as_of < known_until`.

This is different from the current schema guide the librarian uses when designing and filing new tables. For a dated question:

* Up to 40 visible labels per populated label column are ordered by frequency, then by label to break ties.
* Current free-text descriptions and declared enum choices are withheld. An enum's presence in today's schema does not show that it existed earlier. For example, a future enum not seen in any visible row is not presented as a known option.
* Tables/columns with no populated row values at the cutoff are not advertised. This omission is not proof that the schema or a label did not exist then.
* Necessary table names, populated column names/types and keys are described as the **current query interface**, not a proven historical catalog. The underlying free-form SQL surface still uses today's physical schema. This change neither encrypts schema names nor blocks a caller guessing them.
* The cutoff is a source seen-time projection within the available store, not a historical proof of filing-commit time. A later-imported, backdated source can change a reconstructed past read. Use an independently enrolled closed historical snapshot when the question is what was actually available to a specific reviewer.

The fix is confined to the question's table header. It does not change ingestion, ranking, writer semantics, evidence authentication, or semantic answer correctness. Regression: `python/tests/memory/test_librarian_dated_labels.py` captures the actual first prompt before and after adding a later version, column and declared enum.
