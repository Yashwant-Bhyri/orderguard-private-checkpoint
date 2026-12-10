# Narrow historical dependency-supersession repair

This is a new synthetic candidate based on exact `fae6494a6060739bab952502fe0b76da95670df9`. The original branch and [P4's failed independent receipt](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7601930634) are unchanged. [Narrow P4 route](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7602218794) · [P3 reservation](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7602258597).

Only the path for the exact enrolled older, pending C1 notice can newly accept `SUPERSEDED_REQUIRED_DEPENDENCY`. It first passes the unchanged scope, current generation, review, exact sequence and writer head, enrolled event ID, stock pending inventory, and immutable completed C2 packet checks. Inside a read-only writer snapshot, it reopens the exact subscription archive, verifies the stock committed prefix through the same C2 head, identifies the at-C1 root still bound to the archived required leaf and the genuinely different active replacement, then recomputes the stock historical comparison. The result must specifically name superseded required evidence at that exact C1. A reason string alone is not a trusted proof. This path cannot write job state, ACK a notice or reopen anything. C2 and C3 still require their original changed-evidence checks and go through their original paths.

## Author checks on three new fictional instrument-library fixtures

| Control | Actual candidate result |
|---|---|
| Genuine older supersession, presented twice | Historical and pending both times; zero job changes |
| Genuine previous changed-evidence reason | Historical and pending, unchanged |
| A fresh synthetic fixture seeded with the same reason string without matching historical evidence | Withheld unverified, zero jobs |
| Exact completed C2/head A | Duplicate completed |
| Well-formed notice for same C2 sequence but unverified head B | Withheld unverified, never duplicate |
| Genuine aligned C3 and exact repeat | One reopen of the existing job; duplicate pending on repeat |

The fixture constructs stock writer, publication and notice state during setup only. The deliberate reason-only negative is seeded in its own isolated fictional fixture after a separate stock evidence check has computed a different reason. The state CLI itself opens Memory and the inbox only in read-only mode. Independent before/after stock inventory CLI output is kept separate from fresh job-state readbacks. All seven no-op job file observations were byte-identical. Only the genuine newer C3 opened the disposable job store writable. Completion and sibling receipts, and all stock file bytes/identity/mode/mtime and notice IDs/states, were unchanged across each observer phase. No reviewer/old fixture rerun, no new integration, no production or authority claim.

## Run and inspect

From repository root with the existing MCP-enabled Python:

```sh
python -B -m research.p3_review_job_state.repair_verify > /tmp/c1-repair-check.json
```

[Exact author stdout and separate stock inventories](repair_capture.json) record eight actual presentations and their read-only audit data. The runner uses the unchanged `state present` / `read-jobs` [CLI contract](README.md) in fresh processes. Fresh layouts may change exact event IDs because they include physical file identity; each reconstruction independently checks exact IDs and compares stable outcomes, writer heads and proof hashes.

**Next owner: P4 Sol non-author `applicability_eval`.** Run the existing independent reviewer procedure against the new exact state module and keep the independent failing receipt unchanged. Both exact older pending supersessions must now be historical/pending and leave jobs unchanged, while the existing C2, head B, C3 and inbox checks must still pass. P4 lead owns acceptance. The author has not replayed or accepted the reviewer fixture on P4's behalf.
