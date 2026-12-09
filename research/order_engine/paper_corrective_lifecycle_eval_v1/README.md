# An original paper fill exists. A linked correction does not.

The [frozen C04/C05 expectations](EXPECTATIONS.md) separate the execution, its revision lineage and the order whose economics would change. **Entry gate: unsupported on the available authoritative paths.** There is no measured before/after correction, order-residual change, new funds movement or independent unaffected-order comparison across a real correction.

**What was read:** the pre-existing [clean paper receiver](../paper_revocation_race_v1/cases/clean/) and its custody pin were inspected with its own [native read-only command](../paper_revocation_race_v1/closed.mjs). The chain and exact order matched. At native sequence 1 this receiver recorded a full simulated fill of 40 SYN at $10. The closed-file SHA stayed identical across the read. That one creation has a concrete physical occurrence; its event hash is not evidence of a replacement or a supersession contract. The result [captures](existing_cut.json) no correction revision, corrected quantity or authorized release. The unchanged DB under **read-only inspection** is not a production test of editing an order or money with malicious prose.

**Why other artifacts do not fill the gap:**
- The [prior W1 projection](../../memory_architecture/w1_paper_order_lifecycle/README.md) already models a useful linked E2 correction; its execution register is expressly fictional. Its separate native order remained HELD. Those sources cannot be promoted into a single upstream-authorized paper execution history.
- The [adapter capability inspection](../offline_adapter_capabilities/README.md) found order-level cumulative quantities rather than occurrence/revision links. A decline in `dealt_qty`, API status, proposal or model text does not identify which fill changed.
- The [C12 native probe](../paper_corrective_lifecycle_v1/inspect_gap.py) found a direct cumulative decrease refused; when comparing lower external aggregates, the legacy path proposed a transition at the previous higher cumulative value, and in its cancellation comparison proposed release. Those events were not applied. That probe of an unsigned aggregate does not prove a safe correction or authorize releasing anything.

**Next handoff:** A forward-only, source-owned original paper execution receipt is useful on its own; do not call it a correction interface. To evaluate a correction, require the paper authority itself to emit a newly admitted occurrence revision bound to the original, its active predecessor and scoped order incarnation. Independently enroll both source cuts and reporting units. Then verify re-read of the original still shows its old view, a duplicate applies once, no unrelated order changed, and unsupported content changes neither the execution nor funds. Only an accounting authority may separately attest a release or settlement. The oracle authenticates neither a self-declared issuer nor the truth of arbitrary JSON; independently obtained pinned evidence is a prerequisite.

```sh
D=research/order_engine/paper_corrective_lifecycle_eval_v1
# Closed native read; no network, permission to write files, or simulator required.
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
  .venv/bin/python -B "$D/read_existing.py"
.venv/bin/python -B "$D/oracle.py" "$D/existing_cut.json" \
  --enrolled-sha256 5e65986352719174f2527ce1218b7271b16e7f3c3a9d4efa32580566c5d4c985
# Expected exit 2: unsupported source class; remaining five tests unmeasured.
.venv/bin/python -B -m unittest discover -s "$D" -v
```
No newly generated market events, corrected fills, model runs, real venue access or product writes.
