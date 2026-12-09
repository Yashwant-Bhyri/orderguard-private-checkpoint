# W1-EVID-CUT-01: a small replay candidate, not a memory system

**Question.** If an amendment changes only a date, can an operator reopen (a) the original bytes behind the untouched amount, (b) what the system had accepted at a particular commit, and (c) the exact bytes that crossed a named local output boundary? If somebody says the report was delivered, what evidence distinguishes that from a send attempt?

This is **candidate B**, isolated synthetic development, one SQLite database and a Python-standard-library CLI. This is not the legacy comparator, an independent evaluator, a release gate, a backtest or a trading capability. It does not modify OrderGuard's existing read/order path. No network, provider, credential, service, or GPU is required. Use a temporary database, not a product database.

## Running it

From the worktree root, run `python3 -B research/memory_architecture/w1_proof_receipt/candidate.py PATH/temporary.sqlite [--trust-json PATH/synthetic-trust.json]`. Each stdin line is one JSON request; each stdout line is exactly one JSON response, either `{"ok":true,"result":{…}}` or `{"ok":false,"error":"…"}`. Ordinary rejected requests do not terminate the process and do not allocate commits. Reopen the same path to replay; use the same key fixture to verify additional ACKs. Already accepted ACK events remain available when the file reopens. Trust keys are never loaded from event input.

All requests require `op` and strict `scope={"tenant":"T","book":"A","role":"owner"}`; no wildcards. IDs, including revisions, are exact nonblank strings. Times and cuts are integers; point comparisons are inclusive. Byte fields are canonical base64; source bodies must be UTF-8, packet bodies may be arbitrary bytes. Digest is lowercase SHA-256 hex. Extra/unknown request arguments are rejected, not silently ignored.

| Operation | Required addition to envelope | Evidence / response |
|---|---|---|
| `source` | `occ,revision,published,observed,body_b64` | Immutable scoped occurrence + revision → `commit,source_digest`. Identical bytes do not merge occurrences, positions, books, or roles. |
| `raw` | `occ,revision,cut` | Exact raw bytes with scope, provenance, source commit and separate published/observed times; error if not available by cut. |
| `put` | `entity,field,occ,revision,start,end,value_b64,effective` | Accept one field from precisely that source occurrence, revision and half-open UTF-8 **byte** span. Bounds, exact bytes, and UTF-8 alignment must match. Returns `commit`. |
| `read` | `entity,fields,valid_at,cut` | `cells[field]` gives copied bytes + original scope-relative occurrence/revision/range + source digest/times/source commit + field acceptance commit/effective time. Scope and reducer version also returned for the read. Missing **any** requested field returns error, never partial success or a claim of absence. |
| `origin` | `entity,field,commit` | Single field leaf at this exact acceptance commit (not a source ID or an as-of read). Optional `occ,revision,start,end,source_digest,value_b64` must each match. No fallback to a similar span. |
| `capture` | `packet,boundary,recipient,cut,body_b64` | Passes opaque bytes through this experiment's in-process mock presentation sink, archives the accepted bytes plus the declared input cut and immutable boundary/recipient; returns `commit,digest`. Named boundaries: `owner_output` and `model_request`. Capture is not delivery. |
| `packet` | `packet` | Returns exact bytes and ordering, scope, recipient, named boundary, pinned evidence cut, capture commit and digest. Optional `boundary,recipient,digest` assertions reject mismatches. No rerender or current lookup. |
| `send` | `packet,attempt` | Records the simulated send attempt separately; `sent_unconfirmed`, not a receiver receipt. An attempt ID cannot be reused within a scope. |
| `ack` | `packet,attempt,recipient,digest,mac` | Correlate to captured content and existing send, authenticate independent receiver fixture, then record `delivery_confirmed`. Invalid MAC, wrong recipient, attempt, packet, digest or scope cannot upgrade the result. Duplicate ACK is rejected. |
| `status` | `packet,attempt` | Scoped status for that attempt only, including send/ACK commits, digest and recipient. No ACK ⇒ `sent_unconfirmed`; `human_read:null` always means unknown, not false. With no attempt supplied, `captured_only` is returned **only if there has been no send for that packet**; otherwise explicitly requests an attempt ID. Unknown/wrong attempts error. |

Every accepted mutation has a unique transaction sequence from the single database. With current step-function semantics (effective from a given instant, no end), each requested field independently selects greatest `(effective, commit)` among accepted leaves with `effective≤valid_at` and `commit≤cut`. **Published/observed** are not substitutes for commit. Merely arriving as a raw document changes no accepted field. Corrections to different fields do not replace prior evidence. Cut 0 denotes an empty DB; future/negative cuts fail closed. Commits are per-operation, not batched across multiple accepted fields. Reads require an exact cut; an earlier `read` and the exact archived `packet` are different kinds of evidence.

