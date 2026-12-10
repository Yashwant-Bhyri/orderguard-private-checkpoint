# Frozen workload before routing results

All arms get the same host-authorized scope, producer metadata, availability cut, newest-first candidate window, and explicit cap: 32 candidate records, four item/reference pairs and 250 canonical UTF-8 reference-array bytes. The arms differ in selection policy only: newest admissible (broadcast), literal query (pull), and relevance score (personalized shadow route). A shuffled input arm tests ordering invariance. Source records are synthetic, and no result is delivered anywhere.

Exact target labels are authored independently of the router in `fixture.py`:

- A real source-backed dependent receives one separate required invalidation. Its optional golden set is empty. A reserved cue in the shared corpus must never appear in optional output.
- A recovery worker could rationally change its next check on receiving `cold-open-epoch`. `blue-sheet-custody` is a useful conceptual analogy with no tailored routing terms. We expect lexical overlap alone may miss it; do not change labels after seeing the score.
- A new reviewer can open the right prior source and find the evidence owner on receiving `first-review-map`. `prior-owner-exception` is also relevant and within authorization/time, but is intentionally outside the common bounded pool.
- The unrelated formatting worker has no useful context in this corpus. A nearby typography record is a tempting distraction, not gold. Track whether each arm surfaces it or other irrelevant items instead of silently treating "suggested" as "useful."
- A west worker has one useful west record. Foreign-scope, unavailable, expired, and ungranted records are absolute exclusions, exact on every route.

The acceptance checks measure exact independent labels, missed positives, irrelevant output, visible reference bytes, and whether a pre-specified deterministic next-check analog is exposed by each packet. A useful source in the returned refs exposes its fixed check; it does not establish that a model understood it. Candidate/matched counts describe hypothetical fanout or selection pressure, not actual interruptions. A score that misses the semantic case or shows noise is a result, not a reason to relabel; privacy/budget violations are failures.
