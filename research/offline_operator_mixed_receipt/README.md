# Portable mixed-pane synthetic receipt

This fixture runs the exact accepted mixed component at
[`81a393c1`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/81a393c1667a3b3a07d7616e77d2a82251c2953c).
It is a new saved-artifact front door, not the already accepted suite.

Build the 12-member archive once with Python 3 in a source checkout:

```sh
python3 -B research/offline_operator_mixed_receipt/pack.py mixed-pane.tar
```

Compare the archive's SHA-256 with the independently communicated pin
`f1c4439b222333b5d1a93549ea82b8991c3f1172cd2fa7ff4fafc56e19c6947c`;
then extract into an empty controlled directory. From the extracted root,
using only Node, save the receipt outside the extracted source:

```sh
node research/offline_operator_mixed_receipt/verify_and_run.mjs > /tmp/mixed-pane-fixture-receipt.json
```

On success there is one LF-terminated line, no stderr, and exit zero.
Success must mean that line **and** the observed exit, never an empty
file or a process exit by itself. SHA-256 for the exact line including
LF is `3b253560b740e5f45af2f1d411e607609bd029369f0ca1631b51a839597a51d2`.
Closure SHA-256 is
`b35716cd9d789109f757de87fe02feb8625483fca971c7c5d3609f3d06f9bc7d`;
entry-point SHA-256 is
`5403b49210bfc1aa0597f3ad4c8c82761618f6db4e6f395bde0092ab2a6c396d`.
The bootstrap pins its closure, not itself. The verified archive
contains both, so the pins aren't cyclic. Verification assumes
a controlled immutable extraction, not isolation from hostile or
concurrently edited local files. No package install, checkout, Git,
MCP, launcher, browser or network is needed to run the extracted
archive; Python is needed only to build it in the source checkout.

The observed comparisons are two independently scoped synthetic cases,
each staged through the unchanged mixed component: all real typed lag
checks and the actual verified projection/one-cohort validators, supplied
with injected fixture facts. At 199 both published (one and four rows);
at the equal cutoff of 200 both refused without visible mutation.
After independent simulated cleanup, each fresh opposite-mode successor
remained unchanged by the old exact callback, swap and stale clear requests.
Only row counts and comparison verdicts appear in the public receipt;
no rendered quotes, identifiers tied to private scope, paths or raw
observations. This is not a live run, authority, proof of current stock
evidence, real physical lineage/teardown, or comparable latency evidence.

Focused test (builds/extracts fresh archives, checks no overwrite, exact
receipt, verified dependency closure and no output on refused entry):

```sh
python3 -B research/offline_operator_mixed_receipt/test_portable_entry.py
```
