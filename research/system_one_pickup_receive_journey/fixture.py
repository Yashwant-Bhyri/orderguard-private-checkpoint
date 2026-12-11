"""Independent fictional byte-level receiving fixtures. No author imports."""
from copy import deepcopy
import hashlib
import json

ENROLLMENT = "og.system-one-pickup-receive.enrollment/v1"
VIEW = "og.system-one-pickup-view/v1"
VERIFIED = "VERIFIED_PICKUP"
UNAVAILABLE = "CURRENT_EVIDENCE_UNAVAILABLE"
MESSAGE = "current evidence unavailable"
REFUSAL = {"authorizes_action": False, "status": "WITHHELD_UNVERIFIED"}


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def label(text):
    return sha(text.encode("utf-8"))


def occurrence(index, key, producer, sequence, kind, original, lo, hi, quote):
    source = original.encode("utf-8")
    assert source[lo:hi] == quote.encode("utf-8")
    return {"seq": sequence, "claim_key": key, "source_sha256": sha(source),
            "start": lo, "end": hi, "quote": quote, "span_sha256": label(quote),
            "arrival_id": index, "producer": producer, "kind": kind}


def rehash(packet):
    pin = sha(wire({k: v for k, v in packet.items() if k != "receipt_sha256"}))
    packet["receipt_sha256"] = pin
    return pin


def packet(cut, review, leaf, decision):
    pkt = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED",
           "authorizes_action": False, "cut": cut, "roots": [review],
           "required": [leaf, decision], "optional": [], "optional_truncated": False}
    rehash(pkt)
    return pkt


def eligible(tag, *, same_words=False):
    # New fiction; no writer/picker process and no old fixture.
    host_scope = {"tenant": "conservatory", "book": "drawer-" + tag, "generation": "g8"}
    review, dependency, producer = "slot-depth", "depth-witness", "fixture-drawer-" + tag
    job_id = "reviewed-drawer-" + tag
    notice_id = label("conservatory/pending/" + tag)
    cut = lambda seq: {"scope": host_scope, "committed_seq": seq,
                       "head_sha256": label("conservatory/" + tag + "/head/" + str(seq)), "effective_tick": 75}
    historical_cut, current_cut = cut(10), cut(18)
    oquote, nquote, rquote = ("19 mm" if same_words else "23 mm"), "19 mm", "arrange 7 seed trays"
    old_leaf_text = "🌿 Depth: " + oquote + ". Prior tray witness."
    new_leaf_text = "🌿 Depth: " + nquote + ". New calibrated tray witness."
    old_root_text = "¶ Root: " + rquote + ". Historical drawer request."
    new_root_text = "¶ Root: " + rquote + ". Current drawer request."
    inputs = [
        ("past-depth", dependency, 7, "source", old_leaf_text, 12, 17, oquote),
        ("past-root", review, 8, "decision", old_root_text, 9, 29, rquote),
        ("now-depth", dependency, 15, "revision", new_leaf_text, 12, 17, nquote),
        ("now-root", review, 16, "decision", new_root_text, 9, 29, rquote),
    ]
    rows, originals = [], {}
    for stem, key, sequence, kind, text, lo, hi, quote in inputs:
        arr = tag + "-" + stem
        rows.append(occurrence(arr, key, producer, sequence, kind, text, lo, hi, quote))
        originals[arr] = text
    old, new = packet(historical_cut, review, *rows[:2]), packet(current_cut, review, *rows[2:])
    identity = {"job_id": job_id, "notice_id": notice_id, "job_status": "pending", "authorizes_action": False}
    payload = {"status": VERIFIED, **identity, "historical_completion": {"status": "historical", "receipt": old},
               "current_cut": current_cut, "current_proof": new, "changed_source": rows[2]}
    expected = {"schema": VIEW, "status": VERIFIED, **identity, "scope": host_scope, "review": review,
                "evidence_only": True, "historical_completion": {"status": "historical", "receipt": old},
                "current_cut": current_cut, "current_proof": new, "changed_source": rows[2],
                "source_byte_ranges_independently_checked": True}
    enrolled = {"schema": ENROLLMENT, "scope": host_scope, "review": review, "dependency": dependency,
                "producer": producer, "job_id": job_id, "notice_id": notice_id, "historical_cut": historical_cut,
                "current_cut": current_cut, "historical_receipt_sha256": old["receipt_sha256"],
                "current_receipt_sha256": new["receipt_sha256"], "source_text": originals}
    return enrolled, payload, expected


def package(raw, enrolled, expected=REFUSAL, *, pin=None):
    data = wire(enrolled)
    return {"raw": raw, "enrollment": data, "host_pin": pin or sha(data),
            "exit": (2 if expected == REFUSAL else 0), "response": wire(expected)}


