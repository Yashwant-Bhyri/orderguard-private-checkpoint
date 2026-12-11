"""Independent fictional pickup/receive and recipient oracle; no author imports."""
from copy import deepcopy
from hashlib import sha256
import json

UPSTREAM_ENROLL = "og.system-one-pickup-receive.enrollment/v1"
UPSTREAM_DISPLAY = "og.system-one-pickup-view/v1"
ENROLL = "og.system-one-recipient.enrollment/v1"
DISPLAY = "og.system-one-recipient.display/v1"
OK, UNAVAILABLE, WITHHELD = "VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE", "WITHHELD_UNVERIFIED"
MESSAGE = "current evidence unavailable"


def wire(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def label(s):
    return sha(s.encode())


def receipt(scope, known, items, claim, words):
    cut = {"scope": scope, "committed_seq": known, "head_sha256": label(scope["book"] + "/head/" + str(known)),
           "effective_tick": 431}
    packet = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED", "authorizes_action": False,
              "cut": cut, "roots": [claim], "required": items, "optional": [], "optional_truncated": False}
    return {**packet, "receipt_sha256": sha(wire(packet))}


def upstream(fixture, *, unavailable=False):
    scope = {"tenant": "fictional-linen-shed", "book": "linen-" + fixture, "generation": "g14"}
    claim, dependency = "recount-labels", "count-witness"
    job, producer = "review-" + fixture, "label-keeper-" + fixture
    event = label("notice/" + fixture)
    texts, spans = {}, []
    for key, sequence, use, full, lo, hi, excerpt, kind in [
        (dependency, 20, "old-count", "🧵 Count: 26 labels. HISTORIC-CANARY " + fixture, 12, 21, "26 labels", "source"),
        (claim, 21, "old-question", "❧ Root: recount blue labels. Earlier draft.", 10, 29, "recount blue labels", "decision"),
        (dependency, 25, "new-count", "🧵 Count: 18 labels. Confirmed by " + fixture, 12, 21, "18 labels", "revision"),
        (claim, 26, "new-question", "❧ Root: recount blue labels. Scoped worksheet " + fixture, 10, 29, "recount blue labels", "decision"),
    ]:
        arr = fixture + "-" + use
        assert full.encode()[lo:hi] == excerpt.encode()
        texts[arr] = full
        spans.append({"claim_key": key, "source_sha256": label(full), "seq": sequence, "quote": excerpt,
                      "span_sha256": label(excerpt), "arrival_id": arr, "start": lo, "end": hi,
                      "producer": producer, "kind": kind})
    old, current = receipt(scope, 24, spans[:2], claim, "old"), receipt(scope, 30, spans[2:], claim, "new")
    bare = {"job_id": job, "notice_id": event, "job_status": "pending", "authorizes_action": False}
    for_receiver = {**bare, "status": UNAVAILABLE, "message": MESSAGE} if unavailable else {
        **bare, "status": OK, "historical_completion": {"status": "historical", "receipt": old},
        "current_cut": current["cut"], "current_proof": current, "changed_source": spans[2],
    }
    pulse = wire(for_receiver) + b"\n"
    upstream_enrollment = {"schema": UPSTREAM_ENROLL, "scope": scope, "review": claim, "dependency": dependency,
                           "producer": producer, "job_id": job, "notice_id": event, "historical_cut": old["cut"],
                           "current_cut": current["cut"], "historical_receipt_sha256": old["receipt_sha256"],
                           "current_receipt_sha256": current["receipt_sha256"], "wire_sha256": sha(pulse),
                           "source_text": {} if unavailable else texts}
    displayed = {**for_receiver, "schema": UPSTREAM_DISPLAY, "scope": scope, "review": claim, "evidence_only": True}
    if not unavailable:
        displayed["source_byte_ranges_independently_checked"] = True
    return {"input": pulse, "output": wire(displayed), "enrollment": wire(upstream_enrollment),
            "current_text": {} if unavailable else {span["arrival_id"]: texts[span["arrival_id"]] for span in spans[2:]},
            "expected_view": displayed}


