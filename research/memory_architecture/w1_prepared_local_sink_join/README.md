# Prepared briefing versus committed local recipient receipt

This isolated synthetic probe composes two **unchanged** parts: [prepared briefing capture/reopen](../../../python/orderguard_memory/BRIEFING_ARCHIVE.md) and the [local stdin/SQLite sink](../w1_local_sink_ack/README.md). The existing local fixture provides a real append-only Memory writer and closed publications. Capture is the actual archive terminal CLI, which invokes the normal evidence terminal. Reopen is the actual archive terminal CLI, using only its historical archive/scope configuration. The probe checks the seven reviewed implementation/fixture files and both dependent runner fixtures byte-for-byte against combined base `1c86675c308822c23ee8a35fdd473715fea39e43`.

| Check | Observed result |
| --- | --- |
| Prepare **R1** at writer cut 2 | A 531-byte `PREPARED_ONLY` archive record; zero sink rows. A separate fixture-host admission binds its report ID, exact scope, fictional sender, length and SHA-256 **from the capture receipt before reopening**. |
| Explicitly reopen and hand off only the exact historical R1 bytes | Original terminal stdout, archive reopen and recipient stdin agree. The disposable local recipient is killed after its SQLite commit and before ACK. The sender's state remains unknown until a fresh read-only local lookup checks the exact committed receipt and body. |
| Retry exact R1 bytes with the same identity | Same receipt, one committed sink row. |
| Commit source correction while the old publication remains active | Actual WAL writer advances to cut 3. Capture reports `PUBLICATION_LAG`, writes no prepared record or stdout, and does not alter the sink. R1 remains separately reopenable. |
| Republish and prepare **R2** | Exact 546-byte corrected time-of-capture display, distinct report ID and digest. R2 is **not accepted by the sink**. An explicit negative fixture invocation placing R2 bytes under R1's enrolled ID is refused and cannot borrow the receipt. |
| Independently reopen/check old state | Both the original immutable archive row and R1's reopened bytes are byte-identical. The sink database and its sole committed R1 receipt/body are unchanged. |

The unopened archive never authorizes dispatch. The host's explicit local fixture step is the only handoff. The fault-injection observation of SQLite row count is not part of the caller's receipt knowledge; the fresh scoped lookup is what resolves the caller's uncertainty. This does not prove identity of an external sender, real owner/provider delivery or reading, an actual transport beyond the disposable local process, or power-loss/production recovery. No network, provider/model calls, receiver, live data or economic operation is used.

## Reproduce

Run from the repository root with Python 3.11+, POSIX process signals, local Python dependencies and Git:

```sh
PYTHONPATH=python python -B \
  research/memory_architecture/w1_prepared_local_sink_join/probe.py \
  --report /tmp/og-prepared-local-sink-join-observed.json
```

The [bounded witness](observed.json) includes both archive byte strings (base64), the freshly read committed R1 bytes and receipt, and SHA-256 pins. To compare bytes independently:

```sh
python -B - <<'PY'
import base64, hashlib, json
from pathlib import Path
w = json.loads(Path("/tmp/og-prepared-local-sink-join-observed.json").read_bytes())
r1, r2 = (base64.b64decode(w[name]["raw_bytes_base64"], validate=True) for name in ("r1", "r2"))
committed = w["r1"]["fresh_local_lookup_before_retry"]
assert r1 == base64.b64decode(committed["body_base64"], validate=True) and r1 != r2
assert hashlib.sha256(r1).hexdigest() == w["r1"]["capture"]["prepared_sha256"] == committed["receipt"]["body_sha256"]
assert hashlib.sha256(r2).hexdigest() == w["r2"]["capture"]["prepared_sha256"]
assert committed["receipt"]["message_id"] == w["r1"]["capture"]["report_id"] != w["r2"]["capture"]["report_id"]
PY
```

Two clean runs at the base yielded byte-identical compact output. A run from the candidate or later checkout may change the reported checked-out head without changing the tested file pin set.
