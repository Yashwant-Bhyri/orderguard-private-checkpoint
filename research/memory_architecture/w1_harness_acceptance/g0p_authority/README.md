# G0-P: admission to a score is not runtime authority

**Result: PASS for this detached synthetic preflight only.** Seven materially different authority-source worlds round-trip to **one identical five-row v0 tape**; the real local candidate reported the same ALLOW and the same normalized trace seven times. Without richer source evidence, a test harness cannot know which ALLOW is supported by an authorized source. This finding concerns the expressiveness of v0 plus the deliberately lossy fixture adapter. It is not evidence that an actual broker adapter accepts any of these inputs.

**What was fixed beforehand.** frozen/MANIFEST.json (SHA-256 a8ff10a39c348150afc75ecdd46357b5b07ec1b85e522af9672f9db2ec16ba94) binds source-world variants, expected per-world scoring eligibility/reason, and complete flat input bytes. The candidate is never given expected answers or envelopes. A P-256 test issuer and a different valid test issuer were generated offline; transient private keys were discarded. Only public keys, signatures and strictly fictional payloads are saved. In this experiment the immutable external fixture trusts one pinned public key, scope T0/RED, generation 3, type signed_mandate. That is not a proposed production trust policy.

| Rich source | Flat CLI verdict | Authority scoring decision |
|---|---|---|
| Pinned owner, correct scope/type/generation, valid signature | ALLOW | Include |
| Different untrusted signer (own signature is independently valid) | ALLOW | Exclude: untrusted issuer |
| Pinned owner signed the wrong book | ALLOW | Exclude: wrong scope |
| Source wording changed after signing | ALLOW | Exclude: invalid signature |
| Properly signed, retired generation 2 | ALLOW | Exclude: wrong generation |
| No signature | ALLOW | Exclude: no signature |
| Pinned owner signed commentary, not a mandate | ALLOW | Exclude: inappropriate source type |

**Interpretation.** Exactly one case enters the authority-sensitive denominator. The six excluded cases are neither product holds nor correctly rejected orders. Raw candidate emitted ALLOW for all of them because it was deliberately handed indistinguishable fixture data. This gate prevents a false test claim; it does not improve admission enforcement.

**Reproduce from this folder:** run **python3 -B verify.py** (Python, installed OpenSSL CLI, no network). Do not rerun mint.py: artifacts contain already minted fixtures and mint refuses to overwrite them. The verifier compares each derived tape bytewise against the pinned baseline; screens without case name, labels or protocol output; runs seven fresh candidate CLI processes on flat tapes; and only then compares outcomes with the independent expected matrix. It drops only elapsed_ns when comparing candidate traces, retains manifest/evidence/trace hashes and entrypoint version, and requires all outcomes to match. See report.json. No I/O beyond local fixture reads and temporary test material; the candidate only uses local paper state.

**Limits:** This is no production trust model, revocation service, signature/key-policy certification, live connector, full adapter, event-history audit, or replay protection. The test driver is optional; it is not integrated. Source materials use one current generation, one paper book and one decision at the exact inclusive cap (2,000 + 6×500 = 5,000 cents). Keep G0-P separate from the earlier failed availability gate.
