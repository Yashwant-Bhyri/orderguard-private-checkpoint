# Does a lower total mean the earlier fill was corrected?

No. These two **separate** development sources answer different questions. Nothing is sent, retried, settled or released.

From the project root:

    .venv/bin/python -I -B research/system_one_lab/lead/paper_execution_evidence_handback_v1/read.py aggregate-only --expected-original paper-source-gap
    .venv/bin/python -I -B research/system_one_lab/lead/paper_execution_evidence_handback_v1/read.py native-order --expected-original paper-original
    .venv/bin/python -I -B research/system_one_lab/lead/paper_execution_evidence_handback_v1/test_handback.py

* **C12 aggregate-only:** the native in-memory ledger had previously recorded 39 units of an order; its direct attempt to decrease the cumulative amount refused. The probe offered the native reconciler a hypothetical lower total of 38. The reconciler proposed keeping 39; in a separate cancellation scenario it also proposed a release. Neither proposal ran. No source named a predecessor execution. Neither “one unit busted” nor “one unit is now available” is justified. The older 39 is not an assertion of current corrected exposure.
* **L8 enrolled native order (separate case):** an actual disposable receiver recorded a 40-SYN-unit simulated filled order at its first journal event. The SDK saw the local reply. We check the closed database bytes and pinned readback, corroborate their exact scope, original, event and cut against an independently produced scoped source view, and then project only that order. A local chain event addresses this occurrence; it is not a venue execution ID or a revision relationship. There is no evidence that the C12 39/38 belongs to this order.
* **What is not supported by either source:** a later accepted replacement of one exact original execution, an updated working amount, a returned reservation, or a venue outcome. The UI represents unsupported as null, not zero. A new forward-only original receipt can answer “which original?” once independently verified; it would still not answer “was it replaced?”.

`evidence` uses the existing public checked-vs-advisory view; no model ran. Fixtures are selected from an internal allowlist, not caller-selected files. The optional original is a scope check for these known paper fixtures, not owner authentication. A changed source, missing physical native file, or wrong stated original yields no facts. This reader cannot place an order or send its draft. Exact byte pins protect these local captures; they are not venue signatures.
