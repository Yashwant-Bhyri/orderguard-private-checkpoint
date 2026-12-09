# “Was this flagged then?” differs from “would we flag it now?”

The existing fictional museum desk tracked 24 hours of work. Against its originally signed preservation purpose, the native statistical monitor first raised a review at work-18. An informal note did not change that. Against its genuine, already-signed fixture amendment allowing a different work mix, exactly the same activities raised no cumulative rate alarm. Neither answer says the underlying work was authorized or unauthorized.

A separate diagnostic kept the **same first 21 activity rows** and the **same signed amendment bytes**. At the earlier read the observer withheld that document, representing a reviewer who had not received it yet. The actual monitor returned a work-18 alarm (CUSUM 7.04763). Once the early-dated amendment was supplied, recomputing those same 21 rows put work-18 under the revised purpose and returned **no alarm** (CUSUM 0). The amended calculation can be the right answer now without being what the reviewer reported then. Local delivery timing is a test assumption here; no native or human delivery receipt was invented.

The public CLI accepts a fixed pinned fixture and mode, not an independently enrolled local knowledge cut: `--mode signed_change --known-through 21` exits 2. On the in-process reader, a later source record reclassifying the same activity ID is rejected, not admitted as a revision. The original local artifact that *did* show the alert remains useful; this fixture's native reader cannot retrieve that prior report by a dated receipt. Existing fixture tests that intentionally sign a *different document with a later recorded date* answer another question. This observation created no signature, key or amendment.

**Smallest useful next change:** add a scoped first-seen/commit sequence for each exact received source revision and the signed purpose in use. A review receipt should bind that input cut and the original result. Return “what we reported then” and “what the same work means with today's evidence” as distinct reads; changes can flag an operator re-review, never an automatic blanket hold or retroactive finding of misconduct.

Reproduce without network, write access, model or order surfaces:

    /usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B research/order_engine/paper_drift_after_revision_observation_v1/check.py

[Result](witness.json), SHA-256 `adfadfd706826e2e01581a7c63dfd9773a9d313c85f5dc652c07a88ebdf18477`. [Unmodified reader](../../system_one_lab/c11_purpose_drift_view/view.py); [unchanged native monitor](../../../python/orderguard_autonomy/supervise.py). This is a bounded single-scope fixture, not a population false-alert bound, a deployed drift detector, or financial-advice policy.
