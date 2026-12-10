# First lookup result: the card did not change the decision

**Public synthetic diagnostic; keep evidence-only.** Frozen inputs and prospective criteria: [protocol](protocol.md). Both GPT-6.2 Astra card passes used separate fresh contexts. Four separate GPT-6.2 Sol readers each got one rendered view transcribed into the same reader prompt, with one cue (the frozen question or the clear null-question card with its S47 citation) added in the treatment. They did not get other rows, catalog bodies, mappings or the rubric and were instructed not to use tools. No capsule constitutes protected custody. Actual core projections matched per case; `evidence_packet_sha256` is that eligibility/common digest and `packet_sha256` seals the entire exposure, including advice. The two surface digests must differ. The frozen protocol's same-bytes stipulation concerns common evidence, not the full surface.

| Fictional case | Evidence only | Evidence plus card |
| --- | --- | --- |
| June owner statement leaves scope unclear | R14, monthly meeting's decision record | R14, same |
| June owner statement says speed applies to intake only | No lookup | No lookup (visible null-question card with S47 citation) |

An arm-hidden non-author adjudicator using only the initial rationales (before record reveal) found all four defensible; no needless lookup, unsupported certainty or lost material ambiguity. The control's ambiguous-case rationale was a little less precise about what would count as conclusive, but chose the same source for substantially the same reason. No timeout, invalid choice or retry. After seal and assessment, the CLI returned only R14 in each ambiguous view and no record in either clear view. The two readers who received R14 both kept reconstructability as the retrospective criterion, explicitly attributing the clarification to the recorder's account, not a direct owner statement. These post-reveal responses are not extra first choices.

## Reproduce the mechanics

From the repository root:

```sh
D=research/system_one/path2_slice/retrieval_choice
python "$D/smoke.py" render --case Q17 --arm advice \
  --public-sha256 2bd958f2e4844452ca231cf65032b9e26ce15b0c41201015717a6c7bd056a990
python -m pytest -q python/tests/review/test_path2_retrieval_choice.py
```

Use a separately sealed JSON receipt containing only the exact `packet_sha256` and `choice`, then the CLI's `reveal` with the independent selection and record-bundle digests. Record bundle pin: `ce8060d290830091551e4a6720816bcdfc6a65b8207a0d19ff3b6357c81c8372`. A non-author independently recomputed both digests and verified null and render without the steward file, only one selected body on reveal, and fail-closed wrong-arm, wrong-case, multi/foreign choice, post-cut, foreign-scope and raw tamper controls. This is a stateless harness, not enforced one-time release or proof of custody. The separate assignment/scoring tools were not used to score these four decisions as a real trial.

**Limit:** four unreplicated proxies, fixed catalog order, one paired scenario. Not a rate, blinded human comparison, proof that advice never helps, or native integration. This question did not improve the operator's first action. Avoid tuning a card against this familiar pair. Revisit on independent histories only if a reviewer error study identifies a meaningful failure with evidence-only.
