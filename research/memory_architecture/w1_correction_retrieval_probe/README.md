# Can multiscale search recover slow drift from corrected evidence?

**For this synthetic development benchmark, coarse lexical windows made retrieval worse, not better.** The fixed 32→8→leaf beam discarded at least one required source on every question *before* final ranking. A trusted stable identity plus valid-time and knowledge-time selection recovered every chain. This supports testing multiscale methods as optional **discovery** aids, not letting them decide which mandatory evidence can be discarded. It does **not** establish that semantic clustering is useless or that OrderGuard solves drift.

## What was fixed before ranking

[Fixture manifest](frozen/manifest.json), SHA-256 `14618804ff254dd6bd161afcd1c55373e6a3d16ca5e805ee52bb4952f322b645`: 3,884 generated fictional records; two development seeds × six scenario families = 12 episodes; five questions per episode = 60 correlated queries. Inputs are neither real, held out nor an evaluation of a financial strategy. Candidates see generated evidence and query, not family/labels. [Full oracle](frozen/oracle.json) and primary metric were frozen before any selector was run.

- One registered fictional setting is attested at effective days 0, 20, 40 and 60. That spacing separates proof records by dozens of distractors. In correction scenarios a revision committed on day 79 changes the record that applied from day 60. At a fixed valid day 70 the answer therefore differs before vs after day 79. A future-effective update is already known from day 72 but must not apply until day 90. Commit and effective cutoffs must both be honored.
- Families: creeping +1 changes, a change in the *topic of discussion* without setting drift, delayed upward and downward corrections, an abrupt jump, and a future-only jump. Another synthetic scope reuses names and revision IDs. Different registered fields and nonoperative notes share query terms. Some relevant rows use a channel alias rather than the literal subject name. Distractor density is intentionally adversarial, not calibrated to any operational corpus.
- For this controlled label only, gradual means a net increase of at least three units from baseline through at least three successive unit rises. A jump hitting the threshold without that path is abrupt. Smaller net changes are clear. These labels describe a numerical pattern, **not** intent, violations or real reviewer judgment. Forty gold queries are clear, 12 gradual, 8 abrupt; constant “clear” would already get 40/60 final labels.
- The primary test is whether **all** 3–5 mandatory source occurrences needed for the chain are present within 5 or 8 returned IDs. Retrieval may include extras; full-chain *presence* does not establish selection of the correct newest revision or an authoritative answer. We separately record mean per-question gold-source recall, old-revision hits and cutoff violations. Gold pins scope, source ID, revision, SHA-256, exact UTF-8 byte interval and quoted integer. The same integer appears elsewhere in each source. There are 228 required spans **across questions**, not 228 distinct events.

## Results (development data only)

| Method | Complete @5 /60 | Complete @8 /60 | Mean source recall @8 |
|---|---:|---:|---:|
| Flat BM25 over scoped visible sources | 6 | 6 | 13.33% |
| Multiscale lexical beam over the same sources | 0 | 0 | 7.39% |
| Flat BM25, registered sources only | 4 | 4 | 52.67% |
| Multiscale beam, registered sources only | 4 | 4 | 52.67% |
| Most recent registered rows by effective day and commit, ignoring exact key | 0 | 0 | 54.67% |
| Exact supplied key, registered role, authoritative revision per effective day and cut | 60 | 60 | 100% |
| **Deliberately leaky control:** exact key, ignores knowledge cutoff | 56 | 56 | 98.33% |

[Machine metrics, including scenario-family breakdown](observed/metrics.json) · [per-query ranked IDs](observed/ranked-results.json) · [independent controls](audit-results.json).

**How the comparison works.** Flat and hierarchical BM25 receive the same source text, question terms, scope and visibility filters; the leaf-level score is identical. The hierarchical version concatenates contiguous groups of 32 eligible rows, selects the top two by BM25, chooses four groups of eight from those parents, then scores individual evidence in those groups. This is fixed two-level time/order windowing, **not K-means, approximate attention, semantic embeddings, learned drift or a trained model**. Source visibility is filtered *before* computing IDF, including for historical queries. The reference computes flat statistics across the eligible set; do not infer production speedups or 4M-token scalability from the pruned final beam. Filtering to registered envelopes changes the corpus/IDF and removes many decoys, but role alone still cannot distinguish unrelated registered fields; more partial coverage need not improve complete-chain count.

**Why it failed here.** Even allowing *all* leaves in the selected blocks rather than just eight results, the unrestricted beam retained only 103 of 228 gold occurrences and all required sources on **0/60** questions. No downstream reranker can reconstruct the omitted evidence. With registered-only scopes the eligible pool contained at most 18 records, so the beam no longer cut out any gold; it matched flat ranking. [Pruning diagnostic and concrete omissions](beam-diagnostic.json). For `dev0-0/before_fix`, the unrestricted parent selection excluded both D040 and D060. This is a mechanism observed on a templated fixture, not a universal property of hierarchical retrieval.

**Why the exact baseline won.** It receives the pre-established claim key CAL, correctly typed/registered records and effective dates from the fixture. It selects the latest committed revision for each eligible effective date and retains the chronological chain. This is a deliberately privileged structured baseline, **not** a fair claim that natural-language entity linking, fact extraction, real authority, or the production application is solved. Only that baseline and the negative control attempt a numerical label: it got 60/60 under the defined rule; the invalid lookup got 56/60 and returned four not-yet-known revisions. Flat and hierarchical routes return candidate IDs, never authoritative answers.

**Controls and limitations.** Independent audit recomputed 228 gold span occurrences, bitemporal winners, label distribution and 840 ranking traces; it rejected a valid number taken from the wrong byte occurrence and a genuine older revision presented as current. The topic-only cases stay clear despite discussion shifting subjects. Abrupt and future-effective changes are not mislabeled as slow drift by the structured baseline. We did not test long natural-language propositions, fuzzy authority, independently signed records, clock skew, tombstones, uncertain extraction or missing source coverage, irregular/ragged updates, downward drift, multilingual query matching, or production storage. Time stamps are generated, not a real measured stream. There is no independent holdout, statistical confidence or model evaluation. The repeating shape and deliberately strong distractors can favor the structured baseline and hurt BM25.

## Reproduce

From this directory on Python 3 (standard library, <10 MB artifacts, no external service):

```sh
python3 -B evaluate.py --out /tmp/og-correction-new-result
python3 -B audit.py /tmp/og-correction-new-result
```

Choose a new output path. [Fixture writer](freeze.py) refuses to overwrite the frozen bundle; run it only in a fresh directory to regenerate. [Selectors](compare.py) produce all ranks before [the evaluator](evaluate.py) loads the gold file. [Independent auditor](audit.py) imports neither the generator, selector nor scorer.

**Next experiment, not yet run:** freeze a fresh paraphrase/ambiguous-entity family in which the query has no canonical claim key. Compare flat seeds + bounded revision/lineage expansion against variable windows and a lexical-clustering arm using identical metadata and a fixed byte budget. Require abstention on unresolved identity, conflicting evidence, or missing mandatory provenance. Separately measure routing/retrieval success, coverage attestation and only then the quality of the drift judgment. Do not tune on a reused “blind” fixture.
