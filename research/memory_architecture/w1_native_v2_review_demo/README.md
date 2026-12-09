# Local review demo

Run from the Bud checkout:

```sh
python3 -B research/memory_architecture/w1_native_v2_review_demo/demo.py
```

This opens no service: the command prints a founder-readable review. Add `--format json` to inspect the exact observations, source-byte spans, proof revisions, scopes and missing-evidence verdicts. Try the saved [review](story.md) or [machine-readable result](result.json) first.

The demo runs the real native paper shadow CLI and the existing checked Memory witness over two separate, closed synthetic fixtures. It explains three distinctions that affect user trust: what was originally held vs what remains tied up; what was knowable then vs what the source later corrected; and why missing evidence cannot be treated as zero or approval. The paper cancellation and sensor correction **are not connected by evidence**. This is a usable local review of two independently scoped examples, not live finance, a unified authority, or an end-to-end native admission test.

Requires the existing project .venv for Python's bounded SQLite evidence reader and the local Node runtime with TypeScript stripping. No install, key, network, GPU, order, or external data. Snapshot and catalog pins are fixed in the demo, not derived at runtime from mutable dataset metadata. Each run checks both input files stayed unchanged and prints no successful review on witness/checksum errors.
