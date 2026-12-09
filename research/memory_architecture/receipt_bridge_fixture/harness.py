"""Local synthetic request boundary, never connects to an inference or trading service."""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from frozen import AMEND, INITIAL, FIELDS, SCOPE

HERE = Path(__file__).resolve().parent
CANDIDATE = HERE.parent / "w1_proof_receipt" / "candidate.py"
PIN = "5969aa97a940084a41c8d80a9a9a86cd39ff28695cec6aa90d99efe59d1d975e"
RECIPIENT = "local-synthetic-sink"
B64 = lambda x: base64.b64encode(x).decode("ascii")
DIGEST = lambda x: hashlib.sha256(x).hexdigest()


class Ledger:
    def __init__(self, db):
        if DIGEST(CANDIDATE.read_bytes()) != PIN:
            raise RuntimeError("unreviewed candidate bytes; repin explicitly after audit")
        self.proc = subprocess.Popen([sys.executable, "-B", str(CANDIDATE), str(db)],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    def __enter__(self): return self
    def __exit__(self, *exc):
        self.proc.stdin.close()
        self.proc.stdout.close()
        if self.proc.wait(timeout=10):
            raise RuntimeError("candidate did not exit cleanly")
    def call(self, op, **kw):
        self.proc.stdin.write(json.dumps(dict(op=op, scope=SCOPE, **kw)) + "\n")
        self.proc.stdin.flush()
        result = json.loads(self.proc.stdout.readline())
        if not result["ok"]:
            raise RuntimeError(f"{op}: {result['error']}")
        return result["result"]


def seed(c):
    for occ, rev, raw, field, lo, hi in (*INITIAL, AMEND):
        c.call("source", occ=occ, revision=rev, published=1, observed=2, body_b64=B64(raw))
        c.call("put", entity="obligation", field=field, occ=occ, revision=rev,
               start=lo, end=hi, value_b64=B64(raw[lo:hi]), effective=1)


def row(field, cell):
    ref = f"{cell['occ']}@{cell['revision']}:{cell['start']}-{cell['end']}"
    return field.encode() + b"\t" + ref.encode() + b"\t" + base64.b64decode(cell["value_b64"], validate=True)


def present(c, folder, state, cut, name, mutation=None):
    cells = c.call("read", entity="obligation", fields=list(FIELDS), valid_at=2, cut=cut)["cells"]
    lines = [row(f, cells[f]) for f in FIELDS]
    if mutation == "reordered": lines[0], lines[1] = lines[1], lines[0]
    if mutation == "dropped": lines = lines[1:]
    if mutation == "aliased": lines[0] = lines[0].replace(b"owner@1", b"report@1")
    if mutation == "stale":
        prior = c.call("read", entity="obligation", fields=["day"], valid_at=2, cut=6)["cells"]["day"]
        lines[2] = row("day", prior)
    context = "full history available" if state.get("history") else state["summary"]
    preamble = [b"OG/SYNTHETIC-1", b"context=" + context.encode(), f"cut={cut}".encode()]
    body = b"\r\n".join(preamble + lines) + b"\r\n"
    # The producer's tap and the receiving stub are independent observations.
    archived = body[:-2] if mutation == "pretransport_tap_trims" else body
    wire = body[:-2] if mutation == "posttransport_trims" else body
    c.call("capture", packet=name, boundary="model_request", recipient=RECIPIENT,
           cut=8 if mutation == "wrong_cut_label" else cut, body_b64=B64(archived))
    if mutation == "exit_after_capture":
        os._exit(71)  # hard stop after commit, before invoking this fixture's local receiver
    subprocess.run([sys.executable, "-B", str(HERE / "sink.py"), str(folder / (name + ".wire"))],
                   input=wire, check=True, timeout=10)


def main():
    folder, mode = Path(sys.argv[1]), sys.argv[2]
    session = folder / "session.json"
    with Ledger(folder / "ledger.db") as c:
        if mode == "initial":
            seed(c)
            state = {"history": ["synthetic records", "first conversational turn"]}
            present(c, folder, state, 6, "fresh")
            # Explicitly throw away the original history, retain a deliberately inaccurate summary.
            state = {"summary": "lossy summary: limit may be 90"}
            present(c, folder, state, 6, "compact")
            session.write_text(json.dumps(state), encoding="utf8")
        elif mode == "resume":
            state = json.loads(session.read_text(encoding="utf8"))
            present(c, folder, state, 6, "resumed")
            present(c, folder, state, 8, "current")
        elif mode == "mutant":
            mutation = sys.argv[3]
            state = json.loads(session.read_text(encoding="utf8"))
            present(c, folder, state, 8 if mutation == "stale" else 6, mutation, mutation)
        else:
            raise ValueError(mode)


if __name__ == "__main__": main()
