# Retained and selected does not mean received

Compare an exact scoped obligation at the sender and the callback that receives the request. Run from repo root:

    PYTHONPATH=python python -B research/memory_architecture/w1_delivery_boundary_comparison/delivery_boundary.py

One synthetic inventory line appears verbatim in both accounts. Only the line in the designated source closes the obligation. The librarian's exposure label correctly describes source-level exposure, not exact delivery of a particular span.

| Arm | Target retained and selected | Exact target span prepared | Exact target span received |
|---|---|---|---|
| Open full sources | yes | yes | yes |
| Same sender payload, simulated relay omits target span | yes | yes | no |
| Actual librarian search excerpt | yes | no | no |

The literal still appears somewhere in the received request in all three arms. The first two have identical final sender digests and different receiver digests. A source label, global substring check, or a sender digest cannot prove receipt of this scoped obligation.

The callback and omission are synthetic; the excerpt arm calls real librarian code. This is a comparison of weak proxies with a declared, scoped exact-span check, not an observation of a production transport or a measure of semantic understanding. The next test should inspect the received bytes of an actual local runtime call after a real compaction, at the same declared evidence budget.
