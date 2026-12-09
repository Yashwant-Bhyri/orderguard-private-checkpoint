# Should we retain a prospective paper correction as evidence?

**Current answer for the frozen 40-unit original: unsupported.** The source is enrolled to report originals; no authenticated correction for that frozen execution has been supplied. The 60-unit original is a *different order*, not its correction. The physical receipt, its exact enrolled native head and the existing signed record remained unchanged across this read-only run.

[Predeclared contract](CONTRACT.md) • [Pure reference predicate](oracle.py) • [Runnable specification and public input pins](diagnose.py) • [Observed specification diagnostics](spec_read.json)

**What the proposed filter would do.** Suppose a separately enrolled correction source proposes a change to a 40-unit original. The tiny design oracle exercises adjacent *absolute replacements* of 39 and then 38 units; these values are invented for the specification, not new native observations. The second transition must cite the exact accepted 39-unit revision, not merely the original order ID. A day-3 revision reporting an effect from day 0 cannot appear at a day-2 knowledge cut. Repeating the exact record is not another admission. If two legitimate proposals offer different replacements from the same predecessor, both are unresolved until an independently supported resolution, not “whichever arrived first.” The prior history is retained for old-cut reads. Do not net hypothetical quantities against cash or capacity or infer that the two-unit difference is working or cancelled.

**Scope of the executable check.** `Cut` describes a **hypothetically independently verified, complete** roster and history at K, not a substitute for verifying signatures, a correction grant, observation time or completeness in real life. An external authority must establish these independently of the claimant. Source generation/role, complete order material, execution identity, exact native head, digest and known-by time are separate inputs. Normalized digest conventions in this design are tagged internal reference values, not event hashes, file checksums, or a promised native correction wire format. No key is created or read, nothing is signed, no orders or events are appended, and no economic state is derived. The only externally established evidence in this packet is the prior captured original + independent original acceptance; the real source capability remains unavailable. `actual_accepted_corrections:null` means *not measured*, not “the world has zero corrections.”

Positive quantities, whole instrument units and the same whole-cent per-unit USD price are it for v1; zero/bust, price changes, partial lots, currency conversion and rounding disputes are unsupported, not zero or trade errors. We make no claim about behavior of a future mutating ingestion path, real locking, forks across unobserved shards, independent timestamp issuance, venue settlement, retries or production accounting. That requires an authorized actual writer and a different independent audit.

From the Mac checkout (no internet, models or installations):

```sh
d=research/order_engine/paper_correction_source_admission_spec_v1
sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
   .venv/bin/python -B "$d/diagnose.py" | cmp - "$d/spec_read.json"
```