def cases():
    host, complete, expected = eligible("east")
    sibling, other, other_expected = eligible("west")
    equal, equal_packet, equal_expected = eligible("chalk", same_words=True)
    framed = wire(complete) + b"\n"
    bound = {**host, "wire_sha256": sha(framed)}
    outcome = {
        "complete_single_lf": package(framed, bound, expected),
        "complete_repeated_fresh_process": package(framed, bound, expected),
        "sibling_own_enrollment": package(wire(other), {**sibling, "wire_sha256": sha(wire(other))}, other_expected),
        "eligible_same_word_different_occurrence": package(wire(equal_packet), {**equal, "wire_sha256": sha(wire(equal_packet))}, equal_expected),
    }

    def framed_probe(raw, updated=None):
        return package(raw, {**host, **(updated or {}), "wire_sha256": sha(raw)})

    without = {k: complete[k] for k in ("job_id", "notice_id", "job_status", "authorizes_action")}
    without.update(status=UNAVAILABLE, message=MESSAGE)
    unavailable_expected = {k: expected[k] for k in ("schema", "scope", "review", "job_id", "notice_id",
                                                     "job_status", "evidence_only", "authorizes_action")}
    unavailable_expected.update(status=UNAVAILABLE, message=MESSAGE)
    unframed = wire(without)
    outcome["unavailable_pending_no_fallback"] = package(
        unframed, {**host, "wire_sha256": sha(unframed), "source_text": {}}, unavailable_expected)

    outcome["sealed_input_plus_single_lf_not_unframed"] = package(framed[:-1], bound)
    outcome["pinned_two_lfs_noncanonical_frame"] = framed_probe(framed + b"\n")
    outcome["pinned_trailing_object"] = framed_probe(framed + b'{}')
    outcome["pinned_duplicate_json_key"] = framed_probe(wire(complete)[:-1] + b',"status":"VERIFIED_PICKUP"}')
    outcome["wrong_enrollment_pin"] = package(framed, bound, pin=label("a different file"))
    outcome["independent_target_rejects_exact_sibling_wire"] = framed_probe(wire(other))
    # Genuine, same words and valid source data for the sibling; a trusted
    # wire pin and target job/notice cannot make its foreign proof in-scope.
    spoof = deepcopy(other)
    spoof.update(job_id=host["job_id"], notice_id=host["notice_id"])
    sibling_originals = {"source_text": sibling["source_text"],
                         "historical_receipt_sha256": other["historical_completion"]["receipt"]["receipt_sha256"],
                         "current_receipt_sha256": other["current_proof"]["receipt_sha256"]}
    outcome["scope_substitution_with_target_job_and_notice"] = framed_probe(wire(spoof), sibling_originals)

    for field, value in (("job_id", sibling["job_id"]), ("notice_id", sibling["notice_id"]),
                         ("authorizes_action", True), ("job_status", "completed")):
        mutation = {**complete, field: value}
        outcome["pinned_wrong_" + field] = framed_probe(wire(mutation))

    wrong_review = deepcopy(complete)
    wrong_review["current_proof"]["roots"] = ["seed-color"]
    rpin = rehash(wrong_review["current_proof"])
    outcome["pinned_wrong_review_root"] = framed_probe(wire(wrong_review), {"current_receipt_sha256": rpin})
    wrong_cut = deepcopy(complete)
    wrong_cut["current_cut"]["head_sha256"] = label("authenticated-looking different same-sequence head")
    wrong_cut["current_proof"]["cut"] = deepcopy(wrong_cut["current_cut"])
    rpin = rehash(wrong_cut["current_proof"])
    outcome["pinned_same_words_unapproved_head"] = framed_probe(wire(wrong_cut), {"current_receipt_sha256": rpin})
    outcome["right_wire_wrong_receipt_binding"] = framed_probe(framed, {"historical_receipt_sha256": label("other receipt")})

    move = deepcopy(complete)
    move["current_proof"]["required"][0].update(start=11, end=16)
    move["changed_source"] = deepcopy(move["current_proof"]["required"][0])
    rpin = rehash(move["current_proof"])
    outcome["rehash_cannot_make_shifted_utf8_span_valid"] = framed_probe(wire(move), {"current_receipt_sha256": rpin})
    outcome["offered_rehash_cannot_replace_trusted_wire_pin"] = package(wire(move), bound)
    originals = dict(host["source_text"])
    idx = complete["changed_source"]["arrival_id"]
    originals[idx] = originals[idx].replace("New calibrated", "Not the approved")
    assert originals[idx].encode("utf-8")[12:17] == b"19 mm"
    outcome["right_wire_wrong_complete_original_same_substring"] = framed_probe(framed, {"source_text": originals})
    detached = deepcopy(complete)
    detached["changed_source"] = deepcopy(detached["historical_completion"]["receipt"]["required"][0])
    outcome["pinned_current_changed_source_replaced_by_history"] = framed_probe(wire(detached))
    partial = deepcopy(complete)
    lost_leaf = partial["current_proof"]["required"].pop(0)
    partial["current_proof"]["optional"] = [lost_leaf]
    rpin = rehash(partial["current_proof"])
    outcome["rehash_missing_required_leaf_with_optional_lookalike"] = framed_probe(
        wire(partial), {"current_receipt_sha256": rpin})
    outcome["pinned_unavailable_with_fallback_excerpts"] = framed_probe(
        wire({**without, "historical_completion": complete["historical_completion"], "current_proof": complete["current_proof"]}))
    return outcome


def frozen():
    return {name: {"stdin_sha256": sha(case["raw"]), "enrollment_sha256": sha(case["enrollment"]),
                   "host_pin": case["host_pin"], "exit": case["exit"], "stdout_sha256": sha(case["response"])}
            for name, case in cases().items()}
