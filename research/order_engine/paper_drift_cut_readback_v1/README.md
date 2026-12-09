# Did we raise this review, or would we raise it now?

**We raised it in the earlier paper report.** With the same records and the evidence admitted at the time of that report, the native monitor reproduces the review at work-18. With a later-admitted signed change of purpose, those same 21 activities no longer trigger a review. That is a change in interpretation, not a change to the report, proof of misconduct, or permission to act.

| Public read | What the independent check could establish |
|---|---|
| Recorded / old | The exact 1,128 saved bytes are at [4454,5582) in the [earlier artifact](../paper_drift_after_revision_observation_v1/witness.json). They are a **summary**, not the full original trace or evidence the owner received it. |
| Replay / old | The old scoped prefix contains only receipt 1. Re-running now returns that same summary and the exact full native digest already recorded earlier. Work-18 statistic: 7.04763; review. |
| Recompute / later | The fixture's next local receipt admits the identical public signed amendment, effective Jan 21, before the Feb 24 activity. Same 21 rows; at work-18 the revised statistic is 0, no review. Neither result overwrote the archive. |

We verified the two public signatures, their predecessor link, scope, exact physical source bytes, prefix membership and frontier separately from the public reader. Missing receipt, a transcript claiming a change, missing/wrong operator pin, an unenrolled book, and asking for the historical report at the later cut all returned no result. There is **no positive second signed book** in this source. Finite membership, not global absence. The local receipt clocks were sampled during fixture enrollment in December 2026, **not** proof of real-world delivery or knowledge in 2025.

[Preregistered conditions](preregister.md) · [Independent result](observed.json) · [Actual operator reader](../paper_drift_known_cut_v1/read.py). No simulator, writer or signing in this checker. We did not measure drift sensitivity/false alerts across independent histories or demographic groups.

From the Bud checkout on the Mac:

    /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' .venv/bin/python -B research/order_engine/paper_drift_cut_readback_v1/readback.py

Both runs returned SHA-256 **4064999e697a521cd7c1e9cd521a3dfefc5fba0e371913966068dbb241af0b8c**. The file takes a second clean read of the archived report after the retrospective queries. No deployed multi-book capability, authorization, or real notice is implied.
