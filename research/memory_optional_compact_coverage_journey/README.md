# Compact-coverage comparison fixture and grader

The [preregistration](PREREGISTRATION.md) and known byte pins fix this synthetic episode before any new model output. Both protocols have the same model, same authorized eight candidate IDs and exact reference cutoff. Each protocol gets format-state counts first: verified ranked, verified empty, operational unavailable, or protocol-refused. A role enters the semantic denominator only when **both** returned verified valid output. Two fixed roles require no-fit abstention; they count for the comparative abstention rate only if both protocols are valid on that role.

Portable execution, using the actual comparison CLI under no-network permissions with the model disabled, tests label-free parity and independent grading:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_compact_coverage_journey.runner portable > "$out"
cmp research/memory_optional_compact_coverage_journey/observed-portable.json "$out"
```

Prepare exact pinned local comparison inputs without starting inference:

```sh
python -B -m research.memory_optional_compact_coverage_journey.runner prepare --destination /new/disposable/inputs --model-port 49154
```

The independently authorized operator may supply the printed JSON `cli_module` and `evaluate_args` as exact subprocess argv to the reviewed disposable `research.memory_optional_local_ranking.launch` wrapper, using the same fixed port and existing pinned qwen3:4b files. Use default verbose-first for the prespecified primary run. Do not use a shared service. Capture the scorer's redacted JSON stdout in local disposable storage, then:

```sh
python -B -m research.memory_optional_compact_coverage_journey.runner grade --comparison /disposable/capture.json
```

Use the grader's `format_coverage`, `paired_semantic_roles`, `paired_known_no_fit_roles` and `matched_semantic_totals`. In particular, null paired semantics are not zero quality or successful abstention. The test validates exact scoped IDs and reference bytes, does not claim hidden holdout custody or model comprehension, and never sends results, modifies the required lane, or activates new behavior.

The checked-in portable receipt uses the pinned formatter code with both models intentionally disabled. It records five operationally unavailable roles per arm, no scored pairs, and no evidence of how either formatter performs under inference. Five status-pair controls and three tampered-receipt checks test the grading boundary separately.

## Real local primary run

[Exact comparison](observed-local.json) and [independent grade](graded-local.json), using the prespecified verbose-first order and a disposable, pinned loopback-only Qwen3 4B service:

| Measure | Compact | Verbose |
|---|---:|---:|
| Valid responses / five attempted roles | 5 | 4 |
| Protocol refusals | 0 | 1 |
| Operationally unavailable | 0 | 0 |
| Useful references / two expected positives on four matched roles | 1 | 1 |
| Irrelevant references on the four matched roles | 4 | 4 |
| Correct abstentions / two matched no-fit roles | 0 | 0 |

Both arms used 422 canonical reference-array bytes across the four matched roles. The unmatched role is excluded from semantics, not counted as an abstention. Order and warm-up effects were not measured; the one-response coverage difference is not a reliability estimate. The change did not improve usefulness or abstention in this fixture. The portable receipt above remains a separate disabled-model control. No sends, default activation, or mandatory-lane changes.

Keep the compact codec as a research option, not a rollout candidate. The next useful experiment, if pursued, is a separately frozen relevance/no-fit decision comparison; do not rerun this fixture to select a winner.
