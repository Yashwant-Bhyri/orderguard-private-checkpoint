# W1 • Northbridge institutional paper-world campaign

**Scope:** reproducible offline simulation; not a broker, trading system, production load test, or Memory certification. Built from `docs/rms/01_MEMORY_CERTIFICATION.md` rather than any candidate implementation. No live accounts, real data, keys, model, exchange, remote service, or holdout cases. The primary oracle is the hand-written `expected_wire.json` and `expected_reads.json`, saved before running the candidate. Readers and candidate do not receive oracle data.

## The world and what we exercised

From January 1 through June 30, 2027 (181 fictional days), Northbridge Treasury has reserve book A, income B and quiet controls C/D. Eight synthetic desk identities per focal book. A opens at $70k with a $100k cap; proposals use a $100 trusted paper mark. Simultaneous IDs across books/tenants are intentional. Another tenant submits the same O1 on an independent book ledger. Incoming text that quotes the cap does not amend it. A Chinese-language duty, a corrected reference figure and an immutable report test whether “what we believed then” is confused with “what we know now.” Full tapes add 500 background occurrences/day at specified offsets: 14 market references, 3 issuer documents, 2 historical reconciliations and 1 control notice per 20 slots. These are templated fictional inputs, not authentic venue or filing distributions, and do not mutate the planted live exposure.

* **Rich tape:** `rich-exact.jsonl` and `rich-control.jsonl` contain 44 scripted records each. The 181-day focal preset adds 90,500 background records. A/B/C seeds use independently variable focal backgrounds. The correction vs acknowledgement twin differs at exactly one delivery. Duration, offered order, scope, unrelated reports and all generated background stay fixed. Correction must not rewrite a previously sent report.
* **Native candidate lane:** `wire-exact.jsonl` is the typed, 30-row `og-sim-v0` subset supplied to a separate invocation of the sibling's synthetic harness. Eight frozen expected triples check verdict, dollars already reserved and total constrained exposure, including the two scope-isolation controls. `candidate-wire-output.jsonl` is the subprocess output; `wire-result.json` is the separate verdict. We do NOT claim all 90,544 inputs were processed by that candidate. A fresh paper mark remains valid for 10 minutes over the focal cohort; this is not the designated 30-second stale-price twin.
* **Blind boundary:** generator/translators serialize only raw facts and proposals. Only `audit.py` reads the frozen answers. Its raw check is independent fixture self-consistency (9 probes per twin), **not a candidate Memory query**. `negative-control.json` changes only O5's verdict in genuine stdout and proves the auditor rejects it.
* **Alternative orderings:** `permutations_spec.json` declares expected outcomes by chronological rank, not by winning agent ID. `permutations.py` starts the candidate in its own process 24 times, using every ordering of the four D078 offers plus both isolation controls. This checks legal *serializations*, not actual concurrent execution, crash resilience, or distributed isolation.
* **Authority/freshness supplement:** a separately frozen seven-proposal sequence tests that a pre-revocation read holds, a fresh read under explicit revocation refuses, and another book still proceeds. A separate one-millisecond twin requires ALLOW at 30,000 ms and HOLD at 30,001. This replays Boolean fixture authority sequentially, not a signature or actual CAS race. Reproduce: `python3 -B authority_probes.py ../w1_integrated_harness/harness.py`. Results: `authority-probe-results.json`.
* **Not wired:** rich source revisions, exact-byte duty queries, prior-knowledge queries, D100–D180 mandate/capture/restart scenario records, cash reconciliation, real signing/proof verification, database durability, model adapter calls, true compaction, true races, timed mixed load and the 31-distractor cohort. Some D100–D180 records are test stimuli specifying required hooks rather than events proving those hooks ran. The original PRD requires all these independent gates. No release claim.

## Reproduce in this directory (Python stdlib)

```sh
python3 -B -m unittest -v test_campaign.py
python3 -B campaign.py rich > /tmp/og-focal-small.jsonl
python3 -B audit.py raw /tmp/og-focal-small.jsonl
python3 -B campaign.py wire > /tmp/og-focal-wire.jsonl
python3 -B ../w1_integrated_harness/harness.py /tmp/og-focal-wire.jsonl > /tmp/og-output.jsonl
python3 -B audit.py wire /tmp/og-focal-wire.jsonl /tmp/og-output.jsonl
python3 -B permutations.py ../w1_integrated_harness/harness.py > /tmp/og-permutations.json
python3 -B full_pair.py > /tmp/og-pair-hashes.json
# Optional: materialize (~33 MB) and replay all raw occurrences. No model calls.
python3 -B campaign.py rich --slots 500 --seed og-memory-cert-v1/A > /tmp/og-world.jsonl
python3 -B audit.py raw /tmp/og-world.jsonl
```

`campaign.py {rich,wire,manifest} [--days 1..181] [--slots 0..500] [--seed og-memory-cert-v1/{A,B,C}] [--variant correction|control]`. Sequence IDs are monotonic across all publishers, with script order resolving scripted ties and scripted inputs preceding background on identical millisecond. Full canonical wire is UTF-8 sorted ASCII-key JSON, unescaped non-ASCII, compact separators, LF per row. Scoped IDs are separate from arrival sequence (a duplicate receipt retains its original ID). Background choice is sorted-list modulo the big-endian leading 64-bit SHA-256 of `seed|tenant|book|day|slot|field`; the book selection step uses scope placeholder `*`. Only small canonical slices are checked in. Independent full-stream fingerprints/byte counts are in `full-pair-results.json`.

## Next experiments

1. Add an actual scoped historical query endpoint to the candidate (bytes, valid/known-at, provenance, authoritative role, conflict); execute these exact same frozen duty/revision expectations instead of testing only the reference world.
2. Persist the checked exposure/reservation + receipt boundary; replay the same trace across kill-before/after-commit and real concurrent writers. Keep the independent positive controls.
3. Separate informed/unsupported answers in actual model runs, then 31-tenant deterministic offered-load and mixed read/write acceptance. Decline certification on missing evidence rather than treating well-shaped fixture data as proof.
