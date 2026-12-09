"""One opt-in, offline paper caller attempt. This adapter has NO transport or send method.

The caller provisions this one-slot store once and retains the returned enrollment
in trusted configuration OUTSIDE its restore set. A restarted reader needs only
that configuration and an intact persisted attempt to recover the material request.
A missing store, missing anchor or stale generation never grants a retry.
"""
from __future__ import annotations
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import uuid

from .broker import _fingerprint

VERSION = "og.paper-caller-slot/1"
PHASE = "original_outcome_unconfirmed"
HEX = re.compile(r"[a-f0-9]{64}\Z")


class Unavailable(ValueError):
    """Caller evidence unavailable. The code is not a transport result."""


def _wire(v):
    return json.dumps(v, ensure_ascii=True, sort_keys=True, separators=(",",":"), allow_nan=False)


def _token(v):
    return type(v) is str and bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,159}", v))


def _material(a):
    if (type(a) is not dict or set(a) != {"symbol","side","quantity","limit_price"}
            or type(a["symbol"]) is not str or not re.fullmatch(r"[A-Z][A-Z0-9.-]{0,15}",a["symbol"])
            or a["side"] not in ("buy","sell") or type(a["quantity"]) is not int or not 0 < a["quantity"] <= 2**53-1
            or type(a["limit_price"]) not in (int,float) or not 0 < a["limit_price"] <= 1e12
            or not math.isfinite(a["limit_price"])):
        raise Unavailable("unsupported_request_shape")
    return {**a,"limit_price":float(a["limit_price"])}


@dataclass(frozen=True)
class Enrollment:
    version: str
    caller_id: str
    tenant: str
    book: str
    mandate_id: str
    receiver_epoch: str
    store_incarnation: str
    intent_instance: str
    client_order_id: str
    sdk_material_sha256: str

    def __post_init__(self):
        if (self.version != VERSION or any(not _token(v) for v in asdict(self).values())
                or not HEX.fullmatch(self.sdk_material_sha256)):
            raise Unavailable("invalid_caller_enrollment")


def _open(path, mode):
    # Existing file only. No automatic creation/recovery/fallback to other generation.
    p = Path(path)
    if p.is_symlink() or not p.is_file():
        raise Unavailable("caller_store_unavailable")
    db = sqlite3.connect(p.resolve().as_uri()+"?mode="+mode, uri=True,timeout=2,isolation_level=None)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        if mode=="ro":
            db.execute("PRAGMA query_only=ON")
        else:
            if db.execute("PRAGMA journal_mode").fetchone() != ("delete",):
                raise Unavailable("unsupported_caller_journal_mode")
            db.execute("PRAGMA synchronous=EXTRA"); db.execute("PRAGMA fullfsync=ON")
        return db
    except BaseException:
        db.close(); raise


def provision(path, *, caller_id, tenant, book, mandate_id, receiver_epoch, client_order_id, action):
    """Deliberate, first-only enrollment in an existing protected directory. Never call on a failed recovery."""
    a = _material(action)
    ticket = Enrollment(VERSION,caller_id,tenant,book,mandate_id,receiver_epoch,
                        uuid.uuid4().hex,uuid.uuid4().hex,client_order_id,_fingerprint(a))
    p = Path(path)
    # A crash or provisioning failure leaves the slot unavailable; never remove
    # a surviving file or create a replacement silently.
    fd = os.open(p,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); os.close(fd)
    db = _open(p,"rw")
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE enrollment (slot INTEGER PRIMARY KEY CHECK(slot=1), config TEXT NOT NULL)")
        db.execute("CREATE TABLE attempt (slot INTEGER PRIMARY KEY CHECK(slot=1), anchor TEXT NOT NULL, digest TEXT NOT NULL)")
        db.execute("INSERT INTO enrollment VALUES(1,?)",(_wire(asdict(ticket)),)); db.commit()
    finally:
        db.close()
    dirfd = os.open(p.parent, os.O_RDONLY | os.O_DIRECTORY)
    try: os.fsync(dirfd)
    finally: os.close(dirfd)
    return ticket


