# Decision lineage: find what needs to be recalled

**Intended capability:** when a new correction arrives, an operator can identify which facts, calculations, recommendations and executed actions relied on the earlier version. They can see the original reasoning evidence as recorded at the time, which result is now stale, and the next safe check. Unrelated work keeps going. A correction doesn't erase history or automatically reverse any action.

## Three links, not one

1. **Visible:** the exact ordered external inputs, tool calls, results and context displayed to the model. Useful for replay, incident scope and handoff; visibility isn't reliance.
2. **Used:** verified source references supplied to an evaluated declarative calculation, or evidence surfaced as explicitly cited by a reviewer. For an opaque model, actual reliance is not generally knowable. An observed citation is not proof of semantic support, sufficient coverage, or internal reasoning. Tag unknown rather than claiming no impact.
3. **Authoritative:** the verified current source has the right kind and scope of power to determine a state. This is checked by the deterministic owner, never inferred from exposure, prose labels, graph edges, hash or a model's score.

Capture external artifacts with immutable, versioned references; record effective and known time, scope/unit, origin and clock coverage. Put any high-impact output behind declared source and computation links. Give broad low-risk context a lightweight packet-level manifest rather than pretending every token can be tagged as a verified fact. A numeric receipt records typed input IDs, units, operation and version, output, rounding if applicable, and scope. Provide scoped arithmetic by default; reserve constrained/read-only Python for nonstandard exploration and re-verify any output needed for a material decision. Plans, proposed commands and tool results remain advisory/untrusted until independently checked. Do not log secrets, private model reasoning or unnecessary unrelated text.

## One small test with a real product consequence

Use synthetic paper data only. A source initially confirms 39 of 40 expected units. A linked correction changes the confirmed quantity to 38. Show the first review's original evidence, recompute 1 outstanding → 2 outstanding, and list the affected reviews/reservation assessments without mutating either. Leave a second explicitly unrelated review untouched. Include a report that merely saw the source; surface visibility separately from dependency. If a required input or coverage is unknown, fail closed at the smallest justified scope. Do not use this to infer authority or to send, cancel or retry an order.

**Architectural decision:** build a thin event/check/derivation receipt over the existing Memory catalog, context diff and checked arithmetic before choosing a graph store. Track the review that changed and the work untouched, not number of nodes. Use replay and user-visible explainability to judge whether a broader rollout earns its storage, latency and policy-maintenance costs.

**Precedents, not dependencies:** [W3C PROV](https://www.w3.org/TR/prov-dm/) separates entities, activities, usage and derivation; [OpenLineage field-level lineage](https://openlineage.io/docs/spec/facets/dataset-facets/column_lineage_facet/) distinguishes how input fields contribute to output fields. OrderGuard adds scoping, temporal coverage and meaning/authority checks rather than inheriting them from those models.
