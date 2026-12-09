# Two local examples the LoRA data path can actually read

An imaging original is missing at 09:20, while the steward’s direct R2 nursery count is present. Answer **not established by two primary methods**, not false. At 09:30 the same two reports lead to two distinct enrolled original observations, each recording four occupied trays in R2 at 09:00. Answer **corroborated in this registry**. No hidden rationale or grader answer is used. Both examples share **one previously seen development-world root**: neither belongs in a holdout.

* [Two JSONL messages rows](dev_only.messages.jsonl), SHA‑256 `001c04b945fb4afe0938531e71d03114698cbdae3938b388096514645e852dc6`. Constructor uses only the original [C08 raw input registry](../c08_source_corrob_read/nursery.json) and eligible primary/report bytes. Labels follow the declared matching-quantity/unit/time/scope and separate-observer convention. The [provenance and split manifest](split_manifest.json) records each row’s known cutoff, source file pins, original-world root, target pin and evidence fingerprints. General semantic independence, real-world truth and authorization are not labels here.
* [Native trainer](../../system_one/s1train/train_lora.py) imports heavyweight model libraries and its main loads weights **before** opening the data file. We ran its unchanged JSONL loader comprehension, actual `encode` function and empty-target filter as AST-extracted, source-pinned code, without starting the trainer or importing its optimization/model layers. An offline wrapper read the **real cached Qwen2.5‑32B‑Instruct** tokenization graph and original Jinja chat template using already cached tokenizers/Jinja. The checked-in project Python lacks torch, PEFT and Transformers; a fully offline attempt to resolve the Transformers wrapper could not resolve cached dependencies. No tokenizer/model was downloaded, no weights read, and no full AutoTokenizer or deployment-tokenizer parity is claimed.
* At 4,096 max tokens, the actual input masks were **518 masked / 15 learned**, then **646 masked / 19 learned**. Decoding each target span reproduces exactly its assistant JSON plus EOS (ID 151645); no evidence prompt appears in the learned span. With an eight-token budget both examples lost the entire answer and the native filter discarded both. [Observed dataset preflight](observed.json), SHA‑256 `8c2f13889512d93cecdb6f16b64f1330e514a987ea573ef9140abb05a47c161a`.
* Split guard rejects the root, plus the existing [C16 exact evidence fingerprint + screen](../c16_eval_trace_export/export.py) rejects renamed exact copies. Only its four pure helpers were selected: no grading records or past model answers were opened. Unknown hashes do **not** establish holdout eligibility; partial or semantic overlap and exposure in other contexts remain out of scope.
* No model, loss, optimization step, training run, benchmark, quality measurement or calibration. This packet is a data compatibility fixture, not a sufficient training dataset. Never split these two siblings across development and validation.

## Run
From this directory, a read-only reproduction:
```sh
python3 -B packet.py --jsonl | cmp - dev_only.messages.jsonl
python3 -B packet.py | cmp - split_manifest.json
python3 -B preflight.py
python3 -B -m unittest -v test_preflight
shasum -a 256 -c MANIFEST.sha256
```
The local tokenizer snapshot is pinned and both tokenizer files are hash-checked. For a separately provisioned offline machine, optionally pass `--tokenizer-dir` to a local copy of that **same** snapshot with the existing tokenizers and Jinja packages. If unavailable, fail rather than invent a token count. No live endpoints or writes occur in these read paths.
