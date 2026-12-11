"""Pure offline preparation of two standalone single-review v3 plan byte strings."""
from dataclasses import dataclass
import hashlib
import hmac
import json
from pathlib import PurePosixPath
import re
import stat

PLAN = "og.offline-operator.single-review-plan/v3"
OBS = "og.offline-operator.prep-source-observation/v1"
VERIFIED, UNAVAILABLE = "VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE"
GAP = "current evidence unavailable"
TOKEN = re.compile(r"[A-Za-z0-9_.:/-]{1,96}")
SEGMENT = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
SHARD = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}")
SHA = re.compile(r"[0-9a-f]{64}")
ZERO = "0" * 64
C1, C2, C3, C4 = 2, 4, 6, 8
ADMITTED_TICK = 507
MAX_JSON = 131072
MAX_CENSUS = 512
ROLE_NAMES = {"pickup", "system_one", "recipient", "layout", "frontier", "pointer", "memory_enrollment", "subscription"}
WIRE_NAMES = {"pickup", "system_one", "display"}


class Refused(ValueError):
    pass


@dataclass(frozen=True)
class Sealed:
    raw: bytes
    sha256: str


@dataclass(frozen=True)
class Role:
    path: str
    blob: Sealed


@dataclass(frozen=True)
class Case:
    root: str
    plan_path: str
    run_id: str
    roles: dict
    wires: dict
    observed: Sealed
    census: Sealed


def need(ok):
    if not ok:
        raise Refused("offline preparation binding unavailable")


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(value):
    return type(value) is str and SHA.fullmatch(value) is not None


def token(value):
    return type(value) is str and TOKEN.fullmatch(value) is not None


def exact(value, keys):
    need(type(value) is dict and set(value) == set(keys.split()))
    return value


def pairs(values):
    obj = dict(values)
    need(len(obj) == len(values))
    return obj


def sealed(item, maximum=MAX_JSON, *, lf=False):
    need(type(item) is Sealed and type(item.raw) is bytes and 0 < len(item.raw) <= maximum
         and pin(item.sha256) and hmac.compare_digest(sha(item.raw), item.sha256))
    raw = item.raw
    if lf:
        need(raw.endswith(b"\n"))
        raw = raw[:-1]
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    need(type(obj) is dict and wire(obj) == raw)
    return obj


def uint(v):
    return type(v) is int and 0 <= v < 2 ** 63


def absolute(s):
    need(type(s) is str and 0 < len(s.encode("utf-8")) <= 2048 and "\0" not in s)
    p = PurePosixPath(s)
    need(p.parts[0:1] == ("/",) and len(p.parts) >= 2 and ".." not in p.parts and str(p) == s)
    return p


def relative(s):
    need(type(s) is str and 0 < len(s) <= 512)
    parts = s.split("/")
    need(all(SEGMENT.fullmatch(item) for item in parts))
    return PurePosixPath(s)


def pickup_relative(s):
    p = relative(s)
    # Mirror stock pickup's enrolled_path depth, not an outer census limit.
    need(len(p.parts) <= 6)
    return p


def scope(value):
    exact(value, "tenant book generation")
    need(all(token(v) for v in value.values()))
    return value


def frontier(value):
    exact(value, "committed_seq head_sha256")
    need(uint(value["committed_seq"]) and value["committed_seq"] > 0 and pin(value["head_sha256"])
         and value["head_sha256"] != ZERO)
    return value


def show_cut(scoped, observed_tick, sequence, head):
    return {"scope": scoped, "effective_tick": observed_tick, "committed_seq": sequence, "head_sha256": head}


def lineage(rows, sc, n):
    # The supplied stock observation must have already verified actual row
    # contents and selected authority. Recompute the head algebra only.
    need(type(rows) is list and len(rows) == n)
    previous, heads = ZERO, {}
    for i, row in enumerate(rows, 1):
        exact(row, "seq previous_head intent_sha256 head")
        need(type(row["seq"]) is int and row["seq"] == i and row["previous_head"] == previous
             and pin(row["intent_sha256"]) and pin(row["head"]))
        expected = sha(wire([wire(sc).decode("utf-8"), i, previous, row["intent_sha256"]]))
        need(row["head"] == expected)
        heads[i] = previous = expected
    return heads


