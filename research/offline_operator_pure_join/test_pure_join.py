from copy import deepcopy
import json
import unittest
from unittest.mock import patch

from ..offline_operator_materializer.plan import build_pair as exact_builder
from ..offline_operator_package_inventory.prep_verify import BOOTSTRAP, ENTRY, Refused, SCHEMA
from . import compose
from .oracle import LANES, digest, independently_project, json_bytes, lane_material, tagged

ASSET = {
    "healthy": "44a8951630f62fe0585e65321324281ba8dab02a9cd9c8d87bcb2ce8d610479f",
    "lag": "ee9020d95ad92fa90d4cdcb0fb55c2d2da44976b291d66203858123cd6a8f000",
}
TAG = {
    "healthy": "7f2707ea27795b76da1a072880f2bdadcc1a31a0be61999db4cdd9fa5c037e36",
    "lag": "e6deae882cfe3d8bc2ecff1d3666cdd8a7ca89ff69825e7f5936f491de02925d",
}
# Established using oracle.py standalone before compose.py existed; never
# filled from build_pair. Compare both bytes and these separate lane pins.
GOLDEN = {
    "healthy": "b5b6387316b2a7f7eac3750701f475c52a56e9f99e7a9a7ea076f58c23e457b8",
    "lag": "249cb8fc04c812731d64904472a8f4ac5ec4dfe3ba05fa291e0069a8c986844b",
}


def approved_fixture(assets=ASSET):
    src = "inert:/source"
    return {
        "schema": SCHEMA, "stage": "PREP",
        "nomination": {"entry_path": ENTRY, "entry_origin": src + "/" + ENTRY,
                       "entry_sha256": "7fc3c3a4610f1d8b35aa38811355ca031ff3c6945d9866521190c87d49ec2e2f",
                       "bootstrap_path": BOOTSTRAP, "bootstrap_origin": src + "/" + BOOTSTRAP,
                       "bootstrap_sha256": "db8a1fd2df5d0b7ffa7977705e0e3b31eddd8be7402ecf54f268edac7eedafa6"},
        "host_profile": {"identity": "fictional_kiln", "architecture": "inert_arch", "policy_sha256": "c" * 64},
        "interpreter": {"origin": "inert:/stdlib/python", "sha256": "1" * 64, "abi": "inert-abi",
                        "stdlib_sha256": "2" * 64,
                        "sqlite": {"origin": "inert:/stdlib/sqlite", "sha256": "3" * 64, "journal_mode": "DELETE"}},
        "dependencies": [],
        "search_roots": [{"origin": "inert:/stdlib", "role": "runtime", "sha256": "2" * 64},
                         {"origin": src, "role": "source", "sha256": "4" * 64}],
        "assets": [{"origin": compose.asset_name(lane), "mode": "READ", "sha256": assets[lane]} for lane in LANES],
        "command": {"entry": ENTRY, "operation": "prepare_fake_healthy_lag", "dispatch": "injected_only", "children": []},
        "expected_plans": {lane + "_sha256": GOLDEN[lane] for lane in LANES},
    }


class PurePrepJoin(unittest.TestCase):
    def setUp(self):
        self.approval = approved_fixture()
        self.observed = approved_fixture()
        self.material = {lane: lane_material(lane) for lane in LANES}
        self.frames = {lane: (json_bytes(self.material[lane]), TAG[lane]) for lane in LANES}
        self.trace = []

    def run_join(self, *, approval=None, observed=None, frames=None):
        approval = self.approval if approval is None else approval
        frames = self.frames if frames is None else frames
        raw = json_bytes(approval)

        def observe():
            self.trace.append("facts")
            return json_bytes(self.observed if observed is None else observed)

        def read(lane):
            self.trace.append("signed-" + lane)
            return frames[lane]

        return compose.prepare_synthetic_pair(raw, digest(raw), read_facts=observe, read_envelope=read)

    def test_exact_two_lane_join_matches_standalone_byte_oracle(self):
        for lane in LANES:
            frame, signed = self.frames[lane]
            self.assertEqual(digest(frame), ASSET[lane])
            self.assertEqual(tagged(frame, lane), signed)
            self.assertEqual(digest(independently_project(self.material[lane])), GOLDEN[lane])
        with patch.object(compose, "build_pair", wraps=exact_builder) as builder, \
                patch("builtins.open", side_effect=AssertionError("opened physical file")), \
                patch("pathlib.Path.open", side_effect=AssertionError("opened physical path")):
            pair = self.run_join()
        self.assertEqual(builder.call_count, 1)
        self.assertEqual(self.trace, ["facts", "signed-healthy", "signed-lag"])
        for lane, cut, output in (("healthy", 6, pair.healthy), ("lag", 8, pair.lag)):
            self.assertEqual(output, independently_project(self.material[lane]))
            self.assertEqual(digest(output), GOLDEN[lane])
            self.assertEqual(json.loads(output)["source"]["writer_seq"], cut)

    def test_failed_bootstrap_does_not_read_signed_assets_or_call_pure_builder(self):
        observed = deepcopy(self.approval)
        observed["host_profile"]["policy_sha256"] = "d" * 64
        with patch.object(compose, "build_pair") as builder, self.assertRaises(Refused):
            self.run_join(observed=observed)
        builder.assert_not_called()
        self.assertEqual(self.trace, ["facts"])

    def test_lane_swap_or_invalid_signature_blocks_before_builder(self):
        bad = {"healthy": self.frames["lag"], "lag": self.frames["healthy"]}
        with patch.object(compose, "build_pair") as builder, self.assertRaises(Refused):
            self.run_join(frames=bad)
        builder.assert_not_called()
        self.assertEqual(self.trace, ["facts", "signed-healthy"])
        self.trace.clear()
        bad = {**self.frames, "lag": (self.frames["lag"][0], "0" * 64)}
        with patch.object(compose, "build_pair") as builder, self.assertRaises(Refused):
            self.run_join(frames=bad)
        builder.assert_not_called()
        self.assertEqual(self.trace, ["facts", "signed-healthy", "signed-lag"])

    def test_reenrolled_signed_wrong_cut_still_stops_in_exact_builder(self):
        material = deepcopy(self.material["lag"])
        # Actual writer reaches 8, but pending must still be C3 at 6.
        # Even a separately re-enrolled and fixture-signed wrong cut is invalid.
        material["observation"]["pending_row"][1] = 8
        raw = json_bytes(material)
        invalid_assets = {**ASSET, "lag": digest(raw)}
        frames = {**self.frames, "lag": (raw, tagged(raw, "lag"))}
        with patch.object(compose, "build_pair", wraps=exact_builder) as builder, self.assertRaises(Refused):
            self.run_join(approval=approved_fixture(invalid_assets),
                          observed=approved_fixture(invalid_assets), frames=frames)
        self.assertEqual(builder.call_count, 1)
        self.assertEqual(self.trace, ["facts", "signed-healthy", "signed-lag"])

    def test_valid_constructor_cannot_satisfy_swapped_output_pins(self):
        approval = deepcopy(self.approval)
        approval["expected_plans"] = {"healthy_sha256": GOLDEN["lag"], "lag_sha256": GOLDEN["healthy"]}
        with patch.object(compose, "build_pair", wraps=exact_builder) as builder, self.assertRaises(Refused):
            self.run_join(approval=approval, observed=deepcopy(approval))
        self.assertEqual(builder.call_count, 1)
        self.assertEqual(self.trace, ["facts", "signed-healthy", "signed-lag"])
