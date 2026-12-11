# Pure v3 plan construction; preparation only

Source base `15dbad49a31a1818f0dd50270926aa598c106f3f`. Scope:
[P1 admission review](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7623618376)
and [lead reservation](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7623752793).
This slice **does not materialize anything**. It has no CLI or OS-facing
fixture, DB, stock reader, sandbox, package, custody, source or launcher calls.

```python
from research.offline_operator_materializer.plan import Case, Role, Sealed, build_pair
healthy_plan_bytes, lag_plan_bytes = build_pair(healthy_case, lag_case)
```

`Sealed(raw, sha256)` holds bytes and the **independently authenticated
expected digest**, never a hash chosen from a candidate after delivery.
`Role(path, blob)` names a fixture-relative final location and its sealed
file bytes. `Case(root, plan_path, run_id, roles, wires, observed, census)`
represents a single externally bound case. Outputs are only two exact
canonical UTF-8 JSON byte strings, no LF, at most 32,768 bytes each. Exception
`Refused` means neither should be used. The future custodian writes and
authenticates the detached plan digests and final files **outside both
inventoried roots**, through a separately approved operation. No v1
two-arm input, third foreign stock plan, operator display, or scratch fields
are returned.

## Input contract

- `root` and `plan_path` are separately furnished absolute canonical path
  spellings. The future host has to establish their physical identities,
  temporary-root policy, source/role containment and separation; this module
  checks lexical separation and non-overlap of all supplied physical census
  identities. The two run IDs, scoped jobs and notice IDs are distinct and
  separately bound in their views/roles. The trusted custodian, not the
  function, establishes global novelty and authorizes the location.
- `roles` has exactly `pickup`, `system_one`, `recipient`, `layout`,
  `frontier`, `pointer`, `memory_enrollment` and `subscription`. Raw JSON
  is compact and canonical, without LF. The pickup, layout, source, job,
  subscription, inbox and attested C3 files must agree in one producer
  subtree, and both consumer enrollments are outside it. The one-book
  layout's own root, enrolled writer and lock identities are cross-checked
  against the supplied final census and the source observation's exact
  writer/job/inbox digests.
- `census` seals the final existing `helpers.info` shape supplied by the
  future host: a map from every fixture-relative name, including `.` and
  `home`, to `[device, inode, mode, mtime_ns, uid, gid, nlink, sha256_or_null]`.
  Every claimed parent is present. Directories have null content digests;
  regular files are unaliased; nonregular or unbound material is rejected.
  Exact role file pins, writer/inbox/job digests and layout role identities
  must match. WAL and SHM names and exact copies of the three oracle frames
  are not allowed inside these censuses. A copied/replaced census is not
  approved by merely computing a new digest. Trust in completeness and
  observed filesystem facts is an external precondition.
- `observed` is the independently pinned canonical map with schema
  `og.offline-operator.prep-source-observation/v1`. Exact fields after
  `schema`: `root scope shard layout_sha256 effective_tick writer_path
  file_digests journal_mode_rows prefix retained_c3_pointer_sha256
  job_binding pending_row notice historical_receipt current_receipt
  source_text stock_read`. `file_digests` binds actual observed
  `writer`, `jobs` and `inbox` file bytes. `journal_mode_rows` is the
  actual scoped query result in the future observer, exactly
  `[["delete"]]`, not a disposition flag. Independently captured
  `prefix` rows supply `seq previous_head intent_sha256 head`; head
  algebra is recomputed on those observed intents. This is **not** checking
  the actual DB rows or rederiving their full intents. `job_binding`
  contains `job_id sibling_id completed_receipt_sha256`; `pending_row`
  is `[notice_id, committed_seq, head_sha256, evidence_receipt_sha256]`.
  The enrolled subscription yields the expected pending C3 notice.
- `wire` oracles are carried in `wires` as exactly three `Sealed`
  objects: `pickup` (one final LF), `system_one` and raw recipient
  `display` (no LF). Pins are supplied before calling the function, not
  taken from eventual runtime outputs. The prepared healthy frames carry
  the exact history-marked C2 receipt and exact complete C3 proof and
  changed occurrence; all four original UTF-8 sources are cross-checked
  against the two receipts. Lag frames contain the own pending binding
  and unavailable status only; they do not reuse history. Authoritative
  fields or a launcher public card cannot substitute an expected raw child
  result. The three resulting plan pins match these exact reviewed frames.

Healthy requires observed stock `RESOLVED`, exact C3 at sequence 6.
Lag requires observed `PUBLICATION_LAG` with null packet, exact writer C4 at
sequence 8 and C3 (sequence 6) in that scoped prefix. Compare **each case's
own** pending/attested C3 and raw published C3 pointer; two cases do not
share a layout or pointer pin. Archived C2 is sequence 4 in both separate
fixtures. A writer advance with new wording or identical visible wording
cannot be used as current proof for the earlier pending job. The actual
v3 lineage witness will still check the current writer head/tick/pointer
**after the witness and before pickup**, and has not been run here.

## Inert verification

```sh
/usr/bin/sandbox-exec -p '(version 1) (allow default) (deny network*)' \
  python -B -m unittest -v research.offline_operator_materializer.test_inert
```

These tests use only invented in-memory JSON, fake physical metadata, fake
observation rows and impossible fixture paths. They check exact output,
canonical size and framing, and fail-closed rejection of old plan shapes,
a wrong role or census pin, stale/unsafe journal observations, incorrect
C3 ancestor/pointer/pending scope, fallback, and role/case aliasing. No
observed fake value is a real host statement. Preparation, actual source
observation/materialization, custody, private review and RUN each retain
their independent boundaries. No native approval, source or job writes,
cold start, live data, operator authority or deployment is implied.
