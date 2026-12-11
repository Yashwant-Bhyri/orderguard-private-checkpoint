# One-command offline synthetic operator rehearsal

From the repository root (Node and stdlib Python 3 required):

```sh
node research/offline_operator_rehearsal/rehearse.mjs
```

The only fixture child is local Python. It calls the exact accepted inert
PREP/pure plan join on its **synthetic** ceramics envelopes (HMAC with a public test key) and
writes the two actual plan byte strings, unmodified, on its stdout pipe.
Each frame is `OG-PREP-REHEARSAL/1 lane byte_count LF`, exactly that many
plan bytes, then one transport LF. The Node receiver caps the pipe,
per-frame lengths and child wait, requires normal exit, exact two-lane order
and EOF, and checks independently fixed lane/root/run, writer cut, frontier
and pointer, and exact plan SHA-256 **before** selecting a presentation.
The pins come from the preexisting standalone oracle, not this child.
A printed JSON receipt lists only synthetic observations.

The healthy model paints the two quoted spans in the shared in-memory pane.
The lag model first clears it, then publishes exactly one fixed unavailable
paragraph only after separate typed lag and closure injections. These are
different previously enrolled azure/amber synthetic case scopes, with
writer cuts 6 and 8 respectively and the lag case retaining its own C3
publication at 6. The exercise shows a display transition, not a measured
same-book progression. Changing the lane, relabelling an exact other-lane
plan, changing the cut, or changing bytes without changing the cut cannot
select a status or touch the pane. Late verified output, replayed status,
and truncated wire also fail.

Real observation here: Python/Node byte transfer and copied-record memory
readback. **Injected**: the verified projection/spans, wrapper and recipient
facts, lag, waits, lineage assertion, and cohort closure. The actual Python
child exit is transport only, not evidence of any stock waiter, source
publication or recipient. Text creates no duty, retry, release, admission,
custody, or order authority. No physical PREP, runtime deployment, stock or
MCP/service process, provider, browser, cold start, or default is exercised.
This command never invokes a prior suite.

Source carry: exact pure join `d656a3c2b8f82f3ae3f580cbd5a9dd78b03878e7`;
status tree from `06cef628b914f706c3f961056b6e19d349d618c3` then from
`93dfa9d8c65b825f391784b24f83e74c78d04230`, each byte-for-byte. The existing
verified publication, intake, surface and supervision source blobs matched
across both baselines and remain untouched.

To hand off that exact rehearsal without a checkout, build the minimal
synthetic source capsule from a clone containing the reviewed base:

```sh
python3 -B research/offline_operator_rehearsal/build_capsule.py rehearsal.tar
```

The builder reads pinned regular Git blobs, not mutable checkout copies.
It prints the archive SHA-256 and refuses to overwrite an output. The
uncompressed archive contains a byte inventory and a standalone guide.

For this capsule, compare the archive against the reviewed build digest
`db022e7c1cd9a0156296e85129661358097ecfe1ed40d059136eea27acfede24`
before extraction. The internal member inventory is a convenience, not
authority for an archive from an untrusted source. Extract to an empty
directory, then run the documented Node command there. The synthetic
receipt printed by that command has SHA-256
`005fa47ddbad5a3de42934da8ca3da15bec3ef2fd2bd11bdc0ae33cdfb645e66`
including its trailing line feed.
