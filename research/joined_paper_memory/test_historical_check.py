"""Guard regressions. Fabricated observations only exercise the discriminator."""
from contextlib import redirect_stdout
from copy import deepcopy
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import historical_check as h


def fixture():
    requests = {
        "setup_proposal_posts": {"target": 2, "foreign": 1}, "setup_other_action_posts": 0,
        "read_http_requests": 0, "read_proposal_posts": 0, "read_other_action_posts": 0,
    }
    def phase(pid, quote, seq, reader="EVIDENCE_RESOLVED", consumer="EVIDENCE_RESOLVED"):
        return {"child_pid": pid, "wire_response_sha256": "a" * 64, "reader_quote": quote,
                "reader_status": reader, "consumer_status": consumer,
                "observed_memory_frontier": {"sequence": seq},
                "attached_proof": {"quote": quote, "span_sha256": sha256(quote.encode()).hexdigest(),
                                   "source_sha256": "a" * 64} if consumer == "EVIDENCE_RESOLVED" else None}
    observed = {
        "prior": phase(1, h.PREVIOUS, 2), "lag": phase(2, None, 3, "PUBLICATION_LAG", "PUBLICATION_LAG"),
        "corrected": phase(3, h.CORRECTED, 3),
        "foreign_same_order": phase(4, h.PREVIOUS, 2, "EVIDENCE_RESOLVED", "WITHHELD_WRONG_STOCK_BINDING"),
        **{name: phase(pid, h.SIBLING, 2) for pid, name in
           enumerate(("sibling_prior", "sibling_during_lag", "sibling_after"), 5)},
    }
    transplant = {"own_scope_status": "STOCK_HISTORICAL_BINDING_MATCH",
                  "target_scope_status": "STOCK_BINDING_WITHHELD", "target_scope_reason": "STOCK_SCOPE_PIN_MISMATCH",
                  "target_binding": None, "mcp_invocations_attempted_before_refusal": 0}
    memory = {
        "status": "JOINED_STOCK_HISTORICAL_IDENTITY_AND_FICTIONAL_MEMORY",
        "memory_source_origin": "SYNTHETIC_HOST_ENROLLED_CONTEXT",
        "sibling_kind": "SAME_BOOK_INDEPENDENT_MEMORY_WRITER", "mcp_phase_count": 7,
        "authorizes_action": False, "proves_model_receipt": False, "proves_current_hold_or_economics": False,
        "observed": observed, "stock_transplant_control": {x: deepcopy(transplant) for x in h.TRANSPLANTS},
    }
    economics = {
        "unchanged": True, "cashBalance": "unobserved", "receiverSends": "unobserved",
        "books": {k: {"counts": {"cancelled": 0, "filled": 0, "held": count},
                      "grossNotionalUsdCents": {"cancelled": 0, "filled": 0, "held": gross},
                      "target": {"status": "held", "notionalUsdCents": subject}}
                  for k, (count, gross, subject) in h.EXPECTED_BOOKS.items()},
    }
    refusal = {"status": "JOINED_MEMORY_WITHHELD", "reason": "TARGET_STOCK_BINDING_WITHHELD",
               "mcp_invocations_attempted": 0, "authorizes_action": False}
    return {
        "schema": "og.joined-paper-memory/v1", "paper_base": h.PAPER_PIN, "memory_base": h.MEMORY_PIN,
        "claims": {"default_product_integration": False, "live_freshness": False,
                   "model_reasoning": False, "trading_authority": False},
        "network_control": {"boundary": "macos-sandbox-exec-deny-network", "profile_sha256": "b" * 64,
                            "loopback_control": "connected_and_observed",
                            "confined_loopback_control": "permission_denied_no_connection_observed"},
        "receiver_ingress": {"schema": h.INGRESS_SCHEMA, "observation": "independent_loopback_listener",
                             "runs": [deepcopy(requests), deepcopy(requests)]},
        "economics": [deepcopy(economics), deepcopy(economics)], "closed_ledger_images_unchanged": 4,
        "memory_evidence": memory, "executable_refusals": {x: deepcopy(refusal) for x in h.REFUSALS},
    }


