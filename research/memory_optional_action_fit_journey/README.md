# Action-fit comparison: frozen cases and an independent grader

See [the preregistered synthetic tasks](PREREGISTRATION.md). The eight eligible IDs, four tasks, three positive labels and one true no-fit case are bound by exact input digests. Both policies get the fixed recent pool and caps of 185 compact reference-array bytes and three references per role. The two analogy tasks share only function words with their respective clue descriptions.

Portable execution uses the actual comparison CLI with model disabled and kernel network denial. It checks identical label-free routing, that no-inference statuses stay unscored rather than becoming abstentions, and that the independent grader refuses tampered receipts. It does not start a daemon or simulate model behavior.

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_action_fit_journey.runner portable > "$out"
cmp research/memory_optional_action_fit_journey/observed-portable.json "$out"
```

To prepare input files for a separately authorized isolated local run, choose a **new** disposable directory. This command only writes pinned synthetic inputs, prints the scorer CLI args and never starts inference:

```sh
python -B -m research.memory_optional_action_fit_journey.runner prepare --destination /new/disposable/input --model-port 49154
```

The separate kernel-sandboxed operator can route using the printed JSON `cli_module` and `evaluate_args` fields as a subprocess argument vector. Prefix its Python invocation with the already reviewed `research.memory_optional_local_ranking.launch` wrapper using the same port and preinstalled exact model. Capture the scorer's JSON stdout without transcripts. Do not point this command at a shared model service. Grading accepts only the scoped policy results, checks exact returned IDs and bytes and independently compares the labels. With no complete pair the paired totals are null, not zero:

```sh
python -B -m research.memory_optional_action_fit_journey.runner grade --comparison /disposable/captured.json
```

Use `--expect-live` when requiring every role/policy to be scored, not to reinterpret a technical failure as bad ranking. The grade tracks bounded reference selection and a deterministic next-check analog, not actual agent decisions, production throughput or private holdout performance. No sends or required-lane mutation are involved.

The checked-in portable receipt uses the final action-fit scorer modules, with the model disabled and network denied. It verifies the entry contract and labels but says nothing about comparative model quality.

## Actual paired local run

The lead ran one disposable loopback-only pinned Qwen3 4B evaluation on the frozen fixture using the launch recipe above. The two policies saw the same eight scoped cards per role and the same cap (3 references/185 canonical reference bytes). See [exact comparison](observed-local.json) and [independent grade](graded-local.json).

Only 2 of 4 roles yielded valid outputs from both arms. On that matched subset each returned 0 useful references, 2 irrelevant references, and 176 reference-array bytes in total. Both missed the same useful low-overlap case and returned the same irrelevant card on the no-fit task; neither abstained. The action-fit arm returned two invalid-review refusals, unscored, not abstentions. Rank-only independently found 2 of 3 positives across all four roles, which is not comparable to the two-role matched total. No gain was demonstrated. No sends, required-context changes, hosted inference, or default changes.

Next, if pursuing this model, separate response reliability from semantic selection: compare a shorter structured decision format that preserves allowlists, explicit empty and fail-closed invalid responses, then preregister an independently authored, different family to test no-fit and low-overlap selection. Do not tune or rerun this fixture for a positive headline.
