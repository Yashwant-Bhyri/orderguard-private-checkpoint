# Crash between committed fictional intake and evidence publication

This is an isolated POSIX prototype. It reuses the real append-only `Memory.add` and `Memory.verify`, the closed/catalog format used by the existing paper evidence resolver, and the normal read-only Python MCP stdio application. The writer acknowledgement, replay projector, publication pointer, and orchestrated fault are prototype-only; nothing wires the product to a live source or makes MCP aware of the source writer's latest frontier. The scenario writes only within disposable fixture and explicitly supplied report paths.

## Run

```sh
repo="$(git rev-parse --show-toplevel)"
d="$repo/research/memory_architecture/w1_projector_process_recovery"
out="$(mktemp -d)"
PYTHONPATH="$repo/python" python -B "$d/runner.py" scenario \
  --repo "$repo" --report "$out/report.json"
```

Requires local MCP dependencies, a SQLite build capable of the pinned reader, and POSIX signal/fsync support. The scenario uses a fresh temporary directory. Inputs are four fictional text events: two distinct North counts and two South events (one count and one heartbeat). Two separate append-only SQLite logs have independent sequences. The first North count is eight cartons and the explicitly linked correction is seven; no claims concern actual inventory or financial activity.

## Fault, replay and observations

1. The source child calls `Memory.add`, records the resulting committed sequence and chain hash in a separately persisted acknowledgement, and exits. An initial projector publishes North through cut 1. South independently reaches cut 2 without changing its count.
2. The writer commits North's correction at cut 2. A separate projector reads a verified committed prefix and syncs a replacement closed SQLite image. It signals readiness and deterministically waits before the atomic generation/pin pointer replacement. The runner verifies the staged file digest and old pointer then sends SIGKILL, checking the actual negative subprocess exit status.
3. A new MCP process opens only the pointer-selected old North export. At effective tick 12, historical cut 1 still returns the original exact revision. Independently requesting the writer-acknowledged cut 2 yields `COVERAGE_GAP` and no later proof. The deliberate wrong question uses cut 1 as 'later' and does return exact old evidence; the prototype explicitly rejects treating that as an answer about writer cut 2. The independent South process still returns both complete, unchanged cuts.
4. A fresh projector verifies the source chain, confirms the previous publication belongs to its prefix, replays the two North events in committed order and atomically publishes the new cut with scope, source head and image/catalog pins. A new standard MCP process returns eight at cut 1 and seven at cut 2, with exact UTF-8 source ranges, proof digests and a revision delta. The old image and historical proof have not changed; a fresh South read is identical.

The prototype demonstrates one bracketed **actual projection process failure** after a confirmed source write. It does not crash the writer; it does not test interruption during pointer rename, concurrent readers/writers, replay checkpoint signatures, active-pointer rollback, general coverage authenticity, crash/fault durability under power loss, compaction, real service freshness, full RMS release readiness, shared multi-tenant auth, or throughput. Exact bytes here describe fictional source claims, not verified inventory or action authorization. The next useful control is opposite-sides publication (kill immediately before and after the atomic pointer replacement), with a process-visible expected frontier, a gap in the captured source prefix, and a separately ordered scope that still progresses while recovery runs.

[Observed summary](observed-summary.json) is from a repeat on the published product tree. A non-author independently reproduced the original run and inspected the actual commit-before-kill barrier. The separately persisted writer acknowledgement is useful to drive this experiment, not authoritative currentness: a writer can crash after committing SQLite intake and before replacing the acknowledgement. The product seam must sample a committed frontier in the writer transaction instead.
