# Independent refusal telemetry verification

The [freeze](PREREGISTRATION.md) fixes 20 fresh synthetic attempts covering 15 distinct response sizes. Nothing invokes a model or reuses a native benchmark. The independent observer checked every exact CLI result and absence of stderr, compared prior strict parser acceptance and valid rank order on all 18 strings, and checked aggregate counts and order invariance.

The CLI contract allows at most 12 enrolled consumers and exactly one attempt per consumer. The 20 individually verified attempts were rewrapped into two ten-consumer cohorts for aggregation without modifying content, classifications or the ordered eligible pool. Counts matched each cohort and were unchanged when the sidecar order was reversed. The final tally is the **sum of those two separate receipts**, not a single production aggregate. A 20-attempt request, duplicate attempt, invalid input pin or envelope produced only the fixed refused result with null counts.

## Reproduce

From the assembled checkout on macOS using the repository fixture Python:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_refusal_telemetry_journey.runner portable > "$out"
cmp "$out" research/memory_optional_refusal_telemetry_journey/observed-portable.json
```

The runner made 33 real offline CLI calls under the existing read-only, no-network profile. On aggregate, two responses ranked, two were genuinely empty, one was operationally unavailable and one was natively refused. Malformed replies split into five schema, two version, three coverage and four ranking failures. Nine invalid envelopes were refused. Neither successful nor refused telemetry contains raw output, raw lengths, source refs, candidate IDs, requestor details, or scores. This tests process/output semantics on synthetic inputs only; it does not measure actual model behavior, production aggregation, or ranking quality.
