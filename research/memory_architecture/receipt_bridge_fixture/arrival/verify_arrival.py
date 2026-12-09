"""Fail-stop probe after local delivery, before separately importing receiver's ACK."""
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from harness import CANDIDATE, PIN

S = {"tenant": "receipt-fixture", "book": "A", "role": "review"}
B = dict(S, book="B")
RECEIVER = "synthetic-spool-receiver"
PRIMARY = dict(scope=S, packet="p", attempt="a", recipient=RECEIVER)
TARGETS = [(S, "p", "a"), (S, "p", "retry"), (S, "twin", "b"), (B, "p", "a")]
# Opaque request: this delivery-only probe deliberately makes no read-cut/source-selection claim.
BODY = "OG/SYNTHETIC-DELIVERY-1\r\nobservation=演示\r\nscope=delivery-proof-only\r\n".encode()
ORIGINAL = "b0170d017eaf79773a9922a963788773914f0741c75a1c6e9a42ae28db8379b1"
sha = lambda data: hashlib.sha256(data).hexdigest()


def need(ok, why):
    if not ok: raise RuntimeError(str(why))


def cli(folder, request, expect_ok=True):
    out = subprocess.run([sys.executable, "-B", str(CANDIDATE), str(folder/"ledger.db"),
                          "--trust-json", str(folder/"trust.json")], check=True,
                         input=json.dumps(request)+"\n", timeout=10, text=True, capture_output=True).stdout
    obj = json.loads(out)
    need(obj["ok"] == expect_ok, (request.get("op"), expect_ok, obj.get("error")))
    return obj["result"] if expect_ok else obj["error"]


def capture(folder, scope, packet):
    return cli(folder, dict(scope=scope, op="capture", packet=packet, recipient=RECEIVER, cut=0,
                            boundary="model_request", body_b64=base64.b64encode(BODY).decode()))["commit"]


def states(folder):
    return [cli(folder, dict(scope=s, op="status", packet=p, attempt=a)) for s,p,a in TARGETS]


def resign(ack, key):
    # Independent serialization for negative fixtures; keys never persist beyond one test run.
    sc = ack["scope"]
    parts = ["og-ack-v1", sc["tenant"], sc["book"], sc["role"]]
    parts += [ack[k] for k in ("packet", "attempt", "recipient", "digest")]
    msg = json.dumps(parts, separators=(",", ":"), ensure_ascii=True).encode()
    return dict(ack, mac=hmac.new(key, msg, "sha256").hexdigest())


def crash_producer(folder):
    need(sha(CANDIDATE.read_bytes()) == PIN, "unreviewed candidate")
    for s, p, a in TARGETS:
        if a != "retry": capture(folder, s, p)
        cli(folder, dict(scope=s, op="send", packet=p, attempt=a))
    subprocess.run([sys.executable, "-B", str(HERE/"receiving_fixture.py"), str(folder),
                    json.dumps(PRIMARY)], input=BODY, check=True, timeout=10)
    # Receiving child exited completely and flushed both files. No ACK request has been imported.
    os._exit(72)


