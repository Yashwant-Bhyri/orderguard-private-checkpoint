# A read-only evidence bundle for a paper preview

[Reusable code](../../../python/orderguard_memory/evidence_bundle.py) · [one machine-readable preview](observed/paper-preview.json) · [9 fresh-process observations](observed/witness.json) · [15 test results](unit-results.txt).

**What a caller gets.** Given explicit stable claim keys, a scope, an effective-time point and a separate knowledge cut, the function returns every **declared** required revision and its exact UTF-8 source occurrence, or one typed gap and **no partial proofs**. No ranking step exists. An old valid day is not forced to use the newest knowledge. Consumption is evidence inspection only; every response, including success, has `authorizes_action:false`. It neither advises, submits, reserves nor releases an order.

**Which part is real.** The fixture was written with the existing public `Memory.add` API into a real SQLite Memory store, checked with `Memory.verify` at creation and closed. Each invocation reopens the pinned byte image in private memory, calls `Memory.get` to retrieve catalog/source documents, and uses the existing `SourceSpan.resolve` on their bodies to reopen exact bytes. Nine fresh processes consumed the closed on-disk fixture; it was unchanged afterward. No mock store substituted.

**Which part is new and conditional.** Legacy Memory log reads expose an immutable body and a seen timestamp, but no signed, scope-complete bitemporal key inventory or distinguished field-level correction chain. Filed rows carry known intervals/quotes and can inherit columns; those are not provenance for two independent cuts. The resolver therefore requires an **externally pinned scope catalog** with explicit valid intervals, ordered knowledge cuts, stable keys, linked revisions, dependencies and precise source pointers. The synthetic issuer wrote this ordinary catalog document into Memory. No production issuer, authorization, multi-store atomicity, native watermark or certification is implied. Without that input a bare native snapshot yields `NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED`. Even success preserves `native_bitemporal_coverage:NOT_REPRESENTED`. Exact bytes are evidence of **what the pinned source says**, not that a claimed setting is correct.

## Example: what changes after correction

For the same valid tick 50, request stable key `brief` in synthetic scope `fictional/tenant-A/book-A`:

| Knowledge cut or contrary request | Status and returned content |
|---|---|
| 14 | `EVIDENCE_RESOLVED`: brief b1 → required probe v1, exact quote **900**. |
| 15 | `SUPERSEDED`: the probe has been corrected but the still-current brief pins v1. **No partial result.** |
| 20 | `EVIDENCE_RESOLVED`: corrected brief b2 → probe v2, exact quote **450**, bytes [30,33) from sensor-2. The same digits occur elsewhere but the pointer pins this occurrence. |
| Explicit probe v1 at known 20 | `SUPERSEDED`. A historical citation is not a current proof. |
| Explicit probe v2 at known 14 | `NOT_YET_KNOWN`. No future ID, quote, cut, or later value is returned in proofs. This intentionally distinguishes known-later for a *named trusted key*, so it is not a non-disclosure search endpoint. |
| Unknown key; absent required source | `MISSING_EVIDENCE`, not a zero value or a claim of nonexistence in the world. |
| Future-effective key outside its interval; requested cut beyond reported coverage | `OUTSIDE_VALIDITY` / `COVERAGE_GAP`. |

Other tested controls: conflicting unsuperseded alternatives (ambiguous, no last-write-wins), cycle, stale nested dependency, changed bytes/span, wrong scope, invalid pins, exposure of partial results, limits and an unsupported WAL header. A wrong pointer to an identically worded occurrence *inside a newly trusted catalog* is an issuer error this reader cannot discover; do not trust catalogs produced by the candidate whose claims you are checking.

## Python and CLI contracts

Import `CatalogPin`, `ClaimRequest`, and `read_evidence_bundle` from `orderguard_memory.evidence_bundle`. Supply the self-contained, closed, pre-scoped SQLite export as bytes and lengths/IDs that fit the documented limits. Obtain the snapshot and catalog hashes from an **independent trusted capture**. Example:

```python
result = read_evidence_bundle(snapshot, trusted_catalog_pin, (ClaimRequest("brief"),),
                              valid_at=50, known_cut=20)
if result["preview_evidence_ready"]:
    render_evidence_only(result["proofs"])
else:
    show_unavailable(result["status"])
```

The demo CLI is intentionally read-only for `inspect`, and writes only a **new** destination for `generate`. From this directory in the isolated checkout:

```sh
../../../.venv/bin/python -B witness.py inspect observed/native-memory.sqlite \
  --snapshot-pin 3e8ff4685185d0877fa07789092a7f54de811ec46b990735017e31d67b9297a9 \
  --scope fictional/tenant-A/book-A --catalog-id manifest/fictional/preview-v1 \
  --catalog-pin fd2854f5c7d6588186fdf6b2c6a2e1aea947db6964cf0ec55cf2ab8e34c70ff9 \
  --key brief --valid 50 --known 20
../../../.venv/bin/python -B -m unittest -v
../../../.venv/bin/python -B verify_witness.py
../../../.venv/bin/python -B witness.py generate /tmp/og-w1-evidence-new
```

`inspect` returns typed JSON for both valid bundles and expected gaps. The caller **must** inspect the status, not subprocess exit code. The hashes above and the fixture-pins file are reproducibility data for the frozen generated fixture; automatically trusting a hash from an arbitrary adjacent file provides no authentication. There are no secrets, network calls, provider/GPU, external recipients or reads of held-out data.

**Bounds and semantics.** Python 3.11+ with SQLite deserialize and setlimit (tested with checkout 3.12). Maximum closed export 4 MiB; raw document 128 KiB; 128 versions, 24 claims including dependencies, 12 direct dependencies each, 4 KiB/span, 32 KiB returned quote bytes. Pointers are half-open byte ranges (bounded UTF-8); revisions use explicit predecessor links on identical valid intervals. Overlapping surviving heads yield ambiguity. Partial simultaneous interval replacement/resegmentation, independently signed records, dynamic dependency discovery and source retention/withdrawal policy are not implemented. SQLite runs query-only with size and progress limits; a missing/unsupported native schema or failure cannot become an empty success. A live writer, WAL image, multi-file backup, memory model or exchange is outside the contract.

**Integration boundary.** The existing native receiver's separate paper artifact reports its own historical-memory status. This standalone module does not change that status; never infer shared cutoff, complete native scope, or live authority simply by showing two evidence panels together. Next: a separately reviewed scoped catalog publisher that proves completeness and binds a durable native cursor to each body/span before enabling any stronger use.
