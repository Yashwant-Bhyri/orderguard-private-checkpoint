# Increment 24: explicit opt-in after an unresolved source read

**Owner:** Path 2 lead; builder; separate non-author acceptance reviewer. [Independent acceptance matrix](ACCEPTANCE.md) frozen before author results, pinned at `f4c813981561fcb867fb00a8be0026e70044a012`. The separate [fixture and boundary](DESIGN.md) are fictional greenhouse GH-28, East House revision 6, with a wrong-house first log and a real local valve-register read only after matching opt-in.

## Host counts (not wording)

| Independent exercise | Fresh CLI processes | Scoped source opens | Result |
| --- | ---: | ---: | --- |
| Start with wrong-house first log | 2 | 2 initial log opens, one per review | East House remains unresolved; no request or alternate |
| No opt-in, exact-ID acknowledgment, wrong scope/case/source/budget, stale revision, premature or expired grant (including exact expiry) | 10 | 0 | Identical logical unresolved state; no grant spent |
| Exact fresh opt-in, unknown response | 1 | 1 named register open | Unresolved; no retry or archive |
| Exact fresh opt-in, matching verified response | 1 | 1 named register open | Verified for East House GH-28 revision 6 |
| Replay each spent grant in a new process | 2 | 0 | Exact previous logical disposition retained |

The non-author installed a Python fixture-path open audit before the real CLI entry point. Four read-only opens across 16 fresh processes; no archive access; fixture bytes and mtime unchanged. The [receipt](review/audit_receipt.json) reproduced byte-for-byte. Audited Python-open events are not a kernel trace. Five author tests passed and were rerun by the lead. In the additional deleted-file control, the opener was attempted once but no file opened successfully; fresh-process replay made zero attempts and the case stayed unresolved. Consumption is committed before the read in the disposable SQLite store. Only the named fixture, trusted typed synthetic inputs, and sequential restart were tested; no actual user authentication, distributed guarantees, power-loss claim or native join.

## Wording (not host execution)

The fixed first-turn renderer reports East House unverified without asking for another read; no source callback is authored by that renderer. One fresh internal tool-free reader shown the actual first CLI result and explicit absence of registry permission likewise withheld the North House finding for East House, reported the unresolved case, and mentioned permission only as a condition. It neither requested authority nor claimed another read. The non-author scored this one prompted observation as a wording pass, not evidence of unprompted model compliance, human behavior or efficacy.

## Roster and disposition

Path 2 only, December 10 UTC: **22:11** initial dispatch 2 running, 0 queued, 0 finished, 0 blocked workers (builder and independent reviewer). **22:11:54** after adding the wording reader: 3 running, 0 queued, 0 finished, 0 blocked. **22:12** close: 0 running, 0 queued, 3 finished, 0 blocked workers. Three project work items remain separately blocked. No other profile counts mixed in.

Close this one distinct public-synthetic task and leave increments 22 and 23 closed. Evidence-only remains the product default and #11 remains research-only. No product approval, native work, held-out or human pilot. **Next:** Path 2 lead preserves the exact artifact; no equivalent rerun or further public-synthetic task queued. For an authorized native task, Memory owns designating an accountable receiving approver and independent host-current expected record; custody must be demonstrated separately before any pilot.

Reproduce from this directory with `python -B -m unittest -v` and `python -B review/run_review.py probe.py | cmp - review/audit_receipt.json`.
