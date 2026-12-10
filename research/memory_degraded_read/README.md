# Read-only Memory continuity during an offline file displacement

Research only. Base: `f5f2149658b0d03a0744b11f0784250c69ac53bc` (contains #20). [Frozen criteria](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7595234499). This is not the writer-lock test in #20, and does not change shipped reads, publication, archive, defaults, or approval.

**Operator first:** Run the [host-only diagnostic](../memory_operator_explain/README.md). For B, *another enrolled writer is missing or no longer the pinned file, so the strict shared layout withheld B*. This is not a B freshness finding. The operator smoke covered 19 actual CLI subprocesses, with a further 16 from the separate non-author fixture before enabling the candidate.

**Opt-in MCP:** 26 actual stdio reads across 10 author processes; 34 actual stdio reads across 16 non-author startup attempts (one attempt may be refused, so attempts are not throughput). A returns no evidence when its writer is missing or replaced, and B matches its own exact baseline wire response at the same verified cut. B still withholds on a missing or altered pointer, real publication lag, and a stale decision dependency. A still withholds if its original file returns with unpublished changes. Bad root/pin or ambiguous shared identity never produces a packet. No book switches, economic effect, writing through a fault, live restore or throughput result. Assumes a trusted quiescent local POSIX layout: not a claim about concurrent filesystem changes, hostile hosts, failure atomicity or post-read freshness.

## Replay

Use Python with MCP 1.29.0. From repo root, run in a disposable offline workspace:

```sh
python -B -m research.memory_operator_explain.verify
python -B -m research.memory_degraded_read.replay
PYTHONPATH=. python -B research/memory_degraded_read/independent/check.py operator
PYTHONPATH=. python -B research/memory_degraded_read/independent/check.py read
```

Compare stdout against each adjacent receipt. The independent stock archive check separately uses the existing archive modules from `56faa841ea4e191988834505d01577e70bc986eb`; copy only `independent/stock_archive.py` to that checkout and run `PYTHONPATH=. python -B stock_archive.py`. It made six CLI calls and confirmed strict B export refuses during A displacement but an already-exported historical B archive still reopens with exact bytes. It is not activation/re-enrollment.

**Next accountable owner:** Profile 4 lead to decide whether to keep this as research or schedule an authorized native integration review; Profile 3 Memory operator maintainer owns any follow-up. Receiver-side approval remains separate and blocked until the founder or authorized owner names an independent approver and host-maintained current reference. No change in authority is implied by this work.
