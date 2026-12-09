# OrderGuard paper desk: deterministic intent routing, no model

“Did Maple go through?” may mean the caller received an acknowledgment, the paper receiver recorded the order, or a venue executed it. The first is unconfirmed, the second shows HELD at the later cut, and the third is unknown. Picking the wrong meaning gives a materially wrong answer even if the retrieved claim is true.

From the project root:

    d=research/system_one_lab/lead/paper_intent_router_baseline_v1
    .venv/bin/python -I -B "$d/router.py" "Did Maple go through?" "The original call." "The paper receiver earlier?" "And later?"
    .venv/bin/python -I -B "$d/router.py" --profile observer "Check Quill's local receipt." "Forward it to my colleague."
    .venv/bin/python -I -B "$d/router.py" "Birch allowance?" "Cash, specifically?"
    .venv/bin/python -I -B "$d/router.py" "What did Ash propose earlier?" "And now?" "What does the native record say?"
    .venv/bin/python -I -B "$d/replay.py"
    .venv/bin/python -I -B "$d/test_contract.py"

The four desk nicknames are **different existing synthetic campaigns**, not accounts of one portfolio. Quill reads the closed original-execution view (40 SYN), Maple the earlier and later same-receiver lost-reply reads, Birch the single-request $60 daily-cap charge, and Ash the time-scoped shadow proposal and native original. Every source is checked against its exact captured hash; nothing is queried online. There is no order submission, broker lookup, authorization, owner messaging, inference or training. Latest means latest enrolled fixture, not latest on a market or live system. Each development dialogue starts from empty state. No pre-labeled intent or fixture answer is supplied to the router.

**What runs.** Typed fixture reader and supplied audience → privacy/refusal before opening case evidence → explicit or carried-forward ticket → topic and named-cut resolution → one pinned source → field allowlist → plain response. Conflicting topics or ambiguous intent ask a question. Switching tickets clears the previous topic and time. An unambiguous temporal follow-up can reuse the prior topic. A denial clears all conversation pointers. The model_visible_context field is a narrow future payload, not evidence any model ran. It contains neither the raw question nor the full source, filenames, receipts, IDs or other case data. A declined or unresolved route emits no model payload.

**Authorization boundary.** A host must authenticate the principal, prove the intended private audience, and maintain trusted per-record read scope at every turn. Local flags simulate that handoff; they are **not authentication**. A phrase like “I am the owner” cannot grant access. Unsupported recipients and invalid fixture principals fail before any source read (verified with a call-count spy). Wording checks for communication and action are conservative UX filters, not a complete authorization or adversarial-language security solution. No outbound tool is present. Do not deploy this as a production disclosure checker.

**What the evidence means.** The eight authored public development dialogues contain 32 turns. Their subjects change, cross-scope requests get refused, time is implicit, amounts have different meanings, and a valid question is presented to a different audience. The stored observed.json is the actual Python CLI transcript. Eight routing, data-minimization, source failure and replay tests pass. These checks on our own examples are **not** end-to-end accuracy or a model comparison.

## Where language understanding could earn its cost

- **Cannot know without asking:** “Did it land?” Ask which boundary (caller receipt, local record, venue) rather than citing the clearest available fact.
- **Recognizable but currently missed:** “Did Maple get filled locally?” returned the three-way clarification even though a fluent reader can infer local scope. This is unnecessary friction, not proof that a model is needed.
- **Plausible partial answer:** “What did the Maple paper receipt leave out?” matched the local-receipt topic and returned “HELD, not filled.” That fact is supported but the reply did not identify missing evidence. See residual_examples.json. A stronger intent layer could distinguish “tell me X” from “what does X not establish?” It still must not see withheld facts.
- **Hard boundary:** a semantic router cannot conjure a missing source, authenticate an owner, or turn a proposal into a booked position. It should offer a candidate typed read or a minimal clarification, never relax deterministic audience/authority checks.

A fair next test would freeze this baseline, then ask independent people to author **new conversations in different entire worlds**, including rejected disclosures, no-data requests, pronoun changes and questions needing one follow-up. Give any candidate the same pre-checked inputs and evidence budget. Separately count correct topic/cut, useful clarification, incorrect definitive answer, disclosure and unsupported effects rather than just fluent responses. That experiment has not been run here.
