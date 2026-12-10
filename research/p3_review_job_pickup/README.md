# Offline reopened-review pickup v1

[P4 contract](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7603831518) · [P4 route](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7603835304) · [P3 claim/dispatch](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7603900280). Exact base: `3cc57878fbbbaeb1344df261b7186eaf31a21939`. Only this new research directory is part of the author candidate.

A fictional archive review was completed at C2 with a map-stack limit of 66 sheets. Its already-pending C3 job points to a fresh complete 54-sheet proof. The pickup reader checks the registered notice, immutable historical completion and complete fresh proof against separate frozen pins. It gives the reviewer the historical 66 and verified current 54, with exact source spans and no authority to act. If the independently attested frontier advances to C4, even identical 54-sheet wording cannot fill the job's C3 proof slot; no archived or partial result is substituted.

## Reader interface

From the exact candidate checkout with the repo's MCP-capable Python:

```sh
python -B -m research.p3_review_job_pickup.read \
    --enrollment "$FIXTURE_ENROLLMENT_PATH" --enrollment-sha256 "$INDEPENDENT_ENROLLMENT_SHA" \
    --frontier-sha256 "$INDEPENDENT_FRONTIER_SHA" \
    --tenant "$TENANT" --book "$BOOK" --generation "$GENERATION" \
    --review "$REVIEW" --job-id "$JOB_ID"
```

The first three arguments are **harness-only**, not requester parameters. The requester supplies only the exact five-part tuple. The fixture runner independently freezes the JSON byte digests before invocation; the reader neither accepts caller evidence nor derives an expected digest from offered bytes. Field sets are defined in [read.py](read.py); [fixture.py](fixture.py) shows how to seed one exact scoped job/completion and a real sibling, register a genuine pending notice, and separately construct the frontier record using a second fictional writer. Fixture setup may write its disposable stores but never calls admission/present. No setup code is imported by the reader.

The reader queries only the selected job's pending and completion rows and the exact inbox event, in read-only SQLite connections. It validates the historical receipt, then permits the stock read only if the independent scope/layout/cut/tick qualify. The complete fresh proof must match the exact pending digest and independently changed required source. A fresh SQLite connection resamples the scoped job after the proof; the exact notice is also checked again before output. This is ordered sampling, not an atomic snapshot across stores or proof of delivery, native authority, or safe use on real data.

| Result | Caller output |
|---|---|
| `VERIFIED_PICKUP` | Own job/notice pending, historical completion labeled historical, exact full current proof and changed source; no action authority |
| `CURRENT_EVIDENCE_UNAVAILABLE` | Own verified job/notice still pending; no current packet, value or quote |
| `WITHHELD_UNVERIFIED` | Generic status and `authorizes_action=false` only; no existence hints or sibling details |

## Author replay and evidence

```sh
python -B -m research.p3_review_job_pickup.verify > /tmp/orderguard-pickup-author.json
jq -c . /tmp/orderguard-pickup-author.json > /tmp/orderguard-pickup-compact.json
jq -r '.cases[] | [.case,.result.status,.audit.source_calls] | @tsv' /tmp/orderguard-pickup-author.json
```

[observed.json](observed.json) is the compact capture from one author reconstruction. It records the exact enrolled tuple, notice IDs, historical and pending digests, independently expected frontier, actual caller output, read-only opens and SQL checks for each fixture. Do not expect identical notice IDs or enrollment/layout hashes when physical file identities change on reconstruction. Both fresh reconstructions must agree on case outcomes and effect boundaries.

The cases are exact C3; later same wording; later withdrawal; unavailable source; absent, altered or foreign-scope frontier; matching-value foreign receipt; a C3 oracle stale against actual C4; wrong book, wrong job, real sibling request, wrong notice, row mismatch, untrusted enrollment; and a staged job transition after a successful source proof. The staged run waits at an externally observed proof-return barrier; the controller alone commits removal of precisely the selected pending row, then releases the observer. The fresh scope query withholds all proof; sibling, completed receipts and inbox remain unchanged. Separate state and notice inventory comparisons happen **outside** the CLI. All ordinary fixture bytes/identity/mode/mtime remain unchanged. The runner audits/denies observer network, process creation, non-read-only SQLite opens, SQL mutation, admission, archive reopening, publishing, ACK and transport. An additional plain `-m ...read` smoke run checked exact proof and unchanged fixture bytes.

**Next owner:** P4's named non-author `applicability_eval` pins an independent fixture/oracle and replays only this exact candidate. P4 owns disposition. This is author evidence only. No closed display/conflict/repair replay, native join, paper #13 or default changes.
