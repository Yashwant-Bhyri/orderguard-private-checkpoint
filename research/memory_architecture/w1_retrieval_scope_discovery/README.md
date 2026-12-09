# Discover changed evidence without treating search results as permission

**Useful route:** if a paper decision is missing a dependency whose earlier *scoped occurrence* is known, follow the issuer’s declared amendment links from that occurrence. Use ordinary search to discover possible anchors when none is known, but do not quietly promote a search hit into a trusted binding. Read-only, non-authorizing development comparator; no models, provider, native order path, or changes to the context compiler.

[Preregistered fixture and methods](frozen/manifest.json) · [exact returned source IDs, byte ranges and hashes](observed/exact-candidates.json) · [metrics and negative controls](observed/report.json). The entirely fictional input comprises 43 sources across three scenario families and their near-identical mirror scopes. Each family deliberately pairs unrelated vocabulary in the amendment with an attractively worded irrelevant registered bulletin, more recent desk commentary, and a document that *claims* to be from the issuer. Six source scopes reuse the same local document IDs. There are nine bound questions and three no-anchor questions, not twelve independent deployments. These hand-authored cases demonstrate behaviors, not expected real-corpus prevalence.

## Three contrasts, same top-two budget

| Route | All required observed candidates present (9 bound questions) | All amendment candidates present after correction (3 questions) | Desk/import results across all 12 queries |
|---|---:|---:|---:|
| Scoped, cut-filtered BM25 on user wording | 3/9 | 0/3 | 18 of 21 returned rows |
| Same sparse search, with typed scope→issuer-channel eligibility | 6/9 | 0/3 | 0 of 21 |
| Scoped channel plus graph walk from supplied missing-dependency seed | 9/9 | 3/3 | 0 of 10 |

All routes apply knowledge and valid-time restrictions to returned candidates. The dependency route walks known edges through historical parents, but a future-effective child does not hide its currently applicable parent. None leaked another scope or returned a future candidate in these examples. **The last route has more input**, a meaningful reference to an earlier source. It is not evidence that a graph can infer arbitrary user intent or identify an anchor unassisted. “Required” is the fixture oracle’s discovery target, not authorization.

- **Later amendment despite lexical dissimilarity.** Query `return freezer rack after maintenance` at valid tick 12, known cut 20. Sparse returned desk `[nine instead]` and unverified `[unlimited]`. Restricting to registered channels instead returned original `[two bells]` and unrelated `[blue label]`. Following the known `bulletin-0` dependency returned scoped `folio-7`, bytes **[39,51)**, exactly `[four bells]`. Its body has no matching user query terms. At valid tick 8 the same route instead returned the earlier candidate.
- **Two surviving descendants.** The loading case had two registered children of the same earlier source. The route returned both `[violet lamp]` (bytes [22,35)) and `[five lamps]` ([41,53)), marked **competing candidates**. With a budget of one it flags overflow and returns no apparent winner. Recency does not settle the conflict.
- **Missing decision context or missing evidence.** With no supplied dependency anchor the graph route answered `needs_dependency_binding` on 3/3 cases. With a missing scoped seed it did not substitute the mirror’s identically named occurrence; changed source bytes failed the pinned span check. **If an amendment is silently omitted from an otherwise plausible input, the route still returns the original candidate.** Every return carries `corpus_completeness: NOT_ESTABLISHED` and `authorizes_action: false`. Source enumeration, continuity and complete lineage must be established elsewhere.

## Data boundary and reproduction

`source_class`, scope, cutoffs, links, and body/span hashes come from **trusted synthetic receiver envelopes**; the scope→allowed-class map is separate from prose. No signature chain, authenticated fetch, semantic entailment, completeness attestation, protected interval replacement, or multi-key authority check is tested. A forged, misclassified or omitted transport envelope is not cured by lexical ranking. The code is beside the compiler, not wired into a release path. The graph traversal admits at most 8 anchors and 128 eligible rows; not a throughput measurement.

Use Python 3.9+ standard library from this folder:

```sh
python3 -B measure.py --out /tmp/og-discovery-new
```

Choose a nonexistent destination. The scorer verifies the frozen fixture manifest before running all selectors, then loads the labels. Reproduction does not rewrite existing fixtures. Only the offline fixture writer creates new inputs; no case-specific strings or gold answer IDs are used in [the selector](discover.py).
