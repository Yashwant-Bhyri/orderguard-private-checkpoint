# Paper review and reserved hold: a capacity differential

One owner sees two requests described as “on hold.” One is waiting for a decision and has not claimed budget; the other is a paper order that already reserved budget. A shared unqualified HOLD field either starves good requests or permits oversubscription. Preserve source, hold kind, confirmed and reserved amount separately, with account, policy revision, decision time, release basis and whether new admissions are still permitted.

## Evidence on 2026-12-09

**Reference comparison.** Same $1,000 cap, zero initial spend and $600 request. In the non-reserving branch a competing $500 fits, so approval of the original $600 cannot bypass a fresh capacity check. In the reserving branch that $500 does not fit. The competing $500 in the reference is modeled as a completed charge, not a claim that Python ALLOW fills an order. A Python ALLOW creates a working reservation, not a fill. Nine named reference cutpoints have hand-written expected values; a deliberately wrong spent/reserved split is detected even though the total is unchanged.

**Real native paper receiver** (six cutpoints, each checked against expected row amounts, headroom and revocation state and independently verified using the ledger verifier). Fixed same-day clock, single synthetic symbol, in-memory SQLite, no issuer, credential or external service:

| Event | Spent | Reserved | Arithmetic room | Observed |
|---|---:|---:|---:|---|
| Step-up for $600 | $0 | $600 | $400 | held |
| Different $500 request | $0 | $600 | $400 | daily cap refusal |
| $600 approval without challenge or passkey | $0 | $600 | $400 | invalid approval; nothing released |
| Different $400 request | $400 | $600 | $0 | filled, at cap |
| Local mandate revoked | $400 | $0 | $600 | mandate-wide revoked event; original local held order became cancelled |
| New $100 request | $400 | $0 | $600 | mandate revoked; no fresh authority |

Release evidence here is a **local mandate revocation plus local cancelled row**, not a venue cancellation or an invented per-order reason. Revocation removes an unsent local hold, preserves an existing fill, and prevents further admissions on the revoked mandate. Do not interpret arithmetic room as permission to spend. One same-day policy only; daily room is not cross-day position capacity.

**Python callback**: the real `AdmissionController.resolve_hold` with an instrumented admission boundary executed three cases: rejection does not call admission; approval re-enters admission exactly once (current $500 room refuses $600, current $600 room permits it at the boundary). This does **not** test the real underlying admission decision. Inspection of `python/orderguard_autonomy/admission.py` lines 359–370, 512–519 confirms the HOLD path returns before reservation and the resolution calls admit again. `receiver/core/receiver-core.ts` lines 303–312, 491–505, 655–689 implement the native coverage. Existing full-controller example `python/tests/autonomy/test_autonomy_admission.py::test_stale_state_and_review_threshold_hold_rather_than_refuse` was read, not executed here.

## Reproduce offline from this directory
```sh
python3 -B -m unittest -v test_projection.py
python3 -B projection.py
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../../../python ../../../.venv/bin/python -B review_callback.py
# Existing local installed dependencies only. If present in this worktree, omit NODE_PATH.
NODE_PATH=/Users/yash/Orderguard/orderguard/node_modules TSX_DISABLE_CACHE=1 node native.cjs
```
Expected: two unit tests pass; nine reference cutpoints in `reference_observed.json`, three callback checks, six native cutpoints in `native_observed.json`. No network calls, real orders, GPU, API, generated signing keys, real passkeys or imported secrets. No product code modified.

## Next gate
Complement rather than merge the two products: add the producer-qualified hold kind and reserve amount to a paper event projection, then compare real emitted Python and native receipts against separately scored expected prefixes. Reject a generic HOLD when its producer, amount or release basis cannot be established. Do not promote this small experiment to signed-proof, end-to-end, concurrent, restart, venue or load evidence; those are separate gates.

## Bounded follow-up: executable typed reporting gate

Two source-specific, **read-only** reporting adapters now operate in this scratch directory. They emit a tagged result, a reserved amount (integer cents or unknown), an optional release reason, and `grantsAuthority=false` on every path. Unknown amounts stay null, never zero.

- `typed_review.py`: a current controller-owned pending request paired with a typed HOLD receipt lacking a certificate or reservation reports **awaiting review, reserved $0**. A pending ID is local, so the current pending entry must also match the exact original request object under the ledger lock. A disappeared entry, a plain “hold,” conflicting reservation evidence or an ID from the wrong request yields **unavailable**, not evidence of cancellation. Five adapter checks use constructed local receipts/current entries, not fully signed admissions. No claim of reconstructing historical Python review queues.
- `typed_native.cjs`: reads the native receiver directly. Checks mandate/client-order binding, ledger verification, an **exact** externally supplied sequence and hash (not merely prefix membership), held-origin event and row, and checks the head again after reading. A valid native HELD is a **$600 reservation**. A verified later local revocation plus a matching cancelled order and no competing per-order disposition can report **released $600, remaining reserved $0, reason mandate_revoked**. A clean fill is not a hold. Prior evidence cannot stand in for a newer cut. Approved and policy-change histories are deliberately not supported in this narrow gate.
- Eleven native reporting checks passed, including $600 held, invalid approval, wrong book, unknown/mismatched cut, exact newer cut, stale pre-cancel pin, post-cancel release, and a simulated mid-read change. The first native pass exposed a real adapter mismatch: the receiver exports event payloads as JSON **strings**, not objects; the adapter now parses the strings and fails closed on parse failure. Output: `typed_native_observed.json`.

```sh
PYTHONPATH=../../../python ../../../.venv/bin/python -B -m unittest -v test_typed.py test_projection.py
NODE_PATH=/Users/yash/Orderguard/orderguard/node_modules TSX_DISABLE_CACHE=1 node test_typed_native.cjs
```

Trust boundary: native tests independently captured the expected ledger cut from the same genuine local in-memory receiver and held it across changes. This is **not** a remote attestation, an independently stored checkpoint, proof of production freshness across machines, or a multiprocess atomic snapshot. The simulated mid-read transition tests reporting behavior only. Python receipt association assumes a trusted in-process caller; it is not a transport/edit-proof proof of identity. No integration, live APIs, keys or product edits.
