# Native paper ledger: interrupted fill
**Pass for the two claimed crash boundaries.** An isolated instance of the repository’s TypeScript `ReceiverCore` filled a $250 synthetic order once, even after either the unfinished commit or its acknowledgment was lost. The order ledger and its event were never split in these two runs.

| Interruption | What an independent database reader saw both before and after process death | Two retries in two fresh processes |
| --- | --- | --- |
| First write transaction had appended the fill event and order; SQLite COMMIT had not executed | No order, no event, zero cents | One fill effect, then a replay |
| SQLite COMMIT had returned but `propose()` had not returned to the caller | One order, one event, 25,000 cents | Both replayed the existing order, no new effect |

The writer's in-transaction flag and writer-visible rows were checked before signaling it. Both child exit statuses were −9. On reopening, native hash-chain verification and SQLite integrity checks passed. A changed order quantity under the same ID was rejected as an idempotency conflict in both cases. The script bundles unchanged receiver source with cached local dependencies, uses fresh temporary WAL ledgers, starts no server or venue, and runs Node under filesystem permissions with network disabled. The instrumentation observes and pauses the target COMMIT call in the test process only; it does not modify repository source.

**Public tests:** Two existing tests in `receiver/test/ledger.test.ts` also passed when rerun. Despite the first test’s title, it closes one ReceiverCore and constructs another in the same JS interpreter. The second raises SQLite ABORT after appending an event and cleanly does a restart. Both are useful controls, neither constitutes actual process death.

**Not covered:** R5’s mesh; an actual broker; concurrent sends, refused-intent immutability, partial/terminal settlement; signed-policy synchronization; disk/controller power failure or fsync interruption. The TypeScript paper core tested here tracks immediate fills, not the Python RMS reservation ledger; this does not close earlier controller mismatches.

**Reproduce:** From this directory, run `python3 -B run.py --node-modules ../../../../../orderguard/node_modules` (or point it at a matching local checkout's installed dependency directory containing esbuild and the WebAuthn package). No npm install or external access needed. `EXPECTATIONS.md` is the pre-run oracle; `RESULTS.json` contains the native source hash, Node version, captured public tests, kill statuses, balances and replay flags.

**Next eligible packet:** a distinct, bounded paper test for held orders requiring owner approval, including whether replay before approval leaves the order held and whether the same approval can be charged twice. Treat signed passkey verification as a separate acceptance layer instead of pretending synthetic scope is authorization.
