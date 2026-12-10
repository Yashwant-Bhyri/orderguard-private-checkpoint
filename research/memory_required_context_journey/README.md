# Required context from publication to worker restart

A quiet source correction changes an east dispatch limit from 25 to 15. Worker A's archived decision requires that exact source, while another worker in the same book only had the same source as optional context. A third worker requires the same claim key in a separate west book with a limit of 90. The scenario checks that the explicit host observer queues one durable invalidation for A without interrupting either other worker. The optional worker can pull the new optional excerpt; its required evidence remains byte-identical. West's live response, database and publication remain byte-identical.

The first real recipient process receives a line from the supported inbox CLI, then is killed before acknowledgement. A fresh process recovers the same pending notice without a new source observation, and a repeat observation cannot add a duplicate. Durable acknowledgement records delivery state only. The actual MCP current route still withholds stale evidence until a source-backed rebind is published; then it serves the exact 15-load receipt. A new subscription can use that receipt, while the old acknowledged notice and archived 25-load basis remain distinct and intact.

Run from the assembled checkout on macOS with `/usr/bin/sandbox-exec` and the repository's fixture Python with MCP (tested with MCP 1.30.0):

```sh
set -eu
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.memory_required_context_journey.runner > "$out"
cmp research/memory_required_context_journey/observed.json "$out"
```

The fixture uses temporary scoped databases, actual source intake and publication, and real read-only MCP. Child processes have no network, an empty isolated home, and deny writes or restrict them to the fixture. This is host-pinned, required-dependency routing. It proves targeted transfer, not push, a production scheduler, model comprehension, an optional feed ranker, or an autonomous guarantee that every host observes source changes. Unpublished changes leave current evidence unavailable; the inbox makes no assertion until an explicit host observation can validate the publication.
