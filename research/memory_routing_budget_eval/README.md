# Evidence retrieval under a real byte limit

Predeclared, before measuring: reproduce the public seed-1102 challenge at 1,000,000 body words, 30 cases per stratum. Limit each candidate evidence packet to **1,280 canonical JSONL UTF-8 bytes**, including the newline, query ID, disposition and metadata for every complete retrieved record. This approximates an evidence transport budget, not an actual model context. Both arms rank by the same as-of inverse-document-frequency weighted lexical overlap; ties by oldest arrival then ID. Only the admissible pool differs: lexical all records vs lexical constrained by trusted desk, subject and known-through ingestion cut. The unrestricted pool is intentionally unsafe and offline only. Pack in rank order without splitting a document; skip nonfitting items. Neither reader interprets current directives; every packet expressly withholds an answer. Do not call “any text found” a correct answer or call always-withholding an effective selective abstention policy.

Score after recording packets: whether every required UTF-8 span is available in full, per-span coverage, forbidden-as-current text exposure by reason (not necessarily *used as current*), wrong-scope/subject and future documents, empty packets, missing-case withholdings with their required withdrawal, and answerable cases withheld. Verify reproduced source IDs, bytes, wire bounds, one packet per query. The answer key never supplies inference-time features. Separate code, separate command lines; no claim that local file separation is sealed custody.

The 150-query reader does **not** enroll a revision graph, trusted directive type, or requested decision root. No three-way graph score from gold labels or text templates. Separately exercise a producer-authored, fictional typed route and a matched lexical reference at the same wire ceiling, including a later correction which invalidates an older declared dependency. Do not pool these cases with the 150 or infer real efficacy. Evidence only, no model, provider, or action.

## Observed, not inferred

| Under the same 1,280-byte ceiling | Lexical, unrestricted | Lexical, desk+parcel+cut |
|---|---:|---:|
| Answerable cases with all mandatory excerpts present | 30 / 120 | 120 / 120 |
| All mandatory spans present, across 150 cases (including abstain) | 30 / 150 | 126 / 150 |
| Individual mandatory spans available | 120 / 240 | 216 / 240 |
| Missing cases withheld **with withdrawal present** | 0 / 30 | 6 / 30 |
| Foreign desk documents / future documents presented | 279 / 62 | 0 / 0 |
| Gold-tagged superseded spans also present | 61 / 180 | 180 / 180 |
| Min–max bytes, complete JSONL packets | 1,232–1,280 | 931–1,280 |

For each of old exception, routine control and foreign-desk distractor the all-spans rate changed from 0/30 to 30/30; fresh correction remained 30/30. All 30 previously complete cases stayed complete; 96 additional cases became complete. A “span available” means *the complete unmodified original bytes arrived inside a returned document*. The retriever did not isolate the gate's exact span, label it current, interpret it, or produce a decision. Wrong-scope document counts include all returned records; gold-tagged foreign/future/superseded exposures are a separate narrower metric in the receipt. Every packet explicitly withholds an answer (including 120/120 answerable cases); do not report a selective abstention accuracy. No empty packets.

The striking result is the **wrong-but-in-scope source**: boundaries removed every wrong desk and future record but let through all 180 labeled obsolete spans, while the actual withdrawal was absent from 24/30 missing cases. A packet containing *both* the old and the correct directive counts as fully covered but cannot establish which is current. These synthetic cases do not validate a decision reader.

## Small functionality check: explicit dependencies, not a guessed graph

In `fictional_producer.json` the fictional herbarium, unrelated to the generator/scorer, records an explicit decision root, opaque arrival identities, supersessions and direct dependencies. Scope/subject/query are enrolled separately from each text. `graph_check.py` inserts them into #16's actual Store and compares three cuts with the scoped lexical reader at the identical maximum wire size (different wire schemas; no utility or byte-efficiency claim). At cut 5 the router presents the specifically enrolled conservation slip and catalog instruction (1,085 bytes). At 6 the old binding is stale: 410-byte unavailable diagnostic, **no excerpts**. At 7 the renewed root brings back the corrected slip (1,082 bytes). The lexical control finds only the three question-like records at each cut. Assertions compare actual IDs, raw ranges/digests, unavailable reason and transmitted bytes; this is one positive/change/recovery walkthrough, not three independent examples.

**Next product requirement:** a source-owning adapter must enroll original arrival-specific identities, issuer/scope, revision/withdrawal links and versioned decision prerequisites *before* a graph comparison on a larger cohort. Allow proposals from semantic retrieval, but do not silently promote a proposed edge to a current directive. Neither the existing 150 sources nor the 150 answers can confer this authority. The small example uses trusted fictional metadata, not authentication; the timeline is not proof all relevant dependencies were declared.

## Replay

Run from this directory; Python 3.12, standard library only. Use a fresh temp directory (output paths must not already exist). To run without network on macOS, prefix each Python command with `/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)'`.

    d=$(mktemp -d)
    python3 -B ../memory_routing_corpus/generate.py --out "$d/data" --tokens 1000000 --split challenge --per-stratum 30
    python3 -B retrieve.py "$d/data/reader" "$d/packets"
    python3 -B score.py "$d/data" "$d/packets" > "$d/scored.json"
    cmp observation.json "$d/scored.json"
    python3 -B graph_check.py > "$d/graph.json"
    cmp graph_observation.json "$d/graph.json"

`observation.json` pins all three corpus-file hashes, each full output stream's SHA-256, per-stratum counts and measured wire lengths. Reader and scorer are deliberately separate APIs; a public generator and separate directories are not a blind holdout. No live provider, model, customer data, trading, or deployment.
