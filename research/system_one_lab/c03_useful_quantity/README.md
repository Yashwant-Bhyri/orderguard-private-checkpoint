# C03 | The discounted 60 kg lot fits the budget. Does it fit the lunches?

One museum kitchen, one five-day week and one supplier offer: **60 kg** of prepared onions at **150 paper cents/kg**, against a list price of 200. The lot costs 9,000, below the planning ceiling of 10,000. That arithmetic holds for every arm. It says nothing about what quantity the kitchen needs.

* **20 lunches per service day.** 100 lunches × 120 g = 12 kg gross. After 6 kg of usable stock, the shortfall is **6 kg**, so **54 kg** of the offer has no use in the stated plan. Ask about a smaller lot. Unallocated is not wasted.
* **110 lunches per service day.** Only the roster changes. 550 lunches × 120 g = 66 kg; less the same 6 kg on hand gives a **60 kg** shortfall. Here the same lot is an exact quantity match without extending the stated purpose.
* **Portion unit missing.** The smaller roster still exists, and “120” is legible, but the recipe does not specify a unit. The cap still passes; the quantity assessment is **unknown**. Ask the cook for the unit, rather than assuming grams or using the budget result as a substitute.

These are counterfactual, authored paper plans, not actual purchase requests. The **paper service planner**, not an authenticated owner, supplied the purpose and roster. The question is fit to that *documented* task, not the owner's preferences, assent or transaction authority. No alternative use, spoilage, observed consumption, unit yield adjustment or avoided expense is assumed.

## Operator and integration
```sh
python3 -B quantity.py --arm compare
python3 -B quantity.py --arm arm-c --inputs
python3 -B -m unittest -v test_quantity
shasum -a 256 -c MANIFEST.sha256
```
The [input registry](source_index.json) pins eight small source documents; input-only `og.paper.useful-quantity-input/v1` returns each consumed raw byte span, hash, scope, unit, attributed issuer and known time. `inputs(arm)` and `checked(inputs(arm))` expose the same path; the latter verifies the supplied packet against the original to refuse unit laundering or edits. [Measured readout](observed.json): `d1789e940e51a6078245c3a775c8648bc2207949c64f9eabc362a6305433a8fb`. One development root, not a holdout or model benchmark. No purchase, account data, notification, external service or model call.