class HistoricalCheck(unittest.TestCase):
    def main(self, args):
        stream = io.StringIO()
        with redirect_stdout(stream):
            rc = h.main(args)
        return rc, json.loads(stream.getvalue())

    def test_default_returns_before_prerequisites_or_fixture(self):
        with patch.object(h, "_fixed_runner", side_effect=AssertionError("candidate must not be imported")) as start:
            self.assertEqual(self.main([]), (3, {
                "status": "HISTORICAL_FIXTURE_BLOCKED", "reason": "EXPLICIT_OPT_IN_REQUIRED",
                "authorizes_action": False,
            }))
        start.assert_not_called()

    def test_cli_accepts_no_capture_paths_or_abbreviated_opt_in(self):
        script = Path(h.__file__).resolve()
        for args in (["--enable-historical-che"], ["--enable-historical-check", "--capture", "arbitrary.json"]):
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, "-B", str(script), *args], capture_output=True, check=False)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")

    def test_unsupported_host_is_prerequisite_before_import(self):
        with patch.object(h.sys, "platform", "linux"), patch.object(
            h.importlib.util, "spec_from_file_location", side_effect=AssertionError("candidate started")
        ):
            code, value = self.main(["--enable-historical-check"])
        self.assertEqual((code, value["reason"]), (3, "VERIFIED_MACOS_SANDBOX_REQUIRED"))

    def test_missing_candidate_and_contradicted_run_are_distinct(self):
        with patch.object(h, "_fixed_runner", side_effect=h.Prerequisite("DIRECT_RECEIVER_INGRESS_CANDIDATE_REQUIRED")):
            code, value = self.main(["--enable-historical-check"])
        self.assertEqual((code, value["status"]), (3, "HISTORICAL_FIXTURE_BLOCKED"))
        fake_candidate = SimpleNamespace(run=lambda *, observe_ingress: {"status": "claimed_pass"})
        with patch.object(h, "_fixed_runner", return_value=fake_candidate), patch("network_boundary.verify_and_wrap"):
            code, value = self.main(["--enable-historical-check"])
        self.assertEqual((code, value["status"]), (1, "HISTORICAL_FIXTURE_CONTRADICTED"))

    def test_explicit_interface_invokes_only_fixed_observed_mode(self):
        with patch.object(h, "_fixed_runner") as implementation, patch("network_boundary.verify_and_wrap") as boundary:
            implementation.return_value.run.return_value = fixture()
            code, value = self.main(["--enable-historical-check"])
            implementation.return_value.run.assert_called_once_with(observe_ingress=True)
            boundary.assert_called_once()
        self.assertEqual((code, value["status"]), (0, "HISTORICAL_FIXTURE_ACCEPTED"))
        self.assertFalse(value["authorizes_action"])
        self.assertFalse(value["default_product_enabled"])

    def test_no_denial_control_substitute_for_measured_ingress(self):
        report = fixture()
        report.pop("receiver_ingress")
        with self.assertRaisesRegex(h.Contradiction, "DIRECT_RECEIVER_INGRESS_MISSING_OR_UNVERIFIED"):
            h._accept(report)

    def test_counters_bind_exact_hold_setup_and_all_reads(self):
        for key, mutate, expected in (
            ("proposal-count", lambda x: x["setup_proposal_posts"].update(target=1), "RECEIVER_SETUP_POST_COUNTS_DISAGREE"),
            ("unexpected-post", lambda x: x.update(read_other_action_posts=1), "UNEXPECTED_RECEIVER_INGRESS_DURING_READS"),
            ("unexpected-read", lambda x: x.update(read_http_requests=1), "UNEXPECTED_RECEIVER_INGRESS_DURING_READS"),
            ("boolean-zero", lambda x: x.update(read_proposal_posts=False), "UNEXPECTED_RECEIVER_INGRESS_DURING_READS"),
        ):
            with self.subTest(key=key):
                report = fixture()
                mutate(report["receiver_ingress"]["runs"][1])
                with self.assertRaisesRegex(h.Contradiction, expected):
                    h._accept(report)

    def test_refusals_must_execute_no_memory_and_economics_must_match(self):
        report = fixture()
        report["executable_refusals"]["same_book_other_review"]["mcp_invocations_attempted"] = 1
        with self.assertRaisesRegex(h.Contradiction, "WRONG_REVIEW_OR_GENERATION_REACHED_MEMORY"):
            h._accept(report)
        report = fixture()
        report["economics"][0]["books"]["target"]["grossNotionalUsdCents"]["filled"] = 10
        with self.assertRaisesRegex(h.Contradiction, "HELD_ORDERS_OR_ECONOMICS_DISAGREE"):
            h._accept(report)
