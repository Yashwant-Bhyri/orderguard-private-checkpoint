# Synthetic browser observation receipt comparator

This is a pure, standard-library model for reviewing injected observations of
the existing retirement fixture. It does not start or inspect a browser,
qualify a host, alter its sandbox, authenticate observers, or collect DOM or
frame evidence. Output is a fixed status, not a release receipt or authority
to execute anything.

Pin an independent enrollment for the exact trial, fixture, host run, capture,
arm, document, observer, and observation window. The window models the
withdrawal or restoration boundary and an exclusive stop before reconciliation.
Inputs must already share a trusted ordering domain; timestamps from separate
streams, sample receipt time, and local callback order are not a substitute.
The first DOM observation and first actually presented frame each require
coverage from the boundary with no initial gap. DOM observers, animation
callbacks and ordinary screenshots do not establish presentation.

The restore arm also needs a witnessed retirement on departure and native
trusted persisted page-show for the same document, before the review window
closes. The frame can arrive before event dispatch; it is bound to the actual
restore window, not inferred from dispatch order. This arm models retirement
**on departure**, not changes while frozen or native source watching.

Both first observations neutral yields `PASS_MODEL`. An attributable stale
first observation yields `STALE_OBSERVED`, even if its peer was not collected.
Missing, late, untrusted or unbound observations remain `UNVERIFIED`; a late
clean screenshot cannot supply an earlier observation. Authenticity, actual
browser behavior, capture completeness and approvals are external to this model.

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v research.offline_operator_browser_receipt_model.test_model
```
