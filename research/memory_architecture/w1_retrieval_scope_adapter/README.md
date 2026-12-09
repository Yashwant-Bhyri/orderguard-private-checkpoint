# Scoped revision links for candidate discovery

A small read-only adapter for a **known decision dependency**, not an adjudicator. Starting from an exact (scope, occurrence ID, source SHA-256) seed, follow only observed revision links from eligible source roles whose commits are visible at the requested knowledge cut. Return the resulting candidates with enough information to reopen the exact words. An observation, including a single surviving leaf, is never “the operative version.”

From this directory (standard library, Python 3.9+):

```sh
python3 -B adapter.py samples/corpus.json samples/queries/current.json
python3 -B adapter.py samples/corpus.json samples/queries/fork.json
python3 -B check.py
```

[Actual input corpus](samples/corpus.json) · [current amendment query](samples/queries/current.json) · [exact normal output](samples/outputs/current.json) · [competing outputs](samples/outputs/fork.json). Inputs are authored fictional documents adapted from the [earlier scoped discovery comparison](../w1_retrieval_scope_discovery/README.md). No hidden/gold labels are loaded by the adapter. It prints JSON, never edits the corpus, and makes no network calls.

**Compiler seam.** Import `candidate_links(corpus, *, scope, dependency_occurrence, valid_at, known_cut, max_candidates=4)`. `dependency_occurrence` is a dict with `scope, source_id, source_sha256`; `valid_at` and `known_cut` each contain a **distinct named clock and integer tick** matching the caller's envelope. Scope is an opaque, trusted compound namespace (for example tenant/book); the adapter does not infer it from strings in a document. Do not map ticks from another dataset by numeric coincidence. Each result carries:

- `scope`, `origin_role`, exact `occurrence`, the source tuple `source_span=[source_id,source_sha256,lo,hi,span_sha256]`, and its UTF-8 literal at half-open bytes [lo,hi).
- `known_from`, finite half-open `valid_interval`, immediate `revises` reference, and the full ordered `path_from_dependency`. IDs may legally repeat in other scopes and are never resolved unscoped.
- `corpus_completeness:"NOT_ESTABLISHED"`, `proves_operative_version:false`, `authorizes_action:false`. The caller must bind envelope scope, role, links, timestamps and source hashes at trusted ingress. The adapter validates local consistency and bytes, not signer identity, omission or source truth.

**Five concrete runs.** At knowledge cut 18 and valid day 12 a scoped issuer child with opaque ID `folio-7` yields `[four bells]` at bytes [39,51). Desk commentary and an import impersonating the issuer are ineligible. Before that amendment was known the old occurrence is returned only as an observed candidate. A fork exposes both children, no latest-write-wins. If the budget is too small for a fork, the adapter reports its observed count, not a partial winner. When a known child is outside the requested valid window, the links alone do not say whether it withdrew the old interval or only took effect later. The adapter returns `VALIDITY_TRANSITION_UNRESOLVED` with **no** candidate selection; whole-interval authority needs a separate pinned contract. A seed from the mirror scope is refused even though the local document IDs match.

If an unannounced amendment is removed from the input, the old seed can look like the sole leaf. The adapter intentionally makes no completeness claim. Use these as suggestions to the compiler's **optional** lane only; neither a missing candidate nor a newest reachable candidate should replace mandatory proof or justify execution.

Limits: 128 input nodes, path depth 32, 64 KiB/body, 4 KiB/returned span and at most eight candidates. The CLI caps each JSON input at 768 KiB and rejects duplicate JSON keys. This is designed for small enrolled slices, not latency/throughput certification. It leaves gaps on ambiguous occurrence identity, mismatched digests, incompatible clocks and unavailable lineage metadata. [Checks](check.py) rerun five real CLI calls, independently recalculate every returned span and exercise five contrary cases.
