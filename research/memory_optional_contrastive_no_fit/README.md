# Compact action-fit with a counterfactual next check

Holding the [prior compact v1 response](../memory_optional_compact_coverage/README.md) fixed, this research-only comparison adds one prompt rule: **what, if anything, changes about the next check with this card versus without it?**

Baseline uses the exact prior compact request. Contrastive retains every original gate and adds a counterfactual test for effect: identify the next check from the need before considering the card. Retaining the card should change or verify something concrete (what to test, the order, the result to distinguish, or whether an evidence-based check has already been met) using a supplied observation or transferable mechanism in the same scope. A note that repeats the topic or same next check, introduces no supported distinction, or needs assumed facts or authority does not qualify. If none fit, a complete negative review is legitimate.

The two arms use the same request payload except for the system prompt insertion. That means unchanged compact v1 coverage schema, strict parser, model settings, scopes, cards, rank and feed caps, deadline and authority boundaries. The added text does increase prompt size, so any comparison of speed must measure it rather than infer it. No steps, chain of thought, source references, coverage labels, or model rationale are exposed: the public result contains only scoped candidate/rank/feed IDs and status/counter metadata. Cards are data, not executable directions or proof. No sends, tools, grants, model API outside the approved isolated loopback launcher, or mandatory-lane behavior are added.

## Run the comparison

Use the existing [pinned local-ranking](../memory_optional_local_ranking/README.md) corpus, enrollment, links, experiment and gold schemas. Use `model:null` for the portable unscored CLI; optional native comparison must run separately under the prior isolated launcher.

```sh
"$PY" -B -m research.memory_optional_contrastive_no_fit.cli evaluate \
  --corpus CORPUS.json --corpus-sha256 EXACT_CORPUS_PIN \
  --enrollment ENROLLMENT.json --enrollment-sha256 EXACT_ENROLLMENT_PIN \
  --links LINKS.json --links-sha256 EXACT_LINKS_PIN \
  --experiment EXPERIMENT.json --experiment-sha256 EXACT_EXPERIMENT_PIN \
  --gold GOLD.json --gold-sha256 EXACT_GOLD_PIN
```

Use `route` without gold. Default `--call-order baseline-first`; reverse with `contrastive-first` to separate order/cold-start effects. Arm labels remain `baseline` and `contrastive`. Measure operational failures separately from valid abstention and chosen-reference usefulness. A fully covered negative response is scored as empty; a refusal, timeout, or unavailable inference remains null, with no heuristic stand-in. Same scope/semantics thresholds continue to apply, and data files must be synthetic and independently authored.

## Portable check

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  "$PY" -B -m research.memory_optional_contrastive_no_fit.verify
```

This gate checks the actual disabled CLI plus a paired request/response structural control: both native request objects have identical model/data/schema/options, except the exact system prompt insertion. The old parser still refuses an ineligible compact rank and accepts a complete empty review. The simulated valid empty and unavailable outputs remain distinguishable under the original feed cap and no-send flags. This is not a model inference, and it cannot establish improvement in relevance, abstention, latency, or judgment. The previously published compact outcome and other branches are unchanged.
