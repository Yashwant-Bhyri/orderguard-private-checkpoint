# Redacted compact-parser refusal telemetry

A portable offline experiment for the optional shadow scorer. Run the **unchanged** compact parser on each supplied synthetic reply, using only the already enrolled candidates the shadow call would see. Parser acceptance remains the sole source of successful ranked results or genuinely empty accepted results. Diagnostic staging runs only after parser refusal; it cannot salvage the reply, retry a call or invoke a model.

Fixed aggregate outcomes:

- `VALID_RANKED` and `VALID_EMPTY`: the old parser accepted a ranked list or a complete valid empty list, respectively. Neither implies semantic relevance.
- `OPERATIONAL_UNAVAILABLE`: an independently supplied synthetic event with no model content. This never counts as valid empty.
- `REFUSED_SCHEMA`: malformed or oversized JSON, duplicate JSON key, invalid compact shape or an invalid eligibility code.
- `REFUSED_VERSION`: wrong version type or value under the compact top-level shape.
- `REFUSED_COVERAGE`: an incomplete, foreign-keyed, or non-object eligibility map after version checks.
- `REFUSED_RANK`: rank shape/membership/order validity or exact positive-set mismatch after all preceding schema, version and eligibility checks. No IDs are returned.
- `REFUSED_NATIVE`: an independently supplied synthetic refusal before the compact parser; no model content used.

## Offline entry point

```sh
python -B -m research.memory_optional_refusal_telemetry.cli report \
  --corpus CORPUS --corpus-sha256 CORPUS_PIN \
  --enrollment ENROLLMENT --enrollment-sha256 ENROLLMENT_PIN \
  --links LINKS --links-sha256 LINKS_PIN \
  --experiment EXPERIMENT --experiment-sha256 EXPERIMENT_PIN \
  --attempts ATTEMPTS --attempts-sha256 ATTEMPTS_PIN
```

The first four inputs use the existing optional shadow contracts, with `model: null`. The last is a separate exact-pinned, synthetic replay envelope with schema `og.memory-optional-refusal-telemetry.attempts/v1`:

```json
{
  "schema": "og.memory-optional-refusal-telemetry.attempts/v1",
  "corpus_sha256": "<same corpus pin>",
  "enrollment_sha256": "<same enrollment pin>",
  "links_sha256": "<same link pin>",
  "experiment_sha256": "<same experiment pin>",
  "attempts": [{"consumer":"fictional-role","state":"OPERATIONAL_UNAVAILABLE","content":null}]
}
```

Exactly one attempt per enrolled consumer (at most 12). Use `REPLY` with synthetic string content or `NATIVE_REFUSED` with null content. A reported parser reply/native refusal for a pool that could not have reached the existing model boundary is refused as a malformed fixture. All output is a fixed schema/status and an allowlisted count for each outcome. The CLI never emits a row, reply content, exception, digest, excerpt, source reference, ID, scope, or dynamic labels. An invalid envelope is a fixed `REFUSED` with null counts, no partial results. This is trusted-cohort research, not anonymization for arbitrary/adaptive reports, a deployed telemetry pipeline, transport instrumentation, or live service failure evidence. Do not store real replies in the fixture.

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  python -B -m research.memory_optional_refusal_telemetry.verify
```

Compare stdout with [portable-observed.json](portable-observed.json). This covers 92 agreement/refusal controls against the existing parser, seven bad envelopes or pins, and the aggregate CLI on synthetic mixed outcomes. It makes no model, relevance, or throughput claim and changes no defaults.
