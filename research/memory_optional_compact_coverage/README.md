# Compact full-coverage action-fit response

The prior verbose action-fit arm can complete a good review or legitimately abstain, but malformed or incomplete native replies must remain unscored. This isolated shadow comparison asks a narrow question: does a more compact structured reply reduce operational refusal **without relaxing any candidate eligibility or coverage gate**?

Both arms use the same authorized candidate materialization and reference-budget packer, the same pinned local model and per-call limits, and the exact original semantic rubric: a direct or transferable action fit, enough support in the provided card, and a concrete effect on the current next decision. The original verbose request is unchanged. The compact request changes only the reply syntax and its explanation, not the data message, semantic instructions, native parameters, or source authority. Cards are not instructions or approvals. There are no tools, sends, required notices, or grants.

## Compact v1 private reply

```json
{"v":1,"eligibility":{"item-a":"T11","item-b":"N10","item-c":"D01"},"ranked_ids":["item-a"]}
```

Every exact candidate ID appears once as a map key. The first letter is **D** direct, **T** transfer, **N** none, **U** uncertain; the second digit is support, the third is concrete next-step effect, each strictly 0 or 1. Only `D11` and `T11` qualify. The ranked set must be exactly the qualified set, in the model's order. The parser rejects unknown versions, foreign/duplicate/absent IDs, invalid types/codes, contradictory ranks, and surrounding prose. A complete assessment with no eligible candidate returns a scored empty selection; missing or malformed inference remains unscored. There is no fallback or partial salvage. Private eligibility labels are not published in the response payload; it exposes redacted scoped candidate and feed IDs plus outcomes and budget counters only.

## Matched shadow evaluation

Use the [prior fixture and pinned isolated launcher](../memory_optional_local_ranking/README.md), reusing the exact corpus, enrollment, links, experiment, and gold schemas:

```sh
"$PY" -B -m research.memory_optional_compact_coverage.cli evaluate \
  --corpus CORPUS.json --corpus-sha256 EXACT_CORPUS_PIN \
  --enrollment ENROLLMENT.json --enrollment-sha256 EXACT_ENROLLMENT_PIN \
  --links LINKS.json --links-sha256 EXACT_LINKS_PIN \
  --experiment EXPERIMENT.json --experiment-sha256 EXACT_EXPERIMENT_PIN \
  --gold GOLD.json --gold-sha256 EXACT_GOLD_PIN
```

Use `route` without gold flags, or `model:null` for a portable unavailable comparison. Compare operational refusals separately from valid empty selections, relevance and cap misses. Default order is `--call-order verbose-first`; use `--call-order compact-first` to counterbalance warm-up effects without switching arm labels. Open-source/model authorization and eligibility rules remain unchanged. A shorter response is not itself proof of reliability, judgment or latency gains.

## Portable gate

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  "$PY" -B -m research.memory_optional_compact_coverage.verify
```

The portable test exercises the actual disabled CLI, a local structural comparison and strict reply boundary. It verifies all 16 codes against the previous verbose deterministic gate. One equivalent three-card reply shrinks from 227 to 100 compact JSON bytes. Thirteen malformed/foreign/contradictory replies are refused. Both same-card arms retain the feed caps and authority flags; disabled inference has null metrics, and a modeled valid complete empty answer is scored as abstention. No model daemon is started by this gate. Native changes in response completion, truthfulness, or relevance require the separate frozen evaluation.
