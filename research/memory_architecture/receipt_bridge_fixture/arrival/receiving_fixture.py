"""Independent file-backed receiving stub; supplied key is synthetic and ephemeral."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import sys


def publish(path, body):
    with path.open("xb") as handle:
        handle.write(body)
        handle.flush()
        os.fsync(handle.fileno())


def main():
    folder = Path(sys.argv[1])
    envelope = json.loads(sys.argv[2])
    observed = sys.stdin.buffer.read()
    publish(folder / "arrived.wire", observed)
    # Sign what this endpoint actually read from stdin, not the original sender's promised digest.
    digest = hashlib.sha256(observed).hexdigest()
    s = envelope["scope"]
    signed = json.dumps(["og-ack-v1", s["tenant"], s["book"], s["role"], envelope["packet"],
                        envelope["attempt"], envelope["recipient"], digest],
                       separators=(",", ":"), ensure_ascii=True).encode()
    key = (folder / "fixture-only.key").read_bytes()
    mac = hmac.new(key, signed, hashlib.sha256).hexdigest()
    ack = dict(envelope, op="ack", digest=digest, mac=mac)
    publish(folder / "pending-ack.json", json.dumps(ack).encode())


if __name__ == "__main__": main()
