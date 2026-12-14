# Signed fictional L8 originals projected into Memory

This offline prototype calls the existing signed-source verifier in an isolated subprocess, pins the native enrollment, and projects two **distinct** local-paper originals into a detached enrollment used by the real read-only Python MCP application. It never starts a receiver, executes or approves an order, or modifies source artifacts. It writes only a disposable local SQLite projection. It does not integrate the active publication protocol.

| Case | Native event/head | Synthetic Memory arrival | Actual MCP observations |
|---|---|---:|---|
| Held at earlier native cut | head 2; no completed evidence | 101 observation only | no proofs at 101 or 102 for the later approved order |
| Distinct approved original, 60 SYN | execution 3, creation 2, head 3 | 103 | receives exact projection + 857-byte canonical signed native body at 103 and 107 |
| Original, 40 SYN | execution/creation 1, head 3 | 107 | unavailable at 103, receives exact projection + 855-byte native body at 107 |
| Unsupported execution correction | none | none | no catalog entry or proof at either cut |

The held result carries no native execution. It creates **no** catalog record; the subsequent proof belongs to the separately verified approved original. The 60-unit original never replaces the 40-unit original. Their order-incarnation and occurrence IDs are distinct. This is a bounded synthetic example, not a general model of fills or partial executions.

### Binding and boundary

- Enrollment pins source-image hash, exact native head, original scoped order/action identity, and the Ed25519 publisher. The projection reads only a validated local verifier response, not arbitrary submitted DTOs. It then reopens the immutable pinned SQLite image and rechecks event identity, type, sequence and native event hash, validates native scope/order/quantity/clock fields against the typed result, re-derives the canonical signed body, verifies the pinned public key and signature over those exact bytes, and rechecks the image. Stored raw JSON event payload and model-bound data are different layers; this is the actual **canonical signed body**, not the exact surrounding SQLite JSON bytes.
- Each typed projected original depends on the independently verified canonical native body as an immutable Memory proof. The MCP reply must include both exact byte ranges and digests to pass. The whole native body is the evidence span, located by exact native event and envelope then measured as UTF-8 from 0 to its actual length, not by searching for a number or hardcoded offsets. The export's scope derives from the full pinned native scope. All proof is evidence, not authority.
- The Memory host arrival sequence is a separate synthetic clock. The reversed delivery is deliberate: using native seq as Memory known-from would incorrectly reveal the 40-unit original before arrival. The fixed effective tick 1 is only a fixture index for immutable occurrences; no business-effective date or settlement claim is inferred from native sequence, simulator timestamps, or arrival.
- A safe resume integration would need an actual arrival sequencer, dedup/concurrency and publication guarantees, an independently authenticated frontier, and a native-correction contract. Neither activity nor payment readiness, external settlement, venue acknowledgment, correction, reserve movement, active order state, compaction or model behavior was tested.

### Reproduce

Use the project Python dependencies. Run from the Path 1 draft checkout:

```sh
repo="$(git rev-parse --show-toplevel)"
d="$repo/research/memory_architecture/w1_l8_signed_projection"
out="$(mktemp -d)"
PYTHONPATH="$repo/python" python -B "$d/test_projection.py" "$repo"
PYTHONPATH="$repo/python" python -B "$d/projection.py" "$repo" > "$out/observed.json"
PYTHONPATH="$repo/python" python -B "$d/projection.py" "$repo" | cmp - "$out/observed.json"
```

The negative harness mutates copied DTOs or trust configuration only. Those checks are not another runtime observation. The fixed source reader, original issuer fixture, and normal MCP application are reused unchanged.

Non-author reproduction: `PYTHONPATH="$repo/python" python -B "$d/check_independent.py" "$repo"`. It independently checks the native event chain and signatures and makes five direct stdio calls (ten cut observations). Signatures are verified at intake; the MCP reply does not include detached signatures and trust roots for downstream re-verification. The synthetic Memory arrival ticks are inputs to verification, not an observed ingestion clock.
