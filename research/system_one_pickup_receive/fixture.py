"""Hand-authored fictional P3-format wires. Not a pickup emulator or producer."""
import hashlib
import json

SCOPE = {"tenant": "fictional-observatory", "book": "lens-log", "generation": "j6"}
REVIEW, DEPENDENCY, PRODUCER = "review-lens-screen", "screen-separation", "fictional-lens-curator"


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def line(value):
    return wire(value) + b"\n"


def freeze_receipt(packet):
    body = {k: v for k, v in packet.items() if k != "receipt_sha256"}
    return {**body, "receipt_sha256": sha(wire(body))}


def build():
    source_text = {}

    def span(seq, arrival, key, kind, prefix, quote, suffix):
        # Multibyte prefix and a repeated literal elsewhere disambiguate the slice.
        original = prefix + quote + suffix
        raw, fragment, offset = original.encode(), quote.encode(), len(prefix.encode())
        source_text[arrival] = original
        return {"seq": seq, "arrival_id": arrival, "claim_key": key, "kind": kind, "producer": PRODUCER,
                "source_sha256": sha(raw), "start": offset, "end": offset + len(fragment),
                "quote": quote, "span_sha256": sha(fragment)}

    def packet(seq, head, n, words):
        clue = f"spacing {n} mm"
        leaf = span(seq - 1, f"reading-{seq}", DEPENDENCY, "revision", "Fiche λ / ", clue,
                    f"; previous labels use {clue} only as an illustration.")
        root = span(seq, f"review-{seq}", REVIEW, "decision", "Optiqué / ", words, " — archived control.")
        return freeze_receipt({"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED",
                               "authorizes_action": False, "roots": [REVIEW], "required": [leaf, root],
                               "optional": [], "optional_truncated": False,
                               "cut": {"scope": SCOPE, "committed_seq": seq, "head_sha256": sha(head),
                                       "effective_tick": 82}})

    old = packet(8, b"fictional lens C2 committed head", 42, "use baseline calibration")
    current = packet(12, b"fictional lens C3 committed head", 35, "inspect narrow lens sleeve")
    link = {"job_id": "pending-lens-brief", "notice_id": sha(b"fictional current-cut lens notice"),
            "job_status": "pending", "authorizes_action": False}
    positive = {**link, "status": "VERIFIED_PICKUP", "historical_completion": {"status": "historical", "receipt": old},
                "current_cut": current["cut"], "current_proof": current, "changed_source": current["required"][0]}
    unavailable = {**link, "status": "CURRENT_EVIDENCE_UNAVAILABLE", "message": "current evidence unavailable"}
    base = {"schema": "og.system-one-pickup-receive.enrollment/v1", "scope": SCOPE, "review": REVIEW,
            "dependency": DEPENDENCY, "producer": PRODUCER, "job_id": link["job_id"], "notice_id": link["notice_id"],
            "historical_cut": old["cut"], "current_cut": current["cut"],
            "historical_receipt_sha256": old["receipt_sha256"], "current_receipt_sha256": current["receipt_sha256"]}
    return (
        ({**base, "wire_sha256": sha(line(positive)), "source_text": source_text}, positive),
        ({**base, "wire_sha256": sha(line(unavailable)), "source_text": {}}, unavailable),
    )
