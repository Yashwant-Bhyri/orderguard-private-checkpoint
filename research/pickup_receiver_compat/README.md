# Offline receiving compatibility boundary

This uses the unchanged System One v1 CLI, previously verified in draft #11. Compare its known-good envelope with canonical serialization of two screened alias outputs from the accepted independent pickup receipt and the extracted current packet. Matching exact byte digests per synthetic test isolate shape and protocol rather than a hash mismatch. The legacy positive control ends in an evidence-only view with full source-byte verification; all three pickup-format probes exit 2 with zero stdout.

Run `python3 -B research/pickup_receiver_compat/check.py` from the repository checkout and compare with `observed.json`. No pickup process was rerun. Screened aliases are deliberately not claimed to be raw transport. This is a real receiver process check, not a new product adapter, native join, host pin enrollment, or delivery proof. A downstream consumer that needs the job binding cannot be built by merely rehashing this inner packet.
