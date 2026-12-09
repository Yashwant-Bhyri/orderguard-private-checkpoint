# OrderGuard Memory coordination board

**Scope:** Memory only; local `bud/memory-research` worktree; synthetic paper-account data. Original checkout is not a target. No live brokers, real orders, external owner data, or commits/pushes.

## Working lanes
| Lane | Owner | Where to report | Current work |
| --- | --- | --- | --- |
| Coding and matched evaluation | Codex Goal, “Compare OrderGuard Memory designs” | GOAL_CHECKPOINT.md | Map existing store, test against alternatives, propose minimal changes. Own product files while actively editing. |
| Research and design review | Bud | BUD_COORDINATION.md or linked, separately named notes | Compare primary papers and actual implementation source, collect negative results, require fair baselines; no architecture selected. |
| Independent test and scale review | Bud + bounded free CLI reviewers | BUD_COORDINATION.md or labeled test artifacts | Reproduce findings on a frozen synthetic corpus, review actual diffs and commands, audit scale/replay separately. Don't edit the Goal worker’s production files. |

Before editing, name the exact files, state the hypothesis, and ensure no other lane is writing them. Keep the same fixed corpus, reader, token budget, and scored outcomes across comparison arms. Use distinct free exact model IDs; no provider switching or paid fallback. Increase the worker count only when there is an independent testable task. Worker output is advisory; run the deterministic gate before believing a claim.

## Verified now
- Worktree branch `bud/memory-research`, base `28714a04` with selected source/docs from Claude. Last direct baseline: 65 Memory tests passed after adding standalone byte-span locator (not wired into Memory).
- **Historical FTS ranking is not preserved by filtering visible rows.** Local SQLite 3.54.0 FTS5 experiment: four visible equal-length rows (one alpha, two beta, one neither). Append twenty future alpha rows, query `alpha OR beta` while filtering future rows out. Visible counts stayed at three, but alpha moved from first to last. The FTS table's global statistics still participated. Use a prefix-only replay oracle, add a cutoff-rank invariance test, and keep exact evidence order/IDs with actual decision snapshots. [SQLite BM25](https://www.sqlite.org/fts5.html#the_bm25_function).
- Free OpenCode DeepSeek produced a scratch patch and reported zero cost after an initial server error. Free Devin standalone returned code and review; unattended file writes were rejected in the earlier sandbox probe. These are different capabilities.

