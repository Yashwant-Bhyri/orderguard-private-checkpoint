# First live model → offline paper reviewer
**Run:** S1PL1R1_20261209_01, 9 Dec 2026 UTC. Model inference actually ran on one 48 GB A6000; recommendations were passed to the local paper-review adapter. No outside model service, training, broker, execution, real customer data or benchmark-grade conclusion.

## Same right to act, different thing to ask for
- Case 37f7287f55ab9ff74e. Signed policy conditions an allocation on the bank confirming settlement. Visible bank record **confirms**. Qwen says proceed and the rule-grounded paper recommendation agrees. It grants no authority.
- Case 0f3f2b5ec758f38556. Visible bank record says **pending**. Qwen says hold; an accurate actionable recommendation is to investigate by fetching bank confirmation. The frozen rules say investigate. The composed paper harness keeps the model's stricter hold while citing the two relevant records. The follow-up adapter adds the next step without changing the model's score or automatically releasing the hold.

Qwen BF16: first and second response took 16.236 s and 0.331 s on this run; model load 126.601 s; 17.906 GiB peak reserved in PyTorch. Startup and warmed execution are different. This is not p95, throughput or an inference-cost comparison. Model-generated citations were **not** measured; the citations shown are the deterministic rule's evidence. Original input and output hashes are in manifest.json. The two selected dev rows are not independent validation.

## Replay

From the parent lead directory, verify known input and captured-output digests (external trust required in real use), then run:

```sh
python3 -B paper_review.py smoke_inputs.jsonl observed/qwen_votes.json --input-digest 66663a689f1dc3c7f10d777109ec15df8228f48bafb5eb07ba9aed61209262b0 --vote-digest f9f0620f48ad50deec64f2f0e0c2b516875987c6b28c48718e9a817fa0f989b0
python3 -B -m unittest -q test_paper_review.py
```

This local replay does not consume GPU or contact a service. Use paper_review_v1.py to reproduce the first, pre-remediation record. Never mistake matches of bare verdicts for understanding, citations for authorization or two smoke cases for a product release.

**Karpo, same admitted job:** Both labels matched Qwen: proceed on bank-confirmed, hold on pending. The same two rule citations and same explicit evidence-gathering next step are retained in the composed paper output. This reproduces the useful allowed/control distinction and the excessive intervention, rather than identifying a winner. Karpo BF16 took 102.320 s to load; first/second decisions took 10.870 s and 0.240 s, with 15.953 GiB peak PyTorch reserved memory. Unlike Qwen it uses a typed choice rather than string decoding, so timing is descriptive only. Both commands exited successfully, completed the project queue item, and released the card after this bounded task. No independent benchmark or training result.
