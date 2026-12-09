"""Verify the public stdin handoff in a fresh process; and count actual reader invocations."""
import hashlib
import json
import subprocess
import sys
from unittest.mock import patch

import recover as r


def test():
    db = r.NATIVE / "held.sqlite"
    before = hashlib.sha256(db.read_bytes()).hexdigest()
    assert before == r.DB_PIN
    real = subprocess.run
    expected = [("known", 1, "exact_original_local_paper_evidence_only"),
                ("wrong-payload", 0, "sdk_outcome_does_not_bind_original_action"),
                ("native-mismatch", 1, "native_original_action_does_not_match"),
                ("no-binding", 0, "complete_original_scope_key_and_payload_required"),
                ("no-caller-evidence", 0, "independently_enrolled_caller_handoff_unavailable"),
                ("wrong-scope", 0, "receiver_epoch_or_scope_not_enrolled"),
                ("wrong-key", 0, "original_client_key_mismatch"),
                ("borrowed", 0, "caller_handoff_does_not_match_original")]
    for name, n, reason in expected:
        req = r.demo(name if name in ("known", "wrong-payload", "native-mismatch", "no-binding", "no-caller-evidence") else "known")
        if name == "wrong-scope":
            req["original"]["book"] = "B"
        if name == "wrong-key":
            req["original"]["client_order_id"] = "replacement"
        if name == "borrowed":
            req["caller_receipt"] = "counterfactual39"
        # Independently count actual shadow subprocess starts; don't trust reported count alone.
        with patch.object(r.subprocess, "run", wraps=real) as instrumented:
            result = r.recover(r.typed(req["result"]), req["original"], req["caller_receipt"])
            assert instrumented.call_count == n
            for call in instrumented.call_args_list:
                assert call.args[0][4].endswith("/receiver/bridge/paper-v2-shadow.mjs")
                assert "(deny network*)(deny file-write*)" in call.args[0][2]
        proc = real([sys.executable, "-B", str(r.HERE / "recover.py"), "stdin"],
                    input=r.wire(req), capture_output=True, check=True)
        assert json.loads(proc.stdout) == result
        assert result["reason"] == reason and result["native_lookup_attempts"] == n
        assert all(result[k] is None for k in ("original_ack", "venue_outcome", "remaining_working_units"))
        assert result["may_send"] is result["may_release"] is False and result["new_submissions"] == 0
        if name == "known":
            local = result["local_record"]
            assert (local["local_status_at_cut"], local["local_reserved_cents_at_cut"], local["as_of"]["seq"]) == ("held", 40000, 1)
            assert local["original_economic_event"]["event_sha256"] == local["as_of"]["hash"]
        else:
            assert result["local_record"] is None
    for units, name in [(40, "known40"), (39, "counterfactual39")]:
        new = real([sys.executable, "-B", str(r.HERE / "capture_fixture.py"), str(units)], capture_output=True, check=True)
        assert hashlib.sha256(new.stdout).hexdigest() == r.CALLERS[name]
    assert hashlib.sha256(db.read_bytes()).hexdigest() == before
    print("8/8 public handoffs reproduced across fresh processes; actual shadow calls 1,0,1,0,0,0,0,0.")
    print("2/2 original typed SDK caller handoffs reproduced on a zero-transport double; snapshot unchanged.")


if __name__ == "__main__":
    test()
