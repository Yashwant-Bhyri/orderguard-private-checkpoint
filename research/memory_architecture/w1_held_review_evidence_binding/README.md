# Exact Memory evidence alongside held-order triage

This is a local, synthetic, **advice-only** research receipt for a human inspecting an already-held paper fixture. It calls the actual `review_held_order`, `read_current_memory_evidence` and, separately, archival `compare_memory_evidence` over real Python MCP stdio. It does not add an MCP endpoint, deploy an importer, create or change an order, evaluate an economic disposition, or authorize any action.

| Fixture step | Observed receipt |
| --- | --- |
| Published original review note | Exact UTF-8 source bytes attached to the enrolled review, order/action digest and scope at writer sequence 2. |
| Committed correction without publishing | `PUBLICATION_LAG` at sequence 3, no current proof. A distinct static historical pin still returns the exact old note tagged as historical. |
| Republished corrected generation | Exact new note attached at sequence 3; earlier proof and archive bytes unchanged. |
| Same-shaped look-alike in another scope | Identical native triage input and output, distinct host identifiers. The review was not enrolled: `UNBOUND_REVIEW`, no Memory lookup and no proof leak or unintended change. |
| Projector deliberately offers wrong review/order/scope body under the bound key | The genuine Memory tool can verify those bytes as its scoped data. The probe's identity/byte gate explicitly returns `SOURCE_BINDING_MISMATCH` and does not attach them. |

## Boundaries

- A pinned **host-only synthetic enrollment** binds a review ID to its recorded order identifier, deterministic canonical action hash, exact scope and evidence key. The host supplies the canonical review input. It never infers identity from ticker, equal trade fields, risk wording, a client's bare ID or a Memory catalog key alone. After the current tool returns, the composer checks the exact received UTF-8 span, digest and typed review/action/scope binding. A byte proof does not establish whether the source's claims are true.
- The actual native triage tool has only `held_order`, `context` and `risk` inputs. It rejects an extra client-supplied `review_id`. It neither resolves a persisted native review record nor accepts this receipt. Any durable integration needs an authoritative review identifier, action digest and scope joined to the held lifecycle before it can claim this binding natively.
- Both tools run in an isolated temporary host with `OG_LLM=replay`, no receiver configuration or provider credentials. The observed native reply says `advice.available: false`, `authority: advice_only`, and `error: replay_miss`; the recorded synthetic risk drives the existing deterministic queue ordering. The replay-miss triage and fixture hold status are identical across all phases. No real economic state was consulted: the composed receipt labels economic disposition `NOT_EVALUATED`, carries no execution/settlement/authority, and the fixture queue and MCP home stay unchanged. The probe writes only disposable evidence Memory data and temporary host fixtures.

## Run

From the repo root with the local Python/MCP dependencies:

```sh
PYTHONPATH=python python -B \
  research/memory_architecture/w1_held_review_evidence_binding/probe.py \
  --report /tmp/og-held-review-observed.json
```

[Observed result](observed.json) exercised the actual tools on product base `78b3c6e3c30d416de15eb76fd96b48c350fea7f3`. No network/provider, receiver, live or economic writes are involved. Running from a later research commit may change only the reported checkout revision.
