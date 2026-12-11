"""Separately frozen fictional OpenCode→recipient frame and host oracle."""
import hashlib
import json

VERIFIED, GAP, REFUSED = "VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE", "WITHHELD_UNVERIFIED"
DISPLAY = "og.system-one-recipient.display/v1"
MESSAGE = "current evidence unavailable"


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(text):
    return sha(text.encode())


def span(group, role, seq, key, kind, source, start, end, text):
    assert source.encode()[start:end] == text.encode()
    return {"seq": seq, "claim_key": key, "kind": kind, "producer": "fixture-meterkeeper-" + group,
            "arrival_id": group + "-" + role, "source_sha256": pin(source), "span_sha256": pin(text),
            "start": start, "end": end, "quote": text}


def packet(group, scope, cut_seq, rows, review):
    cut = {"scope": scope, "effective_tick": 171, "committed_seq": cut_seq,
           "head_sha256": pin(group + "/" + str(cut_seq))}
    body = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED", "authorizes_action": False,
            "cut": cut, "roots": [review], "required": rows, "optional": [], "optional_truncated": False}
    return {**body, "receipt_sha256": sha(wire(body))}


def material(group, unavailable=False):
    scope = {"tenant": "fictional-ripeness-lab", "book": "balance-" + group, "generation": "lot-seven"}
    review, dependency = "pear-mass-check", "scale-reading"
    leaf_text, root_text = "🍐 Mass: 7,5 g. étalon " + group, "§ Plan: vérifier le poids. Banc " + group
    current_leaf = span(group, "new-meter", 22, dependency, "revision", leaf_text, 11, 16, "7,5 g")
    current_root = span(group, "new-request", 23, review, "decision", root_text, 9, 27, "vérifier le poids")
    past_leaf = span(group, "old-meter", 15, dependency, "source", "🍐 Mass: 9,0 g. archive " + group, 11, 16, "9,0 g")
    past_root = span(group, "old-request", 16, review, "decision", "§ Plan: vérifier le poids. Earlier.", 9, 27,
                     "vérifier le poids")
    prior = packet(group, scope, 17, [past_leaf, past_root], review)
    current = packet(group, scope, 24, [current_leaf, current_root], review)
    shared = {"scope": scope, "review": review, "job_id": "verify-mass-" + group,
              "notice_id": pin("notice/" + group), "job_status": "pending", "evidence_only": True,
              "authorizes_action": False, "status": GAP if unavailable else VERIFIED}
    outer = {**shared, "schema": "og.system-one-pickup-view/v1"}
    display = {**shared, "schema": DISPLAY}
    if unavailable:
        outer["message"] = display["message"] = MESSAGE
    else:
        outer.update(current_cut=current["cut"], current_proof=current, changed_source=current_leaf,
                     historical_completion={"status": "historical", "receipt": prior},
                     source_byte_ranges_independently_checked=True)
        display.update(current_cut=current["cut"], required=[current_leaf, current_root])
    enroll = {"schema": "og.system-one-recipient.enrollment/v1", **{k: shared[k] for k in
              ("scope", "review", "job_id", "notice_id", "status")},
              "current_cut": display.get("current_cut"), "required": display.get("required", []),
              "source_text": {} if unavailable else {current_leaf["arrival_id"]: leaf_text, current_root["arrival_id"]: root_text},
              "wire_sha256": sha(wire(outer))}
    return {"frame": wire(outer), "enroll": enroll, "display": display}


def matrix():
    materials = {"target": material("peartree"), "unavailable": material("peartree", unavailable=True),
                 "foreign": material("quince")}
    cases = {}

    def add(name, load, enroll=None, *, mode="deliver", matching_wrong_wire=False, outcome=None):
        run_id = "fruit-scale-independent-" + name
        enrollment = {**materials[enroll or load]["enroll"], "run_id": run_id}
        frame = materials[load]["frame"]
        if matching_wrong_wire:
            enrollment["wire_sha256"] = sha(frame)
        expected = materials[load]["display"] if outcome is None else outcome
        cases[name] = {"frame": frame, "enrollment": wire(enrollment), "run_id": run_id, "mode": mode, "display": expected}

    refusal = {"status": REFUSED, "authorizes_action": False}
    add("complete", "target")
    add("explicit_unavailable", "unavailable")
    add("foreign_own", "foreign")
    add("foreign_against_target", "foreign", "target", outcome=refusal)
    add("foreign_bytes_pinned_against_target", "foreign", "target", matching_wrong_wire=True, outcome=refusal)
    for mode in ("missing", "wrong-call", "retained", "ambiguous"):
        add(mode, "target", mode=mode, outcome=refusal)
    return cases


def freeze():
    return {name: {"frame_sha256": sha(case["frame"]), "frame_bytes": len(case["frame"]),
                   "enrollment_sha256": sha(case["enrollment"]), "run_id": case["run_id"], "mode": case["mode"],
                   "display_sha256_if_displayed": sha(wire(case["display"]))}
            for name, case in matrix().items()}
