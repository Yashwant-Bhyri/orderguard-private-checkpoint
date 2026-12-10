# Sparse 181-day paired Memory archive probe

This is a targeted offline path probe over an independently prepared, fictional cartons archive. It spans day 1–181, but contains only eight declared revisions in two independently enrolled, pre-scoped closed exports. It is not the 90,500-occurrence memory workload. The adapter generates the two exports from `story.json` only; the respective `expected.json` never enters either catalog and must remain frozen.

Run with Python 3.11+ and local OrderGuard MCP dependencies (no service, broker, provider or order activity):

```sh
repo="$(git rev-parse --show-toplevel)"
d="$repo/research/memory_architecture/w1_sparse_181_day_mcp"
out="$(mktemp -d)"
PYTHONPATH="$repo/python" python -B "$d/runner.py" \
  --repo "$repo" --fixture "$d" --report "$out/report.json"
```

The runner records commits and product tree object IDs, fixture and export hashes, runtime versions, per-cut statuses and source bytes returned by MCP. For a required single-cut read at known day K, it calls the normal paired tool with K−1 and K at the same effective tick and checks the later output against the frozen oracle. Every frozen row has K≥1. Both outputs are compared for exact structural equality as parsed MCP payloads after stopping and starting new server processes in reverse query order. The second run observes the same enrolled bytes; it is not append-log replay, compaction, write crash, or proof of what any historical model saw.

Wrong-pinned exports must return typed gaps with no proof. The south session cannot use a scope override or resolve a claim enrolled only in the north export. These checks establish that this particular process uses its own configured, pre-scoped export, **not** authentication or isolation in a shared multi-tenant server. North's sign-off source is never written, and its missing dependency leaves the affected cut with no partial proof. The control book has an independent proof; no model judgment, authority, throughput, publisher, runtime capture or production gate is certified.

[Observed summary](observed-summary.json) records the result on the pinned branch. Both fresh server processes returned identical parsed payloads (not necessarily identical wire framing). The oracle was frozen independently of the builder. A separate non-author rerun reproduced the original 14-row result; a clean rerun on the published product tree verified the archived runner. All scenarios are development fixtures, not held-out data.