def _enrolled(db,ticket):
    if type(ticket) is not Enrollment or db.execute("SELECT slot,config FROM enrollment LIMIT 2").fetchall() != [(1,_wire(asdict(ticket)))]:
        raise Unavailable("caller_scope_or_generation_mismatch")


def _record(ticket,key,a):
    if key != ticket.client_order_id or _fingerprint(a) != ticket.sdk_material_sha256:
        raise Unavailable("original_key_or_material_conflict")
    return {"enrollment":asdict(ticket),"action":a,"phase":PHASE,
            "caller_clock":{"domain":"one-slot-caller-claim", "ordinal":1}}


def _digest(line): return hashlib.sha256(line.encode("ascii")).hexdigest()


def _verified(row,ticket):
    if not row: raise Unavailable("no_anchored_attempt_at_this_read")
    if len(row)!=1 or row[0][0]!=1: raise Unavailable("ambiguous_caller_store")
    _,line,sha=row[0]
    if type(line) is not str or len(line)>8192 or _digest(line)!=sha: raise Unavailable("caller_anchor_integrity_mismatch")
    obj=json.loads(line)
    if (_wire(_record(ticket,ticket.client_order_id,_material(obj["action"])))!=line):
        raise Unavailable("caller_anchor_binding_mismatch")
    return obj,sha


def _capture(path,ticket,client_order_id,action):
    if type(ticket) is not Enrollment: raise Unavailable("caller_enrollment_required")
    db=_open(path,"rw")
    try:
        db.execute("BEGIN IMMEDIATE"); _enrolled(db,ticket)
        record=_record(ticket,client_order_id,_material(action)); line=_wire(record); sha=_digest(line)
        prior=db.execute("SELECT slot,anchor,digest FROM attempt LIMIT 2").fetchall()
        if prior:
            _verified(prior,ticket)
            db.rollback()
            return "already_anchored_reconcile_only"
        db.execute("INSERT INTO attempt VALUES(1,?,?)",(line,sha)); db.commit()
        return "new_anchor_committed"
    finally:
        db.close()


class CaptureOnlyPaperReceiver:
    """Actual ReceiverPaperBroker.propose_once seam, deliberately without downstream transport.

    Even after a successful durable claim we cannot grant a send: no atomic
    remote fence, durable independent high-water service, or delivery evidence.
    """
    def __init__(self,path,ticket):
        self.path,self.ticket,self.last_capture=path,ticket,None

    def propose_once(self,symbol,side,quantity,limit_price,*,client_order_id):
        try:
            self.last_capture=_capture(self.path,self.ticket,client_order_id,
                dict(symbol=symbol,side=side,quantity=quantity,limit_price=limit_price))
        except (OSError,ValueError,KeyError,TypeError,sqlite3.Error) as e:
            self.last_capture=str(e) if isinstance(e,Unavailable) else "caller_record_unavailable"
        # The SDK's third result, not a rejection, fill, promise to resend, or
        # assertion that the hypothetical transport actually ran.
        raise Unavailable("capture_only_reconcile_original")


def read_original(path,ticket):
    """Read-only enumeration of the single enrolled attempt; no caller-supplied order terms or network."""
    base={"status":"unresolved","reason":None,"anchor":None,"anchor_sha256":None,
          "retry_authorized":False,"original_delivery":None,"venue_outcome":None}
    db=None
    try:
        if type(ticket) is not Enrollment: raise Unavailable("caller_enrollment_required")
        db=_open(path,"ro"); db.execute("BEGIN"); _enrolled(db,ticket)
        obj,sha=_verified(db.execute("SELECT slot,anchor,digest FROM attempt LIMIT 2").fetchall(),ticket)
        return {**base,"status":"original_anchor_observed","anchor":obj,"anchor_sha256":sha}
    except (OSError,ValueError,KeyError,TypeError,sqlite3.Error) as e:
        return {**base,"reason":str(e) if isinstance(e,Unavailable) else "caller_record_unavailable"}
    finally:
        if db is not None: db.close()
