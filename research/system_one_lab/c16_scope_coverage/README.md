# C16 | “No false holds” or no opportunity to measure them?

On the native evaluator’s 24 **public, project-authored** scope examples, a deterministic double returned no answer for the first 12 and a fixed high mismatch for the next 12. The input order means the unavailable group was all 12 matching cases. We did not recompute labels. This deliberately lopsided read is an accounting witness, **not a model performance result**.

| Public class | Submitted | Scored | No advice | Holds / scored cases | Conditional accuracy |
|---|---:|---:|---:|---:|---:|
| Matching | 12 | 0 | 12 | Not measured (0 opportunities) | Not measured |
| Mismatching | 12 | 12 | 0 | 12/12 | 12/12 |
| Both | 24 | 12 | 12 | 12/12 | 12/12 |

The existing native report says `n=24, no_advice=12, accuracy=1.0, hold_rate_on_matching=0.0`. Its CLI does show the total no-advice count but labels accuracy only “accuracy” and gives no per-class scored denominators. All 12 scored answers happened to match their public labels; **12 of 24 submissions got a scored correct answer**. These are different quantities. The other 12 have no answer and count neither as errors nor as correct. AUC is undefined because one class has no scored examples.

**Concrete publishing consequence:** the existing site builder's isolated `scope_false` expression formats the missing matching-class opportunity as **“0%”**. A second real issue prevents claiming that this page actually publishes that value: the earlier site expression for `scope_auc` formats `None` as a floating-point number and raises `TypeError` on this input. We called only those scalar formatter expressions, **not** the site builder; no site or archived report was read as an evaluation result or rewritten.

**Proposed migration:** extend the original evaluator additively with submitted/scored/no-advice by class, scored correct/incorrect counts, and explicit numerator/denominator pairs. Report undefined conditional rates as null, not zero, and render “Not measured (0 of N scored)”. Keep a real zero for zero holds when at least one matching response was scored. Expose scored coverage beside conditional accuracy; if a product needs a mandatory-answer penalty, define that separately. Close the nullable-AUC formatting gap at the same time. The native loader and site remain unchanged in this packet.

**Run** from this directory: `../../../.venv/bin/python -B report.py --run`; `../../../.venv/bin/python -B -m unittest -v test_coverage`. [Reproducible output](observed.json) SHA‑256 `22199ab255f822709190a775b4eac14103f41b1be288182805926cb72e09f746`. Uses [native evaluate_scope](../../../python/orderguard_review/evaluate.py), [the existing public scope set](../../../python/orderguard_review/labelled_scope.py), native per-call scope checks and [the publisher source](../../../scripts/build_site_data.py). All 24 native origin receipts correctly classify the local injected caller as unverified, not a live model; the test harness separately knows it only ran a fixed function. No model, online calls, money, sealed set, site build or notifications.