## Research leads, not selection
- Baselines: summary-only, byte-exact lexical, typed account/authority/effective-time/known-time eligibility then lexical. Compare post-filter lexical separately.
- Add hybrid rank fusion, then bounded graph expansion or file-backed search only when fixed-budget tests expose what simpler methods miss. Use oracle evidence to separate reader and retrieval errors.
- Separate identity and authority. Store immutable revisions, extraction version, account-scoped occurrences and spans, claim and provenance, authenticated mandate, and ordered evidence actually served. Deduplicate bytes, not occurrences or independent corroboration. [W3C selectors](https://www.w3.org/TR/annotation-model/#selectors) and [PROV](https://www.w3.org/TR/prov-dm/).
- Reasons to avoid drop-in assumptions: [Graphiti search](https://github.com/getzep/graphiti/blob/main/graphiti_core/search/search_filters.py) gives temporal filters but episode edges are not exact spans; [Mem0 OSS search](https://github.com/mem0ai/mem0/blob/main/mem0/memory/main.py) applies a candidate limit and does not support reference_date in the inspected path; [Hindsight](https://github.com/hindsightai/hindsight/blob/main/skills/hindsight-docs/references/developer/retrieval.md) fuses multiple rankings, not authority; [AgentRunbook-C V2](https://github.com/xiaowu0162/LongMemEval-V2/blob/main/memory_modules/agentrunbook_c_v2.py) shows file-backed evidence probes; [LongMemEval original grader](https://github.com/xiaowu0162/LongMemEval/blob/main/src/evaluation/evaluate_qa.py) tolerates some answers unsuitable as strict release gates.
- Score insufficient, conflict, unavailable and proven closed-scope negative distinctly. Mandatory gates: zero transient authority promotion in the deterministic suite, exact historical reconstructions, no false fill, no silently closed duty, source-span correctness, restart and forced compaction. Scale: 90k and 900k synthetic occurrences, then report p95 retrieval/proof expansion, write/index lag, storage by artifact, and rebuild/replay.

## Handoff format
Date and lane; hypothesis or decision; exact edited files; commands and observed results; reason to doubt; next smallest experiment; whether another worker owns the same files. Do not list credentials, private dataset rows, or raw sensitive logs.

## Independent review, 22:48 Shenzhen
- Re-ran the 65 Memory tests plus six Goal comparison tests offline: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=python OG_LLM=replay uv run --offline --no-project --with pytest --with httpx --python 3.12 python -m pytest -p no:cacheprovider -q python/tests/memory research/memory_architecture/test_experiment.py` → **71 passed**. This validates the synthetic harness, not real compaction integration.
- The Goal checkpoint shows the current store can answer the studied two-time case with an explicit typed effective-time column; typed events standardize the contract rather than adding a wholly absent capability. One graph win used hand-authored links, an upper bound rather than an extraction result.
- `Look.owner_said()` truncates at 40 messages. More context is not a fix: separate verified operative authority from owner chat, promises, paper receiver lifecycle and ordinary evidence. Add an explicit hold/unavailable state when exact authority cannot fit or the view cannot establish completeness.
- Reviewed the 90k single-pattern scale artifact as preliminary, not a capacity claim: 30 repeated calls on one warm query; change selectivity, dependency fan-out and cold/warm state before selecting architecture. Bud passed those decisions and scope to the active Goal chat, with no product file edits.

## Decision checkpoint, 23:18 Shenzhen
- Independently reran the current offline comparison and Memory tests: **73 passed in 0.70 s**. Scale artifacts cover 90k and 900k synthetic events with one repeated query; not a representative workload or production capacity limit.
- Direction chosen for prototype: keep the original hash-chained source log; layer small typed temporal projections and per-decision ordered evidence receipts. Graph retrieval is optional, never an authority path. Separate receipts of what actually happened from arbitrary as-of re-ranking. See `BUD_RESEARCH_HISTORICAL_SEARCH_2026-12-06.md` for the 18-fixture ranking result.
- Signer root: Trust comes from the pinned configured verifier, not the signer embedded in the payload. Apply the current gate's signature/expiry/revocation behavior, keep delegated-chain rules separate, and explicitly reject unknown, stale or conflicting authority. Ordinary chat can trigger review but cannot expand rights. Only the paper receiver sources order lifecycle.
- Bounded follow-up sent to the existing Goal chat: isolated evidence receipt/watermark, deterministic token-budget preflight, and restart/migration tests. No edits to production trade or compaction hook yet. Main and independent verification lanes stay active; dedicated design-research window has reached its stop checkpoint.

## Prototype review, 23:48 Shenzhen
- Independently ran the current Memory/comparison/authority and guard/contract suite offline: **113 passed, 1 skipped (0.80 s)**. No gateway/hook wiring or real account state.
- Additional synthetic probes caught a typed API edge and two readiness/provenance gaps: querying a fresh genesis with a real term returns a bare list; fresh receiver/duty snapshots with empty watermarks render READY; even a normal briefing omits duty-source watermark from its payload.
- Requested a bounded correction and regression tests from the coding lane. Receipts should distinguish exact served briefing from retrieval-only evidence; do not imply independent source observations were atomic. Real provider authentication, one policy activation protocol, and actual hook/tokenizer behavior remain integration gates.

## Restart simulation review, 00:48 Shenzhen
- Independently reran combined offline tests after the synthetic adapter/restart work: **123 passed, 1 skipped (0.79 s)**. This is simulated discard/restart and reader observation, not an actual OpenCode hook pass.
- Additional two-store synthetic check: a captured observation from one store was accepted by another with a different committed prefix. The recipient's hash chain still verified, proving that a valid event chain alone does not validate referenced source history. Matching-store delivery passed. The coding lane was asked to require receipt/render history binding and test matching older prefixes after reopen.
- Local OpenCode 1.18.18 binary SHA-256: `4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422`. Only a no-egress, no-credential mock smoke in scratch was scoped next, and only after the receipt fix. No production hook, source adapters or trading work authorized in this round.

## Hook prerequisite check, 01:18 Shenzhen
- The independent Round 8 memo confirms the later-frame negative: neither a render nor a delivery can borrow a frame appended after its watermark. The correct prefix passes.
- Proved a macOS loopback sandbox control with two live TCP listeners: the selected `localhost:PORT` connected and the other returned EPERM, with no external connection attempt. This was a Python transport control, not proof that OpenCode itself has loaded the hook or honored model tool denial.
- Pinned v1.18.18 source confirms a replacement compaction prompt skips the default context assembly. Asked the coding lane to test an import-free local hook under verified confinement and, separately, specify capture of the summarizer request, persisted summary, and first resumed ordinary request. No external plugin install or model call is permitted. [Pinned compactor](https://github.com/anomalyco/opencode/blob/v1.18.18/packages/opencode/src/session/compaction.ts).

## Receiver and duty consistency review, 01:48 Shenzhen
- Goal's no-egress OpenCode config probe timed out before confirming local plugin load or effective tool denial. No hook bytes, outbound mock request, or forced compaction captured. Do not retry by weakening confinement. The prior TCP control proves only the Python test, not OpenCode confinement.
- Independent offline four-case check exercised fixtures through the synthetic adapter, render, CaptureReader, and exact observed delivery. The consistent control stayed READY, but all three invalid variants also stayed READY and persisted a receipt with a valid chain: one paper order marked pending 0/2 and filled 2/2 simultaneously; a filled quantity of 3 on an order of 2; and one open duty ID with two due dates. Trust in source provenance and full snapshot coverage does not establish row-level consistency.
- Next: keep the real hook blocked, and make invalid authoritative snapshots unavailable before rendering or delivering any state. For this synthetic snapshot contract require unique order/duty IDs and coherent finite decimal quantities. Do not infer fills, collapse contradictions by row order, or invent production status transitions. Verify with matching positive controls and no-delivery assertions.

## Snapshot validation independently verified, 02:18 Shenzhen
- **136 passed, 1 skipped** offline. The three previously invalid fixtures now fail before any render or delivery. See `BUD_VERIFY_ROUND10_2026-12-07.md`.
- Account isolation remains unproven: reusing the same authoritative source snapshots under a second synthetic account still reached the reader. Next bounded gate: validate account scope independently for every authoritative source, not only the action request or receipt. Define an explicit portable synthetic quantity string format; Python Decimal accepts spellings other runtimes may reject. Actual OpenCode hooks remain blocked.

## Synthetic account scope independently verified, 02:48 Shenzhen
- Re-ran the combined deterministic suite in the fork: **159 passed, 1 skipped (0.84s)**. Inspected separate A/B positive controls with equal source-local IDs and the four-by-four missing, wrong-account, wrong-action and bad-digest fixture matrix at both adapter and direct preflight. This confirms consistency checks on synthetic assertions, not account authentication.
- The next decision is a written protocol, not another adapter rewrite. Python's mandate verifier authenticates the canonical mandate body against a supplied key and checks expiry/revocation; the receiver uses a separate signed paper activation and links ledger revision to activation events. Treat them as separate contracts. No automatic conversion and no new issuer until a migration rule and parity vectors are independently reviewed.
- Actual OpenCode hook/forced compaction: still unverified. Continue to hold all production wiring.

## Authenticated-source design review, 03:18 Shenzhen
- Reviewed the read-only contract draft against current receiver source. The draft keeps owner proof, receiver activation, source attestations, and Memory evidence distinct. No production protocol has been approved.
- Required final clarification: a newly signed read wrapper does not make an old source or anchor current. Separately version and test source checkpoints, anchor observations, and request receipts. See `BUD_REVIEW_ADAPTER_CONTRACT_2026-12-07.md`. Actual OpenCode hook and forced compaction remain unverified.

## Overnight handoff, 03:48 Shenzhen
- Reviewed Round 13: three independent freshness checks (request, source observation, anchor observation), stable checkpoint versus per-request receipt, historical-only replay, and later recheck boundary are now in the proposed contract with explicit expected outcomes. These are design and test cases, not implemented or verified claims.
- Research checkpoint ready for review. Keep the append-only source log, typed temporal projections and exact ordered evidence receipts; graph retrieval optional, not authority. Latest independently run suite: 159 passed, 1 skipped (synthetic).
- No production release, actual OpenCode hook, or real forced compaction. Next practical milestone is a minimal offline read-only verifier with independent synthetic source and anchor fixtures. Decide who owns the production anchor and how to retain/replay the original receiver activation proof before any real integration. No next component started. Overnight polling ended on schedule.

## Offline signed-source verifier implemented, 09:34 Shenzhen
- Independently ran the combined offline Memory and guard regression including the new single-source verifier: **176 passed, 1 skipped**.
- Additional independent test: accepted contiguous signed heads 1 and 2 in an isolated temporary database; reopened it, and supplied a freshly signed and anchored head 1 on a new challenge. It returned `checkpoint_rollback`, left exactly two checkpoints/receipts/history rows, and both archived artifacts replayed byte-for-byte. Scope: fixture source and separate fixture anchor only.
- Not yet verified: coherent handling of multiple independently signed sources in one briefing, a production source/anchor trust model, or actual forced OpenCode compaction. No real services or orders.

## Four-source offline briefing verified, 10:02 Shenzhen
- Combined independent offline regression: **186 passed, 1 skipped**. Missing duties did not advance any accepted state. A synthetic SQLite error on the final history insert rolled back group receipt, success receipt and head writes together; after removing the test trigger, retry accepted exactly once. This proves local transaction behavior, not globally atomic source reads.
- Intended limits: each group member is signed by its own source but the group gate does not yet verify the independent latest-head anchor that the separate single-source harness checks. The policy/duty/receiver data remain opaque, and the real OpenCode hook is still unverified.

## Independent witnesses verified for four-source briefs, Dec 7 10:34 Shenzhen
- Independent run: 14 focused passed; **190 combined offline passed, 1 skipped**. Separate two-attempt check: reused a correctly signed receiver witness from a previously accepted group alongside new source observations. Rejected as `anchor_attempt_mismatch`; no writes; with the fresh witness the later group committed exactly once.
- Verified synthetic four-source checkpoint, not production: witness ownership and real source availability, cross-source semantic validity, receiver activation evidence, and actual OpenCode forced compaction are unverified. Next implementation milestone is to use existing read-only paper fixtures to test source-specific policy/receiver semantics in the briefing; don't treat opaque payloads or signed witness statements as production truth.

## Semantic paper briefing independently tested, 11:09 Shenzhen
- Focused: 25 passed; selected combined offline gate: **201 passed, 1 skipped**. Independent boundary probe with valid source, witness and owner signatures: mandate expiring exactly at acceptance held with all four table counts zero; a mandate remaining valid for one second produced one complete briefing.
- Structural group acceptance remains a separate research baseline and does not establish operative semantic authority. Generic reopen verifies anchored input and exact receipt integrity, but does not yet re-run the owner-policy semantics under the pinned historical configuration. That is the next testable gate, not live integration.

## Historical briefing replay independently verified, 11:40 Shenzhen
- Focused suite **31 passed**; combined offline suite **207 passed, 1 skipped**. In a separate temporary store I verified exact historical bytes with no authority after expiry. Changing the test tokenizer's runtime behavior without changing its nominal version caused `UNAVAILABLE`, without writes.
- Structural-only evidence has no semantic success receipt; historical replay does not authorize action. Production activation/authentication and real OpenCode compaction remain unverified.

## Chronological trial independently verified, 12:12 Shenzhen
- Combined suite **208 passed, 1 skipped**. Independent 48-attempt run produced 8 READY, 8 DENY, 32 holds, 12 reopen and 24 historical replay timings. Replay medians 5.26 / 8.97 / 17.70 ms at 4 / 8 / 16 committed groups. Local synthetic trend only; not a capacity result.
- The benchmark's 12..48 parameter claimed support it did not have: 14/15/17 failed assertions, and 13 attempted groups misreported number committed (4 rather than 5). The default 48 counts do match. Assigned correction and modest larger samples without changing the verifier.

## Corrected timeline and larger replay run independently verified, 12:43 Shenzhen
- Combined offline regression: **211 passed, 1 skipped**. Prefixes 13/14/15/17 completed with 5/5/5/6 committed groups, respectively; displayed counts matched actual accepted READY + DENY. The nondefault-size reporting bug is fixed.
- Independent 192 attempts: **42 committed** (10 READY + 32 DENY), **150 held**. Replay p50 on this Mac: 5.50 ms at 4, 9.59 at 8, 17.77 at 16, 27.62 at 26, 42.55 at 42. These are current full-history-path timings on synthetic data, not capacity evidence.
- Do not optimize on this experiment alone. The next gap to close is native paper receiver read-evidence parity, explicitly preserving the absence of retained full activation proof. Actual OpenCode compaction and all live integration remain out of scope for this pass.

## Native paper receiver export checked, Dec 7 13:13 Shenzhen
- The native test was blocked in the fork only. Reused existing installed dependencies from original repo read-only; copied the fork's unchanged tracked receiver files to a temp folder; ran Node 26 with network denied and home writes denied. **14 native core tests passed.** No installs, source checkout changes, or services.
- Independently generated a signed parent and activated one signed child in a local synthetic SQLite ledger (zero orders), restarted the native receiver, and exported parent/child snapshots. Both native integrity results were true, revisions correctly 0 and 1 respectively; neither export contained the exact original parent or child payload/signature. Candidate structural classifier on the actual exports correctly returned `parent_proof_not_exported` and `activation_proof_not_exported`, authority false in both. **216 offline Python checks passed, 1 skipped.**
- Next decision: retain exact original owner and activation proof bytes alongside their scoped ledger events, or formally rely on a separately trusted receiver attestation. Recommend retaining exact proofs and rerunning native read-only replay with them; don't infer authority from digest-only historical exports. No production receiver change or real OpenCode compaction.

## Native proof replay checkpoint, Dec 7 13:40 Shenzhen
- Fresh scratch, no network, no writes outside scratch, no installs. Native suite together with proof-parity suite: **22 passed (14 core + 8 proof parity), 0 failed/skipped**. Controls reject missing activation proof, wrong owner or scope, and different validly signed child evidence. Exact externally retained proof reconstructs the historical child scope with the existing native verifier and is not a present authority grant.
- The Python checkpoint is 216 passed, 1 skipped from the preceding round. Receiver-parity research lane complete. The verified export omissions are unchanged. Before any product wiring, choose and specify durable proof retention and a trusted account-to-ledger mapping, plus independently observed fresh head; actual OpenCode compaction is still not verified. No production changes or other components started.
