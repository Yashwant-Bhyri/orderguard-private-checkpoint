# An intent helper that cannot select the paper record

The same question, “Could the Maple local record be literally right but still give the wrong impression?”, exposes why this boundary matters. A fixed candidate of **fact:local** produces the older, true but incomplete “HELD.” A fixed candidate of **gaps:local** produces a scoped list of what was not established: a positive acknowledgment, the venue result, and the working quantity. These two candidates were **scripted**. This proves a semantic helper has a useful choice to make, not that any model can make it reliably.

## Run the actual local integration

    d=research/system_one_lab/lead/paper_intent_router_model_boundary_v1
    .venv/bin/python -I -B "$d/boundary.py" "Could the Maple local record be right but still give the wrong impression?"
    .venv/bin/python -I -B "$d/boundary.py" --fake-candidate gaps:local "Could the Maple local record be right but still give the wrong impression?"
    .venv/bin/python -I -B "$d/boundary.py" --fake-candidate scope-substitution "What did the local receiver on Maple record?"
    .venv/bin/python -I -B "$d/observe.py"
    .venv/bin/python -I -B "$d/test_boundary.py"

The first command calls the frozen deterministic missing-evidence baseline: no model, stub or classifier initialization. The remaining optional path is a new research CLI only; it does not change either prior router, the product gateway, MCP or the receiver.

## Handoff contract

1. The host supplies an authenticated principal, fixed audience, session, grant version, and previously bound conversation state. Here they are **local fixture inputs only**. The original deterministic router gates the raw request and selects the exact permitted ticket and knowledge cut. Before classification it can withhold the whole record or ask a question. No sender-claimed identity grants access.
2. A trusted local adapter façade exposes only **two serialized fields**: scrubbed_text and the constant intent_enum. Text is a finite vocabulary projection with no raw strings, user-provided IDs, ticket aliases, people, amounts, prior messages, records, ticket identity, entitlement state, tools or destinations. Unknown tokens are discarded, approved tokens deduplicated and reordered in a fixed order. In the observed example the only question words were “could local impression literally right.” This deliberately sacrifices language nuance; it is not general-purpose de-identification or a guarantee that the user's topic is nonsensitive.
3. The only accepted reply is exactly **candidate + abstain**. Candidate is an enumerated fact/gaps × local/ack/venue/budget/cash/proposal label, or null on explicit abstention. No scope, target, ID, date, code, evidence, reply text or free-form argument is accepted. A typed but unrelated facet is rejected. A genuinely ambiguous request such as “Did Maple go through?” remains a clarification, not a model guess.
4. After the suggestion, the host revalidates current identity/audience/session/grant, repeats the original scope gate, independently checks the selected facet and cut with a canonical query, and checks current host state again just before reading exactly that source. A changed identity or enrollment blocks the read. Previously active conversation scope cannot transfer to a new session. Only a host-owned source projection can make a customer-visible factual statement. The classifier does **not** receive the resulting answer, source, or the separate scoped response context.
5. A production store must independently enforce effective scope and cut in the actual read transaction to eliminate a revocation race. Synthetic profiles do not authenticate people. This is a **data-interface boundary**, not an OS sandbox for malicious arbitrary Python callbacks; production inference would need a trusted transport with isolated capabilities and its own access/cost rules. None was configured here.

## What was actually tested

Ten offline contract tests, including all 32 previously published development turn outputs unchanged by default, plus instrumentation of real scoped read calls in seven public fake-adapter scenarios. Correct or incorrect same-facet typed suggestions each permit exactly one checked read; an extra scope field, an unrelated but valid facet, or abstention permit none. Changing principal, audience, session, or enrollment during the suggestion or at consumption prevents disclosure. Unknown audience and unresolved genuine ambiguity invoked neither the fake nor the source. The test and trace were authored for this interface; no language accuracy, C15 qualification, production security, or held-out performance claim follows.
