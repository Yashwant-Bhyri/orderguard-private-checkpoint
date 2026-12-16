"""Synthetic child instrument: observe the exact bytes fetched by the unchanged receiver."""
import json
import sys
from types import SimpleNamespace

from . import receive


class ObserveOnce:
    def __init__(self, stream):
        self.stream = stream
        self.observation = None

    def read(self, size):
        if self.observation is not None or size != receive.LIMIT + 1:
            raise ValueError("unexpected stdin read")
        raw = self.stream.read(size)
        self.observation = {"input_sha256": receive.sha(raw), "bytes_read": len(raw)}
        return raw


def main():
    old = sys.stdin
    reader = ObserveOnce(old.buffer)
    sys.stdin = SimpleNamespace(buffer=reader)
    try:
        status = receive.main()
    finally:
        sys.stdin = old
    # Private process pipe, not a public diagnostic or display.
    sys.stderr.buffer.write(json.dumps(reader.observation).encode("ascii") + b"\n")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
