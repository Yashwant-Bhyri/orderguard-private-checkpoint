# OrderGuard PRD: working files

The PRD itself is a Claude Doc: "OrderGuard PRD", https://claude.ai/artifact/PpMRb73hooGM95mvEu9gEA (begun 6 December 2026). It is the product's single source of truth and wins over every other document, `docs/ORDERGUARD.md` included.

The [located December 6 Word export and browsable reading copy](canonical/README.md) are checked in alongside these working files. The hosted Claude Doc remains the source for any later revisions.

This folder holds what it is built from:
- `ledger/`: every idea, problem, finding, decision and open question since late October 2026, extracted slice by slice from the founder's messages, the October workspace, the repository's documents and research notes. Each entry has its fate and its source.
- `ledger/00_commits.md`: every commit, in order.

## Doc structure (for whoever continues the writing)
- Doc id `b8c5982a-e4eb-4828-b922-3b52c9a10a57`.
- Tabs, as (tab file id, body node id):
  - The product: (2afabf75-0e5c, 6321f637-8d70)
  - The problems: (b2493139-4163, 893a94e3-d53c)
  - Components, the parent tab: (941f7811-91b1, fd6dc7f6-4488)
  - Decisions and dropped ideas: (419607f6-63bc, aaf8cb42-06e0)
- Component tabs 1 to 15, as (tab, body):

| # | Component | Tab | Body |
|---|---|---|---|
| 1 | The owner's authority | 2db500e5-5cce | 1ad729d4-a69e |
| 2 | Understanding the owner | ed67e62b-c6d4 | 6104cd96-67f5 |
| 3 | Memory | 9343b771-2a1b | d33110d5-7328 |
| 4 | Numbers and the chain of proof | 2c4182b6-2c2c | 9d4a50fb-ca10 |
| 5 | Claims and untrusted input | e46e8889-a34a | 8b4d5932-0963 |
| 6 | Time | c74c90a4-ce76 | 4855b8dd-8277 |
| 7 | Telling the owner | b2907634-489b | 27272534-7f9f |
| 8 | Drift and purpose | ee71624f-39b1 | 37038a83-254f |
| 9 | The order path | d6a13075-1496 | a1701bb6-2ad7 |
| 10 | What really happened | a86a58f6-6522 | cec0cd48-8173 |
| 11 | Many agents | c13acc71-e41a | 2518de88-908d |
| 12 | Holds and human review | 13e0a6e4-15f9 | 3d509f68-3e1a |
| 13 | The engine | 41248649-5701 | ae26a7af-e925 |
| 14 | Our models | d8484985-1962 | e425afb7-8b0a |
| 15 | Evidence | b66e23c4-b469 | ce90bb5e-0fc4 |

Every component tab follows the same sections:
1. The problem
2. What we know
3. Our answer
4. How it works
5. Built with
6. In the product
7. Evidence and research
8. Other ways
9. Open
10. History

## Writing progress
Every component tab has the template plus a **frontier** section (state-of-the-art paradigm, algorithm, and how we test it).
- 6 December: all 15 component tabs, The problems tab and Decisions and dropped ideas are written.
- Source for each tab: `digests/Cnn_*.md`, `digests/PROBLEMS.md`, `digests/DROPPED.md` (built from `ledger/by_component/`).
- Next: fold any extra digest items into tabs as they come up; keep tabs in step with what gets built.
