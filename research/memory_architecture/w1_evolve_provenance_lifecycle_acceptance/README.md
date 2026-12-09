# Can an accepted schema experiment silently turn source tracking off?

**Before: yes. After this fix: not in this single-owner race.** A disposable native Memory store had an older 4°C entry from before cell provenance was enrolled. A separate thread opened a trial for a new unit column. While it was paused after copying the store, the operator enabled cell provenance. Filing a scratch value on a disposable **copy** confirmed tracking was active; no event was added to the original during the interleaving.

[Before](before.json), the stale schema trial returned *kept*. The next filing stored the value 6 but could not identify a supplier. [After](after.json), the unchanged race got “the memory changed during the test: try again.” The next filing explained that **service-note** changed the value and recovered its exact quote **6 C**. The prior 4°C entry remained unattributed, as it should. A fresh schema trial succeeded and preserved service-note as the source of 6°C.

**Operator action:** on an explicit stale-trial refusal, recompute the proposal against the current store, not the old trial copy. Never infer provenance for older data from a successful enrollment. This check covered two threads using **one** native Memory owner in a new in-memory SQLite fixture; no live DB, independent writer process, backup/restore, durability or production migration was tested.

[Expected behavior frozen ahead of the fix](EXPECTED.md). From repository root on macOS:
```sh
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' .venv/bin/python -B research/memory_architecture/w1_evolve_provenance_lifecycle_acceptance/replay.py
```
