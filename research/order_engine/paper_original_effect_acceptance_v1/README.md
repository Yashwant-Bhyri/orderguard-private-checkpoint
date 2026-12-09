# Independently reading a locally issued paper fill

At the final captured head, the native L8 paper receiver has **two signed original executions**, not three: a 40-unit immediate fill and a 60-unit fill after approval, both at $10 per SYN. Event 2 was a hold on the latter order; it was not itself an execution.

| Check run on the frozen authority driver's inputs | Independent observation |
|---|---|
| Original | Event 1 and its physical 40-unit order row agree on instrument, side, order/client/action IDs, fill price and 40,000 USD cents. Separate Python Ed25519 verification of the exact stored body succeeded against the enrolled public key. Two separately launched Node readers returned the identical original receipt. |
| Hold → approval | At the stored event-2 cut: 60-unit order held, no fill price or signed original for it. The same two events are the prefix of the final file. Event 3 is the actual receiver's paper approval: exactly one signed 60-unit original for that order, 60,000 cents. Driver reports accepting the synthetic passkey; the archive proves the approval event and linked row, not a human's identity. |
| Opt-out | Separate legacy schema-v1 file contains a matched 40-unit filled order but no enrolled source or original receipt in any event. Its own true cut does not make the source reader issue an original retrospectively. |
| Negative reads | Supplying the (valid but wrong) mandate signer's key instead of the original-source public key, or changing tenant or ledger incarnation, returned unavailable and no receipt. Using a real earlier head present in the final chain also returned unavailable, not an as-of answer. An unavailable read does not establish that no fill happened. |
| Transaction boundary | The sole driver's logged exception only fires after the signed event is visible inside the same transaction, before insertion of the order row. Its independently opened post-failure backup has the installed trigger, intact source enrollment, and **zero orders/events**. The later output is separate. We did not observe the live exception independently or inject a signing failure. |

**Replay.** From the Bud fork on the Mac, using preinstalled Node/tsx and the project Python environment:

```sh
d=research/order_engine/paper_original_effect_acceptance_v1
sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)' \
  .venv/bin/python -B "$d/read.py" | cmp - "$d/witness.json"
```

The authority driver's public artifact manifest in the sibling `paper_corrective_lifecycle_v1/original-v1` (SHA-256 `e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96`) and preregistered acceptance in `EXPECTATIONS.md` are pinned in the independent runner. It imports no authority driver or writer. It checks the original-source and mandate public keys separately, verifies the signed parent and exact tenant/book/ledger enrollment, rehashes the actual event chain, verifies the actual signatures and rows, calls the native read-only function with positive and negative queries, and checks artifact digests before and after. `witness.json`, SHA-256 `42faff52d75fe69a1abce0b2803beccb17b069154662d76fd9af7e7fcb1d3535`, contains sanitized physical evidence. Keys were published by the fixture issuer, not obtained from a real external venue or independent identity registry.

No correction was issued or accepted, no residual was computed, and no held funds, settlement, real consent or owner report were tested. Source-reported time is not independent execution time. Two read-only processes are a reader-restart check, not proof of OS/power-loss durability or a global exactly-once guarantee. Exact integer cents here are not a test of arbitrary fractional rounding.
