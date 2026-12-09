# T17-shaped source admission at the native C15 trainer

**Status: source eligibility and complete target/EOS now have separate opt-in checks at the trainer.** With no source enrollment, eligibility is still not measured. No checked-in producer was found that consumes T17's train-gated cases and converts them to C15 training messages. This is a missing link, not evidence that anyone trained on a restricted source.

| Boundary | What the code does |
|:---|:---|
| [T17 registry](../../work/T17/t17/registry.py), [build](../../work/T17/t17/build_all.py), [loader](../../work/T17/t17/loaders.py) | Registry requires `usage_class == "train"` and available status. A direct training load additionally checks the on-disk training flag; the iterator joins converted cases with sidecar labels. Case ID, group/episode, `provenance.public_source` and label source ID exist here. The separate audit inspects copied records for restricted IDs; it is not called per yield by the loader. The summary's raw-cap hashes are not commitments to generated chat lines. |
| [Track A](../prep_track_a.py) | Reads instruction/answer rows from a DianJin snapshot and writes messages after filters. Its FinQA-family evaluation questions are overlap filters, not the T17 training loader. |
| [Track B](../assemble_b.py), [student writer](../track_b_data.py), [operator runbook](../../CODEX_RUNBOOK.md) | Builds its own synthetic situations and pairs them with teacher output. Its student file has situation ID + messages, not a T17 source receipt. |
| [Sync](../sync.sh) → [evaluation builder](../build_evals.py) | A similarly named FinQA path provides a dev file for evaluation. This is not a converted training case sent to the SFT writer. |
| [C15 trainer](../train_lora.py) → [complete-target preflight](../complete_targets.py) | Reads JSONL from a caller-selected path. In strict mode the optional SHA checks the file bytes; the validator checks the conversation and complete answer+EOS on the enrolled tokenizer. Those target checks alone establish no source eligibility. The optional [source check](../source_admission.py) runs first and binds the same file digest to the target check. |

The checked source search included SFT producers, Python/shell consumers of the T17 loader and converted paths, and the runbook. It does not attest to notebook cells outside this checkout, manual transforms or remote jobs. It did not inspect dataset rows, labels from any corpus, closed evaluations, or host logs.

## Producer contract and boundaries

1. **At the converter**, consume the train-gated source snapshot and independently approved partition manifest. Require the case ID prefix, case source, label ID and label source to agree; reject duplicated or missing joins. The registry's train usage is source-level, **not** a per-record train split. Do not turn an enrolled public reader-question label into an owner endorsement.
2. **Keep lineage out of the model prompt.** For each output, a separate run manifest binds the exported JSONL SHA-256 and row number (or unique output ID) + exact line SHA-256 to the immutable upstream case/label hashes, case/source ID, root/group and upstream split; include every parent for composite samples. Pin the registry, permission/split manifest and transform version/digest. A digest calculated from a newly submitted anonymous line is not a trusted enrollment.
3. **At intake**, require a manifest digest supplied independently of the file in a declared T17-derived job. Verify exact one-to-one coverage of exported lines, all parent identities/bytes, split eligibility, current project registry eligibility and disk permission. Unknown class, missing lineage, repeated/omitted row, split disagreement, changed source/target, or unapproved transform means no training admission. A sender-provided `"source_id"` or matching file hash alone never clears this gate. A completely laundered, falsely attested upstream source is outside a digest check.
4. Report **source eligibility** separately from **complete target/EOS**; for this source path both must pass on the same byte snapshot before model initialization. Neither answers whether the target is true, generalizes, or reflects owner intent. Existing Track A/B are not silently reclassified. **The intake checks an independently pinned receipt; no actual T17-to-SFT converter, independently authenticated dataset origin or legal interpretation is supplied.**

## Public preflight

From `research/system_one/`, use the native entry point and a previously installed enrolled tokenizer:
```sh
python -B s1train/train_lora.py --preflight-only --base "$LOCAL_TOKENIZER" \
  --data s1train/source_intake/smoke/chat.jsonl \
  --source-enrollment s1train/source_intake/smoke/manifest.json \
  --expected-source-enrollment-sha256 92d14907f10a5344c4be583268cbc60017a439d1fb3ccdbce309e23787bea265
```
**Pass:** one invented row eligible, one full JSON answer plus EOS kept, exit 0. **Refuse:** substitute `eval_only.manifest.json` and its separately fixed pin `3f70c73ed46bc4e8f6793b60efa9c8a0641fcff58b052e2aefa27694cdf6aaeb`. Its exact same chat and parent files now describe an evaluation split: zero rows admitted, `nontraining_or_unknown_split`, target check **not run**, exit 2. Conversely, `--max-len 1` with the training enrollment admits the lineage but rejects the target. No model loads in preflight-only mode.

**Scope of v1.** One source, one case and one sidecar per distinct exported line. Use the [toy enrollment](smoke/manifest.json) as the field reference. File hashes cover complete bytes; one-based line hashes cover bytes before LF (an actual CR is retained). `source_index.json` is a pinned native-shaped permission snapshot; the registry is read from the fixed local checkout, so a thin copy of the training scripts lacking it cannot pass. The transform descriptor, case and label files must be present beside the manifest; no URLs or manifest-supplied file paths are followed. No partial-batch release, original dataset content in fixtures, or support for composite/many-to-one transforms. This prototype reads whole files and is not a streaming-scale performance claim.

**Who is trusted?** The operator must obtain the enrollment SHA from a trusted data owner out of band. A freely supplied issuer string, a SHA recomputed from the submitting party's manifest, or these example pins for unrelated rows are not independent clearance. The holder must establish actual origin, permission and the global split map before issuing it. The check binds the declared group to the parent and enforces the declared split; it does not inspect a hidden corpus for group overlaps, authenticate issuers, contact licensors, execute a converter or prove that the answer means what the source says. The fixture only borrows an enrolled source **namespace** to exercise native validation; its nursery card is not a record from that project.

From the checkout root, run the four offline test groups (native CLI with fail-on-import guards for model libraries):
```sh
.venv/bin/python -B -m unittest discover -s research/system_one/s1train/source_intake -p test_native_source.py -v
```
They additionally cover altered exported bytes, altered or absent parent, missing/wrong manifest pin, unknown parent join, a restricted registry class even with a new issuer pin, and the original no-source preflight. No source bundle is attached by default to training. The success path that actually starts a Trainer was not run.

### Reproduce the original source-loader / structural-validator boundary

From the checkout root, with existing System One dependencies (including SciPy) installed:
```sh
python -B research/system_one/s1train/source_intake/check_boundary.py
```
On the recorded Mac checkout, the two existing virtual environments supply NumPy and SciPy separately; the verified invocation was:
```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/yash/Orderguard/orderguard/.venv/lib/python3.12/site-packages .venv/bin/python -B research/system_one/s1train/source_intake/check_boundary.py
```
The witness points the *actual* T17 loader at a temporary directory holding one invented nursery card, an invented sidecar and a fixture manifest. One source class with an affirmative manifest returns that invented pair. Either a restricted class despite a permissive manifest, or an otherwise eligible class lacking manifest permission, is refused. Separately the native C15 conversation validator accepts the same invented chat shape bare or tagged with an ineligible source. That is a **structural** pass, not target-tokenization, admissibility, evidence of a restricted example being trained, or an instruction to train. No real records, tokenizer, model, license reinterpretation or network service was used.
