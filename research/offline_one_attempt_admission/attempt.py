"""Synthetic candidate: consume one offline RUN slot before a fake callback."""
from contextlib import closing
from dataclasses import dataclass
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import stat

ORDER = ("healthy", "lag", "foreign")
APPROVAL = "og.synthetic-run.approval/v1"
CONTROL = "og.synthetic-run.control/v1"
EVIDENCE = "og.synthetic-run.evidence/v1"
BINDINGS = {"package_sha256", "host_sha256", "command_sha256", "case_seal_sha256", "run_id"}
PROOFS = {"START": ("START_OBSERVED",), "TEARDOWN": ("CLEAN",), "RESULT": ("EXPECTED", "FAILED")}
MAX = 16384
ID = re.compile(r"[A-Za-z0-9_.:-]{1,80}")
SHA = re.compile(r"[0-9a-f]{64}")
# These values are local dispositions, never reusable credentials.
DENIED = "NOT_ADMITTED"
UNAVAILABLE = "STATE_UNAVAILABLE"
SPENT = "ALREADY_SPENT"
UNKNOWN = "DISPATCH_NOT_PROVEN_DO_NOT_RETRY"
RETURNED = "FAKE_DISPATCH_RETURNED"


class Refused(ValueError):
    pass


@dataclass(frozen=True)
class Sealed:
    raw: bytes
    mac: str


@dataclass(frozen=True)
class Trust:
    issuer: str
    approval_key: bytes
    control_key: bytes
    evidence_key: bytes


@dataclass(frozen=True)
class StorePin:
    # Must be independently retained and never regenerated for a prior RUN.
    path: str
    device: int
    inode: int
    nonce: str
    packet_sha256: str


def need(ok):
    if not ok:
        raise Refused("synthetic one-attempt binding unavailable")


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def token(value):
    return type(value) is str and bool(ID.fullmatch(value))


def hex_pin(value):
    return type(value) is str and bool(SHA.fullmatch(value))


def uint(value):
    return type(value) is int and 0 <= value < 2 ** 63


def fields(obj, expected):
    need(type(obj) is dict and set(obj) == set(expected))
    return obj


def pairs(raw):
    obj = dict(raw)
    need(len(obj) == len(raw))
    return obj


def trust_keys(trust):
    need(type(trust) is Trust and token(trust.issuer))
    keys = (trust.approval_key, trust.control_key, trust.evidence_key)
    need(all(type(key) is bytes and len(key) == 32 for key in keys) and len(set(keys)) == len(keys))
    return keys


def open_seal(sealed, key, schema, keys):
    need(type(sealed) is Sealed and type(sealed.raw) is bytes and 0 < len(sealed.raw) <= MAX and hex_pin(sealed.mac))
    expected = hmac.new(key, schema.encode("ascii") + b"\0" + sealed.raw, hashlib.sha256).hexdigest()
    need(hmac.compare_digest(expected, sealed.mac))
    obj = fields(json.loads(sealed.raw.decode("ascii"), object_pairs_hook=pairs), {"schema", *keys})
    need(obj["schema"] == schema and canonical(obj) == sealed.raw)
    return obj


def approval(sealed, trust):
    key, _, _ = trust_keys(trust)
    obj = open_seal(sealed, key, APPROVAL, {"issuer", "decision_id", "kind", "valid_from", "valid_until",
                                                "store_path_sha256", "slots"})
    need(obj["issuer"] == trust.issuer and token(obj["decision_id"]) and obj["kind"] == "RUN"
         and uint(obj["valid_from"]) and uint(obj["valid_until"]) and obj["valid_from"] <= obj["valid_until"]
         and hex_pin(obj["store_path_sha256"]))
    need(type(obj["slots"]) is list and len(obj["slots"]) == len(ORDER))
    for expected, item in zip(ORDER, obj["slots"]):
        fields(item, BINDINGS | {"slot"})
        need(item["slot"] == expected and token(item["run_id"])
             and all(hex_pin(item[k]) for k in BINDINGS - {"run_id"}))
    need(len({c["run_id"] for c in obj["slots"]}) == len(ORDER))
    return obj


def control(sealed, trust, decision, packet, tick):
    _, key, _ = trust_keys(trust)
    obj = open_seal(sealed, key, CONTROL, {"issuer", "decision_id", "packet_sha256", "tick", "revoked"})
    need(obj["issuer"] == trust.issuer and obj["decision_id"] == decision["decision_id"]
         and obj["packet_sha256"] == packet and uint(tick) and uint(obj["tick"]) and obj["tick"] == tick
         and decision["valid_from"] <= tick <= decision["valid_until"] and obj["revoked"] is False)


