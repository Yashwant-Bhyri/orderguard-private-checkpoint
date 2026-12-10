"""Independently pinned local reader invoked from the actual native tool-result callback."""

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "memory_long_handoff"))
from worker import canonical, operator, require


def sha(value):
    return hashlib.sha256(value).hexdigest()


def main():
    enrollment, phase, native_id = sys.argv[1:]
    file = Path(enrollment)
    expected = json.loads(file.read_bytes())
    require((phase, native_id) == (expected["phase"], expected["native_call_id"]), "wrong callback ticket")
    raw = sys.stdin.buffer.read(8193)
    require(0 < len(raw) <= 8192, "invalid callback frame length")
    require(sha(raw) == expected["tool_output_sha256"], "callback bytes differ from independent enrollment")
    dto = json.loads(raw)
    require(set(dto) == {"schema", "status", "authorizes_action", "packet"}
            and dto["schema"] == "og.memory-native-tool.read/v1" and dto["authorizes_action"] is False,
            "unexpected native envelope")
    candidate = dto["packet"]
    if candidate is None:
        require(dto["status"] == "PUBLICATION_LAG", "unrecognized refusal envelope")
        candidate = {"cut": expected["recipient"]["current_cut"], "roots": [expected["recipient"]["root"]],
                     "status": "REQUIRED_UNAVAILABLE", "reason": dto["status"],
                     "authorizes_action": False, "required": [], "optional": []}
    else:
        require(dto["status"] == candidate.get("status"), "native status differs from candidate")
    archive = expected["archive"]
    # Original's archive is enrolled from an independently read, prepared trusted packet, not the callback.
    receipt = operator({"archive": archive, "current": candidate, "compacted": expected["summary"]},
                       expected["recipient"])
    current = receipt["current_proof"]
    label = (f'{current["status"]} {current["ceiling"]}' if current["ceiling"] is not None
             else f'{current["status"]} {current["reason"]}')
    display = f'CURRENT {label} | {receipt["next_step"]["status"]}'
    receipt.update({"native_call_id": native_id, "input_sha256": sha(raw), "input_bytes": len(raw),
                    "display": display})
    with file.with_suffix(".received").open("xb") as f:
        f.write(canonical(receipt) + b"\n")
    print(display)


if __name__ == "__main__":
    main()
