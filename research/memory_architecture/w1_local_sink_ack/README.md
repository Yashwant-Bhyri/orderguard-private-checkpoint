# Can a local recipient commit before the caller hears ACK?

This extends the [separate-stdin receipt precedent](../receipt_bridge_fixture/README.md) with a **local SQLite commit and ACK-loss boundary**. Its only prepared message is hardcoded fictional UTF-8/CRLF bytes. The probe does not import a prepared-brief archive, receiver, company or owner data.

A short-lived recipient child accepts raw stdin and checks the host-enrolled ID, scope, sender, length, and digest. It commits the **original BLOB and canonical receipt in one SQLite transaction**, then writes the ACK to stdout. The committed row remains the read-back source even if the sender does not receive an ACK.

| Fault/control | Actual local result |
| --- | --- |
| Kill the child after it announces readiness, before writing any stdin bytes | No row exists and a new lookup returns `NO_MATCHING_COMMIT`. A correctly shaped but invented ACK for that message does not prove receipt. |
| Kill the child after its SQLite COMMIT, before stdout ACK | Separate observer sees one committed row while the child is frozen at the stderr-only fault barrier, actual subprocess exits by SIGKILL, zero stdout ACK bytes. |
| Look up the interrupted delivery before any retry | A newly started read-only child reopens SQLite, matches the exact scoped sender/ID/byte tuple and canonical receipt, and returns the committed original body. |
| Retry the same ID, sender, scope and exact bytes | ACK refers to the same receipt; exactly one row remains. |
| Wrong scope, sender or same-length body, or a receipt queried with different bytes | No evidence. Even enrolling a different sender under the already committed ID cannot overwrite its row. |

A missing ACK by itself means **unknown**, not failed delivery and not proof of successful receipt. Here the declared fault and independent fresh local read establish what happened. Neither a local ACK nor this stored receipt proves transmission to any owner, external service or device, or that anybody read anything. The sender identity is validated against the fixed fixture host enrollment; this does not authenticate a remote sender. This tests an actual local process kill with a committed SQLite transaction, not power loss, cross-host durability, remote transport, replay attacks, or concurrency.

## Reproduce and verify raw bytes

Python 3.11+ with SQLite STRICT table support, POSIX process signals and an ordinary Git checkout:

```sh
d=research/memory_architecture/w1_local_sink_ack
python -B "$d/probe.py" --report /tmp/og-local-sink-ack-observed.json
python -B - <<'PY'
import base64, hashlib, json
from pathlib import Path
w = json.loads(Path("/tmp/og-local-sink-ack-observed.json").read_bytes())
raw = base64.b64decode(w["fresh_read_before_retry"]["body_base64"], validate=True)
assert raw == b"Illustrative local memo\r\nNorth warehouse\r\n" + "北・未配信".encode("utf-8") + b"\r\n"
assert hashlib.sha256(raw).hexdigest() == w["prepared"]["sha256"]
assert hashlib.sha256(raw).hexdigest() == w["fresh_read_before_retry"]["receipt"]["body_sha256"]
PY
```

The [recorded witness](observed.json) names the base under test. Two clean runs from that base yielded byte-identical compact JSON. A later commit affects the checkout field. No network, messaging, provider, live data, model or economic actions are used. The only writes are throwaway SQLite and local fixture files; the report is the explicit local output.
