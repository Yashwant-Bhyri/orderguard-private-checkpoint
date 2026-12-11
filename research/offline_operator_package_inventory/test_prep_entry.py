from copy import deepcopy
from dataclasses import FrozenInstanceError
import hashlib
import json
import unittest

from .prep_entry import InertPreparedPair, prepare_inert
from .prep_verify import BOOTSTRAP, ENTRY, Refused, SCHEMA


def facts():
    def package(distribution, module, pin):
        return {
            "distribution": distribution, "installed_sha256": pin * 64,
            "selected": [{"module": module, "loader": "inert_loader",
                          "origin": "inert:/vendor/" + module, "search_root": "inert:/vendor",
                          "sha256": pin * 64}],
        }

    return {
        "schema": SCHEMA, "stage": "PREP",
        "nomination": {"entry_path": ENTRY, "entry_origin": "inert:/source/" + ENTRY,
                       "entry_sha256": "1" * 64, "bootstrap_path": BOOTSTRAP,
                       "bootstrap_origin": "inert:/source/" + BOOTSTRAP,
                       "bootstrap_sha256": "2" * 64},
        "host_profile": {"identity": "mock_offline_host", "architecture": "inert_arch",
                         "policy_sha256": "f" * 64},
        "interpreter": {"origin": "inert:/python/interpreter", "sha256": "3" * 64,
                        "abi": "inert_abi", "stdlib_sha256": "4" * 64,
                        "sqlite": {"origin": "inert:/python/sqlite", "sha256": "5" * 64,
                                   "journal_mode": "DELETE"}},
        "dependencies": [package("mock_mcp", "mock_mcp.server", "6"),
                         package("mock_transitive", "mock_dep", "7")],
        "search_roots": [{"origin": "inert:/python", "role": "runtime", "sha256": "4" * 64},
                         {"origin": "inert:/source", "role": "source", "sha256": "8" * 64},
                         {"origin": "inert:/vendor", "role": "dependency", "sha256": "9" * 64}],
        "assets": [{"origin": "inert:/observation/layout", "mode": "READ", "sha256": "a" * 64},
                   {"origin": "inert:/output/plan-healthy", "mode": "CREATE", "sha256": None},
                   {"origin": "inert:/output/plan-lag", "mode": "CREATE", "sha256": None}],
        "command": {"entry": ENTRY, "operation": "prepare_fake_healthy_lag",
                    "dispatch": "injected_only", "children": []},
        "expected_plans": {"healthy_sha256": sha(b"not a live plan: healthy"),
                           "lag_sha256": sha(b"not a live plan: lag")},
    }


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class InertPrepEntry(unittest.TestCase):
    def setUp(self):
        self.admitted = facts()
        self.pinned = wire(self.admitted)
        self.pin = sha(self.pinned)
        self.calls = []
        self.two_plans = InertPreparedPair(b"not a live plan: healthy", b"not a live plan: lag")

    def evaluate(self, observed, approved=None, pin=None):
        approval = self.pinned if approved is None else approved
        approval_pin = self.pin if pin is None else pin

        def read():
            self.calls.append("observe")
            if isinstance(observed, Exception):
                raise observed
            return observed

        def fake_prepare(verified):
            self.calls.append(verified)
            return self.two_plans

        return prepare_inert(approval, approval_pin, read_observed=read, fake_prepare=fake_prepare)

    def test_only_exact_immutable_prep_snapshot_can_yield_healthy_and_lag(self):
        result = self.evaluate(self.pinned)
        first, ticket = self.calls
        self.assertEqual(first, "observe")
        self.assertEqual((ticket.stage, ticket.manifest_sha256, ticket.nomination), ("PREP", self.pin, ENTRY))
        with self.assertRaises(FrozenInstanceError):
            ticket.stage = "RUN"
        self.assertEqual(result, self.two_plans)
        self.assertNotEqual(result.healthy, result.lag)

    def test_run_and_run_capable_dispatch_are_refused_before_observation_even_with_matching_digest(self):
        for patch in ({"stage": "RUN"}, {"command": {**self.admitted["command"], "children": ["runner"]}},
                      {"nomination": {**self.admitted["nomination"], "entry_path": "composed_runner.py"}}):
            with self.subTest(patch=patch):
                other = wire({**self.admitted, **patch})
                with self.assertRaises(Refused):
                    self.evaluate(other, approved=other, pin=sha(other))
                self.assertEqual(self.calls, [])

    def test_altered_origin_and_search_order_do_not_reach_fake_setup(self):
        other = deepcopy(self.admitted)
        other["dependencies"][0]["selected"][0]["origin"] = "inert:/shadow/mock_mcp.server"
        with self.assertRaises(Refused):
            self.evaluate(wire(other))
        reordered = {**self.admitted, "search_roots": list(reversed(self.admitted["search_roots"]))}
        with self.assertRaises(Refused):
            self.evaluate(wire(reordered))
        self.assertEqual(self.calls, ["observe", "observe"])

    def test_missing_or_added_distribution_refused_even_when_other_metadata_matches(self):
        for deps in (self.admitted["dependencies"][:-1],
                     self.admitted["dependencies"] + [{
                         "distribution": "new_dist", "installed_sha256": "b" * 64,
                         "selected": [{"module": "extra", "loader": "inert_loader",
                                       "origin": "inert:/vendor/extra", "search_root": "inert:/vendor", "sha256": "b" * 64}],
                     }]):
            other = {**self.admitted, "dependencies": deps}
            with self.assertRaises(Refused):
                self.evaluate(wire(other))
        self.assertEqual(self.calls, ["observe", "observe"])

    def test_failed_or_mutable_observation_never_reaches_fake_setup(self):
        for failed in (RuntimeError("do not surface paths"), None, bytearray(self.pinned), self.pinned + b"\n"):
            with self.assertRaises(Refused):
                self.evaluate(failed)
        self.assertEqual(self.calls, ["observe"] * 4)

    def test_observation_cannot_replace_independently_pinned_approval(self):
        other = wire({**self.admitted, "assets": self.admitted["assets"][:-1]})
        with self.assertRaises(Refused):
            self.evaluate(other, approved=other, pin=self.pin)
        self.assertEqual(self.calls, [])

    def test_interpreter_or_asset_mismatch_blocks_setup(self):
        bad_abi = {**self.admitted, "interpreter": {**self.admitted["interpreter"], "abi": "different"}}
        changed = deepcopy(self.admitted)
        changed["assets"][0]["sha256"] = "b" * 64
        for candidate in (bad_abi, changed):
            with self.assertRaises(Refused):
                self.evaluate(wire(candidate))
        self.assertEqual(self.calls, ["observe", "observe"])


    def test_unconfirmed_fake_pair_is_not_retried_or_returned(self):
        def fail(ticket):
            self.calls.append(ticket.stage)
            raise RuntimeError("partial fake callback")

        with self.assertRaises(Refused):
            prepare_inert(self.pinned, self.pin,
                          read_observed=lambda: self.pinned, fake_prepare=fail)
        self.assertEqual(self.calls, ["PREP"])


if __name__ == "__main__":
    unittest.main()
