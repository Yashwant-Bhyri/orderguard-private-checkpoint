# Do these two paper records describe the same original?

This read-only consumer takes the *existing* `og.stitched-paper-recovery/1` wire, not an order proposal. On the one captured journey the operator can bind the caller's `paper-original` (40 SYN, buy limit $10 per unit) to the receiver's exact order: the closed local native ledger reports **40,000 USD cents reserved at native commit 1**. The read before that source was available remains unknown. The caller's own ordinal 1 is a different clock. No claim of live custody, a returned ACK, execution, settlement, release authority, owner delivery or resend; nothing here creates a case, touches a venue, provisions a database or runs a writer.

From repository root, using the original flow's retained output and **separately pinned** local fixture inputs:

```sh
cat research/order_engine/paper_same_receiver_v1/readbacks/held.json | \
  .venv/bin/python -B research/order_engine/stitched_binding_check/check.py -
.venv/bin/python -B research/order_engine/stitched_binding_check/check.py \
  research/order_engine/paper_same_receiver_v1/readbacks/unknown.json
/usr/bin/sandbox-exec -p '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))' \
  .venv/bin/python -B research/order_engine/stitched_binding_check/controls.py
```

**What binds it.** A same client key or numerical match is insufficient. The consumer verifies the closed caller image digest before and after `read_original`, the issuer's retained local enrollment, the caller's intent/store generations, and the material action. The independently configured scope/epoch/physical source, currency and units come from local custodian pins, not the draft or model. It repeats the existing native shadow lookup with that *same full caller action* (receiver compares its own native action hash), exact scope file and physical receiver digest. The native reader verifies the hash chain, ordered events and economic rows, checks the pinned source again after reading, and returns the observed local record. The presented receiver projection, creation event, original ID, amount, local disposition, native head and material row must agree. The source notional comes from the native trusted-price record, not a multiplication of the caller's limit price. The common sealed file pins the exact view; it cannot prove newest globally. A copied JSON alone has no independent provenance.

**Boundaries.** `reference-pins.json` describes exactly core's one enrolled fictional case. It was prepared from the separately retained source/configuration files and their verified physical digests, not by repinning the presented recovery JSON. If the operator's configuration, byte pins or local custodian can all be substituted together, this is not an external authentication protocol. Additional cases need their own protected pins and cooperating local scope/unit enrollment. Restricted to this flow's HELD record for SYN in USD cents; other economic shapes return unknown rather than silently applying a compatible unit. This binds **fields**, not the truth of surrounding prose, scored owner drafts or the existence of an external order.

**Controls.** `observed.json` records a fresh public CLI consume of both sources plus eight consumer refusals: genuine early read, missing native file, different generation, wrong head, substituted quantity, altered native value, repinned wrong denomination, and different caller intent. No negative case modifies the original data. All eight producer file hashes matched after the run.
