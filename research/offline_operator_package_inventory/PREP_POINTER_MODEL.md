# Synthetic two-lane C3 pointer evidence

[P1's source finding](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7637408677)
separates logical comparison from physical publication evidence. A healthy
logical match carries no pointer field and is not a reason to skip its pointer
check. In lag, the logical expected writer is C4; the retained published
frontier remains C3. Neither lane gets credit if the other lacks protected C3
pointer evidence.

The additive discriminator recomputes the unchanged paired-cleanup/member
and logical comparisons against supplied synthetic inputs. The two C3
frontier/pointer envelopes are canonical, scope-specific **synthetic bytes,
not the stock pointer wire format**, derived from the fixture's independently
specified logical vector. A separately enrolled custodian captures the exact
case-bound frontier and pointer before modeled temp cleanup. The independent
order witness binds both pre-cleanup captures, that cleanup, and both
post-cleanup fresh observations by ordered event stamps in one window. These
must match the distinct case-specific retained objects and exact pinned
bytes. The lag logical observation's pointer digest must match that lane's
actual modeled archive pointer, not an unrelated matching digest.

This is evidence-shape discrimination only. It does not authenticate an actor
or ordering, parse a stock pointer, observe publication or SQLite, measure a
host or protected destination, open a file, or perform cleanup. It does not
alter the separate legal SQLite member policy. Physical two-lane protected
reopen and separate PREP/RUN decisions remain required. The only positive
return is a modeled diagnostic enum, never a launch credential or input.

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_pointer_model
```
