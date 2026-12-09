2026-11-10  OrderGuard: pre-trade guard for AI trading agents
2026-11-11  Live DeepSeek results, L7 in the agent loop, trusted figure lookup
2026-11-11  Product build: web app, init/doctor, Docker, local classifier, DoS defence
2026-11-14  Swarm arena, order-risk layer, MCP server, mandate review, elite dashboard
2026-11-14  Portfolio limits, policy packs, order-risk v2, decision-paradigm study, hardening
2026-11-14  TypeSafe Jev decision model via OpenRouter: recorded client, 200-order head-to-head, docs
2026-11-14  Escalation lane: Jev triage queue, mandate copilot, scope check (advisory, tighten-only)
2026-11-14  Swarm Theater: 90-second guided replay of a real 1,000-agent run at /theater
2026-11-15  OrderGuard Bench: exchange-scale proof with an independent auditor
2026-11-15  Risk features: amortised co-trade map pruning (no rebuild per order past 400k edges)
2026-11-15  v1.0 release narrative, red team, scanner fixes
2026-11-15  Public read-only /evidence endpoint for source links; compact mobile proof strip
2026-11-15  Red team at scale: 0 hard breaches in 234 adaptive attack rounds (95% upper bound 1.6%)
2026-11-15  Add impact-aware simulator core
2026-11-15  Publish impact simulation evidence
2026-11-15  Merge codex/market-sim: impact-aware market simulation (tremors, crowding, mandates at scale)
2026-11-15  Test quality: mutation tester (100% on gate and tighten), metamorphic, differential and stateful tests
2026-11-15  Merge codex/test-quality: mutation, metamorphic, differential and stateful tests
2026-11-15  Rebuild theater timeline after docs/ARENA.md changed (source hash only)
2026-11-15  Developer experience: four-surface quickstart, runnable examples, first-run errors that say what to do
2026-11-15  run_agent: pin the owner's key so a tampered or foreign-signed mandate refuses every order
2026-11-15  Close pre-release review findings: signed bridge path, reference-price validation, shared budgets
2026-11-15  Red team complete: 0 hard breaches in 334 usable adaptive rounds (95% upper bound 1.1%)
2026-11-15  Launch website (site/): narrative, live swarm hero, sourced charts, GitHub Pages workflow
2026-11-15  Heavy million-agent simulation: 616k orders per arm through the real authority, 0 breaches
2026-11-16  Site: unslop polish pass (weights 400/500, 4px spacing grid, no small-text tracking, solid nav, one easing curve, no headline period)
2026-11-16  Site: market-to-ledger hero and launch film chapters
2026-11-16  Narrative: lead with the swarm problem (orders that break no rule on their own)
2026-11-16  Launch site v2: terminal hero, live decision tape, six questions, models with weights, connect
2026-11-16  Launch site v3: product console hero, with/without comparison, plain-language copy
2026-11-16  Launch site v4: interactive authorization hero, three capabilities shown live, film woven in, evidence page
2026-11-16  Site v5: five layers with film segments pinned to each, the real signed mandate, results with context
2026-11-16  Site: solid layer bar, no scrollbar on narrow screens
2026-11-16  Vision: continuous autonomy control, design critique, research brief, code pathways and an acted-out vision page
2026-11-16  Site v8: gates with their checks, timed story, drawn robotics scene, swarm model families, decision adapter examples, one-to-a-million zoom, developer sandbox tab
2026-11-16  Autonomy: risk-aware authorization and continuous supervision, built and tested
2026-11-17  Autonomy: four-system benchmark, judgement baseline, results and docs
2026-11-17  Vision: one product specification with sources, status and gaps
2026-11-19  Vision: System One research (six threads, report) and the exploration that reframes it
2026-11-19  Vision lab: anti-drift paradigm, first wide scan, readout on where System One's moat lives
2026-11-19  System One lab: sprint S1 (claims C1-C6), working policy, 11 task briefs, disk-backed runner
2026-11-19  Lab runner: adopt live workers on restart, per-task keys; external decision model in T05 and T07; T09 GPU path
2026-11-19  T09: use the wilson-gpu alias and the agreed workspace; watcher reopens T09 once the login works
2026-11-19  T09: host rules from the administrator (CUDA 11/12, data volume only, one GPU for this lab)
2026-11-19  Lab runner: resets go through a request file the live runner picks up
2026-11-19  Lab: choices are challenged, not defaulted; T10 architecture study (DeepSeek V4 Pro at max); T09 cut to environment and job wrapper; D10 pending
2026-11-19  T09: idle-GPU rule fixed for a shared host (sustained low load and enough free memory)
2026-11-19  Lead architecture study (D10 provisional: cascade with tournament-chosen readers); T11 GPU readers, T12 owner adaptation; T01 round 4 with schema fixes; GPU ready (wrapper fixed, ~100 TFLOPS bf16); all workers on DeepSeek V4 Flash
2026-11-19  T08: lead decision on SEC access (archive copy accepted, live EDGAR check deferred)
2026-11-19  System One world v2 frozen: schema, reference simulator, validator, SCHEMA.md; lead fixes for family leak via owner key, causal per-action view (model_view_at), schema doc without label rules, validator bounds; 60 tests pass
2026-11-19  Author B: Grok 4.7 replaces GLM 5.3 (three rounds without output)
2026-11-19  Lab: authors and red team build incrementally (no single write over ~250 lines); runner skips reviews when a worker leaves no report
2026-11-19  Lab: DeepSeek-only workers, closed model roster, Sol for high-level questions only
2026-11-19  T11: judges are DeepSeek at max reasoning and the decision model; the better one becomes the escalation judge
2026-11-19  Lab: System One blueprint, end to end (job, functions, cognitive core, architecture, label factory, training, safety, evaluation, build plan)
2026-11-19  Lab: research pass on functions and model combos, lead verdict (COMBOS.md), stack race S0-S5
2026-11-19  Lab: quality first (founder), Karpo 31B and Clef 27B at full precision, evidence-representation test, use-case data, T15 eval spec
2026-11-19  Lab never stalls: backlog promotion and a steward; new tasks T16 benchmark, T17 public data, T19 counterfactual pairs, T20 triage; backlog T21, T23
2026-11-19  Policy: heavy data and CPU work on the host workspace, at most two GPUs, declared APIs only
2026-11-19  Lab: move superseded T10 out of the task queue so the steward never reopens it
2026-11-19  Four independent blueprints and their comparison; factorised model in T04, messy variants in T16, T24 fact extraction
2026-11-19  Runner: task priority (T15 first), six parallel workers, 40 reviews a day
2026-11-19  Runner: Codex quota fallback (DeepSeek reviews and steward, Codex tasks wait, no rounds lost), lead-supplied review requests
2026-11-19  Runner: safe kill on timeout, 75-minute reviews, reviewers write REVIEW.md early
2026-11-19  T03 passed (lead): unit-aware invalidation triggers, report corrections recorded in LEAD_NOTE
2026-11-19  Runner: separate DeepSeek review budget; a budget wait keeps the work and retries only the review
2026-11-19  Lead ruling on T05 authority escalation; reviewers enforce SOL_ADVICE rulings
2026-11-19  Runner: throwaway OpenCode store per run (the shared opencode.db grew to 4.8 GB); disk stop at 4.5 GB
2026-11-19  Lead: T20 ruling with a blind cross-family label check; T31 for the reference world's incoherent clean actions
2026-11-19  Lead ruling on T08: q1 is a frozen-rule score, not an evaluation; one last round for the flag links and privacy scan
2026-11-19  Runner: turn off OpenCode undo snapshots (they copied the repo, 2.5 GB a run); disk floor 2 GB
2026-11-19  T14 passed: taint propagation through the why graph and the single-root-source cap
2026-11-19  Lead: correct the T20 blind check (rules removed); only finding_kind is reliable; backlog T32
2026-11-19  Lead: T05 final round with rulings; runner never shortens a known Codex reset time
2026-11-20  Runner: Qwen-4 Max via Hermes as a worker and cross-family reviewer; git shim; restart adopts isolated and Hermes reviews; hung workers are stopped
2026-11-20  Runner: Qwen reviews DeepSeek's work at max reasoning while Codex is out; Hermes runs take a reasoning level
2026-11-20  G1: self-hosted decision models as zero-shot readers on T05's exact items (staged; host unreachable); Qwen's T14 trial review
2026-11-20  PLAN.md (decision tree, data, training ladder, reasoning extensions) and CASE_STUDY_PARADIGM.md (CS-1000 brief for the case-writing agent); G1 runs in a Python 3.12 env sized to free GPU memory
2026-11-20  GPU wrapper prefers cards with no other users' processes; jobs leave 8 GB headroom on shared cards; 2-card cap unchanged
2026-11-20  G1: Clef-flash 9B zero-shot matches the hosted decision reader on T05's items (authority 0.919 vs 0.924, shifted split)
2026-11-20  Runner: find the verdict in the first lines; an unfinished (provisional) review is redone, not counted. T20: withdraw the round-6 sentence
2026-11-20  Runner: one verdict parser for fresh and adopted reviews
2026-11-20  CS-1000: blueprint v2 (capabilities, ideal reasoning chains, worked example, grading vs ideal, scaling), training paradigms note, CS-0001 review and audit_case.py
2026-11-20  CS-0001 regeneration brief for the case author; G1 run script that passes the HF token over ssh stdin
2026-11-20  System One architecture map and decisions D11-D19
2026-11-20  Lab: queue T14b, why-graph v2 (proof status, fidelity, decisive-claim gate)
2026-11-20  System One lab snapshot: work folders, case suite, lab state and tooling
2026-12-04  OrderGuard: the one document, self-organising memory, chain of proof, component research and Devin's first patches
2026-12-04  Forward-memory test, research notes so far, void RS-02 result corrected, tighter rules for Devin
2026-12-04  og-trade: any AI agent can trade a practice account through OrderGuard
2026-12-06  Harness core: jobs, live memory, checked messages, and a first test against plain OpenCode
2026-12-06  Harness core, part two: the new files
