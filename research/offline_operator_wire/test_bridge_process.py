"""Exercise only the new bridge with a separate inert test child, not OrderGuard."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BRIDGE = Path(__file__).resolve().parent / "callback/bridge.py"
CHILD = """import argparse, hashlib, json, os, sys
p=argparse.ArgumentParser()
for name in ('enrollment','enrollment-sha256','run-id','trace-fd','accepted-ingress-fd'):
    p.add_argument('--'+name, required=True)
a=p.parse_args()
data=sys.stdin.buffer.read()
mode=data.decode()
reported=a.run_id if mode!='trace-swap' else 'wrong-run'
os.write(int(a.trace_fd),json.dumps(dict(run_id=reported,input_sha256=hashlib.sha256(data).hexdigest(),bytes_read=len(data))).encode())
if mode in ('refused','invalid-accepted'):
    if mode=='invalid-accepted':
        os.write(int(a.accepted_ingress_fd), data)
    sys.stdout.buffer.write(b'{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}')
    sys.exit(2)
os.write(int(a.accepted_ingress_fd),data)
sys.stdout.buffer.write(b'{"schema":"og.system-one-recipient.display/v1"}')
"""


class ActualBridgeProcessTest(unittest.TestCase):
    def invoke(self, offered):
        with tempfile.TemporaryDirectory() as folder:
            d = Path(folder)
            child, receipt = d / "test_child.py", d / "receipt.json"
            child.write_text(CHILD)
            p = subprocess.run([sys.executable, "-I", "-S", "-B", str(BRIDGE), str(child),
                                "unused", "unused", "fixture-run", str(receipt), "fixture-ticket"],
                               input=offered, capture_output=True, timeout=5, check=False)
            return p, json.loads(receipt.read_bytes()) if receipt.exists() else None

    def test_actual_wait_and_exact_stdout_for_two_child_dispositions(self):
        for offered, wanted_exit in ((b"accepted", 0), (b"refused", 2)):
            with self.subTest(wanted_exit=wanted_exit):
                p, row = self.invoke(offered)
                self.assertEqual((p.returncode, p.stderr), (0, b""))
                self.assertEqual(row["exit"], wanted_exit)
                self.assertEqual(row["ticket"], "fixture-ticket")
                self.assertGreater(row["pid"], 0)
                self.assertEqual(base64.b64decode(row["raw_stdout_b64"]), p.stdout)
                self.assertEqual(row["stdout_bytes"], len(p.stdout))
                self.assertEqual(row["stdout_sha256"], hashlib.sha256(p.stdout).hexdigest())
                self.assertEqual(row["ingress"]["input_sha256"], hashlib.sha256(offered).hexdigest())
                self.assertEqual(row["accepted_ingress_bytes"], len(offered) if wanted_exit == 0 else 0)

    def test_swapped_trace_or_refusal_with_acceptance_writes_no_receipt(self):
        for offered in (b"trace-swap", b"invalid-accepted"):
            with self.subTest(offered=offered):
                p, row = self.invoke(offered)
                self.assertNotEqual(p.returncode, 0)
                self.assertEqual(p.stdout, b"")
                self.assertIsNone(row)
