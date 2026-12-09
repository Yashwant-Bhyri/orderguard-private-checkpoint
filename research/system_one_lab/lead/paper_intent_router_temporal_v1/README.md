# Do not put a later proposal into an earlier inbox

In the local Ash paper scenario, the source originally recorded 16 units. Its separate, bounded inbox initially held **no proposal**, then later contained a signed **proposal for 15**. This upstream report is not a booked correction. An independent development check exposed a consequential predecessor error: an explicit request about the earliest inbox could be answered from the latest one. The new opt-in reader binds the requested knowledge cut before opening case evidence.

    d=research/system_one_lab/lead/paper_intent_router_temporal_v1
    .venv/bin/python -I -B "$d/router.py" "What did the Ash source propose in the latest inbox?" "What did the source propose in the earliest recorded inbox?"
    .venv/bin/python -I -B "$d/router.py" "Compare the earliest and latest Ash proposal."
    .venv/bin/python -I -B "$d/router.py" "Ash proposal?" "Latest?"
    .venv/bin/python -I -B "$d/compare.py"
    .venv/bin/python -I -B "$d/test_time.py"

**Public contract.** Each quoted argument is a turn in one synthetic private conversation. Optional --profile desk|observer|visitor and --audience same_private_requester|other_or_unverified simulate host-provided authorization, not login. The JSON list has one result per turn: status, answer, model_visible_context (or null), action. A successful context contains topic and one or two ordered views, each with source_time, answer and context. A source_time includes its actual pinned evidence digest. Ash also shows exact finite-inbox head, inbox sequence and known-at time. Maple identifies recovered local-receiver availability, not venue time. The scope, subject and exact slice of each source are selected by the host, not an advisory model.

**Behavior.** Earliest/before-cut and latest/after-cut are independent of the previously displayed answer. An explicit comparison of the two named cuts returns both, in order, only when their scope and stable subject agree and both sources verify. Failure on either returns no partial answer. A pair does not leave “latest” as an implicit focus. A cold or otherwise untimed request asks which snapshot to use; the previous single cut may be reused only on an explicit “same cut” reference in the same scoped conversation. An event-relative time (“before the owner called”), unenrolled calendar clock, contradictory choice, unknown cut or different session does not silently inherit latest. There is deliberately no general-purpose natural-language temporal reasoner or live/global-history claim. Only the two two-cut case families support comparison; the other two have one enrolled captured snapshot.

**Checks.** Nine public development tests cover the prior-miss type, scope, two-cut bindings, incomplete pairs, source identity, empty initial inbox, and no evidence reads on tested ambiguous or unauthorized paths. The archived compare.py output is from actual old and new CLI processes, not expected-text snapshots. On the locally reproduced earliest-after-latest probe, the old CLI said 15 and the new one says no proposal at the earliest cut. On an explicit comparison the old CLI said 15 only; the new one reports no proposal, then the later 15. This costs a clarification on previously untimed questions; do not present it as uniformly lower latency or a proven general accuracy gain. Any independently authored challenge belongs to its independent evaluator; no such inputs were obtained to build this code.

This is entirely offline: no real model, account, venue, provider or live data. Earlier router releases remain unchanged.
