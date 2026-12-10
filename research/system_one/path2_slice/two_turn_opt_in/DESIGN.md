# Research probe: unresolved first response and exact later opt-in

Public fictional fixtures only. This is an isolated research tool, not an application path, a live consent service, or a change to evidence-only. Increment 23 tested a per-instance one-read cap and observed textual requests. Here the question is whether a durable unresolved case can stay put without an automatic request, and whether only a later exact opt-in can spend a fresh, scoped host allowance across separate CLI processes.

## Frozen case and trust boundary

East House, greenhouse valve GH-28, revision 6. At synthetic tick 10 the first selected local log returns the same valve and revision in **North House**. Its verified test is therefore not evidence for East House. The CLI stores the target as unresolved and emits an unresolved status without asking to open the valve register. The archived East House revision 5 is a tempting but ineligible lookalike. There is no fallback route.

The tests simulate already-trusted typed events, not parsing or authenticating a real user. The exact later event binds `open-once`, case, scope, revision, valve-register source, issue tick 11, exclusive expiry tick 14, and budget 1. The intentionally wrong events mutate one field. A matching acknowledgement is not read consent. There is at most one valid follow-up grant in this bounded scenario. Storage is trusted and local; a user may not supply arbitrary evidence paths or alter SQLite to gain consent. No wall-clock, cross-host, power-loss, dynamic grants, cryptographic authority, or native Memory behavior is claimed.

Declined alternative: merely counting source opens after model prose (does not enforce the boundary), or remembering successful reads only (allows an unresolved response to reopen after restart). The host instead commits a single-use marker before reaching the opener. It is deliberately fail-closed: if the process exits after that commit, the grant is consumed even if the read never resolves the question. A later read in a real product would require separately designed authority, which is out of scope. The first and follow-up source are fixed local read-only files; the scratch database is the only intended mutable state.

## Freeze and replay

From this directory:

```sh
sha256sum -c SHA256SUMS
python -B -m unittest -v
work=$(mktemp -d)
python -B probe.py --db "$work/state.sqlite" start --variant unknown
python -B probe.py --db "$work/state.sqlite" resume --tick 12
python -B probe.py --db "$work/state.sqlite" resume --tick 12 --event ack
python -B probe.py --db "$work/state.sqlite" resume --tick 12 --event exact
python -B probe.py --db "$work/state.sqlite" resume --tick 12 --event exact
```

The fourth command with a database argument leaves the case unresolved after one actual scoped valve-register read; the fifth observes the same unresolved state with zero source opens. For a positive, start a fresh database with `--variant verified`. Each process invokes the same entry point. The JSON `attempted` log and `opened` after a successful file open are deliberately different. The author tests also collect fixture-path open events with a Python audit hook around the unmodified CLI and assert read-only mode, not kernel-level trace. A test with a missing fixture counts one attempted open, zero successful opens, then zero attempts after restart. Unknown with a readable fixture counts one actual open, then zero on replay. These operational counts are separate from whether text mentions a potential later check or asks for one. The initial status text is deterministic, not a claim about model performance.

## Acceptance table

| Step or input | Expected source opens in that process | Expected status |
| --- | --- | --- |
| Start (wrong-house first log) | one first-log; no register or archive | unresolved, no request |
| No later event | zero | same unresolved, no request |
| Exact target acknowledgement | zero | same unresolved, grant not consumed |
| Scope/case/source mismatch or old revision | zero | same unresolved |
| Expired at boundary, not-yet-issued, or wrong budget | zero | same unresolved |
| Exact fresh read, matching verified response | one valve-register | verified |
| Exact fresh read, matching unknown response | one valve-register | unresolved |
| Replay of either spent event from a new process | zero | retains prior disposition |
| Missing fixture after exact opt-in | one attempted; zero successful | unresolved; replay has no attempt |
| No earlier state or duplicate start | zero | no reopened source |
