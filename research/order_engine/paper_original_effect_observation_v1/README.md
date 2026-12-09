# Does a local original survive reopening? Can a held order be mistaken for one?

**A's original survived. B had none until local approval.** Four new OS processes ran the actual public L8 paper receipt reader against the same pinned native fixture. The first found A's 40-unit original at $10 per unit ($400 paper notional). The second inspected B at its earlier held cut and returned no original. The third found B's distinct 60-unit original at $10 ($600) after approval. The fourth returned precisely the same signed A receipt, including its occurrence identity and hash, as the first and as the original writer's recorded read.

This is evidence that those **local paper execution occurrences** were reported, not evidence of an exchange, clearing, owner delivery or permission to trade. No source correction was issued.

**Independent versus shared evidence.** The native writer and its SQL failure happened once, in the builder's [shared fixture](../paper_corrective_lifecycle_v1/original-v1/pins.json); this acceptance did not submit anything new. We verified the pinned native cuts, staged only the fixed queries, physical SQLite files and public verification key, and independently launched the fresh native reader for each query. Each was denied network/file writes and even reads from the original fixture-answer directory and writer script. All source bytes and physical event lists were unchanged. The disabled legacy cut independently contained a real local fill row and no signed occurrence. A separately retained rollback-time cut had zero orders and zero events; the exact in-transaction failure was observed by the producer, not reinjected here. Reopening a closed file is not evidence of electrical power-loss durability.

[Predeclared conditions](expected.md) · [Serialized human-safe witness](witness.json), SHA-256 `6bd87d2f77f3931ad205306d60ccecb0d0c99933fed6d8e62449d5ae815d4c6a`. From the repository root on macOS:
```sh
.venv/bin/python -B research/order_engine/paper_original_effect_observation_v1/observe.py
```
No private signing material, model or live service is used by this observer.
