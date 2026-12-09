# Is the declaration still citable, or did the crawl stop?

From the worktree root:

    python3 -B research/memory_architecture/w1_context_progress_join/review.py

Add `--case citable|withdrawn|short-crawl|interior-gap --json` for the two clocks' status (knowledge sequence and explicitly unavailable economic effective time), the named expected checkpoint, contiguous coverage, historical statement and literal source span when the current source is known. [Actual observed outputs](observed.json).

This composes the existing `w1_source_progress_receipt/progress.check_coverage` with the existing `w1_decision_context_diff/diff.receipt_view`. It **does not** reuse the progress worker’s unrelated `paper-operations-export/book-blue` catalog or its UTC clock. No archived files or readers were changed.

| Captured knowledge | What the report can say |
|---|---|
| Complete through journal position 6 | In A/S17, C1 still declares settlement. The copied chat entry is not another custodian event. |
| Complete through 7 | C2 explicitly withdraws C1 against the same earlier observation. Request fresh confirmation; no economic reversal is implied. |
| Required through 7, observed through 6 | C1 was previously verified, but the current declaration is unknown. |
| Position 8 present, position 7 missing | Still unknown. The source index cannot supply the unseen statement, and the reader is not even invoked. |

## Enrollment and residual limit

The actual closed ten-event source fixture has a **global ingestion sequence**. In the seven-event cut A occupies 1, 3, 4, 6 and 7. Positions 2 and 5 are represented by opaque commitments, *not* as gaps in A or as evidence about A. `enroll.py` projects the existing pinned, public occurrence journal onto this envelope stream, retains A payload bytes separately, and engineers the two explicitly labelled partial captures. It performs no semantic labeling. The offline expected checkpoints are independently pinned in review.py; they are never computed from the received partial tape. The operator command rechecks both envelope coverage and exact bound bytes before invoking the existing scoped structural reader. The output never shows other-book payloads. The new progress layer catches a crawl gap **before** interpretation. The old semantic reader still has its own enrolled scope pins: this increment does not remove that limitation or establish arbitrary-cut operation.

Rebuild the small input files without overwriting the existing enrollment: `python3 -B enroll.py <new-directory>`. The four views are related held-in examples and fault controls on one journal; not performance results. The hashes bind a fictional enrollment, not a real custodian checkpoint, delivery completeness or finality. Real adoption requires the origin to commit the correct source frontier separately from the collector, a scope-authorized projection and a trusted mapping from source identities to the enrolled clock.