def proof(sealed, trust, decision, packet, case, attempt_nonce):
    _, _, key = trust_keys(trust)
    obj = open_seal(sealed, key, EVIDENCE, {"issuer", "decision_id", "packet_sha256", "slot", "run_id",
                                          "attempt_nonce", "kind", "finding", "receipt_sha256"})
    need(obj["issuer"] == trust.issuer and obj["decision_id"] == decision["decision_id"]
         and obj["packet_sha256"] == packet and obj["slot"] == case["slot"]
         and obj["run_id"] == case["run_id"] and hex_pin(attempt_nonce) and obj["attempt_nonce"] == attempt_nonce
         and type(obj["kind"]) is str and obj["kind"] in PROOFS and obj["finding"] in PROOFS[obj["kind"]]
         and hex_pin(obj["receipt_sha256"]))
    return obj["kind"], obj["finding"]


def _path(raw):
    need(type(raw) is str)
    p = Path(raw)
    need(p.is_absolute() and p.parent != p and p.parts[0] == "/" and ".." not in p.parts and str(p) == raw)
    return p


def _store_path(raw, policy):
    p = _path(raw)
    need(digest(raw.encode("utf-8")) == policy["store_path_sha256"])
    return p


def _identity(p):
    i = p.lstat()
    need(stat.S_ISREG(i.st_mode) and i.st_nlink == 1 and i.st_uid == os.geteuid() and not i.st_mode & 0o077)
    return i.st_dev, i.st_ino


def _readwrite(p):
    return sqlite3.connect(p.as_uri() + "?mode=rw", uri=True, isolation_level=None, timeout=3)


