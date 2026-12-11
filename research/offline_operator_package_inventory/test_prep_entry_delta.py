from copy import deepcopy
import unittest

from .prep_entry import InertPreparedPair, prepare_inert
from .prep_verify import Refused
from .test_prep_entry import facts, sha, wire


class InertExactSelectionDelta(unittest.TestCase):
    def setUp(self):
        self.approval = facts()
        self.calls = []
        self.pair = InertPreparedPair(b"not a live plan: healthy", b"not a live plan: lag")

    def exercise(self, pair=None, observed=None, approval=None):
        approved = wire(self.approval if approval is None else approval)

        def read():
            self.calls.append("observe")
            return approved if observed is None else wire(observed)

        def fake_prepare(handoff):
            self.calls.append("setup")
            self.assertFalse(hasattr(handoff, "healthy_sha256"))
            self.assertFalse(hasattr(handoff, "lag_sha256"))
            return self.pair if pair is None else pair

        return prepare_inert(approved, sha(approved), read_observed=read, fake_prepare=fake_prepare)

    def test_equal_outside_root_sibling_prefix_and_root_itself_are_refused_before_read(self):
        for origin in ("inert:/other/mock", "inert:/vendor-sibling/mock", "inert:/vendor"):
            with self.subTest(origin=origin):
                changed = deepcopy(self.approval)
                changed["dependencies"][0]["selected"][0]["origin"] = origin
                with self.assertRaises(Refused):
                    self.exercise(approval=changed)
                self.assertEqual(self.calls, [])

    def test_role_binding_conflicting_roots_and_external_loaders_refuse_before_read(self):
        wrong_role = deepcopy(self.approval)
        wrong_role["dependencies"][0]["selected"][0].update(
            origin="inert:/source/mock", search_root="inert:/source")
        overlapping = deepcopy(self.approval)
        overlapping["search_roots"].append(
            {"origin": "inert:/source/inside", "role": "dependency", "sha256": "d" * 64})
        external = deepcopy(self.approval)
        external["dependencies"][0]["selected"][0]["loader"] = "external_namespace"
        runtime = deepcopy(self.approval)
        runtime["interpreter"]["sqlite"]["origin"] = "inert:/vendor/sqlite"
        for changed in (wrong_role, overlapping, external, runtime):
            with self.assertRaises(Refused):
                self.exercise(approval=changed)
            self.assertEqual(self.calls, [])

    def test_host_profile_and_entry_source_bytes_are_independently_closed(self):
        host = deepcopy(self.approval)
        host["host_profile"]["policy_sha256"] = "e" * 64
        code = deepcopy(self.approval)
        code["nomination"]["entry_sha256"] = "e" * 64
        for changed in (host, code):
            with self.assertRaises(Refused):
                self.exercise(observed=changed)
        self.assertEqual(self.calls, ["observe", "observe"])
        self.calls.clear()
        external = deepcopy(self.approval)
        external["nomination"]["bootstrap_origin"] = "inert:/source-sibling/prep_verify.py"
        with self.assertRaises(Refused):
            self.exercise(approval=external)
        self.assertEqual(self.calls, [])

    def test_each_lane_exact_output_or_neither_with_one_fake_action(self):
        self.assertEqual(self.exercise(), self.pair)
        self.assertEqual(self.calls, ["observe", "setup"])
        for result in (InertPreparedPair(self.pair.lag, self.pair.healthy),
                       InertPreparedPair(self.pair.healthy, b"wrong lag"),
                       InertPreparedPair(b"wrong healthy", self.pair.lag)):
            self.calls.clear()
            with self.assertRaises(Refused):
                self.exercise(pair=result)
            self.assertEqual(self.calls, ["observe", "setup"])

    def test_equal_lane_oracle_pins_and_replacement_observation_refuse(self):
        equal = deepcopy(self.approval)
        equal["expected_plans"]["lag_sha256"] = equal["expected_plans"]["healthy_sha256"]
        with self.assertRaises(Refused):
            self.exercise(approval=equal)
        self.assertEqual(self.calls, [])
        swapped = deepcopy(self.approval)
        swapped["expected_plans"] = {lane: sha(value) for lane, value in (
            ("healthy_sha256", self.pair.lag), ("lag_sha256", self.pair.healthy))}
        with self.assertRaises(Refused):
            self.exercise(observed=swapped)
        self.assertEqual(self.calls, ["observe"])
