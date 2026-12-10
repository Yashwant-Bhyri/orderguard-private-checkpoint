# Synthetic offline reopen boundary: exact sequence and writer head

Exact base `6d0b72c02a1a2294786924119fbf4eb975e3789d`. [P4 route](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7601048434) · [P3 reservation](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7601465576). This disposable job-state prototype is not a display rerun, native integration, production policy, automatic action, or authorization.

| Author case | Observed standalone state CLI |
|---|---|
| Actually enrolled pending C1, presented twice after a completed C2 | Historical/pending both times; no reopen or new job. |
| Exact enrolled C2 sequence and head A | Duplicate completed; no new work or ACK, even though the stock notice is pending. |
| Same C2 sequence, different unverified head B | Withheld unverified, not duplicate. The offered ID is well-formed for that alternative head but not present in trusted inventory. Zero changes. |
| Genuinely aligned newer C3, then its exact repeat | First creates a pending entry for the same review ID (one reopen, no second job). Exact repeat is duplicate pending and leaves the entry byte-identical. |

The fictional fern cabinet has one required humidity record. A fresh scoped stock read returned the real C3 proof; the declared dependency is a different exact occurrence and source digest from the immutable C2 completion. The read-only inventory confirms the chosen notice ID, state, scope and exact writer cut. Exact C1 and C2 are independently setup-enrolled and still pending; accepting/rejecting a job transition does not acknowledge any inbox notice. The C2 completion was frozen from the actual stock C2 read before advancing C3. The sibling completion remained byte-exact and never had a pending row. Read verification and the local job transaction are sequential and **not** an atomic cross-store check.

## Reproduce / review

From the assembled checkout with MCP-enabled Python (no service, network or model is needed):

```sh
python -B -m research.p3_review_job_state.verify > /tmp/review-job-replay.json
```

The author fixture seeds only fictional sources, publications, stock notices, and a standalone SQLite completion/sibling. It does not issue ACKs, even at setup. The runner invokes the actual state module in a fresh audited process for every presentation; status and a second fresh `read-jobs` are captured separately from the stock inbox CLI. The actor commands have this form:

```sh
python -B -m research.p3_review_job_state.state read-jobs \
  --jobs JOBS.sqlite --pin-sha256 EXACT_PIN_SHA
python -B -m research.p3_review_job_state.state present \
  --jobs JOBS.sqlite --pin HOST.json --pin-sha256 EXACT_PIN_SHA \
  --layout LAYOUT.json --subscription SUBSCRIPTION.json --inbox INBOX.sqlite \
  --tenant TENANT --book BOOK --generation GENERATION --review ROOT --job-id JOB \
  --notice-id EXACT_ID --sequence SEQ --writer-head EXACT_HEAD
```

`verify.py` documents the manifest fields and seeds the **disposable** state through `state.initialize`, using the exact C2 packet and a separate fictional sibling receipt. P4's non-author `applicability_eval` should use that entry-point contract but construct an independent synthetic scope, declared dependency, exact receipts, cut oracle, and wrong-head ID; do not reuse the author's fixture or expectations. Capture before/after jobs and inventory as separate reads, and check the unauthorized alternative head does not get a duplicate verdict. Treat setup mutations separately from observer behavior.

[Author capture](capture.json) separately records six actual transition outputs, their state readbacks and audits, and before/after stock notice inventory. Two author reconstructions matched exact cuts, verdicts, receipts, audit counts and one-reopen behavior. Fresh directories can change exact notice IDs because the layout binds file identities; each run checks them exactly against its own fixture. Five no-op presentations leave job-state bytes and metadata intact. Exactly one explicitly allowed writable SQLite connection was observed, solely to the disposable job store; five stock inventory calls and two stock current checks in the audited transitions use read-only connections. The case with forged head B reads neither stock nor local jobs. Memory/inbox bytes, inode, mode and mtime and the exact pending inventory stay unchanged. Guards disallow ACK, recorder, publish, transport, or observer filesystem writes outside the disposable transition. No claim about production, concurrent/durable delivery, permission, publisher/catalog identity or model consumption.
