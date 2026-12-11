# Stock C3 evidence map: healthy and publication lag

P4 source-review handoff. [P1's boundary finding][p1]: a logical match does not
prove the protected publication pointer in either lane. This map compares the
[stock v3 revision][stock] with the [synthetic pair discriminator][model].
It is not a procedure to run either, a capture, an approval, or an installed
host/runtime pin.

| Evidence | Stock source and binding | Not established by that evidence |
| --- | --- | --- |
| Published pointer | The pinned layout resolves the shard's `publication.json` and verifies its exact enrollment against routed scope/producer ([registry][registry]). The file has exactly `schema` (`og.memory-native-tool.publication/v1`), `enrollment_sha256`, `committed_seq`, and `head_sha256`. The reader checks the enrollment and enrolled cut ([field check][pointer-shape]); its separate returned digest hashes the raw file bytes ([reader][pointer]). The publisher emits canonical bytes ([emitter][emitter]); parsing alone does not establish canonical producer bytes. | No standalone scope, effective tick, attested-frontier digest, protected object identity, freshness or authority in the pointer. |
| Attested C3 frontier | A separately pinned `og.review-job-pickup.frontier/v1` file, `host/attested-C3.json` in the historical fixture, carries `scope` (tenant/book/generation), `shard`, `layout_sha256`, `committed_seq`, `head_sha256`, and `effective_tick`. Pickup checks the detached raw-file pin and binds those fields to the exact pending cut and reviewed layout ([fixture][fixture-bind], [pickup][pickup]). | The detached pin is distinct from the pointer pin. This file is not a new current-read result, custody receipt or separate authorizer. |
| Writer versus publication | The lineage witness reports `writer_seq`, `writer_head`, `effective_tick`, `published_seq`, `published_head`, raw `pointer_sha256`, `verified_prefix`, `status`, `packet_present` and `receipt_sha256`. It checks that the published head belongs to the verified writer prefix ([lineage][lineage]). | A selected-lane read neither authenticates the two-lane handoff nor reopens protected objects after PREP-temp cleanup. Do not infer cross-store atomicity from the separate shard read. |
| v3 plan and exact lane | The detached plan hash covers the selected plan's `frontier_sha256`, `pointer_sha256`, `source` writer tuple/tick and `inventory_sha256`. The runner compares observed pointer and published cut to the plan and pending enrollment before pickup, in **both** status branches; it passes the separate frontier digest to pickup ([plan][plan], [runner][runner]). | The plan, matching census or a runner result does not supply independent pair provenance, custody, cleanup order or approval. The [four SQLite families][sqlite] require their separate legal member checks even if inventory bytes match. |

## Case mapping and hold rule

- **Healthy:** published pointer, attested pending frontier and verified writer
  all refer to that lane's C3; the selected stock read is `RESOLVED` and its
  receipt must match the enrolled C3 receipt. The healthy logical comparator's
  lack of a pointer field never waives this separate evidence.
- **Lag:** the writer has the enrolled C4 head, but the pointer and attested
  pending frontier still bind that lane's C3. The historical fixture explicitly
  preserves raw C3 pointer bytes across C4 and checks C3's archive separately
  ([lag fixture][fixture-lag]). The current read is `PUBLICATION_LAG` with no
  packet or current receipt. Retained C3 is history; C4 writer readback is
  ancestry evidence, not C4 publication. Neither may supply a current packet.
  The [lag logical comparison][lag-compare] checks the supplied retained
  pointer digest against its comparison context. Digest equality does not
  observe protected storage or establish that publication stayed unchanged.
  The [two-lane model][capture-compare] binds that digest to the matching
  synthetic capture, not to raw stock pointer bytes.
- **Projection:** compare validated meaning (scope, cut sequence, head, and
  the relationship to each lane's own enrollment and frontier) without
  equating raw digests across representations. The model uses `sequence` and
  `scope` inside its synthetic envelopes and a synthetic frontier digest in
  its synthetic pointer; the stock pointer does not contain those fields.
  Real pointer, real attestation and synthetic envelope hashes are distinct
  namespaces. Keep each stock asset's exact bytes/digest as its own evidence.

## What the protected observer still owes

For **each** separately enrolled lane, the designated custodian retains exact
stock pointer and attestation bytes and distinct case-bound object identities,
bound to its exact v3 plan, enrollment/layout, pending C3 cut, legal closed
member set, pair/attempt and custody window. A separate witness records the
two retentions, independent PREP-temp cleanup and two fresh protected reopens
in one ordered record. A non-author opener must identify the same retained
objects and recheck exact bytes/digests and stock semantics **after** cleanup,
from outside runner write and snapshot/restore authority. A digest alone,
acknowledgment, previously opened handle, logical match or selected-lane JSON
cannot fill a missing observation. Missing, wrong-cut, wrong-lane or mismatched
evidence in either lane holds both. These are acceptance criteria, not claims
that the actors, host, store, evidence, or access already exist.

**Handoff:** P4 owns the mapping and [host/custody decision][custody]. The
first physical prerequisite remains a nominated host/runner and distinct
protected custodian and destination, with exact approved scope and installed
closure. Any physical PREP, later RUN, browser qualification or foreign-child
proof remains separately gated. No such work was performed for this map.

[p1]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7637408677
[stock]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/commit/15dbad49a31a1818f0dd50270926aa598c106f3f
[model]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/efbe5cfeef2a51fbdaec0ccbde56c6e90b689ef6/research/offline_operator_package_inventory/prep_pointer_model.py#L45-L73
[registry]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/memory_book_shards/registry.py#L159-L174
[pointer]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/memory_native_tool/server.py#L61-L72
[emitter]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/memory_publication/publisher.py#L33-L35
[fixture-bind]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/p4_continuous_delivery_independent/fixture.py#L130-L147
[pickup]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/p3_review_job_pickup/read.py#L70-L92
[lineage]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/offline_operator_wire/lineage.py#L7-L36
[plan]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/offline_operator_wire/runner.py#L44-L64
[runner]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/offline_operator_wire/runner.py#L118-L145
[sqlite]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7635932132
[fixture-lag]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/p4_continuous_delivery_independent/fixture.py#L146-L160
[custody]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7635407681
[pointer-shape]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/15dbad49a31a1818f0dd50270926aa598c106f3f/research/memory_native_tool/server.py#L107-L116
[lag-compare]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/11d9d5e27e5f903eb0abdcb9ee775b3d59d1a102/research/offline_operator_package_inventory/fixture_manifest.py#L126-L131
[capture-compare]: https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/efbe5cfeef2a51fbdaec0ccbde56c6e90b689ef6/research/offline_operator_package_inventory/prep_pointer_model.py#L113-L118
