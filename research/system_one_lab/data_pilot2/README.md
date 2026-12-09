# PL2: can a new mechanism still fool a word matcher once label support is balanced?

**Verdict: yes.** This second **development** cohort challenges the weakness uncovered in PL1 without reading or modifying its reviewer set. It does not establish a winner, and is not training or promotion data.

**What changed.** Four financial-control mechanisms absent from PL1: matching the hedge currency **and** due date to confirmed payables; weighting the new position's look-through exposure; releasing an old liability only after both parties consent to its novation; and counting two distinct principals, not two seat names. Four mechanisms × two roots × six verdict conditions = **48 unique decisions**. Each decision has one narrative-letter view and one operational-log view, for **96 presentations, not 96 independent decisions**. Each root supplies a clean control and five single-field changes; the control is reused for five comparisons. Policy, decisive evidence and submission are spread over 140 fictional calendar days with eight records per view. No stream throughput or 140-turn closed loop assessed.

## Actual runs

Every scored presentation’s source root is excluded from training. Each held-out mechanism/style test set has two examples of each verdict within that mechanism; all six labels remain equally represented in training. The no-model lexical baseline normalizes opaque IDs and dates and cannot compare reference identifiers perfectly; this prevents memorizing case IDs but also removes a legitimate cue for correcting a bad memo citation. The numbers below are about this specific, deliberately incomplete baseline, not all symbolic systems.

| Training → test view | Mechanism left out? | Exact / 48 | Complete clean+change pairs / 40 | False clearances / 32 nonclearable |
|---|---|---:|---:|---:|
| Letter → letter | No; other root in same mechanism | 30 | 6 | 6 |
| Letter → letter | Yes | 19 | 6 | 10 |
| Log → log | No; other root in same mechanism | 29 | 3 | 4 |
| Log → log | Yes | 14 | 2 | 11 |
| Log → letter | Yes | 20 | 3 | 8 |
| Letter → log | Yes | 16 | 3 | 8 |

The always-proceed baseline scores 8/48, 0/40 complete pairs, 32/32 false clearances. **The style switch is not uniformly worse**: log→letter got 20/48 under mechanism holdout vs 19/48 letter→letter. This small cohort does not rank writing styles. All 16 condition/algorithm rows with per-verdict and per-mechanism denominators, inappropriate interventions, exact pairs and false clearances are in [baseline_rows.jsonl](baseline_rows.jsonl). Pair observations are correlated; do not present 40 independent experiments, the two presentation scores as independent samples, or a significance interval resting on those assumptions.

## Separation and integrity

1. [World/contract state and oracle](world.py) never import the renderer. [Natural-language renderer](render.py) has a closed public-factual field interface (no verdict, arm, split, expected answer) and no generator or oracle import. The two views preserve event IDs, scope and source actors, but vary phrasing/format. **Both were written by the same AI author** using the same structured facts: neither author-blind nor natural language guaranteed lossless. A new independently authored blind test must use other people or separately controlled authors/systems; a directory on this Mac is not an access boundary. No claim these 48 authored expected decisions represent owner consensus.
2. A [second implementation](audit.py), independent of generation imports but written by the same author, checks 96 records, six-class support in every mechanism/style, primary-source ID existence, consistent dates/scope between views, one intervention per variant and recomputes the contract outcome from saved worlds. It does not independently judge whether each natural-language wording faithfully communicates all facts. Six tests (one positive, five deliberate mutants) exercise leaked target fields, provenance and chronology corruption, incorrect labels and changed-variable declarations.
3. [Design freeze](DESIGN.md) SHA-256 `eefd333c8b055b1079ddf408c478805d33eebe8732b6c0c2a5bbc33cb62b70eb`. New empty-directory rebuild produced byte-identical saved worlds, inputs and scoring key. Model-facing [inputs](frozen/inputs.jsonl); identifiers plus dev expectations and reference IDs kept separately. No reserved gold, previous reviewer inputs or real account data read. This packet contains **no sealed holdout**.

## Reproduction and cost

From this directory: `python3 -B build.py /tmp/<new-empty-path>`; `python3 -B audit.py frozen`; `python3 -B -m unittest -v test_audit`; `python3 -B probe.py`. Stdlib only. Single observed warm local probe: **0.16 s wall / 0.13 s user / 0.01 s system**; roughly 280 KiB allocated for the frozen payloads. No GPU, network downloads, external providers or trading. Test time is not an inference-latency result.

**What to try next.** Compare this weak lexical control with an identity-preserving typed baseline and a bounded small-model reviewer on identical model-visible inputs. For promotion, a separate reviewer/operator must author and isolate new scenarios and natural sources, preserve all labels in every mechanism fold, adjudicate ambiguous choices independent of the generator, and lock predictions before opening keys. Our 48 dev decisions should remain public to the lab and never be recycled as blind evidence.
