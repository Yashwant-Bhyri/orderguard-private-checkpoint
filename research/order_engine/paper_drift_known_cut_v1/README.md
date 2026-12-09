# A flag then and no flag now can both be true

A museum desk's original target was 97% preservation; exhibition tasks accumulated. With only that original signed purpose in the named input set, work-18 triggered a statistical review. A previously signed amendment allowed a different mix. Once enrolled, it changed what the **same first 21 hours** looked like on retrospective review.

| Question | Reader | Result |
|---|---|---|
| What result was actually captured earlier? | `--view recorded --cut old` returns the verbatim JSON fragment of a prior development report, without running the detector. | work-18 flagged, 7.04763 |
| What does the monitor reproduce using only that old input set? | `--view replay --cut old` runs the real detector. Its full output matches the SHA recorded in the earlier artifact. | work-18 flagged, 7.04763 |
| How would the same 21 hours be interpreted using the later signed input? | `--view recompute --cut later` runs the detector against the new admitted purpose. | no active alarm, 0 at work-18 |

A local arrival and a purpose's effective date answer different questions. This fixture registers receipt order in a separate, operator-pinned manifest; it samples local UTC when constructing the **test enrollment**. Those timestamps are *not* historical records of a 2025 desk receiving the document. The old-cut membership was reconstructed from a controlled prior experiment whose earlier result is itself retained. “No amendment in this named cut” does not mean nobody possessed one elsewhere. The sponsor signatures are the pre-existing **simulated** fixture signatures, not proof of a legal owner's authorization. Nothing here was published to a customer.

From the checkout root, for this fictional case only:

    export OG_C11_FIXTURE_HOST_SHA256=37622de462ab63b12257990403d3d47736afad12b090704b22889f5a8efa02f9
    D=research/order_engine/paper_drift_known_cut_v1
    .venv/bin/python -B "$D/read.py" --book museum-A --view recorded --cut old
    .venv/bin/python -B "$D/read.py" --book museum-A --view replay --cut old
    .venv/bin/python -B "$D/read.py" --book museum-A --view recompute --cut later
    .venv/bin/python -B "$D/verify.py"

The request cannot select file paths or supply its own root of trust. The local host deliberately enrolls one exact registry hash. Missing/incorrect root, unenrolled scope, claimed unsigned transcript, missing arrival receipt, missing archived fragment and an unavailable required signed object all return unavailable (exit 2), never a silent no-alarm result. During verification the OS denied old reads access to the later manifest and amendment. All three modes used only closed content-addressed fixtures; no default reader, trading code, model, keys or external service changed. There is no separately signed second-book **positive** in this source; only foreign-book rejection was tested.

[Observed outputs](witness.json), SHA-256 `b5afe77a45fc79e0cc36a69c1c83af3ae18941a1c7d06bfce15b2357178fa7b4`. [Earlier full observation](../paper_drift_after_revision_observation_v1/witness.json), SHA-256 `adfadfd706826e2e01581a7c63dfd9773a9d313c85f5dc652c07a88ebdf18477`. The preserved earlier report fragment is byte-for-byte contained in that earlier artifact. Building a new exercise into a new directory with `build_fixture.py` produces new local observed times and a different trust root; it does not overwrite this one. Before any product connection, a real scoped intake service must attest observed arrival independently and retain actual emitted report artifacts. The drift statistic is a review cue, not authorization or a blanket hold.
