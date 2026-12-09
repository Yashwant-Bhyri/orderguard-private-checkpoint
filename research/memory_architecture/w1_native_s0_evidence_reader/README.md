# S0: what the closed native paper fixture actually recorded

**Delivered:** an offline, read-only CLI for the two known native paper ledger exports. It compares the archived fixture call response, the hashed native order-creation event, and the current order row. It does not import a writer, call a service, connect to an exchange, grant authority, dispatch or reserve. This is a narrow S0 observation surface, not an admission engine or native v2 integration.

|Scope / client ID|Historical native evidence|Current native row on reopen|What does not follow|
|---|---|---|---|
|A / O1|Archived native call returned HELD, `step_up_required`, `ledgerEffect:false`. Linked native HELD event records 60,000 cents.|One order exists, now CANCELLED. The subsequent native revocation agrees with the current row. **0** cents are currently held.|The original action did not have zero reserved notional merely because `ledgerEffect` was false. The structured return is not signed proof of receipt or delivery.|
|B / O1|Archived native call returned FILLED, matched to its own 40,000-cent native paper creation event.|One separate paper FILLED row, no currently held rows. Same client ID, different scoped identity.|A paper fill is not an external economic effect or proof that a venue received an order.|

The rows record reference price 100. No trusted quote source/as-of/expiry tuple is represented, so freshness stays **NOT_REPRESENTED**. A missing snapshot is not “zero orders”: explicitly unprovided scope → null counts and incomplete result; missing declared file, bad digest, scope mismatch, unknown schema or contradictory rows → rejection. A missing *original capture* does not erase an independently recorded historical event. Do not synthesize a current permission or an original signed receipt from either. All absent native v2 fields have an explicit NOT_REPRESENTED status. This reader counts rows **at one cut**, not new effects since an earlier cut.

## Run

From this directory, Python 3 stdlib on macOS or Linux:

```sh
python3 -B reader.py --root frozen --manifest-sha256 51f3d252e6057e4184d900564926cf52bec60489a34d8ca700f471a35dc9e167
python3 -B -m unittest -v
```

Exit **0** = both named snapshot inspections succeeded; **2** = a scope was explicitly not supplied; **1** = rejection. READ_OK is about snapshot inspection only. Original-capture availability is separately typed per order even if both ledger files were read successfully. The pin must come from an independent source, not from arbitrary contents supplied alongside a database. It detects ordinary changes, not authorship. See [machine-readable observations](observed.json) and [19 author tests](unit-results.txt).

## Data access and bounds

The [frozen manifest](frozen/manifest.json) pins exact copies from [the earlier independent native subprocess run](../w1_g1_acceptance/independent_native_run1/); its scope-A and scope-B file hashes were also recorded in the [prior direct inspection](../w1_g1_acceptance/native_direct_inspection.json). The optional archive is an exact copy of the fixture run's JSON, from which only the matching native call and event are reported. Files were copied only after checking source digest and absence of SQLite sidecars. **Use only closed, independently captured synthetic files; never point at a live ledger.** Absence of sidecars by itself does not prove the source was offline when originally exported.

The CLI uses fixed data filenames, never follows a manifest path, rejects symlinks, multiply linked files, declared snapshots with journal/WAL/SHM sidecars, files over 2 MiB, unknown schema fingerprints/meta versions and over 120 orders or events per scope. It hashes bytes before handing them to SQLite. It opens a private byte copy with `mode=ro&immutable=1`, query-only settings and bounded SQL work; no SQLite connection is opened on the caller's snapshot. **A writable private temp directory is required** for this Python runtime; set `TMPDIR` to a permitted scratch area. A scratch-allocation failure is an operational error, not zero effects. No file in the input export is changed; no external services or large dependencies are involved.

The reader checks a bounded subset of native creation, approval, cancellation and revocation transitions, source/event linkage and stamped row facts. It is not the full native ledger verifier or a universal schema migrator; unsupported event shapes fail closed. Unit mutations use disposable copied/in-memory controls only. An artificially manufactured still-HELD snapshot checks that the amount remains counted, and an artificially empty scope checks known zero vs null. Neither is described as another observed native run. The two unmodified source snapshots each contain one order but zero *currently held* rows.

## Acceptance boundaries and handoff

[NATIVE_WITNESS_CONTRACT](../w1_g1_acceptance/NATIVE_WITNESS_CONTRACT.md) and the [native shared-authority options](../../../docs/rms/09_NATIVE_SHARED_AUTHORITY_OPTIONS.md) remain the governing scope. Sharing a client ID, parsing a digest or recovering a historical call does not link Memory and receiver atomically. No signed policy generation, current admission-time recheck, shared-cap version, trusted current clock, receipt delivery, quote freshness or durable refusal journal is inferred. The next proposed slice is a separate typed paper v2 envelope reaching the actual parser/core boundary in disabled no-dispatch/no-reservation shadow mode; this parcel neither changes nor enables that path.
