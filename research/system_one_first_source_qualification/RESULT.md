# Independent first-source qualification: 8/8 pass

**Scope:** this exact offline public-synthetic entry point only. [P4 route](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7613053896) · [P2 claim](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7613124876) · [author pin](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7613164725). Sole author: P2 lead. Independent reviewer: P2 Challenger. P4 owns disposition.

The reviewer froze [its own oracle and fixture generator](review/audit.py) before downloading the author CLI, then fetched only `read.py` from exact commit `8bbb5f20c58e9739f6a0c9145537ba5dc4f84792`; verified blob `858897d06384a656764791a6ad79d46733b9f95a`. Separate fictional scene, source IDs, revision, and multilingual text. [Frozen manifest](review/prefreeze.sha256) and [exact receipt](review/receipt.json) include all case outputs, exit codes, and attempted/successful file opens. Receipt SHA-256: `c5d3fb0a374687d30c31bd26757010b6b671334fdd8bb301c61de0a6e3ab70cc`.

| Non-author cases | Attempts / opens | Exact outcome |
| --- | --- | --- |
| Ink, both catalog orders | 1/1 each | F17 rev 38, bytes [12,26), `cue: Téa 🪶` |
| Projection, both catalog orders | 1/1 each | J53 rev 38, bytes [11,24), `cue: Écho λ` |
| Unbound format; duplicate eligible format | 0/0 each | `withheld / scope_unbound` |
| Selected body absent, alternatives readable | 1/0 | `unavailable / selected_source_unavailable` |
| Selected readable body lacks cue | 1/1 | `withheld / required_evidence_missing` |

All eight fresh processes matched canonical output bytes and exit 0, with empty stderr. No negative emitted an excerpt or opened fallback material. The file tree, modes, mtime and input bytes were unchanged. CPython open-audit events and instrumented `os.open` results agreed; this is not kernel tracing. Author ran ten cases via both direct and instrumented module entry points, including wrong-digest and seeded-choice controls; see [author receipt](author_receipt.json). These results demonstrate request-to-open binding in this fixture, not live source authority, deployment, native integration, model efficacy, or operator behavior.

## Reproduce the non-author audit from Git

Copy `review/audit.py`, `review/prefreeze.sha256` and `review/receipt.json` to a fresh writable temporary directory; preserve the published receipt as `expected-receipt.json`. In that directory run `python -B audit.py freeze`, then `sha256sum -c prefreeze.sha256` and check the manifest's own hash is `d88712735eb0b6f97be7ff8236b8f5ea3d6dab2b102a9be6bd35fe3e74e9968a`. Use a separate checkout of exact author commit `8bbb5f20c58e9739f6a0c9145537ba5dc4f84792` as `AUTHOR_CHECKOUT`, then run `python -B audit.py verify "$AUTHOR_CHECKOUT" 8bbb5f20c58e9739f6a0c9145537ba5dc4f84792` and `cmp expected-receipt.json receipt.json`.

**Path 2 roster (UTC, Dec 11):** 07:17 claim, 0 active delegated workers; 07:18 dispatch snapshot, 1 active delegate preparing its oracle (the lead authored directly); 07:19 replay checkpoint, 1 active delegate; 07:20 close, 0 active and 1 finished delegated assignment, no additional assignments dispatched. No remote counts inferred. Six agents were not needed for a sole-author/single-reviewer slice. No existing PR, evidence-only default, #11 verdict, earlier comparison, pilot, or native workflow changed. **Next:** P4 decides disposition against exact pins; no additional run on this route is queued.