**Receiver agreement.** The optional trust file is a list of `{"scope":{…},"recipient":"mock-receiver","key_hex":"…"}` rows. Use dedicated synthetic ≥16-byte keys only; no production credentials. Sign compact ASCII JSON of `["og-ack-v1",tenant,book,role,packet,attempt,recipient,digest]` with HMAC-SHA256; use Python `json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode()`. Send lowercase MAC hex. The pinned key models an authenticated mock endpoint's ACK; it is **not** a browser read receipt, human acknowledgement or proof of model attention. Two attempts with equal bytes still need two separately correlated receipts.

## Reproducing a small semantic check

The snippet exercises both old/new reads and a restart with a new process per request. No key file is necessary. Run from the worktree root with Python 3; for real independent scoring use the assessor's separately frozen oracle, not this snippet.

```python
import base64, json, os, subprocess, sys, tempfile
C = "research/memory_architecture/w1_proof_receipt/candidate.py"
scope = {"tenant":"demo","book":"one","role":"review"}
b64 = lambda b: base64.b64encode(b).decode("ascii")
with tempfile.TemporaryDirectory() as tmp:
    db = os.path.join(tmp,"witness.db")
    def call(op, **kw):
        q = json.dumps(dict(op=op,scope=scope,**kw)) + "\n"
        out = subprocess.check_output([sys.executable,"-B",C,db],input=q,text=True)
        result = json.loads(out)
        assert result["ok"], result
        return result["result"]
    for occ, body in [("source","K=9 D=2"),("amend","D=4")]:
        call("source",occ=occ,revision="1",published=2,observed=3,body_b64=b64(body.encode()))
    def put(field,occ,start,lit):
        return call("put",entity="item",field=field,occ=occ,revision="1",
                    start=start,end=start+1,value_b64=b64(lit),effective=1)["commit"]
    put("amount","source",2,b"9")
    old = put("day","source",6,b"2")
    body = b"amount=9\r\nday=2\n"
    call("capture",packet="sentinel",boundary="owner_output",recipient="mock",
         cut=old,body_b64=b64(body))
    new = put("day","amend",2,b"4")
    for cut, expected in [(old,"source"),(new,"amend")]:
        cells = call("read",entity="item",fields=["amount","day"],valid_at=1,cut=cut)["cells"]
        assert cells["amount"]["occ"] == "source" and cells["day"]["occ"] == expected
    assert call("packet",packet="sentinel")["body_b64"] == b64(body)
    assert call("send",packet="sentinel",attempt="a")["status"] == "sent_unconfirmed"
    assert call("status",packet="sentinel",attempt="a")["human_read"] is None
```

## Engineering checkpoint & losing conditions

Initial developer smoke passed ordinary one-field writes/reads, but **two intentional developer probes failed**: an unrecognised occurrence assertion on an origin read was silently ignored; asking for no attempt after a send mislabeled it as capture only. Revision pinned optional origin/boundary qualifiers, closed unknown arguments, and required a specific attempt once a send exists. Added a raw-at-cut read to make arrival before extraction observable. On Python 3.9.6, the revised candidate passed **35 fresh-process developer CLI requests** covering date-only correction, old/new cuts, duplicate quoted bytes/book IDs, rejected field/scope/commit and capture mutations, packet byte equality across reopen, invalid/wrong/replayed ACK and separated retries. This is **development evidence**, not a holdout score; candidate source SHA-256: `5969aa97a940084a41c8d80a9a9a86cd39ff28695cec6aa90d99efe59d1d975e`.

A wrong scoped leaf, old cut that changes after a later write, packet that rerenders, or forged/unlinked ACK that upgrades delivery is a reason to reject the candidate. No conclusion about passing W1, scale or product readiness.

**Important limits for interpretation:**

* The caller is a trusted synthetic fixture producer: it selects source identity/role, field meaning and valid time. Substring equality does not prove the statement is true, authorised or actually about that field. Scope filters prevent accidental joins, **not** unauthorized access by a caller who can choose a different scope. No authZ or role policy is implemented.
* One DB, one reducer, no distributed snapshots, bitemporal interval ends, retractions/conflicts, typed money/units, derived values, grouped multi-field filing, freshness/completeness proof, schema evolution, or index invalidation. No throughput or capacity measurements. `read` cannot prove a negative; no field or missing coverage fails closed.
* The only observed presentation seam is a **local in-process synthetic byte sink**, not an actual user interface, model host, broker or exchange. The caller supplies the cut and payload; no real selection/template/permission evidence or model-provider compaction trace. **Do not infer** delivery, human reading, or actual model context from a packet capture. A successful ACK is scoped authentication in a single synthetic trust domain, not a real transport or device attestation.
* Append-only through this CLI, **not** tamper-proof against direct database edits, rollback of DB files, administrative misuse, key reuse, or multiple ledger instances sharing identical IDs/receiver keys. No external integrity anchor, rotation, network replay management, encryption or backup guarantees. Synthetic local CPU only.
