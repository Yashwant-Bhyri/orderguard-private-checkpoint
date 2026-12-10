# Read a current Memory evidence briefing in a terminal

For an existing [experimental writer and publication enrollment](CURRENT_EVIDENCE.md):

```sh
python -m orderguard_memory.evidence_briefing --claim stored_count --valid-at 12
```

In a source checkout without an installed package, prefix that command with `PYTHONPATH=python`. The command uses the same enrolled current reader as MCP, with no caller-selected knowledge cut. It prints scope, exact sampled writer sequence and head, and each proof's source occurrence, revision, half-open UTF-8 byte range, and span digest. Quotes are JSON strings: Unicode text remains readable while terminal, bidirectional, and line controls are escaped. Decoding the JSON string recovers the exact quote. Offsets are into the source bytes, not the rendered display.

A resolved briefing describes the sampled committed writer frontier, not wall-clock freshness, world truth, or action authority. During projection lag it returns no old quote, even if the previous publication is still readable independently. Scope, writer, and export pins remain host-enrolled. This command does not create a publisher, sign a source, turn on a receiver, or execute an action. For deliberately historical cuts, use the separate [pinned comparison tool](EVIDENCE_COMPARISON.md).

| Exit | Meaning |
| --- | --- |
| 0 | Resolved proof on stdout |
| 2 | Invalid invocation |
| 3 | Enrollment, source, or verification unavailable |
| 4 | Requested evidence could not resolve |
| 5 | Publication lags the committed writer |

On a read failure, stdout is empty; stderr includes the specific reader reason and the sampled frontier if present.
