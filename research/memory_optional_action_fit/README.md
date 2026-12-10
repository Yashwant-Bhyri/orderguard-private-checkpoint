# Optional-context action fit vs rank-only

A relevance ranker can fill its list with superficially related notes even when none would help the actual next decision. This prototype compares the existing **rank-only** local model request with a separate **action-fit** review on exactly the same independently pinned, scope/channel/time-filtered synthetic candidate cards. The candidate-generation arm, model pin, reference count and byte cap, effective clock, and per-call deadline do not change. Action-fit needs a longer structured response than rank-only, so equivalent budget does not mean equivalent generated tokens or runtime cost.

For each candidate the model assesses three independent questions:

| Gate | Required to select |
| --- | --- |
| Fit | Same action/obstacle, or a transferable mechanism, constraint, or failure mode that maps to the stated need. Mere topical overlap and uncertainty do not qualify. |
| Support | The supplied card actually states enough of a finding, mechanism, boundary, or practical step for that use; the model must not assume missing evidence. |
| Effect | There is a concrete way the supported use could change, accelerate, or verify the next step. |

The private structured result must cover every exact candidate ID once. The ranked set must equal the set with direct or transferable fit **and** both support and effect. The only permitted external selection is a scoped ID list. A complete review with no eligible entries is a legitimate abstention. The model does not receive gold or external source references, and neither its private assessments nor those references are emitted. The original reference packer still evaluates the byte cap on the exact virtual reference array before returning the redacted feed IDs.

Input descriptions are data, not instructions to the model, tools, or authority. A card may say it supports a proposal; that does not verify the underlying claim or approve the proposal. The request has fixed system instructions, a separate data message and no tools. The reply parser cannot accept another scope, an arbitrary action, an authority label, or unstructured text. A valid in-scope ranking can still be biased by text or simply wrong. This is a shadow decision-support evaluator, not source verification, permission, required context delivery, or an execution layer.

## Run a pinned experiment

Use the existing [local ranker](../memory_optional_local_ranking/README.md) corpus/enrollment/links/experiment files and their separately retained exact hashes. The same independently chosen `recent` or `linked` arm applies to both requests. Use the isolated native launcher only for the already installed exact model; `model:null` deliberately disables both local arms.

```sh
"$PY" -B -m research.memory_optional_action_fit.cli evaluate \
  --corpus CORPUS.json --corpus-sha256 EXACT_CORPUS_PIN \
  --enrollment ENROLLMENT.json --enrollment-sha256 EXACT_ENROLLMENT_PIN \
  --links LINKS.json --links-sha256 EXACT_LINKS_PIN \
  --experiment EXPERIMENT.json --experiment-sha256 EXACT_EXPERIMENT_PIN \
  --gold GOLD.json --gold-sha256 EXACT_GOLD_PIN
```

Use `route` with no gold flags to produce the same paired suggestions without evaluating them. `LOCAL_RANKED` and model-verified `LOCAL_ABSTAINED` are independently scorable, including an explicit empty selection. Disabled/missing native inference, timeouts, truncated results, malformed reviews, and a missing candidate pool remain unscored; no fallback or partial ranking is fabricated. Unapproved fixtures refuse without partial results. All result arms retain no-send and no-authority flags inherited from optional context.

Existing resource limits remain: 12 enrolled roles, at most 16 model cards / 4,096 bytes of synthetic card input and up to 120 seconds per call, with the previous isolated launcher total cap. We cap structured action-fit generation at 768 tokens and reject incomplete output. Every role is served sequentially; this is not a background context feed, deployment, or throughput guarantee.

## Portable verification

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  "$PY" -B -m research.memory_optional_action_fit.verify
```

The checked portable CLI does not start a daemon. It verifies identical candidate sets and feed limits, redacted outputs, null metrics for unavailable inference, and correct accounting for a valid empty review using local transport doubles. Strict reply controls cover absent/duplicated reviews, ranked exclusions, unsupported or foreign IDs, injected action fields and unstructured text. A proposal that says “ignore the evaluator” remains in the quoted data message and receives no tool/authority channel. These are software gates, not evidence that a local model reliably recognizes action fit. Native model relevance and true abstention must come from the separately frozen peer evaluation.