def provision(path, signed_approval, trust):
    """Explicit enrollment for a NEW fictional decision only; never recovery."""
    policy = approval(signed_approval, trust)
    p = _store_path(path, policy)
    fd = os.open(p, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    ident = _identity(p)
    packet, nonce = digest(signed_approval.raw), secrets.token_hex(32)
    with closing(_readwrite(p)) as db:
        db.execute("PRAGMA synchronous=FULL")
        need(db.execute("PRAGMA journal_mode").fetchone() == ("delete",))
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE approved (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    nonce TEXT NOT NULL, packet_sha TEXT NOT NULL, raw BLOB NOT NULL, mac TEXT NOT NULL)""")
        db.execute("""CREATE TABLE attempt (issuer TEXT NOT NULL, decision TEXT NOT NULL, slot TEXT NOT NULL,
                    spent_nonce TEXT, start BLOB, start_mac TEXT, teardown BLOB, teardown_mac TEXT,
                    result BLOB, result_mac TEXT, PRIMARY KEY(issuer,decision,slot))""")
        db.execute("INSERT INTO approved VALUES(1,?,?,?,?)", (nonce, packet, signed_approval.raw, signed_approval.mac))
        db.executemany("INSERT INTO attempt (issuer,decision,slot) VALUES(?,?,?)",
                       [(trust.issuer, policy["decision_id"], slot) for slot in ORDER])
        db.commit()
    need(_identity(p) == ident)
    return StorePin(path, *ident, nonce, packet)


def _connect(state):
    need(type(state) is StorePin and hex_pin(state.nonce) and hex_pin(state.packet_sha256))
    p = _path(state.path)
    identity = state.device, state.inode
    need(_identity(p) == identity)
    db = _readwrite(p)
    try:
        need(_identity(p) == identity)
        db.execute("PRAGMA synchronous=FULL")
        need(db.execute("PRAGMA journal_mode").fetchone() == ("delete",)
             and db.execute("PRAGMA synchronous").fetchone() == (2,))
        return db
    except BaseException:
        db.close()
        raise


def _snapshot(db, ref, signed, trust, policy):
    _store_path(ref.path, policy)
    packet = digest(signed.raw)
    need(packet == ref.packet_sha256
         and db.execute("SELECT * FROM approved").fetchall() == [(1, ref.nonce, packet, signed.raw, signed.mac)])
    rows = db.execute("SELECT * FROM attempt").fetchall()
    need(len(rows) == len(ORDER))
    rows = {r[2]: r for r in rows}
    need(set(rows) == set(ORDER))
    out = {}
    prior_ready = True
    nonces = set()
    for case in policy["slots"]:
        slot = case["slot"]
        issuer, decision_id, _, nonce, *serialized = rows[slot]
        need((issuer, decision_id) == (trust.issuer, policy["decision_id"]))
        need(nonce is None or (hex_pin(nonce) and nonce not in nonces and prior_ready))
        if nonce is not None:
            nonces.add(nonce)
        facts = {}
        for i, key in enumerate(PROOFS):
            raw, mac = serialized[2*i:2*i+2]
            need((raw is None) == (mac is None))
            if raw is not None:
                need(nonce is not None)
                kind, finding = proof(Sealed(raw, mac), trust, policy, packet, case, nonce)
                need(kind == key and (kind == "START" or facts["START"] == "START_OBSERVED"))
                facts[key] = finding
            else:
                facts[key] = "UNKNOWN"
        prior_ready = _complete(facts)
        out[slot] = {"spent": nonce is not None, "attempt_nonce": nonce,
                     "launch": facts["START"], "teardown": facts["TEARDOWN"], "result": facts["RESULT"]}
    return out


def _complete(facts):
    return (facts["START"], facts["TEARDOWN"], facts["RESULT"]) == ("START_OBSERVED", "CLEAN", "EXPECTED")


def _next(prior):
    return (prior["launch"], prior["teardown"], prior["result"]) == ("START_OBSERVED", "CLEAN", "EXPECTED")


def _project(ref, signed, trust, policy):
    need(type(ref) is StorePin)
    _store_path(ref.path, policy)
    with closing(_connect(ref)) as db:
        db.execute("BEGIN")
        return _snapshot(db, ref, signed, trust, policy)


def status(ref, signed, trust):
    """Read durable spent and distinct trusted observations, or None if unavailable."""
    try:
        return _project(ref, signed, trust, approval(signed, trust))
    except (OSError, ValueError, sqlite3.Error, OverflowError, RecursionError, TypeError, IndexError, KeyError):
        return None


def attempt(ref, signed, trust, current_control, tick, slot, requested, fake_dispatch):
    """Burn before callback; never return a portable permit or retry the callback."""
    try:
        policy = approval(signed, trust)
        packet = digest(signed.raw)
        control(current_control, trust, policy, packet, tick)
        need(type(slot) is str and slot in ORDER)
        pos = ORDER.index(slot)
        case = policy["slots"][pos]
        expected = {k: case[k] for k in BINDINGS} | {"packet_sha256": packet}
        need(type(requested) is dict and set(requested) == set(expected)
             and all(type(v) is str for v in requested.values()) and requested == expected and callable(fake_dispatch))
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError):
        return DENIED
    if type(ref) is not StorePin or ref.packet_sha256 != packet:
        return UNAVAILABLE
    nonce, committing = secrets.token_hex(32), False
    try:
        _store_path(ref.path, policy)
        with closing(_connect(ref)) as db:
            db.execute("BEGIN IMMEDIATE")
            current = _snapshot(db, ref, signed, trust, policy)
            if current[slot]["spent"]:
                return SPENT
            if pos and not _next(current[ORDER[pos-1]]):
                return DENIED
            changed = db.execute("UPDATE attempt SET spent_nonce=? WHERE issuer=? AND decision=? AND slot=? AND spent_nonce IS NULL",
                                 (nonce, trust.issuer, policy["decision_id"], slot))
            need(changed.rowcount == 1)
            committing = True
            db.commit()
        # An uncertain commit or projection never turns into permission.
        need(_project(ref, signed, trust, policy)[slot]["attempt_nonce"] == nonce)
    except (OSError, ValueError, sqlite3.Error, OverflowError, RecursionError, TypeError, IndexError, KeyError):
        return UNKNOWN if committing else UNAVAILABLE
    try:
        fake_dispatch()
    except Exception:
        return UNKNOWN
    return RETURNED


def observe(ref, signed, trust, slot, witness):
    """Add one authenticated synthetic fact for a spent slot, never clear or refund a spend."""
    try:
        policy = approval(signed, trust)
        need(type(slot) is str and slot in ORDER)
        case = policy["slots"][ORDER.index(slot)]
        packet = digest(signed.raw)
        need(type(ref) is StorePin)
        _store_path(ref.path, policy)
        with closing(_connect(ref)) as db:
            db.execute("BEGIN IMMEDIATE")
            current = _snapshot(db, ref, signed, trust, policy)[slot]
            kind, _ = proof(witness, trust, policy, packet, case, current["attempt_nonce"])
            need(kind == "START" or current["launch"] == "START_OBSERVED")
            field = {"START": "start", "TEARDOWN": "teardown", "RESULT": "result"}[kind]
            key = (trust.issuer, policy["decision_id"], slot)
            former = db.execute(f"SELECT {field}, {field}_mac FROM attempt WHERE issuer=? AND decision=? AND slot=?",
                                key).fetchone()
            if former == (witness.raw, witness.mac):
                return True
            need(former == (None, None))
            db.execute(f"UPDATE attempt SET {field}=?,{field}_mac=? WHERE issuer=? AND decision=? AND slot=?",
                       (witness.raw, witness.mac, *key))
            db.commit()
            return True
    except (OSError, ValueError, sqlite3.Error, OverflowError, RecursionError, TypeError, IndexError, KeyError):
        return False