def census_rows(value):
    need(1 <= len(value) <= MAX_CENSUS and "." in value and "home" in value)
    rows, physical, folded = {}, set(), set()
    for key, row in value.items():
        p = PurePosixPath(".") if key == "." else relative(key)
        need(key.casefold() not in folded and type(row) is list and len(row) == 8
             and all(uint(i) for i in row[:-1]))
        folded.add(key.casefold())
        dev, ino, mode, _, _, _, nlink, digest = row
        ident = dev, ino
        need(dev > 0 and ino > 0 and nlink > 0 and ident not in physical
             and not key.casefold().endswith(("-wal", "-shm")))
        physical.add(ident)
        need((stat.S_ISDIR(mode) and digest is None)
             or (stat.S_ISREG(mode) and nlink == 1 and pin(digest)))
        rows[p] = row
    need(stat.S_ISDIR(rows[PurePosixPath(".")][2]) and stat.S_ISDIR(rows[PurePosixPath("home")][2]))
    need(all(p == PurePosixPath(".") or p.parent in rows and stat.S_ISDIR(rows[p.parent][2]) for p in rows))
    return rows, physical


def path_digest(rows, path, expected):
    row = rows[path]
    need(stat.S_ISREG(row[2]) and pin(expected) and row[-1] == expected)


def identity(rows, path):
    dev, ino = rows[path][:2]
    return {"device": dev, "inode": ino}


def bind_paths(roles, paths, raw, rows, producer_home, p, source):
    sc, shard, owner = p["scope"], p["shard"], raw["memory_enrollment"]["producer"]
    for field, role in (("layout_path", "layout"), ("subscription_path", "subscription"), ("frontier_path", "frontier")):
        need(producer_home / pickup_relative(p[field]) == paths[role])
    job, inbox = (producer_home / pickup_relative(p[field]) for field in ("jobs_path", "inbox_path"))
    layout = exact(raw["layout"], "schema root_identity shards")
    need(layout["schema"] == "og.memory-book-shards.layout/v1"
         and wire(layout["root_identity"]) == wire(identity(rows, paths["layout"].parent))
         and type(layout["shards"]) is list and len(layout["shards"]) == 1)
    spec = exact(layout["shards"][0],
                 "shard_id directory scope producer enrollment_sha256 directory_identity writer_identity lock_identity")
    need(type(spec["directory"]) is str and bool(SHARD.fullmatch(spec["directory"]))
         and spec["shard_id"] == shard and spec["scope"] == sc and spec["producer"] == owner
         and spec["enrollment_sha256"] == roles["memory_enrollment"].blob.sha256)
    folder = paths["layout"].parent / spec["directory"]
    writer, lock = folder / "writer.sqlite", folder / "publication.json.lock"
    need(paths["memory_enrollment"] == folder / "enrollment.json"
         and paths["pointer"] == folder / "publication.json"
         and wire(spec["directory_identity"]) == wire(identity(rows, folder)) and stat.S_ISDIR(rows[folder][2])
         and wire(spec["writer_identity"]) == wire(identity(rows, writer))
         and wire(spec["lock_identity"]) == wire(identity(rows, lock))
         and stat.S_ISREG(rows[lock][2]) and relative(source["writer_path"]) == writer)
    expected = exact(source["file_digests"], "writer jobs inbox")
    for fn, name in ((writer, "writer"), (job, "jobs"), (inbox, "inbox")):
        need(fn.is_relative_to(producer_home))
        path_digest(rows, fn, expected[name])
    # Mirror the fixed mode bits from stock inbox checks. The real owner/euid
    # comparison belongs to the host; this function only sees census bytes.
    need(not (rows[inbox][2] & 0o077) and not (rows[inbox.parent][2] & 0o022))
    need(len(set(paths.values()) | {writer, job, inbox, lock}) == len(paths) + 4)


