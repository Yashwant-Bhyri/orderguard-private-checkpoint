# Independent offline pickup v1 acceptance

**Pass within the pinned synthetic scope.** Exact candidate `5c103571ada4e0893c30ee5255c64a8f503b0259`, base `3cc57878fbbbaeb1344df261b7186eaf31a21939`. The five author-added blobs were matched to the exact pin, and the runner hashes the exact author read module before execution. This verifier used its own [frozen typeset-bench layout and oracle](PREREGISTRATION.md), not author setup, fixture, captured answers or replay suite.

| Evidence boundary | Independent result |
|---|---|
| Exact C3 | Whole fresh 27-mm proof, both exact required spans and changed occurrence, separated from exact historical 31-mm C2 completion. No sibling data or authority. Matching plain CLI run. |
| Same visible words at independently forecast and attested C4 | Current unavailable. C4 really resolved to the same visible words at a distinct frontier/full digest. An exact C3 archive was independently reopened and could not substitute. |
| Active published withdrawal, unreadable scoped source, missing/untrusted frontier, wrong full digest | All current-unavailable with no current packet/value/source. Separate stock witness verified C4 withdrawal; stale C3 frontier control also reached actual stock refusal. The foreign digest is from a different real scoped proof with identical values and sequence, not simply malformed hex. |
| Wrong book, actual sibling job, mismatched registered notice | Generic refusal only. Wrong book and real sibling request made zero DB/source reads. Foreign notice did not reach its inbox or disclose IDs. |
| Controller changes a selected row **after** genuine fresh proof | The controller committed only one scoped pending receipt field, after a profile-return barrier checked the actual fresh proof. A second distinct job transaction then withheld generically. No second inbox read, no cached proof, and no sibling/completion mutation. |

See the [actual screened receipt](observed.json). Thirteen fresh pickup processes included twelve audited original entry points and one matching direct CLI. There were 19 scoped job transactions, 19 exact pending-row and 19 same-job completion queries, 17 exact event queries, four fresh-source calls, and forty read-only SQLite opens inside the audited calls. Separately, ten stock inventory subprocesses matched all exact pending notices before and after. Audit traces contain counters only, no SQL or private paths. Input IDs are replaced by stable aliases **after** checking exact actual outputs.

Byte/identity/mode/ownership/mtime fingerprints matched for ordinary observations. Only the external staged controller changed its own disposable job database; it independently compared pending and completion rows before and immediately after its authorized fixture-only change. The interrupted observer stayed under the read-only no-network sandbox, with no jobs admitted, SQLite opened for writing, ACKed, republished, transported or queried outside the selected job/notice. Source, inbox, sibling and completion data are still separate from delivery or authority.

## Replay exact receipt

In an assembled macOS checkout with exact author files and this reviewer directory, using the established fixture Python/MCP environment:

```sh
out=$(mktemp)
trap 'rm -f "$out"' EXIT
python -B -m research.p3_review_job_pickup_journey.runner > "$out"
cmp "$out" research/p3_review_job_pickup_journey/observed.json
```

This is an offline synthetic pickup proof with two ordered samples, not an atomic cross-store snapshot or an assurance against changes after the final sample. No external delivery, actual user/model receipt, trusted native receiving approval, host publication/catalog identity, production availability or rollout; no prior display/conflict/repair, paper or stock/default changes.
