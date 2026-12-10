# Scoped 181-day selection probe (single-host synthetic)

The runner compares a full committed scoped log scan plus filtering against a warmed SQLite claim-key index plus full historical dependency closure. Both replay/verify the **same** authoritative source separately in every trial, honor identical output caps, build identical detached publications, and use actual Python MCP stdio on the same oracle. This is a targeted lab probe, not product functionality, an SLO or any of the 90k/900k service workloads.

## Fixture and timing boundaries

- The fixture independently authors 21 exact query/status/byte expectations over 181 fictional days, two scopes, corrections, one same-value reattestation, a missing dependency and plausible unrelated matches. Identical cases run at 181, 724, and 2,172 raw source occurrences. Both selectors know the requested root keys, never the expected proof IDs.
- The source fixture's day index is not a native SQLite commit sequence. One enrollment row, explicit authored declaration rows, and one committed day-seal row for each day are added separately **per scope**. Requested day and proof `known_from` are translated to the committed day-seal sequence; ranges, bytes, digests, status and unresolved keys stay unchanged. Day 182 is deliberately beyond the file and requests one uncommitted future tick through the historical tool. Day 181 runs the current MCP tool; earlier days run the pinned comparison, reading the later side of `(K−1,K)`. Any redacted current abstention reason is also checked via a separately pinned historical query at the same cut.
- The warmed index only maps key-to-native-row IDs and is built from one verified committed prefix. Each arm still verifies the full writer chain. Every closure includes all revisions of each reached key, including predecessor histories, competing heads and transitive dependencies; no top-k trim. The same ordered catalog bytes and closed export bytes must match, not just displayed values. Source documents and catalog honor the existing caps.
- One alternating untimed-in-summary oracle-checked warmup runs per arm/scope/tier, then measured AB/BA pairs, with the same file and no cache reset. Reports separate full writer verification, selection, fsync/closed export publication, server startup, primary actual MCP calls, and full elapsed time. The tracked new index setup/verification and allocated index pages are outside the warmed trial, as are input ingestion. The end-to-end timer includes auxiliary archive reason checks and MCP teardown. No concurrency, durability, live, semantic retrieval or operational-scale claim.

## Run

```sh
repo="$(git rev-parse --show-toplevel)"
d="$repo/research/memory_architecture/w1_longer_history_selection"
out="$(mktemp -d)"
python -B "$d/fixture/make_fixture.py" "$out/fixture"
PYTHONPATH="$repo/python" python -B "$d/runner.py" \
  --repo "$repo" --fixture "$out/fixture" --report "$out/report.json" --repeats 4
```

The runner writes disposable, closed fictional SQLite files to a temporary directory. No calls to a model, provider, brokerage, or remote service are made.

The separate untimed negative control keeps the authentic writer intact but deletes one required claim declaration from the derived side index. The real transport must violate the frozen oracle for this early historical query; if the harness misses it, the run fails. Detection belongs to this paired oracle, not to a claim of autonomous index authentication in the shipped product.

There are **21 primary client queries per tier, arm, and repeat across both scopes** (17 north, 4 south), not counting auxiliary history reason probes. Four measured repeats give 504 primary measured queries, plus 126 checked warm-up queries. Within a trial, auxiliary checks are outside the primary-call timer but inside end-to-end. The scan baseline intentionally loads every row/body before filtering; its isolated selector delta is optimistic versus a smarter streaming/SQL-filtered baseline. No net gain from this prototype should be read as a general comparison against all SQL scan strategies.

Independent review reran 2× over real MCP, checked the 4× sample counts and reproduced the missing-index control independently. The 4× report covers 504 primary and 96 auxiliary measured calls, plus 126 primary and 24 auxiliary warm-ups. The stored observation is [observed.json](observed.json); repeat timings and checkout SHA can differ.
