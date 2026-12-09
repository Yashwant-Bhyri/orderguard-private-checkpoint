# Standalone native paper shadow: a read, not a reservation

**What works:** two newly added files, `receiver/bridge/paper-v2-shadow.mjs` and `receiver/core/paper-v2-shadow.ts`, execute on local Node v26 against closed, synthetic native paper-ledger fixtures. The typed envelope has *admission-shaped input*; the module only observes. It does not instantiate ReceiverCore, start the app, register a route, invoke a model, use credentials, or call propose/approve/revoke. A report always says `admission:HOLD`, `new_effect:false`, and `grants_authority:false`. No claim that the live bridge accepts v2 or that any admission gate passed.

## Reproduce (Bud checkout root)

```sh
python3 -B research/memory_architecture/w1_native_v2_shadow/verify.py
```

The test uses only existing small synthetic artifacts in `w1_g1_vertical_slice/artifacts-run2/`. It does not rerun an economic producer. It copies the two closed DBs into a temporary directory; an integrity sensitivity check deliberately changes the payload in a *third disposable copy* without issuing an order. The physical bytes and raw observed economic rows for the two baseline copies are identical before/after. The standalone process also verifies original digest, native replay and logical state a second time before publishing any report.

For a direct observation of the existing $600 paper fixture, run:

```sh
D=$(mktemp -d)
DB=research/memory_architecture/w1_g1_vertical_slice/artifacts-run2/paper.sqlite
H=$(shasum -a 256 "$DB" | cut -d' ' -f1)
printf '{"v":"og-shadow-read-scope/1","tenant":"T","book":"A","mandate_id":"g1a-synthetic-A","snapshot_sha256":"%s"}\n' "$H" > "$D/read-scope.json"
printf '%s\n' '{"v":"og-paper-shadow/1","tenant":"T","book":"A","mandate_id":"g1a-synthetic-A","client_order_id":"O1","action":{"symbol":"SYN","side":"buy","quantity":6,"limit_price":100}}' |
 node receiver/bridge/paper-v2-shadow.mjs --snapshot "$DB" --sha256 "$H" --read-scope "$D/read-scope.json"
```

The example computes a fixture digest for reproducibility, not as independent proof of currentness, database custody or tenant authorization. An operator-provided local map binds labels **for reading this fixture only**. Do not use with live or externally supplied arbitrary SQLite databases. The layout check rejects adjacent WAL/SHM/journal or a symlinked file, even if harmless. A trusted operator must supply a truly closed snapshot; checking sidecar names cannot identify every concurrent rename or certify that a remote writer is stopped. The immutable URI and read-only SQLite handle are mandatory on this route. See [PROTOCOL.md](PROTOCOL.md).

## What the result actually means

- Real source calls: `verifyLedgerDb` replays the native event chain and compares it with native state; `actionHashOf` and `normaliseSymbol` are shared with native code. The operator-pinned read association and native mandate ID must match; the request must match the stored action. UTC day on an observed order is **not** a new, trusted decision time. No runtime package dependencies installed; this local Node environment can directly strip TypeScript types. Execution tested; a separate static TypeScript compilation was not run.
- In the archived producer trace, the initial HELD decision had `ledgerEffect:false`, **yet** a real native creation event reserved 60,000 cents. Shadow reports that original economic event separately from the verified latest row (locally cancelled; 0 cents still reserved for this order). Neither is the original communication/response. For a previous decline known to the test author solely from a producer transcript, no attributed native economic row exists: preview returns *unavailable* (not a refusal, no zero exposure claimed). A disjoint existing fill is visible only through its matching fixture scope and action.
- Original response/recipient bytes, true external acknowledged tail, completeness, two-time Memory coverage, dynamic quote timestamp, clock trust, current issuer fence and authoritative risk membership are not proved by a closed local ledger. They stay explicitly unavailable. A digest identifies observed bytes; it authenticates neither issuer nor delivery.
- No live/native application route was invoked. Reused native source modules and untouched legacy bridge/receiver/valuation/verifier files were checked against the existing checkout. Regression is **observational compatibility** with previously captured native outcomes, not reexecution or broad regression coverage of financial operations. This shadow is separate from other independently designed offline S0 readers and from the experimental single-store writer.

**Checks:** 18 self-authored process/data cases; independently frozen 10-case native-shadow challenge ran twice with identical results, read-only checks of raw SQLite rows and whole-file hashes. See [self-result.json](self-result.json) and independent artifacts under [w1_g1_acceptance/native_shadow_check](../w1_g1_acceptance/native_shadow_check/). These are shadow-reader results only. Native G1 atomic generation comparison, signed authority and two-process admission/recovery remain separate gates.
