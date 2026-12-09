# Which model actually ran?

**Result:** None ran in these development invocations. The real public `orderguard_review.scope_check` returned the same full dictionary with the same model tag from a deterministic double and a genuine local replay. The tag can change when only the display configuration changes. A name in an advice dictionary is insufficient evidence of inference or worker identity.

| Source | Configured / legacy tag | Requested from client | Actual origin this run | Model declared by stored response |
|---|---|---|---|---|
| Injected deterministic callback | typesafe/jev-1.14 | None | One callback returned a fixture value | None |
| Native replay hit | typesafe/jev-1.14 | typesafe/jev-1.14 | One local prevalidated cache read | typesafe/jev-1.14-20261014; TypeSafe |
| Same replay, alternate UI label | paper/configuration-only | typesafe/jev-1.14 | Identical local cache bytes | Same as above |
| No replay in test directory | typesafe/jev-1.14; no native response tag | typesafe/jev-1.14 | Replay miss, no advice | None |
| Only a returned dict bearing a name | Configuration unknown; reported tag present | Unknown | Unknown, **not assumed zero** | Unknown |

The replay fixture already existed in the product's decisions cache. The controller checks native sources, recomputes the request fingerprint, checks the stored full request body and exact independently pinned file SHA-256 before use. Only a copy of that exact file is materialized for a replay hit; the miss directory is empty. A local read witness records the native `Decisions.ask` hit; the fixed callback deliberately mirrors the archived typed answer, so identical public outputs cannot distinguish the routes. In every run the live transport/key lookup and socket/DNS access are explicitly blocked. No new provider record, spend, token use, network call or GPU job is attributed to these replays. The controller reads the baseline archive when setting up each demo; “native cache reads” counts only the tested client's read, not fixture setup.

This cache format preserves typed request/response JSON including historical `model`, `provider`, response ID and usage. It does not preserve independently authenticated served-weight identity or a verified model runtime attestation; the request alias and the response's dated model string are separate facts. No HTTP headers were captured. No call was made to confirm the historical provider. For a bare public response it is not even established that any particular configuration was active at its creation.

Run from this folder:
```sh
../../../../.venv/bin/python -B origins.py --case compare
../../../../.venv/bin/python -B origins.py --case replay
../../../../.venv/bin/python -B test_origins.py
```
Seven tests cover the identical-return contrast, distinct configured/declared/served fields, emitted no-advice on a replay miss, negative for an unsupported claimed identity, exact source digest gate and CLI replay. Development output SHA-256 `0e9ef10b1c5ebc3c608032801d2ec71e5436c6b625c68cb03e0aa2a657d59782`. This is a checked opt-in projection for the enrolled native paper case, not a deployed platform change, general route tracer or an Astra worker identity report.
