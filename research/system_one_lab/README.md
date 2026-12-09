# System One lab

## What would count as progress

Given a proposed delegated action, the evidence knowable at that time, and an owner mandate, decide whether to proceed, notify, revise, investigate, ask, or hold. Cite the smallest sufficient timely evidence and the right authority, preserve uncertainty, and never treat retrieval, a model's confidence, or a recommendation as permission to execute. Scope is paper-only decision review, not investment performance or autonomous exchange execution.

Start with a product-agnostic question: which capabilities make long-horizon decision supervision reliable when information, commitments, and authority change? The lab will compare deterministic controls plus retrieval, an untuned model on the same harness, and genuinely different learned or symbolic approaches. A model must add utility on paired blind cases, without sacrificing critical safety, evidence validity, and calibrated abstention. Test across root families and across corrections, not just paraphrases. Treat fitness, throughput, and cost as separate axes. Do not infer incremental model value if a candidate sees better evidence, tool access, or compute.

## First three assignments (2026-12-09)

- Research lead: find relevant local Claude experiments, distinguish reproduced scores from ideas, survey transferable capabilities and primary prior art, shortlist at most two feasible contenders. First specify the open problem independently of the existing product.
- Active reviewer: freeze and own the grade, propose a competing hypothesis and challenge at least one claim with an independent test; protect blind labels and set promotion/stop criteria before scores exist.
- Data builder: inventory relevant licensed sources, create deterministic paired paper scenarios, separate ground truth and observable inputs, and validate roots, timing, exact spans, and leakage.

## Experiment order and constraints

1. Record source/run identifiers, config, split and baseline. No private history sent to external tools; cite public primary sources independently. Capture failed runs as evidence.
2. Once the test protocol is frozen, prefer already available weights where technically and legally usable. For each candidate record checkpoint and tokenizer digests, exact quantization, context, latency and memory (weights, KV cache, scratch/headroom); loading a checkpoint is not evidence it can serve the required context. Keep the first run within one shared-lab card and record resource usage, seed, commands, outcomes and stop conditions. No GPU job started as of launch.
3. Establish a matched offline baseline and error decomposition before selecting adaptation (e.g. SFT/LoRA, targeted weight interventions, symbolic state, hybrid). Advance only if measurable repeated benefit appears; rerun with an independent scorer. Thresholds must not be chosen after inspecting blind outcomes. Keep the deterministic admission and human approval boundary unchanged regardless of model performance.
4. If blockers persist, continue independent offline tasks rather than calling a missing test a pass. This project uses bounded packets and handoffs, not a guaranteed uninterrupted daemon. Memory remains a separate lane; do not headcount completed workers as active.
