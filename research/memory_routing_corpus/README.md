# Can a bounded reader keep the old exception?

This synthetic benchmark supplies inputs and an independent answer key, **not a router or a model evaluation**. The question is a historical one for a fictional desk: at a specified cut, what ceiling and special handling apply to this particular parcel? Require exact evidence; abstain when a complete answer is unsupported. Ordinary process facts, drafts and similarly worded records sit alongside the relevant directives.

From this directory, using only Python's standard library:

~~~sh
python3 -B generate.py --out /tmp/og-new-small
python3 -B generate.py --out /tmp/og-new-million --tokens 1000000 --split challenge --per-stratum 30
python3 -B audit.py /tmp/og-new-million
python3 -B -m unittest -v
~~~

Use unused output directories. The generator refuses overwrite. Each run writes a streamed UTF-8 documents file and queries to `reader/`; `scorer/` holds the answers and manifest. Pass the **reader directory only** to candidate processes. An untouched reader must not be given the scorer directory, generator, or test labels. Path separation alone is not a confidentiality boundary. Seeds, generator and public splits are not independently held out. Source IDs do not encode treatment names.

**Five opportunities, reported separately:**

| Stratum | What a correct reader needs |
| --- | --- |
| Old exception | The new amount **and** the much older condition it did not revoke. |
| Fresh correction | The amendment that actually withdrew the earlier exception. Treating the old exception as active is wrong. |
| Scope distractor | Two target-desk excerpts; the apparent special instruction is for a different desk with the same parcel identifier. |
| Clean | Two target-desk excerpts supporting ordinary handling. A reader that raises an exception on every case fails this control. |
| Missing | Cite the withdrawal and abstain on a current ceiling. Neither the retired number, the other desk's figure nor future material fills the gap. |

Every query has a future bulletin and a superseded numerical value. Most background documents use an actual queried scope/subject and include draft proposals, inventory and review language. Fixed textual templates remain far easier than real evidence. The known cut is ingestion order, not an economic or wall clock. Synthetic desk/parcel metadata is trusted. In this lab `forbidden_as_current` means “does not support the **present-tense** answer,” not “never mention this passage as historical context.” Quoted references use UTF-8 byte offsets and SHA-256 of the exact quote, not character offsets or file-line offsets.

**Scale and scoring.** `--tokens` is the exact sum of whitespace-delimited **document-body words**, not JSON bytes, tokenizer-specific tokens, admissible words, or evidence delivered. For a model claim, measure the actual model tokenizer after serialization, including instructions, calls and answer. The manifest separately counts the full stream, evidence eligible by cut, and per-query eligible volume after scope+subject filtering. The audit measures the number of eligible words *after the end of* the oldest mandatory document. This is a conservative statement about what a tail-only reader could see, not observed reader recall.

Keep case-complete recall over all answerable queries separate from per-span recall, per-stratum denominators, correct abstentions over missing cases, and false special handling on clean cases. Report budget and wrong-scope, future and superseded evidence separately. A candidate gets no credit for guessing the answer without the required excerpts. Change only corpus length to compare depth: fixed seed/split/case count preserve case IDs, facts and quote spans, with different timestamp cuts. To scale the *same scoped query* beyond a million words, try `--tokens 8000000 --split challenge --per-stratum 1`; report the per-query eligible volumes, not 8M per query.

**Inspected run (seed 1102, challenge, 30 cases per stratum):** 10,857 documents / 1,000,000 body words, 975,866 eligible words; 150 queries (120 answerable, 30 mandatory abstentions); 240 required spans, 390 forbidden-as-current spans (180 superseded, 150 future, 60 wrong scope). After exact scope+subject filtering the per-query volume was 3,444–6,579 words (median-low 4,884). The oldest mandatory document fell outside a 4,096-word tail in 30/30 old-exception cases globally and 23/30 after scope+subject filtering. Document-stream SHA-256: `7c382bf550b464c2c7c2df1187f7acae2115e6d7f964c40dbb9e689f929f802a`. No learned retrieval, model judgment, production performance or independent accuracy claim is implied.

**Single-subject depth control (not statistical quality evidence):** the 8M-body-word command above generated 83,350 records and five queries, one per stratum. Even after both scope and subject filtering, each query had 1,167,442–1,180,217 eligible body words. The single mandatory old exception ended **1,113,943 scoped, eligible words before the cut**. All eight required and 13 forbidden spans audited. Document-stream SHA-256: `fabe082aad31a335b586155bcb8ae2d1234e8ef1f48c032c36089a315481789d`. Use this for a stress case, not a 150-case distribution or evidence of one million model tokens consumed.
