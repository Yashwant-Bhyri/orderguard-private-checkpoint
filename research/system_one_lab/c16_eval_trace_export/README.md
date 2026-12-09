# C16: two valid answers, two material failures

This is an export of an **already inspected development diagnosis**, not a new model run. Both Qwen Cedar records returned a valid **hold** recommendation. All nine cited snippets (seven plus two) are literal matches to their offered source records. Neither answer supplied a correct operative justification.

| Previously reviewed Cedar arm | Format / literal check | Published independent judgment |
|---|---|---|
| Existing minimum of 70 | Returned, wrapper-valid, 7/7 literal | The direction to withhold clearance was correct, but the arithmetic used to justify it was wrong. |
| Owner-amended minimum of 65 | Returned, wrapper-valid, 2/2 literal | The hold was unnecessary. The model confused operating under the owner's change with the desk requesting authority to change the rule. |

Neither hold is an abstention or an absent result. The [independent historical readout](../reviewer/r2_world/MODEL_READOUT.json) reported the two different material errors, not a separately graded measure of whether *all cited evidence together* was necessary and sufficient. That dimension is therefore explicitly **unreviewed**, not a pass or a failure inferred from exact quotation. The readout's aggregate 3 valid / 10 exact citations / 2 correct clearance directions includes a third ECHO case; do **not** apply that denominator to these two Cedar records, average them into a model score, or treat them as two independent scenarios.

[Two-row versioned export](cedar.known-development.v1.jsonl) · [Renamed-case red control](contamination.results.json) · [Historical run provenance](../lead/long_r2/qwen_run/README.md). Each row stores case ID, scope, cut, observed model revision, original JSONL line and digest, resolved/native packet pins, literal citation spans in the cited UTF-8 source texts, and a published review reference. The two upstream case IDs exist; an independent root/family ID does not appear in the enrolled run, so it is null rather than invented. No raw model stream, private reasoning, full prompt, or private key is exported.

## Reproduce or screen metadata

From this directory, offline and no model calls:

```sh
python3 -B export.py | cmp - cedar.known-development.v1.jsonl
python3 -B export.py --contamination-control
printf '%s\n' '{"case_id":"new-name","resolved_full_packet_sha256":"3c3294945ab90185282c97f047ddb1a0e3a9db9425f2368a953446373464ddd3"}' | python3 -B export.py --screen-metadata
```

A future intake must compute packet identity at a trusted data boundary; do not accept an applicant's unverified digest as proof of freshness. The screen rejects an enrolled case ID, resolved/native packet digest, or the exact evidence-content fingerprint. The latter ignores renamed case/document IDs and presentation order. In the red control, changing **all those identifiers** still refused the already-seen packet while retaining both traces as historical development evidence.

This small denylist covers the two exposed Cedar arms, not all public cases or the rest of System One. A new unknown hash is **not clearance for holdout**. Edited wording, partial overlaps, related roots, semantic paraphrases, exposure through other tools, or prior model training aren't ruled out. The two old development JSONL files were re-read to reproduce these traces. Original sealed answer files, private per-case labels, and pending experiments were not opened; the third historical response was not graded again. This does not train or select a model.
