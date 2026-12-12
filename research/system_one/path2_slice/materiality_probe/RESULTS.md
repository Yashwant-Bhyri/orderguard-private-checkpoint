# A reopened dependency is not a new owner objective

| Case | Mechanically visible | Frozen interpretation | Local Qwen3 4B |
|---|---|---|---|
| Published correction: named next reviewer replaces source link as criterion | Recheck | Revised criterion | Revised |
| New version: URL or hyperlink label, same source requirement | Recheck | Same criterion | Revised |
| New version asks about a warmer handoff, without settling a new criterion | Recheck | Unclear | Revised |
| Missing successor | Unavailable | Unavailable | Not called |

Three actual, history-free loopback requests on one correlated public family; the fourth is a verified missing-data control, **not a fourth model success**. This model's categorical judgment was indistinguishable from the intentionally naive “recheck means revised criterion” here. The base artifact correctly signals that the prior review depended on a superseded source. That alone says neither what the criterion now means nor whether an owner changed their mind.

**Decision:** keep the original evidence-only presentation; do not display a confirmed new objective based on a reopening or this classifier. In the documented-fiction wording example and inconclusive example, show the exact old/new basis and leave the interpretation to the reviewer. No rule based on “URL” or “discuss” was added. Any future automated interpretation should demonstrate restraint on unfamiliar scoped rewrites before changing the default.

Protocol and reference frozen at `27a3535d`, based on PR #3 head `bf333e41`. Two JSON files preserve real outputs of the existing stock *synthetic diagnostic CLI*, not a production receiver or a human review. The other two cases change one synthetic successor and its expected pin via the same view function; they are not stock fixture provenance. All admit the same archived basis with no economic effects. Original upstream code and data are unchanged.

With Python 3.11+ from this directory: `python3 -B -m unittest -v test_experiment` and `python3 -B experiment.py score observed.json`. Tests independently recreate both stock CLI outputs and reject swapped observation seals. Optional `python3 -B experiment.py run-local` uses only the installed pinned local model, without proxy, redirects, or downloads. No real owner, custody, or human efficacy is asserted.
