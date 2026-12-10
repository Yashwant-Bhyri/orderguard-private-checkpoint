# Reproduce the joined historical paper review

This development test combines the stock signed paper producer from draft #6 (27c66b03) and the Memory acceptance surfaces from draft #5 (21d4a4b8). It is a separately runnable historical workflow, not a production entry point. Run from the combined tree with the existing Node/tsx dependencies and a Python 3.11+ environment containing the project's MCP dependency on macOS with sandbox-exec:

    python -B research/joined_paper_memory/run_joined.py

The runner creates two independent disposable stock setups. All signed paper holds happen during fixture setup. Each setup includes two distinct persisted held reviews in one book and a second book. It performs a cold restart, closes and independently pins the native ledgers, then runs Memory under a measured deny-network policy with fresh processes. An independent raw SQLite witness compares the exact two holds, raw order/event accounting and frontier before and after; the coordinator separately compares physical bytes. There is no claim that a stored historical frontier remains current.

Memory validates a producer response and its expected scope, review, order, signer and head before attaching evidence, independently of the Memory writer's own revision frontier. The test checks the original synthetic measurement, committed-but-unpublished correction, published correction, and unchanged sibling. A valid capture from another healthy setup must not confer scope or proof. In-scope Memory notes are fictional annotations, not claims about the source of a native order, and cannot alter any ledger. Only the opted-in experimental subprocess is authorized to attach illustrative evidence in this test.

Keep the native and Memory clocks separate. No network in the Memory phase establishes the confinement boundary, not wire telemetry for the entire fixture setup. Stopped ledger verification establishes neither spendable cash nor buying power. No live connectors, owner actions, model judgment, production defaults, load targets, or release. A missing local dependency, platform sandbox, incompatible observation, or unverified economics is a failed experiment, not a passing substitute.

## Explicit historical acceptance, default off

The new checker is a source-controlled acceptance CLI, not a new MCP tool. No argument means no setup or fixture work (exit 3). The only enablement is the reviewed local command:

    python -B research/joined_paper_memory/historical_check.py --enable-historical-check

It accepts no external fixture, runner, executable path or previously claimed result. On the approved Mac with existing dependencies, it runs the fixed disposable workflow. One independent loopback endpoint per setup remains listening across actual Memory reads. In each setup it observes three real proposal POSTs (two for the target book and one for the foreign book), forwards each once, and sees three native held replies. After setup stops, the endpoints never forward. Six fresh Memory clients are configured to one and one is configured to the other. The listeners count requests through the read window; separate kernel confinement stays in place. The independent raw-ledger witness and native file digests remain distinct evidence. Exit codes distinguish verified (0), inconsistent evidence (1), and disabled/missing prerequisite (3); malformed CLI arguments are usage errors (2).

This records arrivals at the configured local endpoints, not attempted sends, other endpoints, cash, live trading, or production readiness. The default MCP tool catalog is unchanged. An independent deliberate request in a separately disposable read window is a positive control for the listener; it is not part of the zero-arrival window.
