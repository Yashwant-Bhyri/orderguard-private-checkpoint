# Offline decision-trace gate (og-sim-v0)

**Question:** for each attempted paper decision, can we identify exactly one scoped result, reconstruct the evidence it cites, and get the same semantic trace on a fresh process? This is an observability check, **not** an oracle for whether the verdict itself is economically correct. A reproducibly wrong verdict can pass this gate and fail independent acceptance.

From this directory, Python 3.9+, stdlib only:

```sh
python3 -B -m unittest -q
python3 -B run_gate.py ../w1_scenario_campaign/wire-exact.jsonl
# Alternatively, validate two already-emitted JSONL files without a packet archive:
python3 -B trace_gate.py TAPE.jsonl OUTPUT.jsonl --compare SECOND_OUTPUT.jsonl
```

The integration runner invokes the actual offline harness twice in separate processes, each with fresh paper/proof databases in a private temporary directory. Its exit code is nonzero for candidate errors/timeouts, bad trace coverage, inconsistent stored evidence, or replay mismatch. It records the tape and entrypoint hashes, Python version and both candidate exits. Entrypoint hash is not a complete dependency lock. No network, provider, broker, credentials, GPU or real data is required. Use only synthetic fixtures.

**Coverage and evidence.** Match row identity, scope, operation and sequence against the input in order, including rejects and nondecisions. Check all decisions have one recognized verdict and numeric ledger fields where applicable. Histories and event IDs are scoped; a replay is a historical label, not another admission. Validate ordered IDs against events already visible at the requested cut. An empty list alone is insufficient; a non-allow needs an explicit missing/suppressed context classification (e.g. `no_authority`, `noncurrent_read_cut`) or a verified historical reference. A captured packet may contain zero facts: that is different from pre-model rejection with no packet. Unknown receipt reports must not claim terminality or change either position or reserved cents.

The archive check independently locates the scoped model-request packet, recomputes its digest from stored bytes, compares the logged ID order to **the actual ordered facts in that packet**, and resolves each scoped revision and byte range back to its immutable source. API-reported hashes alone cannot pass this check. Without the archive, `trace_gate.py` checks visibility and reported digests, **not** archive-byte proof. Neither option establishes the truth of a source, authenticated delivery, or that any external model read the data.

**Reproducibility.** Hash length-framed canonical JSON input/output pairs per scope, then hash their sorted scope manifest. Bind all semantic output, including ordered evidence, verdicts and phase results; remove only output-level `queue_age_ns` and direct `phases[].elapsed_ns`. Changing timing does not change semantic identity. Changing a verdict or reversing the IDs does. Original global sequence is bound, so this digest does not claim equivalence under arbitrary input reordering. Failed trace coverage has no valid digest.

**Measurement.** Reason labels use a finite allowlist, otherwise `OTHER`. No tenant/book/request IDs or free-form provider text are emitted as metric labels. Per-phase elapsed/queue observations use measured min/max in nanoseconds plus sample and missing-or-not-applicable counts. No fabricated zeros, p95, end-to-end latency or throughput. The runner does not claim missing/omitted timing is success, or a tiny sample is representative. This is a local file audit, not live Prometheus instrumentation; it streams input/output but retains scope, evidence-ID and decision-history indexes, not a bounded-memory exchange benchmark.

**Measured fixture results at the recorded hashes** (two process runs per tape, no paid services):

|Tape|Rows / decisions|Trace result|
|---|---:|---|
|Scenario A exact|30 / 8|Pass|
|Capacity|22 / 10|Pass on trace, not a capacity-oracle pass|
|Evidence, original|16 / 7|Rejected as unclosed; candidate exits 2 twice even though all 16 output lines exist|
|Evidence, versioned closed|17 / 7|Pass|
|Identity|16 / 6|Pass|
|Regranted / still-revoked|32 / 12 each|Pass separately; different semantic digests between variants|

On the six valid, partly overlapping tapes: 149 input rows and 55 decision records per pass; 54 captured packet references, 103 evidence-span references including repeats, one explicit pre-model rejection and no queue observations. The fixture pairs are not 55 independent statistical trials. The malformed tape is preserved as a **negative** control, excluded from these counts. See the corresponding `*.report.json` files for actual hashes, counters and timings at capture. Rerun both gates against the current code before asserting release readiness.

**Outstanding:** authorized live adapters, authentic exchange integration, restart/crash durability, high-load throughput, uninstrumented queue dwell, model judgment and alerting remain separate gates. A hash comparison is not a cross-process recovery proof.
