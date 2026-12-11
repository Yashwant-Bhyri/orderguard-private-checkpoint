# Synthetic operation + writer/readback phase diagnostic

Extends the [inert operation model](PREP_OPERATION_MODEL.md) without
modifying it or extending its authority. A phase pass requires its
complete result from the same supplied input batch. Independently fixed
phase expectations bind the **full** supplied contiguous writer prefix
and the publication pointer to both cases' checked C1/C2/C3 writer
heads from the linked operation receipts; each later sampled prefix
must extend its own earlier exact prefix. The exact C4 head and
intervening rows come from the independent phase oracle, not the packet
being checked. This model compares precomputed identities and link
structure; it does not authenticate or validate any actual stock DB.

The five phase captures are healthy C2, healthy C3, lag C2, lag C3, and
lag C4. Each C2/C3 requires RESOLVED plus exact current packet and receipt
identities. The C4 must extend its exact C3 ancestor, leave the C3
publication pointer and historical archive unchanged, retain the exact
pending C3 notice/job and unchanged sibling C2 completion, and report
PUBLICATION_LAG with null current packet and receipt. Its readback is
later than C3 in the same synthetic clock domain. Earlier phase capture
must occur after the named child's wait + EOF and before the next child
reported start. These are typed fake ticks and snapshot facts, not
evidence of enforcement, observed local C4 append, or elapsed time.

Returns a diagnostic (disposition, count of confirmed phase entries,
operation status) only. Wrong, missing or extra proof produces no
success, even if all five expected phases preceded an extra observation.
No plan, data payload, final inventory, seal, custody, command or launch
authority is returned. No host, stock, SQLite, process, callback or
actual clock is used.

Run the new pure tests (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_phase_model
```
