# Default-off recorded-cut fixture rehearsal

This separate portable front door calls the exact accepted recorded-cut
adapter at [`62a21c88`](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/62a21c886fb5eb60c7da755482fe7c865a89c974).
No existing product launch, default, archive, or receipt format changes.
The mixed-pane package at `a6c3a437` stays separate.

Build from a reviewed checkout (Python 3 standard library only):

```sh
python3 -B research/offline_operator_recorded_cut_rehearsal/pack.py recorded-cut.tar
```

The deterministic 13-member USTAR is 81,920 bytes. Compare its SHA-256
with the separately communicated pin
`f162c8ca40c4c7067a0f3904822ae8a4b48ec8aba45c376e32aee519646a78e7`.
Extract into an empty, controlled directory, then from its root run:

```sh
node research/offline_operator_recorded_cut_rehearsal/verify_and_run.mjs > /tmp/recorded-cut-fixture-receipt.json
```

Successful extraction-only invocation needs Node but no checkout, Git,
MCP, outside packages, services, or network access. The bootstrap pins
the exact dependency closure (including the accepted adapter, the
scenario, and the fixture golden receipt), and only then loads it.
Closure SHA-256
`866a936e61843d4c770819d07667ac523ae3d389d54f7ca0857aea17d57563bb`;
entry-point SHA-256
`357a663876b87dccb83d0995928865c9951469e7224c5844fcf7d5aed95ba179`.
The entry pins the closure, not itself; the archive and independent
pins identify both. This checks file bytes in a controlled immutable
extraction, not the authenticity of the Node binary, host, or an
attacked or concurrently edited checkout.

The successful recorded-cut case actually admits the accepted source
projection and displays “Verified at the recorded cut. Current status
not checked.” with unchanged literal cut and quotes. The genuine
injected lag lane shows only its one fixed unavailable paragraph,
without cut, quote, receipt or proof. A valid staged candidate that
arrives at exact owner cutoff does not change the pane. After separate
synthetic cleanup and successor enrollment, the old scope/cut claim
and late old handle cannot repaint or clear the successor. These are
distinct synthetic scope identities, not a live book's history or
proof that an arbitrary stale record can be recognized without trusted
enrollment. The recorded-cut receipt always states freshness was
**not checked**. It carries fixed verdicts and row count only, not
the literal fixture cards, cut numbers, spans, paths or private proof.

Treat success as **exit 0 plus the one exact 411-byte LF-terminated
line**, with SHA-256
`a7b3b6fbd7ccdf72825ce34ef5b2fd33b32a3e3a35505e1420281fc6ad34d210`.
A bare exit, an empty file, or matching a fixture receipt alone is not
production evidence. The refusal path exits 2 with empty stdout.
No physical stock, browser, launcher, host, PREP, RUN, or native
operation is invoked or authorized.

Focused new portable entry checks (not the earlier adapter suite):

```sh
python3 -B research/offline_operator_recorded_cut_rehearsal/test_portable_entry.py
```
