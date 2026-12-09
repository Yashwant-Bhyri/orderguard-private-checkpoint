# Can these two calculations safely use one receipt reader?

Yes, for **binding and reopening**, not for their mathematics. Run:

    python3 -B research/decision_lineage/shared_receipt_v1/demo.py

The reader runs the previously implemented order subtraction and planning annualization, using their actual input IDs in the two pinned published artifacts. It reproduces each original receipt's canonical bytes and reference ID exactly, then reopens its own separate versioned envelope. `--case order|plan --json` exposes the operands, assumptions, scope, clocks, boundaries and result. [Saved output](observed.json).

**Why keep this small piece?** Both earlier calculators accept in-memory typed dictionaries. Changing the amount in one while retaining the old operand ID still allows those mathematical functions to produce a different number. They did not promise protection for arbitrary cached dictionaries; their original fixture programs were separately pinned. This reader requires the body of each supplied operand to match its version ID before calling a calculator. A stale cache record cannot silently masquerade as the recorded operand. Even a self-consistently rehashed outer receipt is compared against a fresh evaluation by the enrolled rule.

| Procedure shared here | Still a domain decision |
|---|---|
| Resolve ordered input IDs; verify canonical content digests, input quantity types, units, matching full scope, rule/operation version and result binding. | Which source is admissible and current, what subtraction or multiplication means, and when a correction displaces a fact. |
| Persist and reopen typed output, references and explicit assumptions; require the requested output measure **and** unit. | Two arithmetically unfilled units are not two working units. Monthly recognized revenue × 12 only under the named constant-pace assumption is a run rate, not recognized annual revenue. |
| Record the evaluator-specific knowledge clock and effective-coordinate meaning without translating them. | Order effective ticks and ingress sequence are not comparable to a filing date and fiscal period. |

`binding.py` contains **no arithmetic formula**. `demo.py` is a two-contract opt-in adapter; it uses the real `lineage.calc` and `review.annualize` callables. Neither prior producer was migrated. The case manifests pin the source artifact bytes; only immediate input identities and the selected operation are re-evaluated by this helper. The full source/derivation DAG is not recursively re-audited. No issuer authentication, independent measure confirmation, coverage guarantee or currentness is supplied by hashes. The scope/dependency context must come from an enrolled producer; do not accept a caller-provided rule registry as authority.

**Build call:** keep this as an optional readback boundary for consumers exchanging or caching numeric receipts. Don't replace both producers, create a general financial ontology or broaden to other formulas without an actual consumer. Replaying arbitrary stored computation is not supported. Test with `python3 -B research/decision_lineage/shared_receipt_v1/check.py` (both canonical outputs, stale-ID input, distinct rehashed scope, tampered-and-rehashed outer value and incorrect display meaning).
