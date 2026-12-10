# Product map and screened Bud handoff

## Read this before starting

Use the [capability charter](STREAM-CHARTER.md) alongside the founder PRD materials. The example at the bottom is an early slice, not the product scope.

1. [Product purpose](../PRODUCT.md), [repo overview](../README.md), [release scope](../RELEASE.md). The shipping evidence here is paper/synthetic. These are not proof of production readiness.
2. [PRD index and dated decision sources](../docs/prd/README.md), [founder operating brief](../docs/rms/03_FOUNDER_OPERATING_BRIEF.md), [build sequence](../docs/rms/11_PRODUCT_BUILD_SEQUENCE.md), [component map](../docs/components/MAP.md). The digest is a navigation aid. Read the [founder PRD export](../docs/prd/canonical/README.md) for the full located document. On conflicting notes, follow the newest founder direction and verify claims against runnable code.
3. [Paper runtime trace](../docs/rms/16_RUNTIME_TRACE_AND_DIRECTORY.md), [recovery contract](../docs/rms/10_PAPER_RECOVERY_CONTRACT.md), [decision lineage](../docs/rms/15_DECISION_LINEAGE.md), [readiness evidence](../docs/rms/18_READINESS_SCORE.md). Do not mistake the internal 62/100 rubric for completion or certification.

## What lives where

- Python guard/autonomy: `python/orderguard_guard/` and `python/orderguard_autonomy/` own typed proposals, admission and limits. `python/orderguard_mcp/` is an operator/tool entry point. The supported MVP candidate is Python MCP → Python paper caller → `receiver/bridge/` → persistent TypeScript `receiver/core/`. Before treating a status as economic evidence, trace where it came from.
- There are other paper paths. `python/orderguard_trade/` is a practice stack; `packages/sdk/` and `packages/mcp-server/` talk to a distinct R5 path. Do not silently combine their state or use them to claim a normal MCP pass. `site/`, the FastAPI preview and Fieldnotes are different surfaces; they are not all live operator telemetry.
- Memory implementation/discovery: `python/orderguard_memory/`, `python/tests/memory/`, `research/memory_architecture/`. Key ideas: immutable source occurrences, exact quotes and byte spans, separate effective/known/report times, typed dependencies, context selection and compaction, and selective invalidation rather than rewriting history.
- System One: `research/system_one/`, `research/system_one_lab/`, and narrower advisory/review code under `python/orderguard_review/`. Evidence admission, heuristics, learned interpretation, and independent evaluation are separate jobs. [Why this evaluation differs from a scripted check](PATH-2-SYSTEM-ONE.md).
- Recorded evidence, not an automatic release: `research/order_engine/`, [Memory certification](../docs/rms/01_MEMORY_CERTIFICATION.md), [readiness rubric](../docs/rms/18_READINESS_SCORE.md). The three worker paths share base `6532de59c24e1661c5091ab5cc22cf28300f4fd3`.

## Readouts from the newer local Bud work

These summaries are deliberately shareable. They are not a copy of the local dirty worktree, raw transcripts, or hidden eval data. Treat them as leads backed by saved observations, not as features on these branches.

| Lane | What the saved work established | Open question worth building on |
|---|---|---|
| Memory | On a synthetic 4,000-version store, capturing the exact evidence and releasing the read before rendering reduced correction-through-commit from about 278–280 ms to 34–51 ms in two runs per arm. Archived evidence retained its exact bytes and a fresh read saw the correction. A separate native OpenCode experiment observed one exact historical record as tool data through compaction and resume. | Carry a useful historical/current view through the normal model or operator interface. Isolate read-scope improvements from scale claims. Don't repeat the same preflight. |
| System One | A deterministic two-cut reader distinguished no proposal, a proposal, and locally held paper status without inferring a booking or venue outcome. An earlier synthetic drift comparison found 11/12 planted shifts with one detector versus 8/12 with its comparator; both found 0/12 clean-history alarms in that fixture. | These are evidence handling and diagnostic results, not proof that a model reads ambiguous intent better. Test actual model judgment, rival explanations and reviewer utility. The alert-to-review connection remains open. |
| MVP | A paper review sidecar resolved one scoped concern, survived local restart and withheld readiness when the source advanced. It approved nothing. A separate enrolled fixture recorded one original handoff, lost the reply and recovered what a local receiver showed. | The default caller's uncertain-send guard is process-local, and the stock snapshot is not an exact source-bound recovery read. Join the supported path; do not market the fixture as a product result. |

Prior ideas worth testing, not obeying: memory that pushes evidence changes to answers rather than waiting for searches; a why-graph from source to claim to decision; a fresh-context “twin” that challenges an agent's possibly drifted story; missing expected events as evidence; models that critique their own interpretation; cheaper evidence scouts before frontier judgment; layered compaction with exact source pins; and a no-frills operator view that shows the history behind a result.

## Shared first story and interface boundaries

One fictional owner, one signed paper budget, one original request, and an independent control account. The reply is lost and the caller restarts. The system doesn't retransmit to find out what happened. It can show uncertainty, then link only what the same receiver actually records. A late correction updates a dependent current view without rewriting the archived view. Add ambiguous owner intent with a plausible benign explanation so flagging everything does not count as success.

- **Evidence:** subject and scope, exact spans/source versions, known/effective/report cut, missing/conflicting evidence, and affected dependencies. This is not authority. Choose encoding and APIs after the prototype.
- **Interpretation:** one or more plausible readings, strongest contrary evidence, uncertainty, and a useful question or suggested review. It can be wrong and it cannot execute.
- **Outcome:** stable original identity, the scoped receiver and its source cut, and a clear difference between review hold, reserved capacity, unknown state, and confirmed paper effect. The exact receiver record, not a model, settles outcome status. An acknowledgment of a review question is not an approval.

The shared story is an integration anchor, not a requirement that all three lanes use the same experimental method or wait for one another. Start with small sample packets. Keep separate, independently held examples for evaluation where possible. Protect scope and economic invariants now; decide on broader system changes after using the slice.
