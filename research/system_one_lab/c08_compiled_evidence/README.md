# C08 | The standing-rule input now has traceable sources

The real graph reader originally saw **three outlet names** for the paper nursery survey at 09:20. The opt-in read of the same inputs shows one enrolled hand count: two articles trace to that count; an imaging digest cannot yet point to a visible original. **Next step: retrieve the imaging team's original instead of treating another outlet as confirmation.** At 09:30 the existing later packet includes the separately enrolled image annotation, so the native input shows two source groups. Both early and late native matcher values are **1.0**, meaning “there is a matching document”, not “one tray”, certainty or permission.

Run from this folder:
```sh
../../../.venv/bin/python -B compile_read.py --cut compare
../../../.venv/bin/python -B compile_read.py --cut later --include-observation-spans
../../../.venv/bin/python -B -m unittest -v test_compiler
```
[Exact observed graph inputs](observed.json), SHA‑256 `a2ec7822a89967070ca4dd8d06232488a2dfb2712e4d82522a9c110a50e86b01`. N.b. the earlier view unions the original [syndicated and pending-original packets](../c08_source_corrob_read/sources.py) at their shared cutoff; the later view uses the original two-primary packet, whose selectors need not show every earlier outlet. No reports or observations were generated.

**Integration.** The adapter calls the actual [TriggerGraph.read_inputs](../../../python/orderguard_guard/graph.py) twice per cut using a read-only non-price matcher and the established `{value, sources, by_source}` contract also consumed by the application. First pass: named outlets with default grouping. Second pass: only resolvable, previously checked citations are fed in; `TriggerGraph.groups` maps each citing outlet to the enrolled observation mechanism. This works for these single-root reports, not arbitrary multi-parent or changing-source feeds. The unresolved digest remains explicitly present in `unresolved_inputs`; two outlets pointing to one original remain individually visible in native `by_source`. The evidence-scope linkage is local to these packets. No changes to the default reader or application path.

**Boundary.** The graph does not validate ancestry, attest real-world independence, or decide whether a sentence is true. It only groups the compiled inputs; `semantic_support_from_graph` is always `not_assessed`. A separate opt-in field carries the earlier reader's exact primary byte spans for the specific date, room, quantity and metric; even that is not an authority verdict. A test spies on the real `read_inputs` and disallows `evaluate`; no rules fire, money moves or messages are sent. No models, training data, held-out evaluations or new cases.
