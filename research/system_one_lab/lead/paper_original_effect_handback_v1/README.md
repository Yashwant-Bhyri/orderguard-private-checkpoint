# Which original paper execution was recorded?

The same order was selected from two immutable cuts of one locally controlled paper receiver. At journal cut 2, no signed original-execution receipt had been observed. At cut 3, after local approval, the receiver recorded one original occurrence of **60 SYN at $10 per unit**. A separate order recorded its own 40-unit occurrence at event 1, read at cut 3. None of these is an external execution, updated cumulative position, correction, cash release or delivery receipt.

From the project root:

    d=research/system_one_lab/lead/paper_original_effect_handback_v1
    .venv/bin/python -I -B "$d/read.py" before-approval --expected-original paper-sim-approval
    .venv/bin/python -I -B "$d/read.py" after-approval --expected-original paper-sim-approval
    .venv/bin/python -I -B "$d/read.py" direct-original --expected-original paper-sim-original
    .venv/bin/python -I -B "$d/test_refusal.py"
    .venv/bin/python -I -B "$d/test_original_replay.py"

Optional `--expected-scope`, `--expected-original` and `--expected-cut` fail to an identical reply before opening a source on mismatch. These selectors identify known synthetic fixtures; they are not user authentication. An unknown named input, drifted file or unsupported source emits no amount, order reference or source-derived scope. `read_evidence` identifies the exact query and immutable cut (including the receipt-less earlier cut); `paper_original` is the positive occurrence only, never a sum.

**Evidence and boundaries.** The runtime reads only pinned local files and an exact previously checked physical database image (digest only; it does not open a native connection). It binds producer's scope, query, public key file, signed occurrence read and independent per-order cryptographic projection. The generic negative string has no identity on its own; the pinned producer query/physical image/closed verification bind the earlier negative to its particular cut. The test compares the downstream readout against a third-party evaluator's pre-frozen native witness. Publisher key is the **paper-simulator** signer and not a venue, mandate holder or cashier. This presenter does not re-sign, re-execute, revise or submit anything. No market prices, credentials or executable receiver state needed.
