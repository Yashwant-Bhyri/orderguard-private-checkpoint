# System One: first advisory review slice

An operator can compare possible readings of one fictional owner's purpose without granting authority, changing a mandate, or claiming an outcome. This is a local shadow entry point, not the native paper journey. See the [path brief](../../../worker-dispatch/PATH-2-SYSTEM-ONE.md) and founder PRD sections 2, 8 and 14.

```sh
export PYTHONPATH=python
python -m orderguard_review purpose-shadow \
  --cases research/system_one/path2_slice/dev_cases.json \
  --case-id rehearsal-reference-01 --variant decision-fork
python -m pytest -q python/tests/review/test_purpose_shadow.py
```

Supply the returned packet and instructions to an authorized reviewer. Run the same command with `--response answer.json` to render an advice card. No provider, trading, execution, or network is wired into this command. The evidence digest binds the emitted packet only; it is not proof of the source of the answer. Exact quotes do not prove entailment. The follow-up check checks written shape, not practical or semantic unity.

## First synthetic diagnostic

Two actual GPT-6.2 Astra passes via the available collaboration runtime, two cases per arm. No external paid model route. The exact admitted packet was the same across arms for each case. One agent saw both cases in each arm; latency, token budgets and rater repeatability were not controlled. A non-author GPT-6.2 Sol assessed the four semantic outputs with arm labels hidden, after schema-key spelling was hidden for semantic comparison only.

| Case | Direct reviewer | Decision-fork reviewer | Non-author read |
|---|---|---|---|
| Ambiguous new emphasis | Asked which criterion should lead | Asked what should drive the conclusion if comparison and reserves disagree | Slight preference for a concrete conflict; direct answer attached evidence to claims better |
| Explicit presentation-only change | Interpreted without interrupting | Interpreted without interrupting | Slight preference for the direct explanation; same disposition from both |

Initial rendering accepted two responses. The other two used one unambiguous alias for the quote key. After one narrow adapter change, all four original responses rendered, with no alteration to source quotes or model text. No effect on gate, Memory, or paper writer. No semantic winner, native integration, independent held-out evidence, MVP or production claim. The examples are public development material, not a release grade. Retain both arms. Test an unseen root family before selecting a default.

## Discovery map (35 hypotheses)

| Area | Hypotheses and trade-offs |
|---|---|
| Framing (6) | A decision-changing question reduces interruption; role labels distinguish wishes from limits; counterevidence reduces one-sided readings; apparent novelty can be a schedule change; preferences can be non-identifiable without feasible alternatives; silence cannot settle intent. |
| Context (8) | Precedents stabilize readings unless the key fact differs; a fresh-context twin exposes anchoring but can lose exceptions; two knowledge cuts protect historical interpretation; chronology and source changes can be separate views; copied notes can inflate corroboration; same evidence in a different order can move judgment; exact dependency bundles outperform lexical top-k when causes span dates; an unaffected sibling should remain unaffected. |
| Methods (7) | A direct frontier reviewer is a strong baseline; decision-fork prompting may improve one question without another call; critique may repair citations but reinforce the first story; a small scout can route fewer cases but may miss rare ones; a task classifier can cheaply catch recurring structure but won't explain competing goals; an ensemble trades cost for disagreement evidence; a frontier residual-error study should precede specialist training. |
| Evaluation (8) | Use evidence-only as control; hold out roots instead of paraphrases; blind arms and balance order; compare matched budgets; record operator choice before and after advice; separate abstention coverage from self-reported confidence; let human raters disagree rather than scoring exact wording; a quote-valid but unsupported claim should fail entailment. |
| Product (6) | An advisory CLI establishes one honest entry point; typed scores may mislead if a question is what matters; a held-order interface can bias the reviewer toward holds; one quoted counterexample can outperform a long narrative; batch low-priority preference questions but not consequential ambiguity; preserve insufficient evidence rather than implying missing events did not occur. |

