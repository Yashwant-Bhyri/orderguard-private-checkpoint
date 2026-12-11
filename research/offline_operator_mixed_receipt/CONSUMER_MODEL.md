# Pure portable mixed-receipt consumer decision

Implements the synthetic evidence discriminator from
[P2's source-only handback](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7635147204)
on exact package revision `a6c3a437c68fe7c2bab8f6d9caa083c4de57f371`.
It does not modify the archived synthetic receipt, build/extract a package,
or invoke the portable entry. Frozen component references are unchanged.

Supply independent package pins (archive/revision and twelve exact regular
members, including the entry, its closure and archived fixture) and a
separately held synthetic observation envelope. The model hashes received
archive bytes, checks both independent extraction observations and rejects
identity, closure, writer or chronology mismatches. It cannot verify that
these identities came from actual storage, that extraction was real or
that there was continuous custody. No archive is parsed or unpacked.

The modeled start is bound to the same archive object and frozen
extraction image, independently pinned Node/startup, exact entry and
invocation/process identities. Both owned streams must be captured
completely through natural EOF; same-child normal exit is independent of
the streams. Wait can arrive before either EOF; all terminal observations
must occur in the scoped review window before the independent post-run
attestation. Exit 0 plus exact pinned LF-inclusive stdout and empty stderr
is a **modeled synthetic replay**. Same conditions with empty stdout and
exit 2 model a refusal, not success. An incomplete or conflicting replay
is unverified, even when a saved receipt is available.

Explicitly saved exact bytes with no replay can only be classified as
historical fixture correspondence. A matching digest/receipt plus an
unrelated exit proves no fresh replay. The result carries only a screened
enum, never raw outputs, paths, approval, current evidence, browser/host
proof, or launch authority. This model does not authenticate its
independently injected provenance or times.

Run the new pure tests only (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_mixed_receipt.test_consumer_model
```
