# A checked number a reviewer may read, not an action it may take

From the project root:

    python3 -B research/decision_lineage/advisory_reader_v1/project.py

Stdout is **exactly the entire JSON envelope** that an untrusted model could receive. [Admitted payload](model_payload.json) · [Unknown payload](model_payload_unavailable.json). No prompt or model was run. No raw tape, other-book data, previous answers, detailed local paths or input documents are included.

One fictional paper order at known source-arrival cut 8 has **2 units unfilled by subtraction**, **1 specifically cancelled**, **1 unclassified**. No field calls the two units working, venue-settled or authorised. Economic effective time is not treated as wall time. The System One presenter retains its existing schema, `advisory.status=not_run`, `charge_or_trade_authority=false` and `outcome=no action`.

The bridge reopens the previously persisted arithmetic receipt with the existing shared reader, binds each relevant execution/cancel leaf to its original typed bytes, checks the two actual order-domain calculations, then calls System One’s real `authority_math_adapter/checked_view.combine`. The separately enrolled projection digest is pinned in the bridge, not supplied by a caller, a model, or the captured fact itself. Source-register trust here is **only the synthetic enrolled fixture**. It does not establish signed venue facts or system-wide source completeness. The bridge supports only this order/cut/field set; a changed source or schema requires new enrollment.

`--case stale-operand` supplies changed operand bytes under the old ID in memory. `--case stale-underlying-fill` does the same in one of the aggregate’s underlying fill leaves. Both yield the **same** unknown envelope: no quantities, timestamps, evidence IDs or earlier values are carried forward. Run `python3 -B research/decision_lineage/advisory_reader_v1/check.py` for an exact stdout check on all three paths.

No existing order engine, calculation producer, receipt verifier, System One presenter or GPU runner was edited. This integration supplies callable presenter input, not evidence that a model used the numbers correctly.