def run():
    need(sha(CANDIDATE.read_bytes()) == PIN, "unreviewed candidate")
    need(sha((HERE.parent/"evidence.json").read_bytes()) == ORIGINAL, "original report changed")
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        key = secrets.token_bytes(32)
        (folder/"fixture-only.key").write_bytes(key)
        # Deliberately same fixture key across two scopes, to test scope binding in the signed content.
        (folder/"trust.json").write_text(json.dumps([dict(scope=s, recipient=RECEIVER, key_hex=key.hex())
                                                     for s in (S,B)]))
        died = subprocess.run([sys.executable, "-B", __file__, "producer", tmp], timeout=30)
        need(died.returncode == 72, "fail-stop point not reached")
        observed = (folder/"arrived.wire").read_bytes()
        need(observed == BODY, "receiver bytes != fixture bytes")
        ack = json.loads((folder/"pending-ack.json").read_text())
        need({k:v for k,v in ack.items() if k not in ("mac",)} ==
             dict(PRIMARY, op="ack", digest=sha(observed)), "spool metadata mismatch")
        archive = cli(folder, dict(scope=S, op="packet", packet="p"))
        need(base64.b64decode(archive["body_b64"], validate=True) == observed, "archive differs")
        before = states(folder)
        need(all(st["status"] == "sent_unconfirmed" and st["ack_commit"] is None and
                 st["human_read"] is None for st in before), "receipt advanced before import")
        last_send = max(st["sent_commit"] for st in before)
        # Two packets have identical bytes; two scopes use identical packet/attempt IDs and key.
        mutants = {
            "wrong_signer": resign(ack, bytes(byte ^ 255 for byte in key)),
            "rebind_same_body_retry": dict(ack, attempt="retry"),
            "rebind_same_body_packet_and_attempt": dict(ack, packet="twin", attempt="b"),
            "rebind_same_ids_and_key_other_book": dict(ack, scope=B),
            "right_key_wrong_digest": resign(dict(ack, digest=sha(observed+b" ")), key),
            "right_key_wrong_recipient": resign(dict(ack, recipient="different-endpoint"), key),
            "right_key_unknown_attempt": resign(dict(ack, attempt="never-sent"), key),
        }
        for label, mutant in mutants.items():
            cli(folder, mutant, expect_ok=False)
            need(states(folder) == before, label + " changed visible attempt history")
        accepted = cli(folder, ack)
        need(accepted["commit"] == last_send+1 and accepted["status"] == "delivery_confirmed" and
             accepted["human_read"] is None, "missing or extra commits before real ACK")
        after = states(folder)
        need(after[0] == dict(before[0], status="delivery_confirmed", ack_commit=accepted["commit"]) and
             after[1:] == before[1:], "upgraded incorrect attempt")
        cli(folder, ack, expect_ok=False)
        need(states(folder) == after, "duplicate receipt rewrote history")
        tail = capture(folder, S, "next-event")
        need(tail == accepted["commit"] + 1, "duplicate receipt silently allocated an extra commit")
        # Another real receiver signs what arrived after a one-byte downstream truncation.
        # It has the right key/IDs, but cannot confirm a different archived byte sequence.
        damaged = folder / "damaged"
        damaged.mkdir()
        (damaged/"fixture-only.key").write_bytes(key)
        bad_envelope = dict(PRIMARY, packet="next-event", attempt="damaged")
        cli(folder, dict(op="send", scope=S, packet="next-event", attempt="damaged"))
        subprocess.run([sys.executable, "-B", str(HERE/"receiving_fixture.py"), str(damaged),
                        json.dumps(bad_envelope)], input=BODY[:-1], check=True, timeout=10)
        damaged_ack = json.loads((damaged/"pending-ack.json").read_text())
        need((damaged/"arrived.wire").read_bytes() == BODY[:-1] and
             damaged_ack["digest"] == sha(BODY[:-1]), "damaged sink did not see truncated bytes")
        cli(folder, damaged_ack, expect_ok=False)
        damaged_state = cli(folder, dict(op="status", scope=S, packet="next-event", attempt="damaged"))
        need(damaged_state["ack_commit"] is None and damaged_state["status"] == "sent_unconfirmed" and
             damaged_state["human_read"] is None, "wrong-content sink ACK upgraded delivery")
        return {"right_receiver_signed_actual_truncated_wire":"rejected; sent_unconfirmed",
                "boundary":"local synthetic receiving process only", "candidate_sha256":PIN,
                "first_report_sha256_unchanged":ORIGINAL, "producer_exit_after_receiver_flush":72,
                "receiver_and_archived_bytes":len(observed),"receiver_sha256":sha(observed),
                "before_receipt_import":"4/4 sent_unconfirmed despite direct local receiver evidence for primary",
                "mutation_controls":sorted(mutants), "mutation_controls_rejected":len(mutants),
                "duplicate_rejected_without_commit":True,"valid_ack_commit":accepted["commit"],
                "last_send_commit":last_send,"next_new_capture_commit":tail,
                "after_reopen":[{"book":s["book"],"packet":p,"attempt":a,"status":st["status"],
                                 "human_read":st["human_read"]} for (s,p,a),st in zip(TARGETS,after)]}


if __name__ == "__main__":
    if len(sys.argv) > 1: crash_producer(Path(sys.argv[2]))
    else: print(json.dumps(run(), sort_keys=True, indent=2))