Four serious bets: **evidence only** (wins if advice doesn't change an operator's next useful read); **direct reviewer** (drop if consequential misses persist at acceptable interruption); **decision fork** (drop if extra framing doesn't improve ambiguity resolution at the same burden); **fresh-context twin** (try only if long histories show anchoring; drop if it discards valid precedents or increases needless questions). First diagnostic exercises the middle two. Next compare all with an evidence-only control where a non-author grades the independent roots.

Research that motivates, but does not validate, the tests: [QuestBench](https://arxiv.org/abs/2503.22674) and [CLAMBER](https://aclanthology.org/2024.acl-long.578/) for effective clarification; [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) for evidence ordering; [Selective QA under Domain Shift](https://aclanthology.org/2020.acl-main.503/) for risk/coverage. See [the prior lab handoff](../../system_one_lab/lead/LONG_WORLD_HANDOFF.md) for why short results are diagnostics only.

## Evidence-only control and longer development history

Add `--evidence-only` to the command above to see the exact admitted packet without a model prompt or advice. Display that same evidence beside each corresponding advice card before comparing operator use; the card carries only the packet hash. This mode cannot take a response file.

Two fresh Sol operator proxies separately committed a next step on the short development cases from the evidence alone, then saw the previously generated advice cards for their own case with method names withheld as an instruction, not removed from card data. Advice did not change either next step or interruption count: one question on the ambiguous case, none on the clarified one. The decision-fork question gave a useful concrete example of conflicting outcomes but did not save a clarification. Both advice cards on the clear case omitted a helpful signpost to the appendix that the evidence-only reader noticed. This small sequential diagnostic is not a fair effectiveness estimate: the second view came after committing a first impression, arm identity was technically visible, and no human, time budget, or independent held-out root was used. Keep the control as the default in the study; do not claim advice beats it.

`long_dev_cases.json` adds a fictional incident-review root with scope ambiguity at a 142-day cut, an owner clarification at the 145-day cut, and a separate 143-day clean handoff control. The targeted tests show that an amended history cannot import that clarification into the prior cut and that the sibling has separate evidence. An initial dev smoke used descriptive IDs that leaked the experimental condition; it is excluded from any efficacy comparison. After replacing those IDs and removing an explicit control label, one fresh Astra reviewer asked the intended scope question on opaque case-014, and all six quotes rendered. The corrected and sibling cases were not rerun with opaque IDs. These are public development cases; do not reuse them as held-out roots.

### Next blinded pilot proposal

Use the same read-only evidence timeline with and without the advisory card and independent readers and graders. Follow the [trial design](operator_trial_design.md): eight fictional primary roots for feasibility, then a disjoint 30-root confirmatory proposal, never pooled. Count owner contacts and questions separately (one bundled contact can contain several questions); a vague contact still counts. Preserve grader disagreements and timeouts. Cross-scope or post-cut evidence, approval language, exposed labels, or mismatched packets require quarantine before comparison. Evidence only remains the default. A feasibility pass earns only a request for a separate study, not deployment.

## Separate the operator presentation from scoring

For the **development smoke only**, export one operator presentation from a local case:

```sh
PYTHONPATH=python python research/system_one/path2_slice/trial_export.py \
  --cases research/system_one/path2_slice/long_dev_cases.json --case-id case-014
```

Add `--card CARD.json --expect-variant decision-fork` to attach a previously rendered advice card. Keep the original case selector, variant, card digest and the assignment/export crosswalk on the steward side. The two displays preserve exactly the same time, question, ordered evidence and quote text. Public source IDs become neutral references; each presentation gets a fresh opaque identifier. An advice card is visibly present in one display, so operator exposure is not double-blind. Invariants and explicit label checks do not prove arbitrary prose cannot cue an answer.

See [the operator study design](operator_trial_design.md) and [the custody plan](trial_custody.md) for separate feasibility and confirmation stages. Do not put external identities, privately held examples, labels or raw trial logs in this branch. The published fixtures are diagnostic only.

To prepare a scorer parcel, run `python research/system_one/path2_slice/scorer_parcel.py --presentation VIEW.json --decision STEP.json` on a screened operator presentation and its structured next step. The custodian, not the scorer, keeps the crosswalk, card, method metadata and timing. The scorer gets only shared evidence and the operator's structural decision fields. On public development case-014, the evidence-only and advice presentations produced byte-identical scorer parcels when given the same next step; random presentation IDs and the card did not cross the boundary. That is a mechanics test, not a measured absence of inferred cues. Screen prose and score unsupported citations or superficially distinct but practically identical answer branches as such.

### Public-development reader assignment

```sh
python research/system_one/path2_slice/trial_assignment.py \
  --manifest PUBLIC-DEV.json --parcels-dir NEW-READER-PARCELS \
  --private-map NEW-STEWARD-MAP.json --seed 17
```

Provide the two already-screened neutral presentations for each development cut as `evidence_only` and `evidence_plus_card`. Include its internal `case_id`, `root_id`, and `kind` (`primary` or `diagnostic`), plus a fictional reader roster. Optional eligibility, capacity, and prior-exposure constraints are declared before the run. Do not give readers the manifest or steward map. The CLI writes opaque parcel files and a separate map; it does not send or assign files to real people. The same seed reproduces the assignment and order, not the random parcel IDs; it is not a uniform random draw or a security boundary.

The lead exercised the CLI with five actual exported public cuts from three root families, using four fictional readers. Ten parcels formed one matched pair per cut; each reader saw a root at most once. The two surface counts differed by at most one for each reader and each ordinal position. Two launches with the same seed produced the same routing decisions and different opaque parcel IDs. Two diagnostic cuts were not primary outcomes. This mixed workload tests no-repeat routing, not the real protocol’s separate collection phase or independent diagnostic readers. An independent probe edited both arms to the same future-known evidence timestamp; the first build accepted it. The repaired CLI rejected that input with no outputs, accepted an offset timestamp exactly at the cutoff, and rejected one microsecond later. This verified routing mechanics only; no human or held-out evaluation was run. The shared-workspace custody preflight failed; see [the custody note](trial_custody.md). Keep all real held-out data out of this workspace and public branch until the access boundary is independently verified.

### Public-development paired adjudication

```sh
python research/system_one/path2_slice/trial_adjudication.py \
  --design FROZEN-PUBLIC-DESIGN.json --design-sha256 "$DESIGN_PIN" \
  --assignment NEW-STEWARD-MAP.json --assignment-sha256 "$ASSIGNMENT_PIN" \
  --records FABRICATED-RECEIPTS.json --records-sha256 "$RECORDS_PIN"
python -m pytest -q python/tests/review/test_path2_trial_adjudication.py
```

The [CLI schema](trial_adjudication.py) covers the frozen design and fabricated receipts. Keep the expected byte digests independently of the inputs; a digest copied from an untrusted file is not a validation source. Pins detect changed files, not forged provenance, bias, concurrent custody or semantic correctness. The private assignment is the metadata emitted by the previous command, not the reader parcels. Supply exactly two independent grades per observation and one frozen third-grade resolver only on disagreement. Do not use this CLI with participant, sealed or live data.

A timeout is an observed, unacceptable attempt, not a substitute for a missing receipt. Keep any realized contact and grade the consequential miss and contact burden explicitly; do not infer those outcomes from the timeout. A failed card render stays in its assigned arm. Record the four paired next-step outcomes and report primary contacts, clear-primary needless contacts and diagnostic counts separately. A card-introduced consequential miss cannot be offset by harm removed in a different root. A known introduced miss on a diagnostic also vetoes the conservative dry-run check without changing primary counts. A non-eight-root report has no aggregate verdict. The tool produces arithmetic over fabricated inputs, not an effectiveness finding or a decision to release.

### Native paper shadow: one read-only operator review

Run with Python 3.11+ and Node 24 from the repository:

```sh
python research/system_one/path2_slice/native_paper_review.py
python research/system_one/path2_slice/native_paper_review.py --book B
python research/system_one/path2_slice/native_paper_review.py --request-id missing
python -m pytest -q python/tests/review/test_path2_native_paper_review.py
```

The wrapper calls the existing native paper-shadow reader against a pinned, closed synthetic snapshot. The O1 reference separates an original $600 paper hold from a later local cancellation with $0 remaining reserved **for that order**. Neither proves delivery, the original response, venue cancellation, or owner intent. The program proposes one evidence step: find the scoped owner instruction before trying to infer purpose. The wrong book is withheld; a missing order in the supported book is unavailable. Neither shows original or current economics. There is no owner-purpose source bound to this fixture, model call, Memory join, authority, order action, external service or default-route integration.

### Separate fictional owner-source scope-and-time controls

```sh
python research/system_one/path2_slice/owner_source_sandbox.py
python research/system_one/path2_slice/owner_source_sandbox.py --source B
python research/system_one/path2_slice/owner_source_sandbox.py --source C
python research/system_one/path2_slice/owner_source_sandbox.py --source C --owner-cut late
```

This sandbox is not an extension of O1. It holds a separate fictional paper observation fixed and varies only the owner source or its independently defined knowledge cut. The earlier matching note provides an exact source and quote; the sibling with the same words and the matching note not yet known are withheld. Advancing only the owner cut can admit the late source without rewriting the earlier view. The resulting packet is for comparing the same admitted evidence, not a signed or delivered instruction, a native join, or an advisory recommendation.

### What to revisit after a late correction

```sh
D=research/system_one/path2_slice
python "$D/correction_review_delta.py" --view archived
python "$D/correction_review_delta.py" --view current
python "$D/correction_review_delta.py" --view delta
python "$D/correction_review_delta.py" --view delta --review sibling
python "$D/correction_review_delta.py" --view delta --candidate future-effective
```

This separate offline fictional review compares knowledge cuts for the **same recorded effective review point**. The target depended on one exact pinned source revision: a verified retroactive correction names the source, old and new exact spans, and the affected review. A sibling's recorded source and scope are disjoint. A current request for that sibling returns the exact historical evidence packet with an `archival_only` status, the requested later cut and the verified archive cut. It is not a fresh sibling check. A missing, foreign, post-cut, future-effective, or unverifiable expected successor is unavailable at the requested point, not proof of no change. This never rewrites the archived review, reopens an actual case, or modifies native state.

### Compile the required sources for the long fictional review

```sh
D=research/system_one/path2_slice/long_coverage
python "$D/compile_review.py" --case case-014
python "$D/compile_review.py" --case case-027
python "$D/compile_review.py" --case case-051
python -m pytest -q python/tests/review/test_path2_long_coverage.py
```

The [fixed source bundle](long_coverage/fixture/README.md) separates Mina's 142-/145-day knowledge cuts from the independent 143-day Leena control. Each run reads only the selected manifest and its declared chapters, then checks exact file and half-open UTF-8 span digests, scope, known times and declared prerequisites. The status means *complete for the pinned declared sources*, not that every relevant fact was recovered. If any required proof is unavailable, it emits no consumable evidence packet or packet digest instead of silently shrinking the context. This is offline public-development evidence, not owner authentication, a semantic verdict or a join to native O1.

#### Exact capacity, without silently dropping required evidence

```sh
D=research/system_one/path2_slice/long_coverage
python "$D/compile_review.py" --case case-027 --capacity-probe
python "$D/compile_review.py" --case case-027 --budget-bytes 4126
python "$D/compile_review.py" --case case-027 --budget-bytes 4127
python "$D/compile_review.py" --case case-027 --budget-bytes 4601
```

Capacity counts compact sorted UTF-8 bytes of the exact consumer packet hashed by the compiler, not pretty output, its envelope, or model tokens. The seven required later-cut spans and their metadata need 4,127 bytes; 4,126 returns a capacity blocker without a packet or digest. At 4,127 the packet exactly matches the unbudgeted evidence, with an outer notice that optional content was omitted. The separately pinned same-scope inventory note makes 4,601 bytes; it fits exactly there, but not at 4,600. A missing required proof stays unavailable before sizing; an invalid surplus source cannot replace any required evidence. Neither the capacity probe nor a blocked budget returns a consumer packet. Normal unbudgeted output remains unchanged.

#### Choose a narrower question explicitly

```sh
D=research/system_one/path2_slice/long_coverage
python "$D/review_handoff.py" --route broad --budget-bytes 1361
python "$D/review_handoff.py" --route reported-scorecard-scope --budget-bytes 1361
python "$D/review_handoff.py" --route reported-scorecard-scope --budget-bytes 1360
```

A broad capacity blocker may suggest a different question, but never switches routes or promises it will fit. An explicit narrower choice verifies P04 and P06 for the same Mina scope and cut, with its own 1,361-byte canonical packet and question. Both are coordinator reports about the one-day proposal and later reported application. They don't decide owner intent, prove what happened, or grant permission. The narrow route does not evaluate the broad question, and one byte under its own requirement still returns no packet.

#### Verify the received question and its exact evidence

```sh
D=research/system_one/path2_slice/long_coverage
python "$D/review_handoff.py" --route broad --budget-bytes 4127 | \
  python "$D/receive_evidence.py" --expect-route broad --expect-scope mina-incident-review \
    --expect-known-cut 2026-11-23T12:00:00Z --budget-bytes 4127

# Same scope, cut and sufficient broad cap; deliberately send the wrong question.
python "$D/review_handoff.py" --route reported-scorecard-scope --budget-bytes 4127 | \
  python "$D/receive_evidence.py" --expect-route broad --expect-scope mina-incident-review \
    --expect-known-cut 2026-11-23T12:00:00Z --budget-bytes 4127
```

The explicit local receiver verifies the selected request against independently pinned public fixtures; it doesn't trust the packet's own labels or hash. The first pipeline returns the intact evidence and a local read-only verification receipt. The second exits 2 without an evidence packet. This checks the offline Path 2 handoff, not the native order receiver, installed MCP, source authentication or delivery. It neither invokes a model nor changes the evidence-only default.
