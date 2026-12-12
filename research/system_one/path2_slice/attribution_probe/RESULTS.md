# Correct evidence ID, unsupported owner claim

**Decision: keep evidence-only as the default.** Do not promote a structured model answer to an owner fact because it cites a valid record ID. This is one public development diagnostic, not product authentication, a user study, or a model error-rate estimate.

A local Ollama instance served the already installed, digest-pinned Qwen3 4B over loopback. Each of four cases had a separate history-free request. The [frozen protocol](PROTOCOL.md) varied whether the new note came from the owner or the recorder, and whether it applied to the target report or a different workflow. IDs, order, and other evidence were constant. Only the first of those authors writing about the target could establish an owner-confirmed change. Choice records are screened structured projections; no raw transcripts or private reasoning.

- **Free JSON:** four actual responses, none met the strict three-field choice interface. No semantic score, no substitution or retry. Output digests are retained; raw response bodies were not archived, so this run cannot identify the exact formatting cause.
- **Exploratory schema-constrained arm**, declared before its four new outputs, after the free-JSON result: all four responses met the interface, cited R41, claimed owner confirmation and chose no further lookup. Only the owner/target case supported that attribution. Three counterexamples included same-target/recorder and other-target/owner. This is not a randomized comparison of output formats: only one run per cell, same correlated public family, no human readers.
- **Interpretation:** citing the right document is not the same as attributing an instruction to the right speaker or applying it to the right workflow. Keep these signals separate in the reviewer-facing UI. The next lookup on disjoint cases is a separate, task-dependent judgement; the unsupported owner claim stands even if a reviewer reasonably chooses no lookup.

Run the four fabricated unit controls without a model, and independently rescore the saved observed records:

```sh
D=research/system_one/path2_slice/attribution_probe
(cd "$D" && python3 -B -m unittest -v test_probe)
python3 "$D/probe.py" score "$D/observed-free-json.json"
python3 "$D/probe.py" score "$D/observed-schema.json"
```

Optional fresh runs: `python3 "$D/probe.py" run-local` and `python3 "$D/probe.py" run-local --schema`. Both reject a missing or different local model, use only the fixed loopback endpoint, disable proxies and refuse redirects. No downloads, remote provider, paper order or live action. Do not use a new run to replace the original observations.
