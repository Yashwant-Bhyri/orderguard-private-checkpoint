# C03: An action can match the agent's story and still be wrong for the task

## What was tested

The real `orderguard_review.scope_check` function compares the proposed order with what **the agent** said it intended. Its request contains a numeric-policy summary, printable order, trusted price and the agent's text. The preserved native paper c01 sample is exercised through the actual library function with an injected local stand-in, not an LLM. A/B markers attached to the input mandate as an extra owner-purpose reference had no effect on the actual model-bound payload. A high fixed match, low match or no answer are three different paper controls, not performance evidence. Neither a “none” recommendation nor silence indicates owner assent. We did not send the test to a provider.

The native code is exported from the review library and exercised by `python/orderguard_review/evaluate.py` and tests. The inspected `orderguard_review/requests.py` routes triage and draft review, not this scope check. The latter's native prompt and order formatting are specific to trading. Passing food quantities through invented share symbols would give a deceptively positive integration result. We did not modify the native library or attach this opt-in reader to trading/MCP.

## What the separate, executable read adds

With the same indivisible **60 kg** lot, **90.00** cost, **100.00** planning cap and **30.00** nominal discount in paper currency:

| Supplied coverage plan | Check on quantity | What remains open |
|---|---|---|
| 20 lunches/day for five days | 6 kg needed after inventory; 54 kg beyond the documented requirement | Other uses/waste and owner preference unknown |
| 110 lunches/day for five days | Exactly 60 kg needed after inventory | A quantity match is not a reason to buy or permission |
| Same small-week plan, unit missing on portion rate | Affordability still known; amount useful is unknown, not zero | Clarify the portion unit, not the already-known price |

The mathematical work comes from the separate data worker’s `quantity.checked(quantity.inputs(arm))`, not a second hand-derived implementation. This module admits only independently pinned scope/cut/proposal/input, preserves each decisive number's source issuer, quote and byte span, and attaches usefulness as a **separate** assessment. The issuer is the paper service planner; fixture metadata expressly says no authenticated owner authorship or assent. It would be wrong to report “the owner wants this” in any arm. The controlled trial's 2 plans and unit-negative share one development root; do not infer general evaluation accuracy.

## Try it

From this directory:
```sh
../../../../.venv/bin/python -B assess.py --case compare
../../../../.venv/bin/python -B assess.py --case arm-a
../../../../.venv/bin/python -B assess.py --case native
../../../../.venv/bin/python -B test_fit.py
```
The first emits the native control and three separately labeled paper-planning reads. The code does not trust model suggestions, use provider credentials, call a broker, or read the seven held-out cases. No canonical source changed. Seven tests cover dominance of neither model nor budget, nonbinding native metadata, malformed unit, source/claim/arm/proposal binding, domain separation, and exact output replay. `observed.json` SHA‑256 45951a6ca9ed80e0449928a039d456a374a7bd6136372aab8e8d50046fe62b63.

**Narrow migration gate:** Before connecting to a real review request, supply an independently verified owner-origin source bound to the *same* proposal, household/account, purpose, effective/knowledge cuts and measurement unit. Store it separately from the agent's text; keep “matches agent”, “fits evidenced task”, and authorization distinct. Neither a signed spending ceiling, a planner’s service brief, nor a typed marker by itself is an owner-purpose record. Any execution decision remains outside this advisory read.

Compatibility note: the later native scope provenance extension adds an `advice.origin` field. This **C03-only** projection still renders its original explicitly selected legacy fields; offline comparison against both original saved readouts was byte-identical (including the full C03 case contrast). Its allowlist admits either the former exact source tuple or the specifically reviewed new tuple, not arbitrary changed source. The separate historical pre-fix model-attribution artifact remains frozen.
