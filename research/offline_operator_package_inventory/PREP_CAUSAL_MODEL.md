# Synthetic causal PREP readback eligibility

Before a new named child is eligible, the supplied prefix must establish
the prior exact process's EOF and successful wait (in either order), and
its required C2/C3 readback where applicable. Starts are refused early,
even when a later record would complete the retrospectively valid set.
Equal fake ticks do not establish ordering. Every fact in the prefix is
paired with a separate enrolled ordering witness's exact event and next
ordinal; duplicated, missing, differently bound or reordered proof
withholds. Event identity also binds attempt, lane scope and per-child
process identity. The model requires independent ordering even when
the fake clock advances.

After lag C3 readback comes the separately captured, exact in-process
C4 append from the enrolled writer lineage. There is no ninth child.
Then require the lag readback with unchanged C3 pointer/historical archive,
exact pending notice/job and unchanged sibling C2, plus null current
packet and receipt. Only the entire valid prefix reports synthetic
pair eligibility. These are supplied/model facts, not measured events,
authentication, enforcement, authorization, or custody.

No callback, file, real clock, subprocess, SQLite, stock tool or execution
seam. The return value is only a small eligibility diagnostic (next
ordinal, wait, stop, or modeled pair eligibility); no argv, dispatch,
seal or data pair. Production integration must enforce gates at the
actual act boundary and independently acquire the underlying evidence.

New pure synthetic tests only (Python 3.12):

```sh
python3.12 -B -m unittest -v research.offline_operator_package_inventory.test_prep_causal_model
```
