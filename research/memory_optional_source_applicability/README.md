# Source applicability in the optional context shadow feed

One narrow synthetic comparison after the prompt-only [contrast](../memory_optional_contrastive_no_fit_journey/README.md). Compare the existing compact ranker unchanged with that same ranker after a separate metadata gate. The gate removes only a previously selected card with an explicit, independently enrolled mismatch on the **same** dimension as the request. A same-dimension match is retained, but not deemed relevant by the gate. No request, no assertion, or a different dimension is **unknown**, not a mismatch or verified match. Unknown cards remain advisory candidates, including possible analogies across domains. The retained cards keep their order. No backfill after omission; output has the old item and wire-byte caps.

## Independent inputs

Use the same corpus, enrollment, candidate links, experiment, and optional evaluation-only gold options as [compact coverage](../memory_optional_compact_coverage/README.md). In addition provide an independent `--applicability` file and exact `--applicability-sha256` pin, selected by the offline fixture host, not the card, request prose or scorer. The manifest's corpus and consumer-enrollment pins must match exact admitted bytes. A sample manifest shape:

```json
{
  "schema": "og.memory-optional-source-applicability.enrollment/v1",
  "corpus_sha256": "<exact corpus pin>",
  "enrollment_sha256": "<exact enrollment pin>",
  "requests": [{"consumer": "layout-review", "dimension": "render-format", "value": "svg"}],
  "assertions": [{"id": "render-notes", "source_ref": "fixture:render/version-2", "dimension": "render-format", "value": "pdf"}]
}
```

One coordinate per request or optional card; each assertion must bind the exact card's enrolled source ref. Duplicate/contradictory records, incorrect pins or missing bindings refuse the entire comparison. This uses declared typed fields and exact identity/byte bindings, **not** truth inferred from prose, verified signed issuer identity, source-body parsing, or actual custody. It is not a native enrollment or authorization mechanism, and hashes supplied by an untrusted party would not establish such a boundary. Each consumer sees only its existing authorized, as-of, in-scope optional pool; no temporal, required, or foreign cards can be added by the manifest. Scorers get only the existing reduced cards (ID, topic, summary), not sidecar coordinates or source refs.

## Run

```sh
python -B -m research.memory_optional_source_applicability.cli route \
  --corpus CORPUS --corpus-sha256 CORPUS_PIN \
  --enrollment ENROLLMENT --enrollment-sha256 ENROLLMENT_PIN \
  --links LINKS --links-sha256 LINKS_PIN \
  --experiment EXPERIMENT --experiment-sha256 EXPERIMENT_PIN \
  --applicability METADATA --applicability-sha256 METADATA_PIN
```

`evaluate` adds `--gold GOLD --gold-sha256 GOLD_PIN`; gold is opened after routing. Output has the normal compact verdict and meters per arm (`baseline`, `treatment`), the existing `candidate_ids`, a `treatment_candidate_ids` subset, and the `applicability` state map (`VERIFIED_MATCH`, `VERIFIED_MISMATCH`, `UNKNOWN`), without source refs or typed values. Call order is `baseline-first` or `treatment-first`. An empty post-filter pool is not an inference result: report `LOCAL_UNAVAILABLE/NO_CANDIDATES`, with null semantic metrics, separately from valid model abstention. Nothing authorizes an action, sends a suggestion or changes the required lane.

Portable verifier (no daemon or inference):

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  python -B -m research.memory_optional_source_applicability.verify
```

It checks the actual disabled comparison/route CLI and refused sidecars, and exercises the ranker boundary with a structural double. Compare stdout to [portable-observed.json](portable-observed.json). No relevance, abstention, latency or deployability finding follows from these checks.
