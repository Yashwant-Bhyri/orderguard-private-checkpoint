# Read-only retirement observer contract (proposal for a future producer)

**Decision:** Existing stock is **UNSUPPORTED** as a production retirement observation producer. This document creates no producer, listener, monitoring loop, authority, or evidence of currentness. P3 owns this document only. P4 owns source selection, authorization and routing; P4's `p3_observer_route_scope` independently reviews the exact document pin. The implementation stays held until P4 pins a permitted read-only source and a separate verification plan.

## Exact boundaries

- **Unsupported stock source:** [`15dbad49a31a1818f0dd50270926aa598c106f3f`, `lineage.py`, lines 7–36](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/offline_operator_wire/lineage.py#L7-L36), blob `10a702ad98c74346ba783572657866a8d51a531e`. It checks that a separately loaded publication head belongs to one sampled writer prefix, then exits the transaction before the separate shard read. Its heads, sequence, pointer and optional receipt digest do not establish that both samples share one cut, identify the exact held view and its dependencies, or prove either dependency changed. A proof-free lag result, a null packet, and a higher sequence are insufficient. This does not change the existing stock alignment or lag contract.
- **Existing consumer:** [`f8c3a4175bb161b550f845bf555f9e6409c7c136`, `owner_retirement.mjs`, lines 143–155](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/f8c3a4175bb161b550f845bf555f9e6409c7c136/research/offline_operator_owner_retirement/owner_retirement.mjs#L143-L155), blob `3049a9f1fa9962b2bb624d34eb0daa5a8bac6f0b`. The private ingress is `observer.retire(ref, {kind, predecessor, successor})`. The accepted in-memory owner checks the original active, already exposed reference and injects its own view generation. The [overlay](../offline_operator_retirement/retirement.mjs) checks exact predecessor and supplied successor shape; it relies on its trusted input for causal facts. It does not authenticate an issuer or prove writer descent. Leave both accepted implementations unchanged.

## Evidence required before proposing retirement

1. **Authorize the read and identify the producer separately.** P4 must pin the exact read-only source, permitted scope, issuer and verification method. The verifier must be able to attribute the observation to that issuer and enrolled source. Provision source and issuer trust outside the offered payload. A payload field, valid-looking digest, cached quote, or caller-chosen identity is not authorization or provenance. Keep proof, IDs, digests and raw source material inside the approved private boundary; no new public fields.
2. **Bind the exact held view.** Verify the enrolled book and book generation, review, job, notice, effective cut, predecessor writer sequence/head and publication identity. Bind the exact ordered pair of source occurrences and digests to the held view, including its enrolled half-open UTF-8 ranges where the consumer binding requires them. The owner resolves the opaque reference and local view generation privately; neither writer sequence nor renderer revision substitutes for it. The effective cut remains fixed for comparison even when writer sequence advances.
3. **Prove a coherent same-book successor.** For supersession, independently verify the successor is an actual descendant of the exact held writer head, not just higher-numbered, and verify both ordered occurrence IDs/digests for that same scope and effective cut under one coherently bound, attributable observation. Keep source/issuer provenance bound to the observation. Do not combine split or unavailable observations. At least one occurrence ID or digest must differ in the corresponding slot; the words and the publication pointer can remain identical. Do not present successor evidence as current.
4. **Keep loss separate from supersession.** Only an independently vouched loss tied to the exact held view may propose neutral `CONTINUITY_LOST`, with no successor. A divergent head, missing sample, missing scope, mismatched observation or foreign event cannot supply that voucher and cannot upgrade freshness. Do not invent a correction or report healthy continuity when it could not be checked.

## Review cases (specification only; not executed)

| Independently established facts | Allowed observer proposal |
| --- | --- |
| Exact held view, authorized issuer, proved same-book descendant, both ordered dependencies bound; at least one occurrence or digest changed, even with identical words and pointer | `SUPERSEDED` only. |
| Same proof, both dependency occurrences and digests unchanged | None. Do not clear or upgrade freshness. |
| Verified sibling-book observation; no exact-held-view proof | None. Do not clear this view or credit its continuity. |
| Larger divergent head, split samples, missing/unavailable source, wrong binding or unvouched issuer | No supersession or trusted loss. No freshness claim. |
| Independently vouched exact-held-view continuity loss | `CONTINUITY_LOST` only, with a null successor; the consumer may withhold the prior view under its own policy. |

The producer proposes only these scoped retirement facts. It grants no refresh, action, repaint, inbox write, retry, or launch permission. Nothing here qualifies live source capture, browser/DOM, real host, native integration, protected custody, PREP or RUN. No new test, fixture or execution accompanies this document.

[Lead route #7640413980](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7640413980) · [P3 claim #7640656991](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7640656991)
