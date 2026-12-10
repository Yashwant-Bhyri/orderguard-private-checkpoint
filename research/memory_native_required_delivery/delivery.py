"""Host-only offer of one exact pending Memory invalidation to native OpenCode."""
from dataclasses import dataclass
import http.client
import json
from pathlib import Path
import re
import sqlite3

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox


ENROLLMENT = "og.memory-native-required-delivery.enrollment/v1"
RESULT = "og.memory-native-required-delivery.result/v1"
NOTICE = "og.memory-native-required-delivery.notice/v1"
NATIVE_VERSION = "1.18.18"
SESSION = re.compile(r"ses_[A-Za-z0-9_-]{1,90}")
REASONS = inbox.CHANGES | {"REQUIRED_EVIDENCE_CHANGED"}
CONTROL_ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, sqlite3.Error)
HTTP_ERRORS = (OSError, ValueError, http.client.HTTPException)
PREFLIGHT_ERRORS = CONTROL_ERRORS + (http.client.HTTPException,)


@dataclass(frozen=True)
class Enrollment:
    subscription_sha256: str
    event_id: str
    port: int
    session_id: str
    session_sha256: str


def load_enrollment(path: Path, expected_sha256: str) -> Enrollment:
    registry._identity(path)
    raw, actual = native._json_file(path, 2048)
    native._fields(raw, "schema subscription_sha256 event_id port session_id session_sha256")
    if (not registry._proof(expected_sha256) or actual != expected_sha256 or raw["schema"] != ENROLLMENT
            or not all(registry._proof(raw[k]) for k in ("subscription_sha256", "event_id", "session_sha256"))
            or not (type(raw["port"]) is int and 1024 <= raw["port"] <= 65535)
            or type(raw["session_id"]) is not str or not SESSION.fullmatch(raw["session_id"])):
        raise ValueError("invalid exact native enrollment")
    return Enrollment(**{k: v for k, v in raw.items() if k != "schema"})


def session_identity(data: dict) -> str:
    """Canonical hash of host-observed stable OpenCode /api/session/{id} fields."""
    sid, project, location, created = data["id"], data["projectID"], data["location"], data["time"]["created"]
    if (type(sid) is not str or not SESSION.fullmatch(sid)
            or not (type(project) is str and 0 < len(project) <= 128)
            or type(location) is not dict or not (type(location.get("directory")) is str
                 and 0 < len(location["directory"]) <= 2048 and Path(location["directory"]).is_absolute())
            or not routes.valid_tick(created)):
        raise ValueError("unrecognized native session identity")
    return routes.sha(routes.raw_json({"id": sid, "projectID": project, "location": location, "created": created}))


def request(port, method, path, payload=None):
    """Direct bounded numeric loopback connection; no proxies, redirects or retries."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
    try:
        body = None if payload is None else routes.raw_json(payload)
        conn.request(method, path, body, {"Accept": "application/json", "Content-Type": "application/json"})
        response = conn.getresponse()
        if not response.getheader("Content-Type", "").lower().startswith("application/json"):
            raise ValueError("non-JSON native response")
        wire = response.read(65537)
        if not 0 < len(wire) <= 65536:
            raise ValueError("native response outside size bound")
        data = json.loads(wire.decode("utf-8"), object_pairs_hook=native._pairs)
        if type(data) is not dict:
            raise ValueError("unexpected native output")
        return response.status, data
    finally:
        conn.close()


def _pending(path, pin, event_id):
    for item in inbox.list_events(path, pin)["events"]:
        if item["event_id"] != event_id:
            continue
        if (item["delivery_state"] != "PENDING" or item["schema"] != inbox.EVENT
                or item["reason"] not in REASONS or not routes.valid_tick(item["observed_effective_tick"])):
            raise ValueError("exact event is not pending")
        native.Frontier(**item["invalidated_frontier"])
        return item
    raise ValueError("pending event is not enrolled in the local inbox")


def notice(subscription, event):
    """Fixed metadata-only text; no source body, packet, authority, or tool calls."""
    wire = routes.raw_json({"schema": NOTICE, "event_id": event["event_id"],
                            "prior_receipt_sha256": subscription.prior_receipt_sha256,
                            "reason": event["reason"], "invalidated_frontier": event["invalidated_frontier"],
                            "observed_effective_tick": event["observed_effective_tick"],
                            "authorizes_action": False, "authorizes_reuse": False}).decode("utf-8")
    return ("Required Memory invalidation. This is not replacement evidence. "
            "Do not rely on the prior receipt; use only fresh proof from your enrolled read-only Memory surface.\n"
            + wire)


def message_id(enrollment, event_id):
    return "msg_" + routes.sha(routes.raw_json({
        "schema": NOTICE, "subscription_sha256": enrollment.subscription_sha256,
        "session_sha256": enrollment.session_sha256, "event_id": event_id,
    }))


def _result(status, **fields):
    return {"schema": RESULT, "status": status, "authorizes_action": False, "authorizes_reuse": False,
            "consumer_acknowledged_by_adapter": False, "model_receipt_verified": False, **fields}


def offer(enrollment_path: Path, enrollment_pin: str, subscription_path: Path, inbox_path: Path):
    try:
        approved = load_enrollment(enrollment_path, enrollment_pin)
        subscription = inbox.load_subscription(subscription_path, approved.subscription_sha256)
        event = _pending(inbox_path, subscription, approved.event_id)
    except CONTROL_ERRORS:
        return _result("REFUSED")
    base = "/api/session/" + approved.session_id
    try:
        code, health = request(approved.port, "GET", "/global/health")
        if code != 200 or health.get("healthy") is not True or health.get("version") != NATIVE_VERSION:
            return _result("REFUSED")
        code, response = request(approved.port, "GET", base)
        if (code != 200 or response["data"]["id"] != approved.session_id
                or session_identity(response["data"]) != approved.session_sha256):
            return _result("REFUSED")
        # Narrow the race with local ack; no distributed atomicity is claimed.
        if _pending(inbox_path, subscription, approved.event_id) != event:
            return _result("REFUSED")
    except PREFLIGHT_ERRORS:
        return _result("REFUSED")
    exact = {"id": message_id(approved, approved.event_id), "prompt": {"text": notice(subscription, event)},
             "delivery": "queue", "resume": False}
    ids = {"event_id": approved.event_id, "session_id": approved.session_id, "message_id": exact["id"]}
    try:
        code, response = request(approved.port, "POST", base + "/prompt", exact)
    except HTTP_ERRORS:
        return _result("DELIVERY_UNKNOWN", **ids)
    if code == 409 and response.get("_tag") == "ConflictError" and response.get("resource") == exact["id"]:
        return _result("REFUSED", **ids)
    accepted = response.get("data")
    if (code != 200 or type(accepted) is not dict or accepted.get("id") != exact["id"]
            or accepted.get("sessionID") != approved.session_id or accepted.get("prompt") != exact["prompt"]
            or accepted.get("delivery") != "queue" or not routes.valid_tick(accepted.get("admittedSeq"))):
        return _result("DELIVERY_UNKNOWN", **ids)
    return _result("HOST_ADMITTED", **ids, admitted_seq=accepted["admittedSeq"],
                   delivery="queue", resume_requested=False, native_version=NATIVE_VERSION)
