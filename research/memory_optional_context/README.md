# Optional context suggestions in shadow

A personalized feed should find relevant work an agent did not know to search for, without drowning it in every update. It is neither memory proof nor the lane for required invalidation. This first offline comparison leaves the required inbox, native queue, and read-only Memory surfaces untouched. It makes false positives, misses, and one deliberate candidate-window failure measurable before selecting a learned model.

## Common scope and budget

The trusted host independently pins an enrollment file and the exact synthetic corpus it permits. Each consumer has one exact tenant/book/generation, explicit optional channels and an effective tick. The router first filters on those metadata, rejects future/expired items and excludes reserved `required-notice` records. Only the remaining newest-first bounded candidate window reaches any strategy. The scorer receives just the enrolled need and candidate IDs/topics/descriptions, not source references, permissions, gold labels, or excluded candidate content.

- **Pull:** require all normalized explicit query terms, newest first; no explicit terms means no search. This models a known search, not a learned retrieval baseline.
- **Broadcast:** newest first, no relevance filtering, under the same candidate and output limits. This is bounded broadcast, not a simulated send. The eligible reference byte count shows the cost of the unbounded in-scope reference feed separately.
- **Topical:** fixed lexical-overlap scoring plus a tiny alias vocabulary (e.g. *compaction / conversation compression*, *new joiner / newcomer / orientation*). Positive-score items rank by score then recency and ID. It is a transparent proxy, not an embedding or frontier semantic model.

All three methods greedily pack whole references in ranked order. No method exceeds the item cap or independently set canonical UTF-8 JSON byte cap for the `items` array, and all can skip a reference that would not fit. Descriptions are not output, no source is opened, and no suggestion grants more access or authorizes action. The process reads a bounded synthetic corpus file, not production authorization storage. A later opt-in local scorer can implement `scorer(need, tuple[ScoringItem,...]) -> dict[id,int]`; the router rejects invented IDs, and the CLI in this slice has no provider option.

## Host files and entry point

Corpus:

```json
{"schema":"og.memory-optional-context.corpus/v1","items":[
  {"id":"note-1","scope":{"tenant":"synthetic","book":"memory","generation":"g1"},
   "channel":"research","topic":"Conversation compression","summary":"A retained citation matched its original source span.",
   "source_ref":"fixture:notes/note-1","available_from":12,"expires_at":null}
]}
```

Independent enrollment:

```json
{"schema":"og.memory-optional-context.enrollment/v1","corpus_sha256":"EXACT_CORPUS_PIN","consumers":[
  {"consumer":"reviewer","scope":{"tenant":"synthetic","book":"memory","generation":"g1"},
   "channels":["research","artifact"],"need":"Preserve evidence through compaction","pull_terms":["citation"],
   "as_of_tick":14,"candidate_limit":64,"feed_limit":8,"feed_byte_budget":1024}
]}
```

Allowed optional channels: `research`, `artifact`, `decision-proposal`. A source reference is an opaque identifier, not a URL the adapter follows. Route without labels:

```sh
/path/to/python3.10+ -B -m research.memory_optional_context.cli route \
  --corpus CORPUS.json --corpus-sha256 EXACT_CORPUS_PIN \
  --enrollment ENROLLMENT.json --enrollment-sha256 EXACT_ENROLLMENT_PIN
```

For evaluation, separately freeze **one** label list per consumer:

```json
{"schema":"og.memory-optional-context.gold/v1","corpus_sha256":"EXACT_CORPUS_PIN",
 "enrollment_sha256":"EXACT_ENROLLMENT_PIN","consumers":[{"consumer":"reviewer","relevant_ids":["note-1"]}]}
```

Use `evaluate` with the same flags plus `--gold GOLD.json --gold-sha256 EXACT_GOLD_PIN`. Gold is loaded after routing, never influences the suggestions, and can label independently eligible references **below** the candidate cutoff. Those count as misses. Labels outside the consumer's actual scope/time/optional channel are refused. Both actions emit redacted shadow results only; invalid inputs exit 2 without partial output.

## Verify and scope the claims

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  /path/to/pinned/python -B -m research.memory_optional_context.verify
```

The synthetic CLI check deliberately contrasts a synonym-only useful item, a newer irrelevant item, a relevant archival item below the common cap, and future/expired/foreign/reserved look-alikes. Under the same one-reference budget, the topical proxy recovered the synonym-only item, pull suggested nothing, and bounded broadcast returned the newer irrelevant item. **All** missed the archival item. Exact caps, no partial text, and unchanged routing with/without gold were verified. A spy sees only eligible candidate views; an out-of-scope scorer ID and a foreign gold label fail closed. This scenario is a functional test, not independent model-quality evidence or production throughput.

Maximums: 1,024 corpus items, 32 consumers, 256 in-window items per consumer, 32 pushed-to-output references and 32,768 array bytes. The corpus is capped at 2 MiB. Results do not establish learned relevance, human usefulness, calibrated cost/latency, change-based filtering, role handoff, fair scheduling, delivery, or external authorization. A larger independently authored fixture should evaluate search quality **and** candidate generation before trying any model.
