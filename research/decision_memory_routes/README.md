# Decision Memory routing baseline

This is a runnable synthetic prototype beside #14, not a replacement for the existing Memory MCP evidence pipeline or a change to any default. It separates a required decision dependency route from optional retrieval. The first ranker is lexical on purpose: a poor lexical score cannot make a declared prerequisite disappear. This validates the boundary before testing learned route proposals or embedding-based candidate retrieval.

Run with standard Python only:

    python3 -B research/decision_memory_routes/routes.py demo
    (cd research/decision_memory_routes && python3 -B -m unittest -v test_routes.py)

The demo uses 192 high-overlap optional documents. It retains a required source with no overlap, selects two independently arrived optional records with identical body bytes, and never includes the foreign scope. A committed correction makes the stale root unavailable until its exact dependency binding is renewed; then the corrected root resolves. The old packet still reopens byte-for-byte. One-byte-under-budget and UTF-8 behavior are checked by tests, separately from the demo's deliberately small budget.

## Host seam

- `Store.append(Scope(tenant, book, generation), arrival_id, claim_key, text, …)` stores one original UTF-8 body per arrival. Same-ID retries with exactly matching terms return the same scoped reference; distinct arrivals are not deduplicated by text. Corrections explicitly link prior rows. No text rewrite or copies in the receipt store.
- `Store.capture(scope, effective_tick, known_seq=…)` pins a committed per-scope sequence and head separately from the effective tick. `Store.route(Request(cut, roots, query, byte_budget, optional_limit))` verifies only that scope and prefix. It resolves declared exact dependency refs before optional candidate ranking. A superseded, absent or ambiguous requirement withholds the entire packet, including optional context. Ambiguous optional claims are omitted; declared decision roots cannot be disguised as optional candidates.
- Budget checks use actual canonical UTF-8 bytes for a successful packet, including metadata and digest, not a word count. A deficit produces a separate diagnostic with no evidence and no receipt hash. Optional ranking admits a deterministic prefix of the ordered candidates within budget and marks truncation.
- `Store.remember(request)` archives successful presentations by immutable refs and digest. `Store.reopen(scope, digest)` recomposes exactly those bytes and checks the digest; it neither runs ranking again nor substitutes current sources. Reopening a packet is retrieval of a historical record, not evidence that a model received or used it.

**Limits.** This is a bounded local scan (up to 4,096 committed rows per scope) and whole-document exact UTF-8 spans. It is not ANN, a service SLO, a search benchmark, tenant authorization, real issuer authentication, proof of undeclared dependencies, model reasoning, native order authority, or send receipt. The host enrolls synthetic scope, arrival/revision identity and decision roots. An SQLite hash chain checks internal consistency against the retained cut; it is not an independent signature or off-host trust pin. A future index must propose opaque refs and prove exact-cut parity before replacing this baseline. Route and archive packet digests are content observations only.
