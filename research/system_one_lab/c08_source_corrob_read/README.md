# C08 | Two reports, but how many observations?

Two paper outlets worded the nursery story differently. At 09:20 both led back to the *same* steward's bench count. They supported the claim once, not twice. A separate imaging digest had arrived, but its original annotation wasn't available yet: the native evidence read counted one origin for this lone digest; the stricter card counted **zero verified primaries** and asked for the original. At 09:30 a second direct observation was available. A separately enrolled overhead-image team and the steward each recorded **four occupied trays in Room R2 at 09:00 UTC**. Two distinct primary observations now support precisely that claim.

## Operator
From this directory:
```sh
../../../.venv/bin/python -B sources.py --case compare
../../../.venv/bin/python -B -m unittest -v test_sources
shasum -a 256 -c MANIFEST.sha256
```
[Actual cards](observed.json), SHA‑256 `286ecf0b5b0a4a0874aa0a25fdffff899435a3207eb9e538ed89b0c7b2ee80ae`. Output separates registered outlet names, content identities, the native verdict, verified enrolled roots, distinct roots actually supporting the exact claim, missing parents and the next step. Only eligible original bodies are opened at each cutoff.

## What was checked
* Calls the actual [native EvidenceStore and claim_flags](../../../python/orderguard_autonomy/supervise.py), with its real registered source ID, observation time and text hash, declared parents, freshness and default near-copy/origin check. All three cases preserve the full original output and show no native claim flags. Those flags catch a missing citation or unit; an empty flag list does **not** establish that the cited record says what we claim.
* The [paper source registry](nursery.json) separately binds known time, room/scope, content bytes, lineage and which primary observers used physically distinct measurement methods. This is a declared fictional registry, not an inference that two organizations are independent. The conservative reader requires traceable ancestry all the way to eligible enrolled observations and checks scope, measurement time, unit, metric and value at the returned exact UTF‑8 byte spans. The primary records support *occupied* trays, not *sterile* trays; a test intentionally asks the latter with the same bytes and gets **zero relevant primaries** despite a clean native provenance result.
* Single bounded claim, one cutoff interval and at most two direct methods; no general natural-language entailment, authentication of equipment, real-world source independence, or complete source-universe guarantee. Missing ancestry is “unknown,” not a declaration that someone fabricated a source. Nothing here authorizes an action, contacts an outlet, mutates native state outside the process, calls a model or measures training contamination.