def recipient(expected, run_id):
    observed = expected["expected_view"]
    host = {"schema": ENROLL, "run_id": run_id, "wire_sha256": sha(expected["output"]),
            "scope": observed["scope"], "review": observed["review"], "job_id": observed["job_id"],
            "notice_id": observed["notice_id"], "status": observed["status"],
            "current_cut": observed.get("current_cut"), "required": observed.get("current_proof", {}).get("required", []),
            "source_text": expected["current_text"]}
    display = {k: observed[k] for k in ("scope", "review", "job_id", "notice_id", "status", "job_status",
                                       "authorizes_action", "evidence_only")}
    display["schema"] = DISPLAY
    if observed["status"] == OK:
        display.update(current_cut=host["current_cut"], required=host["required"])
    else:
        display["message"] = MESSAGE
    return host, display


def matrix():
    up = {"exact": upstream("index"), "gap": upstream("index", unavailable=True), "peer": upstream("cabinet")}
    refus = wire({"status": WITHHELD, "authorizes_action": False})
    cases = {}

    def add(case, binds, src, tweak=None, *, matching=False, caller=None, wrong_pin=False, repair=None):
        # Every wire/host digest and expected output computed *pre* actual output.
        run_id = "linen-accept-" + case
        host, verdict = recipient(up[binds], run_id)
        expected_raw = up[src]["output"]
        if tweak:
            expected_raw = tweak(expected_raw)
        if matching:
            host["wire_sha256"] = sha(expected_raw)
        if repair:
            repair(host)
        raw_host = wire(host)
        cases[case] = {"source": src, "transform": tweak, "stdin": expected_raw, "host": raw_host,
                       "pin": label("not-that-enrollment") if wrong_pin else sha(raw_host),
                       "run_id": caller or run_id, "host_run_id": run_id,
                       "exact_stdout": wire(verdict) if case in ("exact", "gap", "peer_own") else refus,
                       "exit": 0 if case in ("exact", "gap", "peer_own") else 2}

    add("exact", "exact", "exact")
    add("gap", "gap", "gap")
    add("peer_own", "peer", "peer")
    add("foreign_wrong_pin", "exact", "peer")
    add("foreign_wire_matches_expected_target_binding", "exact", "peer", matching=True)
    add("empty_is_not_unavailable", "gap", "gap", lambda _: b"", matching=True)
    add("line_ending_not_normalized", "exact", "exact", lambda raw: raw + b"\n", matching=True)
    add("altered_unchanged_expected_pin", "exact", "exact", lambda raw: raw.replace(b"18 labels", b"19 labels", 1))
    add("foreign_invocation", "exact", "exact", caller="some-other-authentic-looking-run")
    add("wrong_enrollment_file_pin", "exact", "exact", wrong_pin=True)

    def source_tamper(host):
        # Unchanged embedded excerpt and byte positions, other complete source.
        k = host["required"][0]["arrival_id"]
        host["source_text"] = deepcopy(host["source_text"])
        host["source_text"][k] = host["source_text"][k].replace("Confirmed by", "Rejected by")
    add("wrong_original_same_exact_visible_slice", "exact", "exact", repair=source_tamper)
    return up, cases


def freeze():
    up, cases = matrix()
    return {"upstream": {case: {k + "_sha256": sha(v[k]) for k in ("input", "output", "enrollment")}
                         for case, v in up.items()},
            "recipient": {case: {"stdin_sha256": sha(v["stdin"]), "enrollment_sha256": sha(v["host"]),
                                 "host_pin": v["pin"], "host_run_id": v["host_run_id"], "argv_run_id": v["run_id"],
                                 "stdout_sha256": sha(v["exact_stdout"]), "exit": v["exit"]}
                          for case, v in cases.items()}}
