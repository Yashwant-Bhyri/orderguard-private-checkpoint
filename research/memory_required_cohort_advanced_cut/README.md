# Catch up at a newer verified frontier after a partial C1 cohort

The [preregistered test](ACCEPTANCE.md) does not retry C1. It layers the existing local process fault barrier over an actual two-book writer/cohort run. Both same-book required receipts refer to the original source occurrence, one directly and one through an enrolled decision dependency. C1 supersedes the source; C2 genuinely supersedes C1 and still invalidates the original source dependency. The source is merely optional for a third reader, and the fourth holds the same claim IDs in a separate book.

| Stage | First required reader | Missed required reader | Optional / foreign |
|---|---|---|---|
| Real interruption after the first C1 inbox commit | Exact C1 pending | No C1 notice or cursor advance | No notice |
| C2 committed, C1 pointer | C1 still pending, no new notice | Still no notice | No notice |
| C2 published | Exact C1 pending plus one C2 pending | One C2 pending, no C1 backfill | No notice |
| Exact C2 repeat | Both exact pending | Exact C2 pending | No notice |
| C2 with backwards effective tick | Withhold; storage bytes unchanged | Withhold; storage bytes unchanged | Withhold; storage bytes unchanged |

The test witnesses the first SQLite result with stock inbox CLI and raw query-only SQLite while the child is paused after the real commit. It sends actual SIGKILL and verifies no stdout/stderr. At C2 lag the main group scans no source prefix and makes no inbox changes. The independently enrolled foreign book can still be observed. The successful C2 cohort response speaks only to C2, not prior cohort success. Exact IDs and cut pins are rebuilt and checked locally for both recipients; results omit IDs bound to per-fixture physical layout identities. Old receipt bytes and observed producer/publication bytes stay unchanged through inbox operations. The backward test concerns the effective clock only, with the current writer/pointer still at C2.

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
    python -B -m research.memory_required_cohort_advanced_cut.verify
```

Compare stdout to [observed.json](observed.json). Use disposable synthetic state and the repository fixture Python. No native or distributed replay is proved, no power-loss or host-rollback claim, no ACK, no verified review/evidence reuse or delivery, no provider access and no default changes.
