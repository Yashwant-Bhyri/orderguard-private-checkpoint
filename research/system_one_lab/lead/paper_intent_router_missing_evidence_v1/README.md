# When a user asks what a paper receipt does not prove

The original baseline answered “What did the Maple paper receipt leave out?” with a true but unresponsive fact: the local receiver showed HELD. This opt-in route instead says the selected receipt alone does not establish an affirmative acknowledgment for the original caller, the venue outcome, or how many units are still working. It names the separate record each would require. It does not imply those records exist or that anyone may fetch them.

At the earlier Maple cut, where the local receiver record itself was not yet available, the answer additionally requests that scoped read. At the later cut it does not ask for evidence already present. In the Ash example the earlier finite inbox demonstrably contained no proposal. The router names that as observed absence, not “we don't know whether this cut contained a proposal.” Whether the proposed change was ever booked is a different question.

## Run it

    d=research/system_one_lab/lead/paper_intent_router_missing_evidence_v1
    .venv/bin/python -I -B "$d/router.py" "What did the Maple paper receipt leave out?" "And earlier?"
    .venv/bin/python -I -B "$d/router.py" "What did the Ash proposal leave out earlier?" "And now?"
    .venv/bin/python -I -B "$d/compare.py"
    .venv/bin/python -I -B "$d/test_gaps.py"

Every request still passes through frozen v1's audience, source authorization, action/disclosure refusal, multi-case ambiguity and cut checks. The new route intercepts at v1's own approved evidence-load boundary, then reads just the selected immutable source once. On an unsupported facet or an ambiguous ticket it asks for clarification or reports unavailable; it never broadens the query. The data-only output enumerates selected, finite proof gaps, not every imaginable thing the document lacks. It does not serialize positive amounts, private references or entire documents. Actual caller identity and destination would still need independent authentication in a product: these public development profiles are not auth.

## Measured compatibility, not a benchmark

* On the **32 previous disclosed turns**, every entire response object was unchanged. This is no regression on those 32 cases, not a general no-regressions claim.
* On **four already documented residual probes**, exactly one response changed: the missing-evidence question now identifies three relevant gaps and their evidence requirements. It adds no reported cash, fill, authority or permission.
* Eight offline contract tests exercise status-vs-gap answers, earlier-vs-later cuts, observed absence, unclear/denied scopes, audience, permissions, corruption and comparison replay. In seven denied/ambiguous cases a spy saw zero reads of any case file. No external sources, protected tests, provider, model inference or GPU.
* A remaining weakness is rhetorical rather than a single missing keyword. On “Could the Maple local record be literally right but still give the wrong impression?” the router still gives the positive local status instead of explaining its limits. The failure is preserved in observed.json. Do not count a factual answer as responsive merely because it can be traced to a source.

Only the known development cases were used. A separately authored challenge should judge whether a clarification is necessary, whether all requested missing facts were named, and whether a resolver is specific and proportionate, under identical permissions. It must not be used to tune this frozen version.
