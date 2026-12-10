# Scoped historical candidates before optional ranking

A relevance model cannot select an important older record if retrieval never presents it. This offline experiment changes the **candidate window**, not the scorer. It compares the original newest-first window to a window that reserves a fixed small quota for directly linked earlier precedents. Both arms use the existing pull/broadcast/topical comparators and exact per-consumer candidate, item, and UTF-8 reference-array byte limits.

## Two arms

1. The existing trusted exact corpus/enrollment pins independently govern tenant/book/generation, optional channel and effective clock. Reserved required notices, future or expired entries, and ungranted material are removed for both arms **before** the selector or scorer can consider them.
2. `recent` uses the original newest-`K` window. `linked` can reserve `max(1, K // 4)` slots when `K >= 2`, retaining at least one recent item. It substitutes an older eligible target only when an independently enrolled anchor is in the original recent window and has a direct typed `source-precedent` or `decision-precedent` edge to the target. Targets must be below the original cutoff. Unused slots remain recent; newest-first order with ID tie breakers resolves equivalent historical choices.
3. Ambiguous edges never select an item. A contest on the same source/target pair also suppresses any typed edge for that pair. No broad graph search, inference, crossover, transitive expansion, or ranker-based enrollment occurs. A matching description does not authenticate an edge. These are pinned host fixture links, **not** a claim of signed or executable dependencies.

The old baseline's scorer sees only the same bounded descriptions and IDs; neither new links nor labels are scorer inputs. Candidate and final-feed results are measured separately. Linked selection can displace a genuinely useful recent item, and a good historical candidate can still be missed by the same constrained final ranker. The shared scorer's term-frequency weights can differ because its candidate pool changed, not because its formula or limits changed.

## Explicit host entry point

Use the [optional router's](../memory_optional_context/README.md) separate corpus, enrollment, and independent gold pins, plus one link file:

```json
{"schema":"og.memory-optional-candidate-selection.links/v1",
 "corpus_sha256":"EXACT_CORPUS_PIN","enrollment_sha256":"EXACT_ENROLLMENT_PIN",
 "seeds":[{"consumer":"reviewer","seed_ids":["current-review"]}],
 "edges":[{"source_id":"current-review","target_id":"older-note","relation":"source-precedent"}]}
```

Every consumer has exactly one seed row, including an explicit empty list for unanchored readers. All identifiers must name corpus entries; even independently pinned links cannot expand access. Keep file pins independent. The link fixture is bounded at 4,096 edges, 16 anchors per consumer and 2 MiB.

```sh
/path/to/python3.10+ -B -m research.memory_optional_candidate_selection.cli evaluate \
  --corpus CORPUS.json --corpus-sha256 EXACT_CORPUS_PIN \
  --enrollment ENROLLMENT.json --enrollment-sha256 EXACT_ENROLLMENT_PIN \
  --links LINKS.json --links-sha256 EXACT_LINKS_PIN \
  --gold GOLD.json --gold-sha256 EXACT_GOLD_PIN
```

Use `route` without gold flags to inspect the same read-only arms. The emitted candidate IDs are scoped diagnostics, not notification content or additions to the reference feed. Candidate recall counts independently eligible gold, including older items outside either arm's window. Invalid files or unauthorized labels refuse the whole run with no partial suggestions. The optional selector does not issue proof, grant authority, write an inbox, send a message, call a provider, or change any runtime default.

## Reproduce the functional outcome

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  /path/to/pinned/python -B -m research.memory_optional_candidate_selection.verify
```

The CLI test recovers one old linked precedent under a fixed four-item candidate set and identical two-reference/160-byte feed limits. Candidate and topical feed true positives both move from one to two in that synthetic case. The unanchored reader remains identical and the named recency arm exactly matches the previous CLI. A foreign anchor, transitive-only path, contested link, expired target and reserved required notice do not enter either result. No gold influenced any suggestion. This does not establish general quality, fair coverage over many old sources, learned graph extraction, or any production claim. Evaluate on independently authored cases with displacements, inexact links, and genuinely useful recent records before adding a model or using a live dataset.
