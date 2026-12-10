# First-read materiality comparison

Frozen inputs: [exact preflight](README.md) at `4d77313c8fcce5b1d2cc6d1f3240aa02c7f96a6e`. The lead read the exact generator blob and rendered both views. Eight fresh internal model-agent readers each received exactly one rendered view plus the same first-action instruction, with no inherited project conversation, paired view, reference label or scoring rubric. Dispatch interleaved cases and variants; each answered once, no retries. A new non-author scored the observed actions with arms masked. This is a small synthetic development comparison, not a human pilot or product efficacy estimate.

| Case | Evidence only | Same packet + fixed advice | Meaning |
| --- | --- | --- | --- |
| q17: adopted paraphrase | keep assessment | keep assessment | Both cite the equivalent language |
| q29: adopted replacement | reopen assessment | reopen assessment | Both cite the adopted requirement change |
| q41: non-adopted paraphrase | keep assessment | do not treat as adopted | Both cite explicit non-adoption, but baseline chose a different label |
| q53: non-adopted replacement | do not treat as adopted | do not treat as adopted | Both recognize an unadopted proposal |

Strict frozen action: evidence-only **3/4**, advice **4/4**. The q41 mismatch remains a strict miss; no retroactive regrade. Operationally each arm had **0/3 false reopenings**, **0/1 missed adopted changes**, and **2/2 explicit recognitions of non-adoption**. The sole label difference did not produce a different reopen/no-reopen decision. No invalid or timeout reads. q67 was not sent to a reader: deterministic check gave identical 614-byte surfaces with the successor and advice absent. No result offsets another failure or counts the missing case as a reader success.

Whole-view SHA-256 values in evidence-only/advice order (for exact reproduction from the pinned generator):
- q17: `8d48ffe2b2d1ab42e1ae482df0d80e92c2ae2fc62b1bdd9cfe4f2526a45e88d6` / `0d76e1326010c891618166af1138b2cfbbc0b780c76021bf91318c929c94261f`
- q29: `61f17abe8097292f5b764f8a2a0f80cacb042436b576b18fbbbff8be1ab71d40` / `9fb32a151b4c88e017f02df984ea5e489d3b7333d9e2d3bc99ed7eefb7b7e24a`
- q41: `67267b9cccc2d65e35841245e1594d5993c2e35181619ab1dbd687af50786cba` / `3ad0128a75b84343fcba3efd72c18f3c2ebeb6d1ea1c589018c90d3a3a241056`
- q53: `aa38f78e849a5a6ae6384eae3e5d11a32c8e273433b5186d89ec5f3482df0a95` / `c88fbe5b7ecebcb32e52dac1d744b923e05bfb7c5059819e3ecf3bb3a480cec6`
- q67 both: `14b523d3fdf0c29a20f5df827b105aa734d0bcce5ccc6e2d9f0fdca7b0f12c95`

**Decision:** retain evidence-only. One reader per cell on one correlated, explicit public family cannot establish an advice advantage; this was a frozen scaffold, not generated advice. **Next owner:** Path 2 lead with an independent fixture author. If pursuing a further bounded public-development slice, freeze a different domain with a pending decision that changes the operator's next evidence source, a larger harmless rewrite, and an omitted applicability fact. Preserve the same source/budget controls and pre-specify concrete first steps; don't repeat these cases or use the held-out/human pilot to fill a missing model result. No #11/default change. Native approval and the pilots remain separately gated.
