"""Explicit, fixed historical paper/Memory acceptance fixture; default is blocked."""

import argparse
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER_PIN = "27c66b030ecaab80948161d2283b668b94d9fedd"
MEMORY_PIN = "21d4a4b8c9bc19f294b75f60be10edc6df1f22d0"
INGRESS_SCHEMA = "og.joined-paper-ingress/v1"
HEX = re.compile(r"[a-f0-9]{64}")
PREVIOUS = "Fictional context limit = 25 cartons."
CORRECTED = "Fictional context limit = 15 cartons."
SIBLING = "Independent fictional context remains unchanged."
TRANSPLANTS = ("same_order_foreign_book", "same_order_same_book_other_generation")
REFUSALS = ("same_book_other_review", "same_book_new_generation")
EXPECTED_BOOKS = {
    "target": (2, 50000, 20000), "sibling": (2, 50000, 30000), "foreign": (1, 20000, 20000),
}


class Prerequisite(RuntimeError):
    """The fixed fixture is unavailable; no result may pass."""


class Contradiction(RuntimeError):
    """A required observed fact disagrees with the frozen acceptance contract."""


def _need(ok, reason):
    if not ok:
        raise Contradiction(reason)


def _has_shape(value, *names):
    return type(value) is dict and set(value) == set(names)


def _integer(value, expected):
    return type(value) is int and value == expected


def _number_map(value, expected):
    return (type(value) is dict and value.keys() == expected.keys()
            and all(_integer(value[k], v) for k, v in expected.items()))


def _digest(value):
    return type(value) is str and HEX.fullmatch(value) is not None


def _fixed_runner():
    # Deliberately called only after the exact opt-in flag. On an unsupported
    # host even the candidate module is not imported.
    if sys.platform != "darwin" or not os.access("/usr/bin/sandbox-exec", os.X_OK):
        raise Prerequisite("VERIFIED_MACOS_SANDBOX_REQUIRED")
    if shutil.which("node") is None or not (ROOT / "node_modules/tsx/package.json").is_file():
        raise Prerequisite("LOCAL_NODE_AND_TSX_REQUIRED")
    if importlib.util.find_spec("mcp") is None:
        raise Prerequisite("LOCAL_PYTHON_MCP_REQUIRED")
    filenames = ("run_joined.py", "network_boundary.py", "memory_journey.py",
                 "stock_fixture.mjs", "verify_economics.py")
    for name in filenames:
        checked = HERE / name
        if not checked.is_file() or checked.is_symlink():
            raise Prerequisite("PINNED_JOINED_CANDIDATE_REQUIRED")
    spec = importlib.util.spec_from_file_location("_orderguard_fixed_joined", HERE / "run_joined.py")
    if spec is None or spec.loader is None:
        raise Prerequisite("PINNED_JOINED_CANDIDATE_REQUIRED")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    if getattr(runner, "PAPER_PIN", None) != PAPER_PIN or getattr(runner, "MEMORY_PIN", None) != MEMORY_PIN:
        raise Prerequisite("PINNED_JOINED_CANDIDATE_REQUIRED")
    if getattr(runner, "RECEIVER_INGRESS_SCHEMA", None) != INGRESS_SCHEMA:
        raise Prerequisite("DIRECT_RECEIVER_INGRESS_CANDIDATE_REQUIRED")
    return runner


def _check_ingress(data):
    _need(_has_shape(data, "schema", "observation", "runs")
          and data["schema"] == INGRESS_SCHEMA
          and data["observation"] == "independent_loopback_listener"
          and type(data["runs"]) is list and len(data["runs"]) == 2,
          "DIRECT_RECEIVER_INGRESS_MISSING_OR_UNVERIFIED")
    for run in data["runs"]:
        _need(_has_shape(run, "setup_proposal_posts", "setup_other_action_posts",
                         "read_http_requests", "read_proposal_posts", "read_other_action_posts")
              and _number_map(run["setup_proposal_posts"], {"target": 2, "foreign": 1})
              and _integer(run["setup_other_action_posts"], 0),
              "RECEIVER_SETUP_POST_COUNTS_DISAGREE")
        _need(all(_integer(run[name], 0) for name in
                  ("read_http_requests", "read_proposal_posts", "read_other_action_posts")),
              "UNEXPECTED_RECEIVER_INGRESS_DURING_READS")


