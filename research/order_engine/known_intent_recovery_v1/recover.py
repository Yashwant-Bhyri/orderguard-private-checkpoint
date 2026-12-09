"""A scoped, known-intent-only READ. Local closed fixture, not a recovery queue."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
from orderguard_guard.broker import OutcomeUnconfirmed, _fingerprint

CALLERS = {
    "known40": "b6fa6389aab4c349a18569d0695d397f1ba6cd3f93473642a906a9cf3b8818d0",
    "counterfactual39": "0ed81c282157f98fe02b087733702d30dd9c9cdda531f30420da83b52e74e883",
}
NATIVE = ROOT / "research/memory_architecture/w1_paper_order_lifecycle/fixture"
DB_PIN = "6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34"
MAP_PIN = "b19328a22bb166f57155ee89716a87c3a2462446016c134c56d0e777428729ba"
ENROLLED_SCOPE = {"tenant": "DEMO", "book": "A", "mandate_id": "demo-lifecycle-A",
                  "receiver_epoch": "fixture/closed-paper-A/v1"}
SCOPE_MAP = NATIVE / "tape/scope.json"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate field")
        out[k] = v
    return out


def typed(raw):
    if not isinstance(raw, dict) or set(raw) != {"type", "idempotency_key", "request_fingerprint", "reason", "replay"}:
        return None
    if (raw["type"] != "OutcomeUnconfirmed" or not isinstance(raw["reason"], str)
            or type(raw["replay"]) is not bool or not isinstance(raw["idempotency_key"], str)
            or not isinstance(raw["request_fingerprint"], str) or not re.fullmatch("[a-f0-9]{64}", raw["request_fingerprint"])):
        return None
    return OutcomeUnconfirmed(**{k: v for k, v in raw.items() if k != "type"})


def retained(name):
    if not isinstance(name, str) or name not in CALLERS:
        return None
    b = (HERE / "fixture" / (name + ".json")).read_bytes()
    return json.loads(b) if sha(b) == CALLERS[name] else None


def initial():
    return {"schema": "og.known-intent-paper-read/1", "status": "unresolved", "reason": None,
            "native_lookup_attempts": 0, "caller_evidence": None, "local_record": None,
            "original_ack": None, "venue_outcome": None, "remaining_working_units": None,
            "may_send": False, "may_release": False, "new_submissions": 0}


def stop(out, reason):
    return {**out, "reason": reason}


def recover(result, original, caller_receipt):
    out = initial()
    if type(result) is not OutcomeUnconfirmed:
        return stop(out, "typed_unconfirmed_outcome_required")
    if not isinstance(original, dict) or set(original) != {*ENROLLED_SCOPE, "client_order_id", "action"}:
        return stop(out, "complete_original_scope_key_and_payload_required")
    if any(original[k] != v for k, v in ENROLLED_SCOPE.items()):
        return stop(out, "receiver_epoch_or_scope_not_enrolled")
    if not isinstance(original["client_order_id"], str) or not original["client_order_id"] or result.idempotency_key != original["client_order_id"]:
        return stop(out, "original_client_key_mismatch")
    a = original["action"]
    if (not isinstance(a, dict) or set(a) != {"symbol", "side", "quantity", "limit_price"}
            or not isinstance(a["symbol"], str) or not re.fullmatch("[A-Z][A-Z0-9.-]{0,15}", a["symbol"])
            or a["side"] not in ("buy", "sell") or type(a["quantity"]) is not int or not 0 < a["quantity"] <= 2**53 - 1
            or type(a["limit_price"]) not in (int, float) or not 0 < a["limit_price"] <= 1e12):
        return stop(out, "unsupported_or_missing_original_material_fields")
    # Same algorithm + normalized field representation actually used by ReceiverPaperBroker.
    # Native actionHashOf is a DIFFERENT protocol and is verified by its own reader below.
    normalized = {**a, "limit_price": float(a["limit_price"])}
    if _fingerprint(normalized) != result.request_fingerprint:
        return stop(out, "sdk_outcome_does_not_bind_original_action")
    try:
        saved = retained(caller_receipt)
    except (OSError, ValueError):
        saved = None
    if not saved:
        return stop(out, "independently_enrolled_caller_handoff_unavailable")
    exact_original = {**original, "action": normalized}
    if (wire(saved["original"]) != wire(exact_original) or
            wire(saved["result"]) != wire({"type": "OutcomeUnconfirmed", **asdict(result)})):
        return stop(out, "caller_handoff_does_not_match_original")
    out["caller_evidence"] = {"origin": saved["origin"], "sha256": CALLERS[caller_receipt],
                              "caller_cut": saved["caller_clock"], "scope": ENROLLED_SCOPE,
                              "original_client_order_id": result.idempotency_key}
    # A caller's hash is not a trust root. Only these pre-enrolled local files may be read.
    command = ["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)(deny file-write*)",
               "node", str(ROOT / "receiver/bridge/paper-v2-shadow.mjs"), "--snapshot", str(NATIVE / "held.sqlite"),
               "--sha256", DB_PIN, "--read-scope", str(SCOPE_MAP)]
    envelope = {"v": "og-paper-shadow/1", **{k: original[k] for k in ("tenant", "book", "mandate_id", "client_order_id")},
                "action": normalized}
    try:
        if sha(SCOPE_MAP.read_bytes()) != MAP_PIN:
            return stop(out, "closed_native_scope_enrollment_changed")
        out["native_lookup_attempts"] = 1
        run = subprocess.run(command, input=wire(envelope), capture_output=True, timeout=15, check=True)
        d = json.loads(run.stdout)
        if (d["mode"] != "shadow_read_only" or d["new_effect"] is not False or d["grants_authority"] is not False
                or d["request_id"] != result.idempotency_key):
            return stop(out, "native_response_contract_not_met")
        if d["status"] != "observed":
            return stop(out, {"action_binding_mismatch": "native_original_action_does_not_match",
                              "no_attributable_order_evidence": "no_local_record_at_this_cut_not_proof_of_absence"
                              }.get(d["reason"], "native_evidence_withheld"))
        p, event, state = d["provenance"], d["original_economic_event"], d["current_disposition"]
        if (p["physical_sha256"] != DB_PIN or event["order_id"] != state["order_id"]
                or p["head"] != state["current_native_head"] or event["seq"] > p["head"]["seq"]
                or d["original_delivery"] is not None or d["acknowledged_frontier"] is not None):
            return stop(out, "native_evidence_not_bound_at_this_cut")
        out["local_record"] = {"source": "closed-native-paper-snapshot", "snapshot_sha256": DB_PIN,
                               "as_of": {"domain": "native-paper-commit-head", **p["head"]},
                               "original_economic_event": event, "local_status_at_cut": state["native_status"],
                               "local_reserved_cents_at_cut": state["order_residual_reserved_cents"]}
        return {**out, "status": "local_record_observed_external_outcome_unresolved", "reason": "exact_original_local_paper_evidence_only"}
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        return stop(out, "native_evidence_unavailable")


def demo(name):
    # Demonstration constructs caller *inputs*. recover() never fetches a missing original.
    ctrl = name == "native-mismatch"
    key = "counterfactual39" if ctrl else "known40"
    d = retained(key)
    o = d["original"] if name != "no-binding" else None
    if name == "wrong-payload":
        o = {**o, "action": {**o["action"], "quantity": 39}}
    return {"result": d["result"], "original": o, "caller_receipt": None if name == "no-caller-evidence" else key}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("case", choices=("known", "wrong-payload", "native-mismatch", "no-binding", "no-caller-evidence", "stdin"))
    ap.add_argument("--brief", action="store_true", help="display an operator summary rather than JSON")
    args = ap.parse_args()
    try:
        if args.case == "stdin":
            b = sys.stdin.buffer.read(16385)
            if len(b) > 16384:
                raise ValueError("input too large")
            req = json.loads(b, object_pairs_hook=unique)
        else:
            req = demo(args.case)
        if not isinstance(req, dict) or set(req) != {"result", "original", "caller_receipt"}:
            raise ValueError("invalid input shape")
        out = recover(typed(req["result"]), req["original"], req["caller_receipt"])
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        out = stop(initial(), "input_or_caller_enrollment_unavailable")
    if args.brief:
        if out["local_record"]:
            local = out["local_record"]
            dollars, cents = divmod(local["local_reserved_cents_at_cut"], 100)
            print(f"Original paper request {out['caller_evidence']['original_client_order_id']}: "
                  f"{local['local_status_at_cut']} at local commit {local['as_of']['seq']}, "
                  f"${dollars:,}.{cents:02d} reserved at that snapshot.")
        else:
            print({"complete_original_scope_key_and_payload_required": "Original scope, client key, and complete request are required.",
                   "independently_enrolled_caller_handoff_unavailable": "No enrolled caller handoff survives to bind that request.",
                   "sdk_outcome_does_not_bind_original_action": "The supplied request differs from the SDK's original uncertain request.",
                   "native_original_action_does_not_match": "The local record for that key belongs to different request terms."
                   }.get(out["reason"], "No attributable local record can be shown: " + out["reason"]) +
                  f" Native lookups attempted: {out['native_lookup_attempts']}.")
        print("Original acknowledgment, venue outcome and working quantity are unknown. No resend or release.")
    else:
        print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