def read_receipt(proof, expected_cut, review, dependency, owner, originals):
    exact(proof, "schema status cut roots required optional optional_truncated authorizes_action receipt_sha256")
    need(proof["schema"] == "orderguard.decision-memory.route/v1" and proof["status"] == "RESOLVED"
         and proof["authorizes_action"] is False and wire(proof["cut"]) == wire(expected_cut)
         and proof["roots"] == [review] and proof["optional"] == [] and proof["optional_truncated"] is False
         and type(proof["required"]) is list and len(proof["required"]) == 2
         and proof["receipt_sha256"] == sha(wire({k: v for k, v in proof.items() if k != "receipt_sha256"})))
    old, decision = proof["required"]
    for row in (old, decision):
        exact(row, "seq claim_key source_sha256 start end quote span_sha256 arrival_id producer kind")
        need(row["producer"] == owner and token(row["arrival_id"]) and type(row["quote"]) is str
             and uint(row["seq"]) and row["seq"] > 0 and uint(row["start"]) and uint(row["end"]))
        body = originals[row["arrival_id"]].encode("utf-8")
        quote = row["quote"].encode("utf-8")
        lo, hi = row["start"], row["end"]
        need(0 <= lo < hi <= len(body) <= 4096 and body[lo:hi] == quote
             and row["source_sha256"] == sha(body) and row["span_sha256"] == sha(quote))
    need(old["claim_key"] == dependency and old["kind"] in ("source", "revision") and decision["claim_key"] == review
         and decision["kind"] == "decision" and old["arrival_id"] != decision["arrival_id"]
         and old["source_sha256"] != decision["source_sha256"]
         and old["seq"] < decision["seq"] <= expected_cut["committed_seq"])
    return old


def proof_boundary(roles, raw, source, p, tick, heads, lag):
    layout_pin = roles["layout"].blob.sha256
    s = exact(raw["memory_enrollment"], "schema scope producer effective_tick roots query byte_budget optional_limit publications")
    sc, review, dependency, owner, shard = p["scope"], p["review"], p["dependency"], s["producer"], p["shard"]
    need(s["schema"] == "og.memory-native-tool.enrollment/v1" and s["scope"] == sc and token(owner)
         and wire(s["effective_tick"]) == wire(tick) and s["roots"] == [review] and s["query"] == ""
         and uint(s["optional_limit"]) and s["optional_limit"] == 0
         and uint(s["byte_budget"]) and 1 <= s["byte_budget"] <= 65536
         and type(s["publications"]) is list and 3 <= len(s["publications"]) <= 4)
    registered = {frontier(f)["committed_seq"]: f["head_sha256"] for f in s["publications"]}
    need(len(registered) == len(s["publications"]) and {C1, C2, C3} <= set(registered) <= {C1, C2, C3, C4}
         and all(heads.get(k) == v for k, v in registered.items()))
    earlier = {"committed_seq": C2, "head_sha256": heads[C2]}
    fresh = {"committed_seq": C3, "head_sha256": heads[C3]}
    need(wire(frontier(p["completion"])) == wire(earlier) and wire(frontier(p["pending"])) == wire(fresh))
    attested = {"schema": "og.review-job-pickup.frontier/v1", "scope": sc, "shard": shard,
                "layout_sha256": layout_pin, **fresh, "effective_tick": tick}
    pointer = {"schema": "og.memory-native-tool.publication/v1",
               "enrollment_sha256": roles["memory_enrollment"].blob.sha256, **fresh}
    need(wire(raw["frontier"]) == wire(attested) and wire(raw["pointer"]) == wire(pointer)
         and source["retained_c3_pointer_sha256"] == roles["pointer"].blob.sha256)
    sub = exact(raw["subscription"], "schema consumer shard layout_sha256 prior_receipt_sha256")
    need(sub["schema"] == "og.memory-required-context.subscription/v1" and token(sub["consumer"])
         and sub["shard"] == shard and sub["layout_sha256"] == layout_pin and pin(sub["prior_receipt_sha256"]))
    event_schema = "og.memory-required-context.event/v1"
    event_id = sha(wire({"schema": event_schema, "consumer": sub["consumer"], "shard": shard,
                         "prior_receipt_sha256": sub["prior_receipt_sha256"], "scope_layout_sha256": layout_pin,
                         "frontier": fresh}))
    notice = {"schema": event_schema, "event_id": event_id, "invalidated_frontier": fresh,
              "observed_effective_tick": tick, "reason": "REQUIRED_EVIDENCE_CHANGED", "delivery_state": "PENDING"}
    need(wire(source["notice"]) == wire(notice) and p["notice_id"] == event_id)
    historical, current = source["historical_receipt"], source["current_receipt"]
    originals = source["source_text"]
    need(type(originals) is dict and len(originals) == 4
         and all(token(k) and type(v) is str and 0 < len(v.encode("utf-8")) <= 4096 for k, v in originals.items()))
    historical_cut, current_cut = show_cut(sc, tick, C2, heads[C2]), show_cut(sc, tick, C3, heads[C3])
    old_leaf = read_receipt(historical, historical_cut, review, dependency, owner, originals)
    new_leaf = read_receipt(current, current_cut, review, dependency, owner, originals)
    old_pin, new_pin = historical["receipt_sha256"], current["receipt_sha256"]
    need(set(originals) == {row["arrival_id"] for receipt in (historical, current) for row in receipt["required"]}
         and new_leaf["seq"] > C2 and new_leaf["source_sha256"] != old_leaf["source_sha256"]
         and old_pin == p["completed_receipt_sha256"] and new_pin == p["evidence_receipt_sha256"]
         and len(wire(historical)) <= s["byte_budget"] and len(wire(current)) <= s["byte_budget"])
    binding = exact(source["job_binding"], "job_id sibling_id completed_receipt_sha256")
    need(binding["job_id"] == p["job_id"] and binding["completed_receipt_sha256"] == old_pin
         and token(binding["sibling_id"]) and binding["sibling_id"] != p["job_id"]
         and sha(wire(binding)) == p["jobs_binding_sha256"]
         and wire(source["pending_row"]) == wire([event_id, C3, heads[C3], new_pin]))
    stock = {"schema": "og.memory-native-tool.read/v1", "status": "PUBLICATION_LAG" if lag else "RESOLVED",
             "authorizes_action": False, "packet": None if lag else current}
    need(wire(source["stock_read"]) == wire(stock))
    return historical, current, originals, owner


