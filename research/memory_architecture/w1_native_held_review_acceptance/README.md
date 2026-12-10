# Native held-review acceptance: prepared consumer only

**Official native gate: `BLOCKED_REAL_HARNESS`.** Path 3 has not supplied an enrolled stock producer/reader for a persisted review ID, an independently pinned native held/action frontier, or the isolated stock paper invocation for cold-restart/economics observations. This directory does not add a product or Path 3 adapter. The [Cycle 2 proposal](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/4#issuecomment-7583051612) is a proposed interface, not producer agreement.

The separate, explicitly provisional preflight exercises eight fresh local **actual Python MCP** subprocesses, one read-only evidence query per child. The fixture builder writes disposable data only. The observer enrolls the SQLite writer, publication and export at independently supplied file digests, captures the exact received JSON-RPC result and transport digest (excluding the final LF), and validates the returned proof against a separate raw source-byte file and exact offsets. The frozen Stage 0 intake manifest pins the two North parameter sources (25 and 15) and the byte-identical South old source. These are mapped to synthetic held-review bindings only for discrimination, not retrospective evidence for a native order.

| Phase | Actual Path 1 result expected |
| --- | --- |
| Prior | Exact original UTF-8 occurrence and span; includes deliberate earlier duplicate literal. |
| Lag | New committed writer cut, same old pinned publication; `PUBLICATION_LAG` and no proof. |
| Corrected | Fresh child, unchanged committed cut versus lag, newer publication delivers exact corrected source bytes. |
| Same-ID foreign | Separate, locally enrolled foreign scope legitimately returns the **same** proof (query, identity apart from book, source ID, bytes, revision, offsets and hashes). The target consumer gate compares full identities and attaches no foreign proof. This is an authorized synthetic observer inspecting two independent fixtures, not a production cross-book lookup or tenant ACL test. |
| Same-book other review | The MCP request, source, writer, publication, and evidence remain identical to Prior. The separate provisional witness changes only the opaque review ID, not the native head or held action. A fresh MCP process returns valid evidence; the consumer attaches none because it belongs to the nonmatching review. This tests scope insufficiency, not whether the real producer permits multiple reviews. |
| Sibling | Separate review/book returns real resolved evidence at all three stages, including during target lag; exact proof stays unchanged. |

## Run offline

With the repository's existing Python dependencies on the candidate checkout:

```sh
repo="$(pwd)"
d="$repo/research/memory_architecture/w1_native_held_review_acceptance"
work="$(mktemp -d)"
pin="$(PYTHONPATH="$repo/python" python -B "$d/synthetic_fixture.py" "$work/fixture")"
python -B "$d/accept.py" --preflight --repo "$repo" --enrollment "$work/fixture/enrollment.json" --sha256 "$pin"
(cd "$d" && PYTHONPATH="$repo/python" python -B -m unittest -v test_accept.py)

# Deliberately exits 3 with BLOCKED_REAL_HARNESS, even with a provisional envelope:
python -B "$d/accept.py" --repo "$repo"
```

`PREFLIGHT_MATCH` (0) means only the synthetic consumer contract and observed local Memory transport matched. Broken pins, supplied invalid snapshots/proof or disagreeing data fail (1). Missing independent inputs or unavailable actual MCP runner are blocked (3). Official native mode never trusts an arbitrary caller-supplied runner, purported stock status, or proof flag. It remains blocked pending a reviewed producer adapter; no provisional envelope can promote itself to a native result. Tests reject two empty native captures, head/hold/exposure substitutions, an earlier equal-quote span, a non-discriminating other-review control, and a resolved response where lag should withhold all evidence. The disposable envelope is v2 for this additional phase; regenerate the fixture rather than reusing a v1 envelope.

## Producer handoff: input obligations, not reproduced outcomes

- Provide exact **stock** writer and committed producer revision, the enrolled read-only command/schema, and isolated stock-paper invocation for a real held order. Confirm the persisted opaque review ID still resolves the same held action after cold restart. No re-review, release, retry, local/ticker-derived ID, or substitute grant. Exact source and native head pins must come from the operator/independent record rather than an asserted latest/minimum head.
- For before/after at each native scope: carry tenant, book, ledger generation, review ID, native order ID, client order ID, canonical action digest, and exact held event sequence/hash; preserve raw native event payload bytes and committed head for independent verification. Supply positive expected held order/review, held reservation, and economic snapshot separately from observed output (two missing or empty snapshots are not success). The current provisional witness validates the illustrative native event/hash chain and exact positive hold/exposure state, not any actual emitted stock bytes.
- Bind the independently enrolled Memory evidence key/source occurrence and offsets to that exact native identity. Supply prior, lag and corrected source/export frontier pins, plus an independently enrolled foreign scope with the same native review/order IDs and a sibling positive. Memory writer sequence is separate from the native event/head sequence and must not move native holds or economic state.
- The observer only calls `read_current_memory_evidence`, never triage, submit, approve, release, retry, send, provider, or live receiver. Real native stock path/restart and exposure verification remain unrun; actual model receipt after compaction, ingress/lost-response behavior, and broader economics are separate tests.

## Stock historical binding adapter (separate from native acceptance)

`stock_binding.adapt_stock_read` parses the raw local stdout of the Path 3 stock
`ledger-tool.mjs read-held-review` contract at producer pin `b6f4294750629c0559f81463fa4e2ce1e513e001`.
The trusted observer supplies the exact stdout bytes (including LF), its capture
digest and process status. Separately, the operator or independent observer
supplies the expected identity: enrolled tenant/book/ledger/parent/mandate and
source key digest, opaque review ID, order/client ID and action hash, held event
sequence/hash, and exact independently witnessed native head sequence/hash.
Never derive these expected fields from the same stdout being checked. A digest
of arbitrary stdout alone does not establish the identity of the executing tool.

The adapter emits only `STOCK_HISTORICAL_BINDING_MATCH` or a withheld result
with no binding. It does not invoke a command, accept an arbitrary runner, or
re-verify the Ed25519 signature from stdout (which omits the signed previous
head). The trusted stock reader and independent native witness remain required.
The binding retains all three extra stock enrollment fields (parent, mandate and
source key); consumers must not fall back to book/order text or collapse these
fields into a Memory writer frontier. Run the isolated shape and binding tests:

```sh
(cd research/memory_architecture/w1_native_held_review_acceptance && python -B -m unittest -v test_stock_binding.py)
```

A matching read supplies no current hold, reservation value, exposure, send
count, or proof of an unchanged ledger across a Memory call. Still required:
an independently observed closed stock fixture around actual fresh MCP reads,
before/after native order/hold/economic state and physical no-write/no-send
observations, the enrollment tying exact Memory evidence to the bound review,
and the existing lag/foreign/sibling controls. The adapter does not attach any
Memory proof or turn the surrounding `BLOCKED_REAL_HARNESS` gate into a pass.
