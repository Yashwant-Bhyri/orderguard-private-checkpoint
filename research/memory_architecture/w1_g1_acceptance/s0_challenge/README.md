# S0 reader challenge: does the inspector know where its evidence ends?

**Verdict:** eight serial CLI scenarios matched independently frozen semantic requirements on the tested S0 reader. Direct, repeatable result: run2/report.json and run3/report.json; full case outputs in each raw.json. This is a narrow offline reader result, not a fresh G1 study, a production authority verifier, or a guarantee about the live account. A reader-success count is not a case count for current HELD, signed receipt or freshness claims.

### Inputs and independence

- Before inspecting the reader, pinned eight semantic cases and original closed sources. Manifest 794d8b6c811459081df00a9ab1d5eb835d479ae77a76c5dbbba1e3165ed73c4b in frozen/ includes source file hashes and actual scoped native heads.
- Independently asked the existing genuine native read-only exporter to export byte-copies of the original closed A/B databases under a no-network sandbox. Matched both heads to direct read-only SQLite queries and cross-checked the archived earlier native stage. The S0 protocol actually consumes the closed SQLite copy plus an optional observations file, **not** this native JSON export. The independently generated exports validate the oracle, not the reader input format. The exporter's fixed exportedAt is neither event time nor proof of when a user or model received anything.
- The reader ran in a separate OS process for each case with network globally denied, writes denied to original and derived evidence, and only a disposable private temp directory writable (needed for its immutable SQLite read copy). Compared input filename/content hashes before and after and checked scratch was cleaned. Reader SHA-256 64f768b498cb6f74a882a79cac88b5ff24038d9fc2e122e57c3ae9a4d9d40d66; wire manifest 51f3d252e6057e4184d900564926cf52bec60489a34d8ca700f471a35dc9e167. No trade, native proposal, writer, external service, authentication credential or new native order was used.

### Results

| Scenario | Independent outcome |
|---|---|
| Positive closed A/B | A's O1 is now cancelled, stamped 60,000 cents; original native event was held. B's distinct O1 is filled, stamped 40,000 cents. Each scoped fact matched. No current external effect count or new authorization inferred. |
| Wrong pinned manifest hash | Rejected; verified count not returned. |
| Wrong named snapshot content under unchanged digest | Rejected, not an empty portfolio. |
| Genuine B database placed under A with a matching digest for those B bytes | Rejected for wrong underlying logical scope even though both books use client ID O1. |
| Declared required A snapshot physically missing | Rejected, not zero. |
| Manifest explicitly declares A unavailable | Incomplete; A counts, amounts and orders null, unaffected B still readable. |
| Original transcript omitted | Current local row and witnessed historical event remain readable. Captured original response explicitly unavailable; no recipient receipt invented. |
| Archive altered under old pin | Rejected. |

A fixed scalar of 100 is reported only as a reference; the inputs do not prove dynamic mark freshness. Stamped order notional is not spendable headroom. The archived *structured native call return* may be known without proof of exact delivered bytes, a signed receipt, or human acknowledgment. Both known closed snapshots contain zero currently held orders; that is an observed count for these snapshot cuts only. The archived earlier native stage and linked row prove that a 60,000-cent paper HELD order counted against its budget even though ledgerEffect was false. **A currently HELD positive at a genuine closed-database cut was not available; do not claim that branch passes this independent suite.** The positive earlier transcript is not a retained physical HELD-only SQLite database.

A diagnostic run with all filesystem writes denied also rejected on private_scratch_unavailable rather than reporting a valid empty account. The first reader version had misleadingly reported missing evidence on this scratch failure; the later tested version corrected the diagnostic. The first challenge scorer rejected the reader's explicit ARCHIVE_NOT_SUPPLIED token because the scorer listed synonyms but omitted that spelling; raw run1 retained. Fixed the decoding only, without altering frozen semantics; then repeated all eight scenarios twice with identical reports and raw observations. No candidate failure is ascribed to this scorer typo.

### Reproduce

From this directory, no network, no extra package installation:

    python3 -B materialize_exports.py
    python3 -B facts.py
    python3 -B challenge.py --save new_local_run

The audited native archives and independent direct facts are native_exports/ and facts.json. The primary source stores in ../independent_native_run1/ are read only. This harness uses the local macOS sandbox and installed Node/Python; no cross-platform or product performance assertion is implied.
