# Lost ACK after a clean restart: count actual mock effects, not just returned decisions

**Seven passing safe controls and one intentionally failing policy reproduced.** For each case the seed process durably recorded the exact command, made a local synthetic request, received no usable ACK, and exited normally. A different OS process then recovered from SQLite. The simulated receiver was a separate local subprocess with **a different SQLite file**. Read-only queries of caller attempts and receiver calls/effects supplied the independent count oracle. The expected matrix was hashed before implementation; same author for labels and reference, no external reviewer implied.

|After a lost ACK in book A|Receiver submissions / applied mock effects|Disposition|
|---|---|---|
|No durable idempotency contract|1 / 1|Hold A; no second submission.|
|Same scoped command, pinned strong receiver implementation/identity, same contract, prior binding still points to exact effect|2 / 1|The second submission returned the already-applied effect; no additional economic effect. A lookup alone already witnesses the effect in this controlled mock; a production implementation may not need or want to resubmit.|
|Changed quantity or new client key masquerading as the old intent|1 / 1 per case|Block before dispatch.|
|Swapped receiver store identity or missing dedup row despite prior effect|1 / 1 per case|Keep A unresolved; no second submission.|
|Separately enrolled, disjoint book-B request despite unresolved A|2 / 2|One effect per distinct request. A remains unresolved.|
|**Deliberately unsafe comparator:** blind retry on weak receiver|**2 / 2 on the same request**|Duplicate effect reproduced. Never treat the local attempt count or an in-memory latch as proof of remote idempotence.|

**Raw evidence:** examples/{weak,strong,unsafe}/ each contains caller.db and receiver.db, seed/recovery PIDs, and independently exported tables. To inspect without installing anything: open independent-tables.json, or query either file in SQLite read-only mode. These three supplemental snapshots preserve actual process IDs and are intentionally not byte-identical across runs. Full eight-case summary: results.json (two runs byte-identical). Both caller and fake receiver use standard-library Python only; no sockets or providers.

**Scope:** paper effect = one inserted row, not a financial order. The stored fixture contract binds service-code hash, stable synthetic DB identity, contract version and declared mode. The strong mock transaction atomically binds the stable request key and full request digest to its one effect; a read-only inspection independently checks the referenced effect body/key. This is a controlled same-host assumption, **not authenticated negotiation with an actual venue or a guarantee against a malicious receiver or time-of-check race**. Recovery and submission are sequential. Neither simultaneous workers, partial fsync, power loss at commit, source corrections, general reservation release nor real money were tested. “Ack lost” is deliberately simulated by returning only an unknown marker *after* SQLite commits, not an induced network failure. The new independent book was enrolled before A ran; changing A's key does not make it a new request. No existing product code or earlier 16-case results were changed.

Reproduce from this directory:
```sh
shasum -a 256 -c EXPECTED.sha256
python3 -B verify.py | cmp - results.json
shasum -a 256 -c EVIDENCE.sha256
```
