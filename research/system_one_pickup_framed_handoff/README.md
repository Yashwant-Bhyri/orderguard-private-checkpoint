# Actual offline P3 pickup → System One framed handoff

Base `79a07a681b36dbf6c247b80d566162f93b15f1db`. Reserved in [issue #1](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7612655029). This is one new assembled journey, not a rerun of the standalone pickup, receiver, or compatibility suites. The runner uses the independently reviewed typesetter fixture constructor as a setup library on four fresh disposable sources with a new tenant/book scope; the two accepted CLI modules are unchanged and their exact source bytes are checked.

Before **any measured pickup** starts, independently construct each whole expected outer frame from the declared original source bytes and exact independently forecast C2/C3 cuts. Verify the manual old/current receipt construction against stock setup witnesses. Derive the notice from its independently pinned subscription, not from pickup stdout. Freeze the complete host enrollment with expected wire SHA, sources and cuts, including the producer's final LF as wire data.

| Actual producer path | Actual receiver outcome |
|---|---|
| Verified exact C3 | Exact pending job and notice, explicitly historical C2, full C3 plus exact changed source. All four slices checked against complete originals. |
| Published later C4 with identical visible quotes | Pending unavailable. No historical fallback, current cut, proof, or value. |
| Genuine C4 commit with byte-identical C3 pointer and attested C3 | Separate stock source witness reads `PUBLICATION_LAG` with null packet. Actual handoff stays pending unavailable, no fallback. |
| Genuine foreign C3 with same textual job name, visible evidence, and sequence | Valid on its own independently enrolled receiver binding. Identical raw frame to the target binding gives only generic refusal. |
| Exact target C3 frame with only its final LF removed | Generic refusal under the original full-frame pin, despite the same JSON. |

Each measured pickup stdout is captured as bytes, checked against the already frozen independent wire, and passed untouched into the receiver through an unlinked spool opened read-only after the writer closed. Parent `pread` compares its exact bytes and SHA without moving the offset; the actual receiver advances its shared stdin offset to full length on every case. The intentional LF-removal control is the only framing change. All measured subprocesses deny networking and file writes at the kernel; the complete fixture tree (including jobs, inbox, sources, and host enrollment) retains file content, identity, mode and mtime. This is 4 pickup and 6 receiver subprocesses, disjoint from fixture setup, with individual exits and input/output byte counts in the portable receipt.

```sh
python -B -m research.system_one_pickup_framed_handoff.runner > /tmp/og-handoff-replay.json
cmp /tmp/og-handoff-replay.json research/system_one_pickup_framed_handoff/observed.json
```

Use the fixture's MCP-capable Python on macOS; the runner applies its own read-only sandboxes to the two measured CLIs and separate offline setup profiles. Do not wrap the top-level runner in another `sandbox-exec`. [observed-instance.json](observed-instance.json) records one observed set of exact pre-frozen and actual framed hashes; `--include-frame-pins` reproduces that check on a new fixture, but the hashes differ per run because the notice binds physical layout identities. The default portable replay omits just that instance-specific digest block.

No action, ACK, admission, native join or delivery is inferred. No rollout, custody, live record, or production source is involved. Native adoption still requires independent receiving approval, trusted current record and exact approved read-only scope; human/held-out custody remains separate.