def _check_economics(rows, image_count):
    _need(_integer(image_count, 4) and type(rows) is list and len(rows) == 2,
          "CLOSED_LEDGER_WITNESSES_MISSING")
    for row in rows:
        _need(row.get("unchanged") is True and row.get("cashBalance") == "unobserved"
              and row.get("receiverSends") == "unobserved"
              and type(row.get("books")) is dict and row["books"].keys() == EXPECTED_BOOKS.keys(),
              "INDEPENDENT_LEDGER_WITNESSES_DISAGREE")
        for label, (count, gross, subject) in EXPECTED_BOOKS.items():
            book = row["books"][label]
            _need(_number_map(book.get("counts"), {"cancelled": 0, "filled": 0, "held": count})
                  and _number_map(book.get("grossNotionalUsdCents"), {"cancelled": 0, "filled": 0, "held": gross})
                  and book.get("target", {}).get("status") == "held"
                  and _integer(book["target"].get("notionalUsdCents"), subject),
                  "HELD_ORDERS_OR_ECONOMICS_DISAGREE")


def _proof_matches(record, quote):
    proof = record["attached_proof"]
    return (
        type(proof) is dict and record["reader_status"] == record["consumer_status"] == "EVIDENCE_RESOLVED"
        and record["reader_quote"] == proof.get("quote") == quote
        and proof.get("span_sha256") == sha256(quote.encode("utf-8")).hexdigest()
        and _digest(proof.get("source_sha256"))
    )


def _check_memory(memory, refusals):
    phases = {
        "prior", "lag", "corrected", "foreign_same_order",
        "sibling_prior", "sibling_during_lag", "sibling_after",
    }
    _need(memory.get("status") == "JOINED_STOCK_HISTORICAL_IDENTITY_AND_FICTIONAL_MEMORY"
          and memory.get("memory_source_origin") == "SYNTHETIC_HOST_ENROLLED_CONTEXT"
          and memory.get("sibling_kind") == "SAME_BOOK_INDEPENDENT_MEMORY_WRITER"
          and _integer(memory.get("mcp_phase_count"), 7)
          and all(memory.get(k) is False for k in
                  ("authorizes_action", "proves_model_receipt", "proves_current_hold_or_economics")),
          "JOINED_MEMORY_BOUNDARY_DISAGREES")
    observed = memory["observed"]
    _need(type(observed) is dict and set(observed) == phases, "MEMORY_PHASES_MISSING")
    pids = [row.get("child_pid") for row in observed.values()]
    _need(all(type(pid) is int and pid > 0 for pid in pids) and len(set(pids)) == 7
          and all(_digest(row.get("wire_response_sha256")) for row in observed.values()),
          "FRESH_MEMORY_WIRE_WITNESS_MISSING")
    prior, lag, corrected = (observed[k] for k in ("prior", "lag", "corrected"))
    _need(_proof_matches(prior, PREVIOUS) and _proof_matches(corrected, CORRECTED)
          and lag["reader_status"] == lag["consumer_status"] == "PUBLICATION_LAG"
          and lag["reader_quote"] is None and lag["attached_proof"] is None
          and _integer(prior["observed_memory_frontier"]["sequence"], 2)
          and _integer(lag["observed_memory_frontier"]["sequence"], 3)
          and lag["observed_memory_frontier"] == corrected["observed_memory_frontier"],
          "MEMORY_CORRECTION_OR_LAG_DISAGREES")
    siblings = [observed[k] for k in ("sibling_prior", "sibling_during_lag", "sibling_after")]
    _need(all(_proof_matches(row, SIBLING)
              and row["attached_proof"] == siblings[0]["attached_proof"]
              and row["observed_memory_frontier"] == siblings[0]["observed_memory_frontier"] for row in siblings),
          "UNRELATED_REVIEW_CHANGED_OR_UNVERIFIED")
    other = observed["foreign_same_order"]
    _need(other["reader_status"] == "EVIDENCE_RESOLVED"
          and other["consumer_status"] == "WITHHELD_WRONG_STOCK_BINDING"
          and other["reader_quote"] == PREVIOUS and other["attached_proof"] is None,
          "FOREIGN_EVIDENCE_NOT_WITHHELD")
    for label in TRANSPLANTS:
        arm = memory["stock_transplant_control"][label]
        _need(arm.get("own_scope_status") == "STOCK_HISTORICAL_BINDING_MATCH"
              and arm.get("target_scope_status") == "STOCK_BINDING_WITHHELD"
              and arm.get("target_scope_reason") == "STOCK_SCOPE_PIN_MISMATCH"
              and "target_binding" in arm and arm["target_binding"] is None
              and _integer(arm.get("mcp_invocations_attempted_before_refusal"), 0),
              "STOCK_TRANSPLANT_REFUSAL_DISAGREES")
    _need(type(refusals) is dict and set(refusals) == set(REFUSALS), "FULL_ENTRYPOINT_REFUSALS_MISSING")
    for arm in refusals.values():
        _need(_has_shape(arm, "status", "reason", "mcp_invocations_attempted", "authorizes_action")
              and arm["status"] == "JOINED_MEMORY_WITHHELD" and arm["reason"] == "TARGET_STOCK_BINDING_WITHHELD"
              and _integer(arm["mcp_invocations_attempted"], 0) and arm["authorizes_action"] is False,
              "WRONG_REVIEW_OR_GENERATION_REACHED_MEMORY")


