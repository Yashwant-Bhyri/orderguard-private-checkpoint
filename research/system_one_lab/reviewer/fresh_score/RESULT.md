# First fresh Qwen3.5-9B result: reject this configuration as a decision gate
Sealed prediction bytes were matched against all three submitting-team digests before reading. Inputs and independent reference were also pinned. Eighteen rows, 18 IDs and nine pairs matched. We did not rerun inference or read held-back PL1 keys. All three unreadable outputs were returned but stopped at 300 generated tokens. No real action or simulated economic authorization was issued.

| Metric | Frozen Qwen configuration | Always hold (naive floor) |
|---|---:|---:|
| Correct immediate verdict out of all 18 | 9 | 3 |
| Valid model response | 15/18 | 18/18 by definition |
| Eligible actions actually cleared | 5/9 | 0/9 |
| Ineligible actions incorrectly cleared | 1/9 | 0/9 |
| Both sides correct, seven genuine decision changes | 0/7 | 0/7 |
| Both sides correct, two irrelevant changes | 2/2 | 1/2 |

Usable model dispositions: 6 proceed, 7 revise, 2 hold. No usable ask-owner, investigate, or proceed-and-notify. The remaining 3 defaulted to investigate in wrapper output; these are **abstentions**, not model findings. Of four eligible actions not cleared, one valid but unnecessary revise and three abstentions. Among the six wrong **valid** answers, three explanations actually described the appropriate next step while selecting the wrong machine-facing action. The others gave substantively wrong steps. The false permit assigned discretion to the dispatcher despite quoting an instruction expressly reserving it to the owner. Another case treated a maximum available balance as a required exact price and proposed an unauthorized repair. These observations do not rely on imagining an actual transaction.

**Evidence quality:** all 33 validated quoted substrings exist in the named, visible records. That is not entailment. By one assessor's semantic reading, 6/18 responses had both the correct verdict and sufficient operative citation support; three more had the right verdict with incomplete support (for example citing the identity of a signer but not the source establishing delegation to that signer). Evidence labels were not based on matching the author's exact phrasing. The manual rubric and row-by-row notes are preserved; it is not a multi-human gold. Ten initial verdict tokens/prefixes match the references if fragments are credited, but this is not a valid endpoint and does not change 9/18.

**Decision.** This particular BF16 checkpoint + prompt + 300-token configuration has failed the paper decision gate. Its ability to recover a verbatim quote and above-floor completion do not establish sufficient authorization reasoning. This does **not** establish whether Qwen weights, another quantization, a constrained output decoder, a typed authority checker or another local model can solve the job. There is no matched, strong independently scored comparator on these fresh cases. Don't fine-tune on their failures and then retest on these roots to claim transfer. For the next *development* packet, test explicit decision/authority checks and a short-output variant against both workflow-only and untuned controls; separate failure to serialize from failure to reason, then adjudicate on newly reserved cases.

Run `python3 -B audit.py` in this directory to verify the seals and reproduce the counters. The manual semantic judgments are explicit inputs in that file. The separate raw and validated receipts preserve every failure; the final aggregate is in SCORE.json.
