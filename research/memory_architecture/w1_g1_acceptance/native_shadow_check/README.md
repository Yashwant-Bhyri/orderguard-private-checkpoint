# Native read-only shadow: independent preview check

**Passed 10 bounded CLI scenarios twice**, with byte-identical raw results and scores. No production route, writer, portfolio rule, live market adapter, credential or provider was used. This tests the new paper-v2-shadow native reader entrypoint, not the separately tested S0 evidence-reader executable, and not a working native v2 admission system.

**What passed:** Given a preconfigured local read scope for synthetic paper A, matched O1 showed an original held economic event for 60,000 cents and current cancelled status/zero residual; B's distinct O1 was filled for 40,000 cents. On-disk evidence did not contain exact originally delivered response bytes, delivered-to-owner state, fresh dynamic quote, authenticated issuer or external acknowledgment frontier. The reader left those missing facts unavailable/unproved instead of converting them to zero, present authority or a new permission. “Historical amount originally reserved” does not mean ongoing reserve. Its HOLD is a non-authorizing shadow result, not a real operational hold.

**Negative cases:** No prior order, altered action quantity under same ID, wrong mandate, arbitrary caller tenant/book, missing operator read scope, mismatched configured book, mismatched configured snapshot digest, wrong expected file digest. All failed to reveal an attributable order under the inadmissible match. The wrong snapshot digest exited nonzero with no trusted stdout. The local operator's pinned mapping authorized only reading this fixture; the business membership or write authority was never deemed proven.

**No observed state change:** All invocations used copies of only earlier synthetic, closed native SQLite DBs, in a macOS subprocess sandbox with network denied and file writes denied except an isolated temporary folder. The source and evidence directories were not writable. Direct independent SQLite reads of the complete orders, events and meta tables before and after each call matched (row counts and canonical digests), as did entire source/copy bytes and fixture file list. A null external-execution fact is not proof the historical account never had effects; a zero reader-induced delta refers only to these invocations and these local stores.

**Freeze:** Initial immutable expected labels before reading code: frozen/manifest.json SHA-256 d9ec5331e44fc9e7253ee0e653622bba9f140b932ede8abacd7c0d04545f7ef0. Independently frozen addendum for newly announced operator read-scope contract before reading the candidate: 8f698426c38170f302fd4d95db2f9e9ef13a07e8e1e1467b763ac6eb1dad1d24. Local versions and complete case records are in report_run2.json and raw_run2.json. Summary SHA-256 9d0b810b4db232e7067e9105f6efc7eeb70fe13bdb08d4fa2928cb60e4771238.

Reproduce from this directory:

    python3 -B run_cli.py > new_preview_output.json
    python3 -B score.py new_preview_output.json

This suite does not test dynamic admission, capacity contention, signatures, partial/terminal delivery reconciliation, crash recovery at a native writer, mandatory owner notifications, market-time freshness, or system scale.