def _accept(result):
    _need(result.get("schema") == "og.joined-paper-memory/v1"
          and result.get("paper_base") == PAPER_PIN and result.get("memory_base") == MEMORY_PIN,
          "JOINED_CANDIDATE_RECEIPT_DISAGREES")
    claims = result.get("claims")
    _need(_has_shape(claims, "default_product_integration", "live_freshness", "model_reasoning", "trading_authority")
          and all(v is False for v in claims.values()), "UNSUPPORTED_PRODUCT_OR_AUTHORITY_CLAIM")
    network = result.get("network_control", {})
    _need(network.get("boundary") == "macos-sandbox-exec-deny-network"
          and network.get("loopback_control") == "connected_and_observed"
          and network.get("confined_loopback_control") == "permission_denied_no_connection_observed"
          and _digest(network.get("profile_sha256")), "FRESH_NETWORK_BOUNDARY_WITNESS_MISSING")
    _check_ingress(result.get("receiver_ingress"))
    _check_economics(result.get("economics"), result.get("closed_ledger_images_unchanged"))
    _check_memory(result["memory_evidence"], result["executable_refusals"])
    return {
        "status": "HISTORICAL_FIXTURE_ACCEPTED",
        "mode": "explicit_disposable_paper_only",
        "read_ingress_scope": "fixed_monitored_loopback_endpoints",
        "setup_proposal_posts_per_fixture": {"target": 2, "foreign": 1},
        "fixture_count": 2, "closed_ledger_images_unchanged": 4,
        "read_http_requests_per_fixture": [0, 0],
        "fresh_memory_processes": 7,
        "exact_fictional_correction": [PREVIOUS, CORRECTED],
        "paper_authority": False, "authorizes_action": False,
        "default_product_enabled": False, "proves_model_receipt": False,
        "proves_current_hold_or_economics": False,
    }


def _status(status, reason):
    return {"status": status, "reason": reason, "authorizes_action": False}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--enable-historical-check", action="store_true",
                        help="run only the fixed, disposable macOS paper integration fixture")
    args = parser.parse_args(argv)
    if not args.enable_historical_check:
        print(json.dumps(_status("HISTORICAL_FIXTURE_BLOCKED", "EXPLICIT_OPT_IN_REQUIRED")))
        return 3
    try:
        runner = _fixed_runner()
        # Import only from this reviewed source tree after opt-in preflight.
        from network_boundary import NetworkBoundaryError, verify_and_wrap

        # Verify the required host capability independently before stock setup:
        # this tiny probe does not run the fixture or any Memory tool.
        try:
            verify_and_wrap([sys.executable, "-I", "-S", "-B", "-c", "pass"])
            result = _accept(runner.run(observe_ingress=True))
        except NetworkBoundaryError as exc:
            raise Prerequisite("VERIFIED_MACOS_SANDBOX_REQUIRED") from exc
    except Prerequisite as exc:
        print(json.dumps(_status("HISTORICAL_FIXTURE_BLOCKED", str(exc))))
        return 3
    except Contradiction as exc:
        print(json.dumps(_status("HISTORICAL_FIXTURE_CONTRADICTED", str(exc))))
        return 1
    except RuntimeError:
        print(json.dumps(_status("HISTORICAL_FIXTURE_CONTRADICTED", "FIXED_FIXTURE_EXECUTION_FAILED")))
        return 1
    except (AttributeError, KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        print(json.dumps(_status("HISTORICAL_FIXTURE_CONTRADICTED", "INCOMPLETE_OR_INVALID_OBSERVATIONS")))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