def forecast(case, raw, p, historical, current, originals, owner, lag):
    # Closed stage shapes, not launcher public stdout or a caller-provided status.
    need(type(case.wires) is dict and set(case.wires) == WIRE_NAMES)
    for key, blob in case.wires.items():
        sealed(blob, 65536, lf=(key == "pickup"))
    ids = {k: p[k] for k in ("scope", "review", "job_id", "notice_id")}
    status = UNAVAILABLE if lag else VERIFIED
    own = {"job_id": p["job_id"], "notice_id": p["notice_id"], "job_status": "pending",
           "authorizes_action": False, "status": status}
    cur_span = [] if lag else current["required"]
    if not lag:
        need(all(0 < len(row["quote"]) <= 4096 and all(32 <= ord(c) <= 126 for c in row["quote"]) for row in cur_span))
    payload = {**own, "message": GAP} if lag else {
        **own, "historical_completion": {"status": "historical", "receipt": historical},
        "current_cut": current["cut"], "current_proof": current, "changed_source": current["required"][0],
    }
    public = {**own, **ids, "evidence_only": True}
    view = {**public, **payload, "schema": "og.system-one-pickup-view/v1"}
    if not lag:
        view["source_byte_ranges_independently_checked"] = True
    display = {**public, "schema": "og.system-one-recipient.display/v1",
               **({"message": GAP} if lag else {"current_cut": current["cut"], "required": cur_span})}
    need(case.wires["pickup"].raw == wire(payload) + b"\n"
         and case.wires["system_one"].raw == wire(view) and case.wires["display"].raw == wire(display))
    receiver = {"schema": "og.system-one-pickup-receive.enrollment/v1", **ids, "producer": owner,
                "dependency": p["dependency"], "historical_cut": historical["cut"], "current_cut": current["cut"],
                "historical_receipt_sha256": historical["receipt_sha256"], "current_receipt_sha256": current["receipt_sha256"],
                "wire_sha256": case.wires["pickup"].sha256, "source_text": {} if lag else originals}
    terminal = {"schema": "og.system-one-recipient.enrollment/v1", **ids, "run_id": case.run_id,
                "wire_sha256": case.wires["system_one"].sha256, "status": status,
                "current_cut": None if lag else current["cut"], "required": cur_span,
                "source_text": {r["arrival_id"]: originals[r["arrival_id"]] for r in cur_span}}
    need(wire(raw["system_one"]) == wire(receiver) and wire(raw["recipient"]) == wire(terminal))


