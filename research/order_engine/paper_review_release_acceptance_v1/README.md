# C13: the same ticket in another receiver still needs its own approval

An owner-authorized paper review of **60 SYN at $10** belonged to ledger A. The corresponding paper request in ledger B had the **same parent, same stable order ID, same terms digest, and even the same first embedded hold event hash**. Presenting A's owner proof to B did not produce a new approval challenge or change its recorded head. Only B's own proof and simulated local passkey ceremony could turn B's hold into its own single paper fill.

| Preregistered question | What actually happened |
|---|---|
| Clean local release | Previously held A request obtained one native `approved` event for the existing row (60 @ $10). No second order was created. |
| Other incarnation | A's valid owner signature matched every tested signed field except the receiving incarnation. B rejected it at `beginApproval`, before issuing any new challenge or creating an execution. |
| Authority changes before release | A distinct signed owner policy change tightened the paper cap from $1,000 to $600, cancelling a prior 61-unit/$610 hold. A stale revision's proof was rejected, and a new valid proof did not revive a cancelled order. In a *separate earlier check*, a local issuer callback returned false during approval; the method reported `mandate_revoked`, but no durable revocation event was written. These are different reasons. |
| Different terms | The old 60-unit review did **not** match the 61-unit sibling; old owner approval could not start that sibling's challenge. The order ID also changes: this is not a test of an in-place same-ID quantity mutation. Native approval exposes no replacement-terms argument. |
| Duplicate | `priorApproval` returned the original result as a replay; ledger head unchanged, only one approved event over the full physical history. This was a lookup, **not** a repeat `approve` call and not a new authentication. |
| Healthy unrelated scope | After A's sibling was cancelled, an independently scoped, current B proof and B's fixture credential produced B's legitimate local 60-unit fill, while A's 61 remained cancelled. Both physical ledgers share the signed parent but differ in native incarnation. |

Independent evidence: SHA-pinned WHOLE before/after files for A/B, read through SQLite's immutable read-only interface; recomputation of each retained event hash, original-order identity and terms hashes, before/after economics, exact signed scopes, action purpose and revisions. Every claimed intermediate writer head is present at that sequence in the separately opened final ledger. For a failed/no-effect read, a **returned method error** comes from the sole driver's pin, not a denial row inferred from SQLite. Likewise counterfactual reviewer authentication cannot be inferred from a fill record.

The actual review acknowledgment was signed by a **separate synthetic reviewer** over the exact held terms and matched only A's packet. It is not the native receiver's supervisory evidence-closure state. The paper owner signature covers purpose, parent, ledger incarnation, revision and order ID, not a second copy of every raw term: the receiver uses its canonical stored order and challenge binding. Whole-capture hash enrollment is supplied by the fixture publisher, not an outside trust anchor. The test used a real native credential-verification path with a **virtual** local passkey. A human signer, production issuer, final venue outcome, delivery, cash movement and future release permission are not established.

Criteria 78e84e05… frozen before the only writer published its capture c458dec0…. Independent read produced `witness.json` 9f3a1755ef2c959142d917f6937a50f34919a64bfb49a232cc26fcc089e138a9 twice. No other economic writer or simulator was run here. Six topics share one campaign; this is not a pass-rate benchmark. Broader supervisory evidence resolution and true repeat-submission behavior are unmeasured.

    D=research/order_engine/paper_review_release_acceptance_v1
    P='(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))'
    sandbox-exec -p "$P" .venv/bin/python -B "$D/read.py" | shasum -a 256
