# What happened to our one fictional 40-unit order?

The SDK got no confirmed order receipt. An injected local transport handed a request to the disposable paper receiver once; no network or exchange was used. In both recovery reads the original caller slot identifies exactly the same intent. Before the receiver was available for verified read, its state remained unknown (the sent request alone does not establish a hold). Once enrolled, the *same* paper receiver showed HELD with 40,000 USD cents reserved. That is not a fill, released/spendable cash, a venue order, a working-quantity calculation, or permission to retry. Its paper clock is not a delivery receipt.

From this checkout:

    .venv/bin/python -I -B research/system_one_lab/lead/stitched_order_handback_v1/project.py unknown
    .venv/bin/python -I -B research/system_one_lab/lead/stitched_order_handback_v1/project.py held --expected-book LAB-A --expected-original paper-original
    .venv/bin/python -B research/system_one_lab/lead/stitched_order_handback_v1/test_view.py

The module's read_case function returns the existing checked/advisory handback view alongside three separate fields: caller intent; original SDK return and local fixture handoff; receiver at its verified cut. The embedded draft is **unsent**. Artifact coverage, not a generic favorable “ok” verdict, supports the one local-order-state sentence only on the visible receiver arm. Neither arm records owner delivery, a venue event, or contemporaneous acknowledgment. Wrong expected book/key, different source bytes, an unenrolled input or a detached old native snapshot receives no identifier or status. A narrow fixture read, not a general protected customer-data service.

What was actually exercised here: read only the author's three frozen outputs from `research/order_engine/paper_same_receiver_v1/readbacks/`; verify source pins, request identity and material plus original store incarnation, intent instance and receiver epoch; qualify the closed-source results; render both through the existing checked/advisory handback. The separate two-store rehearsal is not a source. No provider, order command, environment change, durable write, or ledger lookup was needed to display this result. Independent assurance owns scorer/transport verification. At this milestone production Gateway and the legacy operator default are unchanged.

**Public research operator dispatch.** Use `.venv/bin/python -I -B research/system_one_lab/lead/uncertain_submission_handback/operator_read.py stitched held` or substitute `stitched unknown`; optional `--expected-book LAB-A --expected-original paper-original` suppresses the readout on mismatch. This dispatch reports the exact verified outputs above without imports of the transport/receiver. Both cases were re-read in clean-shell isolated interpreters, and all four pre-existing operator routes still produced their prior output. No production command or default gateway behavior changed.
