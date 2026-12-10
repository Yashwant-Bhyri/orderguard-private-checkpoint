# Path 2 source occurrence: bounded research decision

**Owner:** Path 2 lead; independent reviewer checks the discriminator. This is separate from exact #11 (frozen, research-only) and the completed narrow-to-broad check. Evidence-only stays default. No native interface, Memory write, issuer authentication, advice, activation, or pilot is authorized here.

## Options

| Option | What it would establish | Trade-off | Decision |
| --- | --- | --- | --- |
| Host-enrolled occurrence tuple plus complete original | The offered bytes are from the specific declared source/revision/range for this typed request | Needs an independent source of expected coordinates; a new revision must be deliberately enrolled | **Start here.** Simple to test without changing a wire format or building a service |
| Immutable authored anchor resolved through a pinned revision index | A stable named section can resolve to new offsets when text moves | The resolver, its approved anchor-to-range mapping, and ambiguity rules become trusted; never fall back to nearest matching quote | Revisit only if explicit re-enrollment is too costly under real edit churn |
| Signed occurrence manifest, or inclusion in a trusted Merkle root | Evidence is bound to the descriptor a trusted publisher enrolled; inclusion proofs could avoid holding whole sources | Needs issuer trust, scope, key/root and version governance; inclusion does not prove semantic intent or independently verify a complete source | Defer. Possible future distribution scheme, not required to answer this experiment |
| Quote hash, surrounding excerpt, or occurrence ordinal alone | Search/discovery hint or proof of matching text | Repeated text/context can be identical; ordinal can shift under edits | Reject as verification; no guessing or auto-rebinding |

## Minimal verification rule

Separately enroll the typed scope, review, claim, effective tick, knowledge cut and required-key closure. For every required key pin the source ID, immutable revision, digest of the complete original bytes, and half-open UTF-8 byte range plus its span digest. A transport hash can verify the candidate's bytes but cannot supply any of the enrollment. Check all declared descriptors against the host's values before resolving sources. Verify the complete source and the exact in-range bytes; no substring search, Unicode normalization, fallback to another copy, or stale revision carry-over. Preserve the exact matching wire bytes. A rejected substitution and an unavailable required original both return no evidence; their statuses remain distinct. The byte-coordinate choice follows the distinction illustrated by the [W3C Data Position Selector](https://www.w3.org/TR/annotation-model/#data-position-selector); this probe does not implement that data model.

**Decisive control:** a multilingual fictional source has the same excerpt byte-for-byte twice. The approved request points to the second copy. Move the offer to the first copy and recompute its transport hash, while all host enrollment stays fixed. The source digest, quote, span digest and review still match, but the occurrence must be denied. Also check same-content replacement under the wrong source or revision, mismatch in scope/review/tick/cut, missing required input, corrupted originals, and untrusted transport bytes. This is evidence about a declared coordinate, not proof of why someone chose it.

**Artifact:** [standalone synthetic discriminator](../research/system_one/path2_slice/occurrence_probe/test_occurrence.py), run from repository root with:
```sh
python -B -m unittest discover -s research/system_one/path2_slice/occurrence_probe -v
```
The final 8 tests passed for the lead and non-author. The non-author's first pass found type-coercion and unknown-field handling gaps; the retest confirmed that float/Boolean ticks, missing or malformed shapes, and extra advice/authority fields return no evidence. The prototype is test-only, in memory, with bounded fixture bytes and no tool calls beyond running Python. It is not a wire parser, signature check, production resource-limit test, live read, or replacement for #11.

**Next exact action:** Path 2 lead keeps the standalone discriminator as the acceptance reference. If Memory proposes a separately authorized read-only integration, have its maintainer identify the existing independently controlled source of the immutable revision and coordinates, and demonstrate that a deliberate revision change needs fresh enrollment rather than silently relocating. Then Path 2 lead and a non-author verify a matched joined run, the duplicate-occurrence control, and no changes or side effects. Do not claim approval or expand #11. Independent custody and eligible readers still gate held-out and human pilots.
