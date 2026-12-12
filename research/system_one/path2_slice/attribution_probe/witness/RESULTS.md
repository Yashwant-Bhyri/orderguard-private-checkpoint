# A speaker-and-scope witness stopped two false attributions; the model still interpreted the words

Six fresh localhost Qwen3 4B decisions, no provider or humans. The code and reference outcomes were frozen at `613e20cd` before the run. The model saw the same paper witness as the presenter. We did not invoke the model a second time for the filtered result.

| Six correlated public cases | Supported owner claims | Unsupported owner claims | Appropriate abstentions | Needless abstentions | Invalid |
|---|---:|---:|---:|---:|---:|
| Model's unaltered decision | 2 | 2 | 2 | 0 | 0 |
| Same decision, admissibility check | 2 | 0 | 4 | 0 | 0 |

On the same declarative words under a different author or collection, the raw model still claimed owner adoption. Checking the separately pinned fictional registry withheld both. The two supported owner-target claims remained visible. On the one-off and unadopted suggestion, **the model itself abstained**. No phrase classifier made those decisions. Indeed, the tests deliberately feed the presenter a wrong positive on an enrolled same-scope suggestion: it passes that wrong judgment through. The metadata check does not solve that semantic failure mode. On missing proof, the output means “not established by this file,” never “the owner did not decide.”

These are row-paired diagnostics on one newly written public museum family and one model. Fixture-generated enrollment digests are not actual signatures, owner authentication, general effectiveness or a product integration. Keep evidence-only as default. Before any real adoption, verify the proposed claim display against a genuine producer-attested, independently scoped record and a separate challenging semantic sample; never let advisory prose become authority.

To reproduce from this directory, run `python3 -B -m unittest -v test_witness` then `python3 -B trial.py score observed.json`. See the separate, unchanged [first diagnostic](../RESULTS.md) for the original four formatting failures and three false direct-owner attributions. A new optional local model run uses `trial.py run-local`; never overwrite the published measurement.
