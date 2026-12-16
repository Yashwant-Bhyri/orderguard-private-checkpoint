"""Exercise the isolated callback seam and actual Python child on a synthetic v3 prompt."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from . import test_receive


class Transport(unittest.TestCase):
    def test_callback_child(self):
        # Reuse only the baseline fixture constructor, not its closed tests.
        fixture = test_receive.TestReceiver()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        wire, sha = test_receive.wire, test_receive.sha
        root = Path(__file__).resolve().parents[2]
        enrollment = fixture.tmp / "enrollment"
        enrollment.write_bytes(wire(fixture.enroll))
        enroll_pin = sha(enrollment.read_bytes())
        current, lag = (wire(row) + b"\n" for row in (fixture.available, fixture.unavailable))
        options = dict(root=str(root), python=sys.executable, run="r1", ticket="native-callback-ticket",
                       enrollment=str(enrollment), enrollmentPin=enroll_pin)
        controls = {}
        for key, raw, overrides in (
            ("current", current, {}),
            ("lag", lag, {"fresh_cut": None}),
            ("foreign", current, {"fresh_cut": None, "observed_scope":
                                  {**fixture.obs["observed_scope"], "book": "other"}}),
        ):
            obs = fixture.tmp / key
            obs.write_bytes(wire({**fixture.obs, **overrides, "pickup_wire_sha256": sha(raw),
                                  "enrollment_sha256": enroll_pin}))
            controls[key] = dict(observation=str(obs), observationPin=sha(obs.read_bytes()))
        before = {p.name: p.read_bytes() for p in fixture.tmp.iterdir()}
        p = subprocess.run(["node", str(Path(__file__).with_suffix(".mjs")), json.dumps(
            dict(options=options, controls=controls, available=current.decode(), unavailable=lag.decode()))],
            capture_output=True, cwd=root, timeout=40, check=False, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(len(p.stdout.splitlines()), 8, p.stdout)
        print(p.stdout, end="")
        self.assertEqual({p.name: p.read_bytes() for p in fixture.tmp.iterdir()}, before)


if __name__ == "__main__":
    unittest.main()
