# One evidence-bound handback loop (development)

A System One handback that says "obtain a matching record" is not generally executable. This controller recognizes exactly an already enrolled inventory producer, its native rejection, the original authorized as-of request and an independently pinned registry with one missing posting. It performs **at most one read** of a fixed local fixture store. There is no model, network/provider, broker, messaging, release, arbitrary dispatch or file-search tool.

**Story.** The North archive could not report its 20 June count because one posting was missing. An exact match for its 17-folio loan → rerun the real existing IC1 verifier and checked-vs-advisory presenter → opening 140 + net 4 = **144 in this registry**. A same-number South slip is not a North loan; a repeated receipt adds no evidence. In both cases (and when the lookup returns nothing) no number is emitted. A blocked GPU asks for no archive record. An unrelated missing receiving-party fact is still a fact gap but outside this reader. Neither category consumes the archive read budget.

Run from this directory:
```sh
python3 -B loop.py --demo
python3 -B test_loop.py
```

An explicit per-request journal demonstrates stopping across process restarts:
```sh
work=$(mktemp -d)
python3 -B loop.py --reason inventory --paper-store missing --budget-db "$work/budget.sqlite"
python3 -B loop.py --reason inventory --paper-store enrolled --budget-db "$work/budget.sqlite"
```
The second command replays the prior unresolved result, **not** a new lookup. Changing the delivery behavior is not authorization for a second lookup. The alternate paper-store modes are controlled fault injections behind the identical exact query. Independent fixture source bytes and native verifier are under `../../inventory_coverage_dev/`; the existing handback compiler and factual presenter are outside this module and unmodified. Original inputs are never overwritten.

**Contract and boundaries.** Preserve full original request, scope/unit, effective and known-through dates, registry pin, expected row ID/revision/digest, original handback, before/after views, transition history and actual number of side lookups. Validate a recovered candidate only against the original receipt, never generate a new trust pin from it. Verifying the listed postings does not prove every upstream event actually made it into the registry. No quantity or suggestion confers authorization or certifies fulfillment. Returned evidence cannot widen the lookup or set the next task.

**Budget trust.** A trusted local SQLite journal reserves the request before looking; a second live reader sees either a sealed result or an uncertain reservation. If the first process dies in the middle, unconfirmed progress remains unknown and the read is not retried. Claims apply only to callers sharing this same intact journal; replacement, rollback or tampering with the journal, distributed deployment and crash-proof locking on remote/shared filesystems have not been qualified. The fixture store has no arbitrary path/query or external transport, and the demos intentionally do not enter a sandbox. A production system would require an authenticated enrollment, durable access-controlled journal, and real read-only upstream connector independently tested.

**Test evidence:** eight checks cover exact lookup and scope/cutoff, authentic but wrong/duplicate/missing inputs, changed handback and zero-calls on unsupported causes, parallel worker total budget, subprocess crash/restart, reproduction of operator CLI bytes. `observed.json` SHA-256 `af08f28a0c2bf82c1c755424380773890a29a12e91a5eb41f7479ffa23e491fd`. Seven obligation cases and keys were not read; there is no GPU or model result.
