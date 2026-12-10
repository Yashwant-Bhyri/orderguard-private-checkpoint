# What a bounded history slot buys, and what it costs

This independent [preregistered](PREREGISTRATION.md) reconstruction case compares newest-only candidates with the same window after eligible typed older links replace at most two recent slots. Four synthetic workers get the same current scope and grant, eight candidates, the identical topical scorer, at most four references and 250 compact reference-array bytes per worker. Activity and labels are separate from selection.

| Candidate policy | Useful items that entered candidates | Useful refs packed by topical scorer | Irrelevant topical refs | Compact ref bytes across workers |
| --- | ---: | ---: | ---: | ---: |
| Newest only | 5 of 9 | 4 of 9 | 8 | 960 |
| Recent plus typed history | 7 of 9 | 5 of 9 | 7 | 974 |

Two earlier precedents reached the feed: the witnessed journal epoch and the custody handoff review. The linked window kept the new digest witness and current-custodian signal in their respective candidate pools, but the digest witness still ranked fourth and did not fit in the rebuild feed under either policy. The older witness displaced a genuinely useful newer reader-compatibility check that the newest-only arm had surfaced. The carbon-copy analogy entered the linked pool and got score zero; the relevant second-hop exception never entered. These are three different bottlenecks, not one recall problem.

The unlinked and west readers saw no change. Ambiguous retrospective notes, foreign lookalikes, expired and future records, and the reserved required-invalidation artifact could not enter the selected pools through a link. The experiment called only offline read-only CLIs and never offered an optional result to a recipient or touched the separate mandatory lane.

From the assembled checkout on the repository's macOS sandbox and fixture Python:

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_optional_candidate_selection_journey.runner > "$out"
cmp research/memory_optional_candidate_selection_journey/observed.json "$out"
```

A returned useful ref exposes a fixed next-check analog; it is not a model comprehension result. Bytes are compact ID/ref arrays, not full-source context, tokens, production latency or cost. Keep the alternatives in shadow while testing a separately authored policy that can protect a high-value recent item and handle semantic misses.
