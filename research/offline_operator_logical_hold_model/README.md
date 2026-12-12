# Synthetic logical-hold endpoint comparison

`compare_hold_endpoints(expected, before, after)` compares independently
enrolled expectations with injected boundary observations. It binds each
jobs/inbox observation to the same case, book, generation, review, job and
attempt, its enrolled store, and its before/after phase. It requires the
target pending tuple and exact prior completion bytes, the enrolled sibling's
exact prior completion and observed absence of sibling pending, and the
notice and exact inbox watermark. A healthy separate book is not the sibling.
Completion bytes are opaque and compared byte-for-byte.

- `MATCHED_ENDPOINTS`: both complete, attributable inputs equal the enrollment.
- `OBSERVED_MISMATCH`: complete, correctly bound inputs disagree with the enrollment.
- `UNVERIFIED`: inputs missing, incomplete, ambiguous, malformed or bound to a
  different scope, store or phase. This takes precedence over mismatch: one
  conclusive database comparison doesn't fill a hole in the other one.

All attribution and each store's internal snapshot must be supplied by a
separate authorized observer. This model authenticates no observer, performs
no reads or writes, and proves no continuous hold, cross-store transaction,
absence of transient mutation, delivery, approval, or action authority. A
successful card or exit cannot substitute for these inputs. The result
contains no evidence bytes or identifiers.

From the repository root (Python 3.10+, standard library only):

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v research.offline_operator_logical_hold_model.test_model
```
