# Contrastive compact no-fit: grade a renderer-only counterfactual

Use the [preregistered, independently authored synthetic episode](PREREGISTRATION.md). The renderer twins share the exact same candidate IDs, scope, grants, poll time, pull terms, whole task text and caps apart from the model-visible renderer token: SVG versus PDF. Both arms use compact full-coverage output and the same local model. The report separately tracks verified ranked/empty, operationally unavailable, and protocol-refused roles. Only both-valid roles contribute semantic scores.

A correct applicability contrast requires both twins valid in both arms. For an arm to pass, it must return the exact useful SVG reference for the SVG twin and produce a genuine empty result for the PDF twin. An unavailable or refused reply is not a correct abstention. The second no-fit audio role and low-overlap orientation precedent test different boundary cases; an exact reference implies only that its preregistered next-check analog was exposed.

Portable, using the actual pinned comparison CLI with no model and network denied:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_contrastive_no_fit_journey.runner portable > "$out"
cmp research/memory_optional_contrastive_no_fit_journey/observed-portable.json "$out"
```

The portable receipt has four disabled/unavailable roles per policy, zero matched semantic roles, null semantics and a null twin comparison. Three explicitly tampered receipt checks and six pure pairing/status controls protect those boundaries. This is not a native result.

To prepare exact files for a separately authorized disposable local comparison, choose a new directory. This command does not start inference:

```sh
python -B -m research.memory_optional_contrastive_no_fit_journey.runner prepare --destination /new/disposable/input --model-port 49154
```

Use printed JSON `cli_module` and `evaluate_args` as subprocess argv to the reviewed `research.memory_optional_local_ranking.launch` wrapper with the same port and its exact preinstalled Qwen3 4B files. Do not point at a shared service. Primary order is default baseline-first; no exploratory reversal or label change is required. Capture only the comparison's JSON stdout. Then grade independently:

```sh
python -B -m research.memory_optional_contrastive_no_fit_journey.runner grade --comparison /disposable/captured.json
```

Use `format_coverage`, `paired_semantic_roles`, `paired_known_no_fit_roles`, `matched_semantic_totals`, and `applicability_counterfactual`. No actual inference, old fixture replay, holds, non-fixture inputs or network access occurred in the journey validation.

## Actual isolated local run

[Exact comparison](observed-local.json) and [independent grade](graded-local.json) preserve one prespecified baseline-first run with pinned local Qwen3 4B. Same codec, eight scoped cards and output cap; only the decision rubric differed. No operational unavailability.

| Measure | Baseline | Contrastive |
|---|---:|---:|
| Valid responses / 4 roles | 3 | 4 |
| Protocol refusals | 1 | 0 |
| Matched useful references / 2 expected positives | 1 | 1 |
| Matched irrelevant references | 4 | 4 |
| Correct abstention / 1 paired no-fit role | 0 | 0 |

Both returned 401 canonical reference-array bytes across the three matched roles. Both found the relevant SVG reference but failed to abstain on the otherwise identical PDF twin. Neither surfaced the matched low-overlap target. The other no-fit role was not valid on both arms and is outside the paired denominator. One extra valid response is not an established reliability gain, particularly with order held fixed. No sends, mandatory lane changes, or default activation.

Do not escalate this rubric or rerun familiar cases to select it. A distinct next research step would be typed applicability supplied by verified source metadata and a separate treatment for unknown applicability, compared against the current shadow ranker. Keep the ability to suggest genuine low-overlap analogies when the relevant mechanism is not captured by a field.
