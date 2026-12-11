# Independent logical fixture expectations

This expected-side reducer freezes the two fictional gauge books from the
[source-only P1 handback](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7635531723).
Its historical schema reference is
[`b5d13b3a` fixture](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/p4_continuous_delivery_independent/fixture.py#L42-L81)
and the [canonical event and packet rules](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/blob/b5d13b3a52f78b4233ff9dbf0c206af14af7f06f/research/decision_memory_routes/routes.py#L141-L164).
No stock code, historical forecast output, SQLite, host paths or runtime
capture is imported or consulted to calculate an expected head.

For each book, fold eight ordered raw UTF-8 events from the zero head. The
scope in the head preimage is the canonical JSON **string**, not an object.
There are separate effective and commit clocks: tick 507 is in the packet,
not the event head. Each phase has a flow event and a decision dependent on
that exact scoped flow event; each correction supersedes the same claim's
previous phase. The prefix head hashes all body bytes, not just shown text.
Each cut supplies the full synthetic logical packet bytes and two separate
digests: over canonical bytes **without** the receipt field, and over the
exact complete canonical packet. Neither is a host transport digest.

Both books carry logical C1/C2/C3/C4 vectors for discrimination. The
historical healthy fixture materializes only C1-C3; its C4 vector here is
hypothetical. The historical lag fixture's C4 is unpublished; its C4 vector
is not a current receipt or acceptance signal, and the retained C3 can
only be compared in its own exact context. The expected logical pins do
not imply publication, device/inode or layout, job/notice, actual sibling
invariance, cleanup, provenance, protected reopen, PREP or RUN. An
independently approved observer would have to supply those separate facts.
Retaining the historical forecast file as a legal custody member does not
make its output an independent oracle.

Run the focused author tests only:

```sh
python3 -B -m unittest -v research.offline_operator_package_inventory.test_logical_fixture_oracle
```
