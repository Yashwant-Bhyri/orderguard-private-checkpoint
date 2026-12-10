# Credential-free historical paper recipient

This research fixture demonstrates one exact signed historical hold whose event is itself the independently retained head. It is not a general export feature, proof for arbitrary ancestors, a statement about current state, or an approval or retry mechanism.

## Boundary and trust model

- Stock producer setup uses disposable fictional mandates and keys and a local paper receiver. Its synthetic stock writer is stopped before any recipient inspection. No private material is copied.
- The recipient gets a bounded event bundle and source public key, not an SQLite image, a writer key, or an asserted pass. A separate trusted fixture path retains the exact expected scope, generation, signer fingerprint, head, and review/order identity. The verifier must not enroll those pins from a candidate bundle. This experiment does not establish actual custody, issuance or absence of undiscovered source material.
- The standalone recipient must verify the original signed held-review body, hash the exact native event, and tie it to the expected head. Later-head inclusion cannot be inferred from a high sequence number. Unavailable evidence stays unavailable.
- The runner gives the recipient only the selected files in a fresh temporary directory and denies access to the original synthetic fixture tree at the process boundary. A control first reads a synthetic marker normally, and then proves the same marker cannot be read under the recipient policy. A separate disposable write control demonstrates denied writes in the recipient profile. Both recipient checks use networking denied. This is a measured fixture-directory and network boundary, not an operating-system-wide confidentiality certification.

Start with the same existing Mac project runtime as #12. The fixture does not download dependencies, use a real wallet/owner account, or change MCP defaults. See the actual runner and its screened result for the proof and negative cases.

Run the combined acceptance fixture from this tree:

    python -B research/paper_recipient/run_clean_recipient.py

It creates two genuine paper occurrences with the same order label and freshly generated books/signers, copies only a minimal bundle, public PEM, and independently observed expectation for each, and launches a standalone verifier with separate expected-JSON digests. Both originals verify in their own scope. Foreign bundle swaps (with the target or foreign public key), missing bundles and wrong expectation pins withhold identity. The fixture-controlled expected head is not third-party custody, and a valid held event at an earlier point is not equivalent to an inclusion proof at a later independent head.
