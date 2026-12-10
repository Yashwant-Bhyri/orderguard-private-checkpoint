# Offline operator view: both required sources or neither

Synthetic research only. Exact base `397fccc51a14bfcdd1a5d3b93488bd8b9bae7a90`. [P4's distinct route](https://github.com/Yashwant-Bhyri/orderguard-private-checkpoint/issues/1#issuecomment-7600506741) cites the separate offline evidence-only receiver that rejects a root-only packet at the same cut. This directory is a standalone operator CLI, not a wire into that receiver, a native MCP tool, a stock/default change, or a deployment.

## Observed behavior

- **Complete:** The old exact C1 notice stays **historical and pending**. A separate scoped stock current read at the enrolled cut returns both verified sources: “Dome review: keep a 10-minute window.” (root, bytes [30,67)) and “Wind limit: 12 knots.” (required dependency, bytes [36,57)). They have distinct source occurrence IDs and full document digests. One enrolled producer supplied both fictional documents; this is not two independently trusted producer identities.
- **Required support withdrawn:** In a separate aligned fictional layout, an isolated read-only witness verifies that the root remains active and its source span is intact. The exact declared supporting source is withdrawn. A different training source contains the same wind-limit wording as the withdrawn source. The stock proof returns `REQUIRED_UNAVAILABLE / WITHDRAWN_REQUIRED_CLAIM`; the display still shows the older notice as historical and pending, and says **current evidence unavailable**, with no partial root, old span, or training substitute.
- **Stale main record:** A separate producer advances the root to C3 while publication remains at C2; stock returns `PUBLICATION_LAG`. A new display invocation gives no partial or cached current span. No fixture notice is implicitly acknowledged.
- **Scope controls:** A foreign real notice ID reveals no notice; a wrong generation performs neither inbox nor evidence reads. Neither can satisfy the intended scope.

The CLI consults the existing read-only inbox for a selected exact pending notice ID and the existing read-only scoped evidence proof independently. It verifies the exact synthetic host pin, subscription/prior receipt, layout, scope, C1/C2 frontier, review root and declared leaf key. It only presents a resolved packet with exactly the stock-verified required closure at that sampled cut, in leaf/root order; the two UTF-8 slices and document hashes are independently checked against the frozen author source bytes. Current and inbox observations are sequential, not an atomic or publication/catalog-attested snapshot. A quote or an acknowledgement grants no authority.

## Replay the author checks

From repository root with MCP-enabled Python, no broker, provider, service, or network needed:

```sh
python -B -m research.p3_complete_evidence_offline.verify > /tmp/complete-evidence.json
```

Actual CLI shape (the runner generates and independently pins HOST.json):

```sh
python -B -m research.p3_complete_evidence_offline.display \
  --pin HOST.json --pin-sha256 EXACT_PIN --layout LAYOUT.json \
  --subscription SUBSCRIPTION.json --inbox INBOX.sqlite \
  --tenant TENANT --book BOOK --generation GENERATION --review ROOT_KEY \
  --notice-id EXACT_C1_ID
```

[Exact author capture](capture.json) separates actual operator output, separately read stock before/after inbox inventories, trace counts and the source-side controls. Two reconstructed author runs matched verdicts, cuts, spans and audit counts. Each run: five audited display subprocesses and one direct CLI control, four stock evidence calls and four inbox calls inside the audited display, and eight read-only SQLite connections there. The audit denies write opens, subprocess/network activity and known write/transport APIs on that path. Fixture bytes, file identity, mode and mtime match through each display baseline; both exact notice IDs and states match the separated before/after inventories. The one deliberate writer advance is fixture setup outside the operator. Recreated layouts can change notice IDs because layout identity incorporates file identity; IDs are checked exactly within each run.

## P4 independent acceptance

Named non-author: `applicability_eval`. Replay this exact CLI on separately frozen fictional documents and a distinct oracle, not the author fixture. Confirm both exact document identities and byte slices at the same cut. For the aligned negative, show that the active root still exists and the specifically required leaf is unavailable even with a genuine unrelated lookalike, then verify zero displayable current spans. Also verify the separate C3 stale-root control as the author did. Verify actual fresh CLI output separately from stock inventory reads, exact unchanged notice states, and a read-only observer. Keep independent receipt and disposition separate from these author checks. No native approval, production need, authority, stock/default edits or paper work.