def one(case, lag):
    need(type(case) is Case and type(case.run_id) is str and bool(RUN.fullmatch(case.run_id)))
    root, plan = absolute(case.root), absolute(case.plan_path)
    need(not root.is_relative_to(plan) and not plan.is_relative_to(root))
    roles = case.roles
    need(type(roles) is dict and set(roles) == ROLE_NAMES)
    rows, physical = census_rows(sealed(case.census))
    paths, raw = {}, {}
    for name, role in roles.items():
        need(type(role) is Role)
        path = paths[name] = relative(role.path)
        raw[name] = sealed(role.blob, 65536 if name == "memory_enrollment" else MAX_JSON)
        path_digest(rows, path, role.blob.sha256)
    need(len(set(paths.values())) == len(paths))
    producer_home = paths["pickup"].parent
    need(str(producer_home) != "." and all(paths[r].is_relative_to(producer_home) for r in
         ("layout", "frontier", "pointer", "memory_enrollment", "subscription"))
         and all(not paths[r].is_relative_to(producer_home) for r in ("system_one", "recipient")))
    p = exact(raw["pickup"], "schema scope review job_id shard dependency layout_path layout_sha256 subscription_path "
              "subscription_sha256 inbox_path jobs_path jobs_binding_sha256 frontier_path effective_tick notice_id "
              "pending completion completed_receipt_sha256 evidence_receipt_sha256")
    sc, tick = scope(p["scope"]), p["effective_tick"]
    need(p["schema"] == "og.review-job-pickup.enrollment/v1" and type(tick) is int and tick == ADMITTED_TICK
         and all(token(p[k]) for k in ("job_id", "review", "dependency"))
         and type(p["shard"]) is str and bool(SHARD.fullmatch(p["shard"])) and p["review"] != p["dependency"]
         and p["layout_sha256"] == roles["layout"].blob.sha256
         and p["subscription_sha256"] == roles["subscription"].blob.sha256)
    source = exact(sealed(case.observed), "schema root scope shard layout_sha256 effective_tick writer_path file_digests "
                   "journal_mode_rows prefix retained_c3_pointer_sha256 job_binding pending_row notice "
                   "historical_receipt current_receipt source_text stock_read")
    need(source["schema"] == OBS and source["root"] == case.root and source["scope"] == sc
         and source["shard"] == p["shard"] and source["layout_sha256"] == p["layout_sha256"]
         and wire(source["effective_tick"]) == wire(tick) and source["journal_mode_rows"] == [["delete"]])
    bind_paths(roles, paths, raw, rows, producer_home, p, source)
    selected = C4 if lag else C3
    heads = lineage(source["prefix"], sc, selected)
    props = proof_boundary(roles, raw, source, p, tick, heads, lag)
    forecast(case, raw, p, *props, lag)
    oracle_pins = {b.sha256 for b in case.wires.values()}
    need(all(row[-1] not in oracle_pins for row in rows.values()))
    out = wire({"schema": PLAN, "root": case.root, "run_id": case.run_id,
                **{k: [roles[k].path, roles[k].blob.sha256] for k in ("pickup", "system_one", "recipient")},
                "frontier_sha256": roles["frontier"].blob.sha256, "pointer_sha256": roles["pointer"].blob.sha256,
                "pins": {k: b.sha256 for k, b in case.wires.items()},
                "source": {"writer_seq": selected, "writer_head": heads[selected], "effective_tick": tick},
                "inventory_sha256": case.census.sha256})
    need(0 < len(out) <= 32768)
    return out, root, plan, physical, sc, p["job_id"], p["notice_id"]


def build_pair(healthy, lag):
    """Purely validate the already furnished inputs; return only two v3 plan bytes."""
    try:
        h, l = one(healthy, False), one(lag, True)
        need(healthy.run_id != lag.run_id and h[2] != l[2] and not h[1].is_relative_to(l[1])
             and not l[1].is_relative_to(h[1]) and not h[2].is_relative_to(l[1]) and not l[2].is_relative_to(h[1])
             and not h[2].is_relative_to(l[2]) and not l[2].is_relative_to(h[2]) and not (h[3] & l[3])
             and h[4] != l[4] and h[5] != l[5] and h[6] != l[6])
        return h[0], l[0]
    except (TypeError, ValueError, KeyError, IndexError, OverflowError, RecursionError, AttributeError):
        raise Refused("offline preparation binding unavailable") from None
