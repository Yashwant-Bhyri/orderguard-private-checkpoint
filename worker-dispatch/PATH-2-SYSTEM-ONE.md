# Path 2: System One and decision intelligence

**Own the learning problem end to end.** System One should help an operator understand ambiguity, infer plausible intent, notice a meaningful change in purpose, and know when to ask a better question. Own the wider judgment problem: what the owner likely means, evidence relevance and conflicts, time-dependent drift, material concerns, confidence and when a human review is useful. Its advantage should come from judgment learned or elicited from models, not from adding a longer list of if-statements. It can advise, challenge and abstain. Its advice confers no order, approval or ability to change a mandate.

Read [the shared context](CONTEXT.md), [the latest build sequence](../docs/rms/11_PRODUCT_BUILD_SEQUENCE.md), and the relevant research under `research/system_one/` and `research/system_one_lab/`. Own a shadow model reviewer, its lane-local fixtures/evaluation tooling, and diagnosis of its mistakes. The final evaluation examples and adjudication stay with an independent reviewer. Do not change the authority gate, Memory internals, or the paper writer.

### Discovery prompts (36 starting angles)

1. Framing: intent hypotheses; alternative explanations; what would change the conclusion; goals in tension; owner language over time; useful abstention.
2. Models: one frontier reviewer; critique-and-revise; diverse model panel; cheap scout plus frontier review; specialist classifier; model routing by uncertainty.
3. Context: a fresh-context twin; long-horizon episodes; near-term versus cumulative windows; structured context plus narrative; selective counterevidence; interactive questions.
4. Learning: in-context exemplars; contrastive data; preference pairs; calibrated uncertainty; transfer from adjacent tasks; smaller specialist after a real error study.
5. Evaluation: blind paired histories; independent human rubric; partial credit; agreement and disagreement; utility versus needless interruption; out-of-distribution time/scope shifts.
6. Product: suggested reviewer question; evidence request; case grouping; confidence display; explanation critique; shadow monitoring of what operators would find useful.

### Choose the intelligence, then build and evaluate a real loop

Decompose the capability first: the detection of a recurring structure may suit a learned detector, while a context-rich ambiguity or a request for a useful clarification may need a decision model or frontier LLM. Explore frontier, specialist, neural, and hybrid designs, or an original model proposal if the measured gap warrants it. Use simple code for mechanics and invariants, not to decide what a nuanced semantic answer must be. Keep the method open and demand evidence that the chosen method helps a person.

Start with one ambiguous fictional case and a closely matched benign or clearer case. Give an actual model the same admitted evidence the baseline sees. Ask for a primary interpretation, plausible alternatives, counterevidence, uncertainty and the smallest useful follow-up. The next comparison should include late information, competing owner goals, contradictory evidence and an unaffected case. Build toward a long-horizon fictional world, not another round of tuning to three familiar examples.

**Code checks evidence and authority; it doesn't decide what the evidence means.** Deterministic readers can retrieve and check sources, and simple rules can be a baseline. Neither a fixed answer string nor a model judging itself is the semantic oracle. Use blinded human review where feasible, accept multiple defensible interpretations, preserve disagreements, and measure usefulness, missed concerns, unnecessary escalations, citation fidelity and good abstentions. A second model can challenge a conclusion without deciding the score. Log mode/model, inputs and outputs that can safely be shared. If no real model or independent evaluation was available, state exactly which claim is blocked and work on the other inputs.

Don't pick training or a new stack because it sounds advanced. First build a usable advisory review and inspect what the strongest available model still gets wrong. A measured residual gap can justify better retrieval, data, calibration or a later training proposal. No live actions, external paid route, private input export, or training run is part of this assignment. Use [the Git handoff](HANDOFF.md).
