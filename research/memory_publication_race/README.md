# One real publication interruption, restart and unrelated-scope control

The development fixture uses the source-owned Memory writer, the actual enrolled read-only stdio MCP server from #18, and the companion durable publisher. Both readers share one SQLite file but have separate scoped enrollments and publication pointers. The target begins with 320 additional source documents; the unaffected desk begins with 160. The two initial decision closures and all three target frontiers are enrolled before a live publisher or reader is started.

| Live phase | Target reader | Unrelated reader |
|---|---|---|
| Initial closed publication | Verified 25 | Verified 90 |
| Correction committed; publisher paused after staging and before replacement | Unavailable, publication lag | Exact same verified 90 |
| Publisher killed; fresh reader processes; 32, 64, then 96 third-scope arrivals commit | Unavailable at every phase | Exact same verified 90 |
| Fresh publisher reaches its pre-replacement barrier | Unavailable, publication lag | Exact same verified 90 |
| Release publication barrier | Withholds, stale decision prerequisite | Exact same verified 90 |
| Explicit rebind not yet published | Unavailable, publication lag | Exact same verified 90 |
| Publish the rebound decision | Verified 15 | Exact same verified 90 |

The barriers are real: each tested publisher child enters the actual publisher's private pre-replacement callback and waits on stdin after staging. The first child is killed without releasing that barrier. The next child reopens using the exact digest of the last acknowledged pointer and is released only after a newly launched reader pair has independently read both scopes. No sleep creates the interleaving. A separate process attempting `BEGIN IMMEDIATE` while the first publisher pauses sees `SQLITE_BUSY`; reads, not concurrent writes, are the positive control while that shared lock is held. Background commits occur after process loss releases the lock and before the retry holds it again. The filesystem pointer remains byte-identical through the loss. Each scoped MCP response is captured from the actual client; the unrelated result is byte-identical at all nine checkpoints. The original and corrected target archives reopen exactly, and the unrelated scope cannot reopen a target receipt.

The fixture observed four actual reader processes, five publisher process invocations and eighteen fresh MCP calls. Timing via `--timing` reports optional wall-clock round trips and elapsed time from the driver's commit to observed pointer acknowledgement on **one** machine/run. In one deliberately interrupted run, correction commit to acknowledgement took about 3.63 seconds (including process loss, reopened readers, barriers and other fixture work); unrelated read round trips were about 7.0–16.6 ms. This is neither an SLO nor a distributed queue claim. Retry intent is supplied independently by the fixture; this scenario does not establish a durable queue, autonomous retry, power-loss guarantees, industry workloads or native OpenCode/model behavior. No credentials, external network, portfolio action or runtime defaults are involved.

## Reproduce

Use an assembled local checkout containing this directory, the #18 source-backed tool and the companion `research/memory_publication/publisher.py`, with the existing Python MCP environment on macOS:

```sh
out=$(mktemp)
python3 -B -m research.memory_publication_race.runner --timing > "$out"
cmp research/memory_publication_race/observed.json "$out"
```

The macOS kernel profile denies network in publishers and readers, and all writes in reader subprocesses. A real loopback connect and writer-file-open control under the reader's profile must return denied. Publisher/fixture subprocess writes are restricted to a disposable directory. `observed.json` intentionally omits timing and private process identifiers; optional timing goes to stderr, not into the deterministic record.
