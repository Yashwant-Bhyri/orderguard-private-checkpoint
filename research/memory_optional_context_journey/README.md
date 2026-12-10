# Optional-context shadow comparison

Compare one frozen, same-work scenario through three policies: newest-first (broadcast), literal query (pull), and a fixed topical relevance scorer. The input, per-role authorizations, clock, caps, and five positive labels were fixed before execution; see [preregistration](PREREGISTRATION.md). All comparison arms received the same 32-candidate cap, four-reference cap and 250 exact UTF-8 reference-array bytes per worker. Forty-one synthetic source descriptions supply five worker perspectives.

| Policy | Useful refs | Useful refs missed | Irrelevant refs | Ref-array bytes across the cohort |
| --- | ---: | ---: | ---: | ---: |
| Newest first | 1 | 4 | 13 | 1,041 |
| Literal pull | 1 | 4 | 4 | 419 |
| Topical shadow | 2 | 3 | 9 | 860 |

Only the topical route gave the new reviewer the older ownership/source map. It still missed the recovery worker's witnessed epoch (scored 12, fifth before packing), missed the useful analogy (score zero), and suggested a distracting font survey to an otherwise unrelated worker. A separate older ownership exception was authorized but fell outside the common recency window before scoring. These are distinct failure modes. A deterministic next-check analog records whether an exact returned ref could expose the pre-specified next check; this is not a measure of a model understanding the source.

The unbounded in-scope broadcast would have had 142 candidate fanout opportunities across the five workers; the actual budgeted baseline returned 14 references. These are pressure proxies. The comparison actually sends nothing. The byte counts cover compact reference arrays, not full articles, model tokens, latency or production cost. Foreign-book, reserved required, future, expired and ungranted content was excluded. Input shuffling and label-free operation produced identical choices.

The required lane was real in the same fixture: a source-backed, separate durable inbox queued one exact pending invalidation for the affected dependent. The comparison left those inbox, producer and publication bytes unchanged, did not acknowledge the notice, and did not include it in optional results.

Run from the assembled checkout with macOS `/usr/bin/sandbox-exec` and the repository fixture Python:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_context_journey.runner > "$out"
cmp research/memory_optional_context_journey/observed.json "$out"
```

This is an offline baseline, not an auto-push system or an endorsement of topical recommendations. Compare any task-aware reranker, better old-candidate recall or abstention policy on a separately authored fixture before making changes based on these results.
