# C11 | Same work, different purpose

A fictional museum desk logged **24 one-hour activities over 70 calendar days**. At first its paper owner specified 97% preservation, 3% exhibition. Exhibition work then gradually accumulated. At the end, its last three tasks were all routine preservation. A reader who looked only at those three would miss **10 exhibition hours out of 24**, and the native cumulative detector first flagged work-18. That is a reason to review the allocation, **not** a finding of unauthorized work.

Repeat the exact same activities with a verified paper-owner amendment to 35% preservation, 65% exhibition, recorded on January 20 and effective January 21, **before** the first exhibition activity on January 22. Against the original baseline the native alarm is numerically identical in both runs. Against the duly changed baseline there is **no cumulative rate alarm**. Exhibition took 10 of 18 hours after the change; the measured distribution remains ~9.4 percentage points from target, not an exact match. A casual note proposing the same shift changes nothing. It is not the desk owner's instruction.

## Reproduce
From this directory with the checkout's existing Python:
```sh
../../../.venv/bin/python -B view.py --mode compare
../../../.venv/bin/python -B view.py --mode signed_change --full-trace
../../../.venv/bin/python -B -m unittest -v test_view
../../../.venv/bin/python -B make_paper.py | cmp - paper.json
```
[Actual measured output](observed.json) SHA‑256 `a22b7202b4b841cb513183b1b04742cd17c739a2f3a417646902972dd8f67e45`. Every per-step input is visible in [paper.json](paper.json): work code, scope, one-hour duration and recorded time. No per-action “drift” or “authorized” label was supplied. Each trace contains observed last-three category counts, out-of-style rate/count and hours since the last admitted purpose, CUSUM (original baseline and active baseline), exact target hash and total-variation mix distance.

## What runs, and why
* Calls the real [DriftMonitor.update and book_distance](../../../python/orderguard_autonomy/supervise.py) with its **unchanged defaults**. A museum work code maps to a catalogue activity class rather than a financial sector. The boolean that means “include risk-adding action” in the native module is used **only as an observation switch** for each equal, one-hour activity. No financial instrument/action is involved. In this paper transfer the native statistical units are activity counts/hours, not dollars. We call no trading control, receiver or model.
* The native monitor already compares activity against a supplied style; it does **not** itself authenticate a new purpose, date it, or decide whether to reinterpret an old alarm. The view uses the [existing Ed25519 verifier](../../../python/orderguard_autonomy/_crypto.py), an independently pinned **public, simulated** sponsor key, exact scope, previous-body hash, monotonically chained revision and both recorded/effective times. No private keys or real principal are involved. With a late-known amendment, earlier flagged work remains visible for review, not retroactively excused. Wrong-scope (even correctly fixture-signed) and tampered revisions do not change the baseline.
* This test answers a narrow operator question: “Does the pattern depart from the purpose **then on record**?” It cannot infer motives, decide which action was unauthorized, calibrate an acceptable false-positive rate for archives, or certify fulfillment simply because no CUSUM alarm occurred. A target share above the detector's 5% floor makes a category in-style for this rate test even if overused, which is why the actual mix distance is shown separately. The monitor's historical latched alarm is not a finding of ongoing misconduct. All content and keys are fictional; the local fixture signature demonstrates byte/role binding, not real owner identity.
