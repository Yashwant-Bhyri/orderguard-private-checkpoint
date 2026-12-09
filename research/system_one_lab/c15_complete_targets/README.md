# C15 | Don't train on half an answer

The existing supervised trainer keeps a row whenever **any** assistant token survives truncation. At a 525-token limit its real encoder kept **7 of 15** answer/end tokens from the first published nursery example. Its own filter accepted that fragment. The second row retained no target tokens. The new opt-in preflight rejects both before model loading, with distinct reasons.

| Token budget | Existing native filter, first row | New packet admission |
|---|---|---|
| 525 | Keeps the first 7 target tokens | 0 keep / 2 drop: partial target; no target |
| 532 | Keeps all 14 JSON tokens but not EOS | First row still dropped |
| 533 | Exact first answer **and EOS** | 1 keep / 1 drop |
| 665 | Both full target spans present | 2 keep / 0 drop |

**Operator:** from this directory, run `python3 -B admit.py --max-len 525 --require-all`. The read-only command prints per-row keep/drop reasons, native-filter behavior and total counts; it exits 2 if any row is dropped or the dataset is empty. At `--max-len 665 --require-all` it exits 0 for this exact corpus. Without `--require-all`, the command is a report only. No data are rewritten and no trainer runs. Replays: [mid-answer](partial.json), [exact first boundary](boundary.json), [both targets complete](complete.json). Tests: `python3 -B -m unittest -v test_admit`.

**What is bound:** both public development prompts and expected assistant bytes derive from [the existing nursery corpus](../c15_training_packet_preflight/README.md), never from the candidate's answer. With `--data supplied.jsonl` a syntactically broken answer or a different valid JSON answer for the same prompt is rejected separately. The opt-in reader pins the [trainer](../../system_one/s1train/train_lora.py), executes its actual `encode` and retained-target predicate without importing model code, and checks the exact prompt prefix, mask, full output IDs, decoded assistant bytes and final EOS. It reuses the local cached Qwen2.5 tokenizer and original template from the earlier preflight; an unknown/missing tokenizer contract drops the rows instead of guessing. The older native trainer remains unchanged, and its default path still has the partial-target behavior.

This is strict exact-answer compatibility for an enrolled **finite JSON** development packet. It is not a generic semantic judge, a holdout, an improvement in trained model quality or validation of another model's tokenizer. No new training examples, model weights, GPU jobs or network downloads.
