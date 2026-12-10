"""Bounded, synthetic decision-memory routing baseline. No product integration."""

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import argparse
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import tempfile

TOKEN = re.compile(r"[A-Za-z0-9_.:/-]{1,96}")
HASH = re.compile(r"[a-f0-9]{64}")
WORDS = re.compile(r"\w+", re.UNICODE)
ZERO = "0" * 64
MAX_BODY = 4096
MAX_SCAN = 4096
MAX_REQUIRED = 24
SCHEMA = "orderguard.decision-memory.route/v1"

DDL = """
CREATE TABLE IF NOT EXISTS occurrences (
    scope TEXT NOT NULL, seq INTEGER NOT NULL, arrival_id TEXT NOT NULL,
    claim_key TEXT NOT NULL, effective_from INTEGER NOT NULL, effective_until INTEGER,
    supersedes INTEGER, deps TEXT NOT NULL, body BLOB NOT NULL, body_sha256 TEXT NOT NULL,
    intent_sha256 TEXT NOT NULL, previous_head TEXT NOT NULL, head TEXT NOT NULL,
    PRIMARY KEY(scope, seq), UNIQUE(scope, arrival_id)
);
CREATE INDEX IF NOT EXISTS occurrence_claim_heads ON occurrences(scope, claim_key, seq);
CREATE TABLE IF NOT EXISTS scope_producers (
    scope TEXT PRIMARY KEY, producer TEXT NOT NULL
);
-- Optional producer metadata. Old rows and their canonical hashes stay unchanged.
CREATE TABLE IF NOT EXISTS occurrence_projections (
    scope TEXT NOT NULL, seq INTEGER NOT NULL, projection TEXT NOT NULL,
    PRIMARY KEY(scope, seq)
);
CREATE TABLE IF NOT EXISTS decision_receipts (
    scope TEXT NOT NULL, sha256 TEXT NOT NULL, receipt TEXT NOT NULL,
    PRIMARY KEY(scope, sha256)
);
"""


def raw_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def valid_tick(value):
    return type(value) is int and 0 <= value < 2**63


def token(value):
    return type(value) is str and TOKEN.fullmatch(value) is not None


@dataclass(frozen=True)
class Scope:
    tenant: str
    book: str
    generation: str

    def __post_init__(self):
        if not all(token(v) for v in (self.tenant, self.book, self.generation)):
            raise ValueError("invalid scope")

    @property
    def sql(self):
        return raw_json(asdict(self)).decode()


@dataclass(frozen=True)
class Ref:
    scope: Scope
    seq: int


@dataclass(frozen=True)
class EvidenceProjection:
    producer: str
    kind: str
    start: int
    end: int
    span_sha256: str

    def quote(self, body):
        if (not token(self.producer) or self.kind not in ("source", "revision", "withdrawal", "decision")
                or not valid_tick(self.start) or not valid_tick(self.end)
                or not 0 <= self.start < self.end <= len(body)
                or type(self.span_sha256) is not str or not HASH.fullmatch(self.span_sha256)):
            raise ValueError("invalid producer evidence span")
        fragment = body[self.start:self.end]
        if sha(fragment) != self.span_sha256:
            raise ValueError("producer evidence span mismatch")
        # A UTF-8 body plus a strictly decoded slice proves both byte boundaries.
        return fragment.decode("utf-8")


@dataclass(frozen=True)
class Cut:
    scope: Scope
    committed_seq: int
    effective_tick: int
    head_sha256: str


@dataclass(frozen=True)
class Request:
    cut: Cut
    roots: tuple[str, ...]
    query: str
    byte_budget: int = 16384
    optional_limit: int = 3


class Gap(Exception):
    """Required context is not established at this point."""


class ProducerNotEnrolled(ValueError):
    """The designated producer for this scope does not match the operation."""


def _words(text):
    return frozenset(WORDS.findall(text.casefold()))


def lexical_rank(rows, query):
    """Reference ranker. A future bounded index may propose optional refs only."""
    words = _words(query)
    ranked = [(len(words & _words(row["body"].decode("utf-8"))), row) for row in rows]
    return [row for score, row in sorted(ranked, key=lambda x: (-x[0], x[1]["seq"])) if score]


def _shape_meta(row):
    meta = {"arrival_id": row["arrival_id"], "claim_key": row["claim_key"],
            "effective_from": row["effective_from"], "effective_until": row["effective_until"],
            "supersedes": row["supersedes"], "requires": json.loads(row["deps"]),
            "body_sha256": row["body_sha256"]}
    if row["projection"] is not None:
        encoded = json.loads(row["projection"])
        EvidenceProjection(**encoded).quote(row["body"])
        if raw_json(encoded).decode() != row["projection"]:
            raise ValueError("noncanonical producer metadata")
        meta["projection"] = encoded
    return meta


def _projection(row):
    return EvidenceProjection(**json.loads(row["projection"])) if row["projection"] is not None else None


def _event_head(scope, sequence, previous, intent):
    return sha(raw_json([scope, sequence, previous, intent]))


def _attach_digest(packet):
    return {**packet, "receipt_sha256": sha(raw_json(packet))}


class Store:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=2.0)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(DDL)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.db.close()

    @contextmanager
    def _transaction(self, write=False):
        self.db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        try:
            yield
        except BaseException:
            self.db.rollback()
            raise
        else:
            self.db.commit()

    def _last(self, scope):
        row = self.db.execute("SELECT seq,head FROM occurrences WHERE scope=? ORDER BY seq DESC LIMIT 1",
                              (scope.sql,)).fetchone()
        return (0, ZERO) if row is None else (row["seq"], row["head"])

    def _row(self, scope, seq):
        return self.db.execute("""SELECT o.*, p.projection FROM occurrences o
                               LEFT JOIN occurrence_projections p USING(scope, seq)
                               WHERE o.scope=? AND o.seq=?""", (scope.sql, seq)).fetchone()

    def occurrence_ref(self, scope, arrival_id):
        """Resolve a scoped immutable arrival identity; absence is not a withdrawal."""
        if not isinstance(scope, Scope) or not token(arrival_id):
            raise ValueError("invalid arrival lookup")
        row = self.db.execute("SELECT seq FROM occurrences WHERE scope=? AND arrival_id=?",
                              (scope.sql, arrival_id)).fetchone()
        return None if row is None else Ref(scope, row["seq"])

    def _existing_ref(self, scope, ref):
        if not isinstance(ref, Ref) or ref.scope != scope or not valid_tick(ref.seq) or ref.seq == 0:
            raise ValueError("dependency/correction reference is not in this scope")
        row = self._row(scope, ref.seq)
        if row is None:
            raise ValueError("dependency/correction reference is absent")
        return row

    def append(self, scope, arrival_id, claim_key, text, *, effective_from=0, effective_until=None,
               supersedes=None, requires=(), projection=None, return_replay=False):
        """One BLOB per arrival; optionally return (Ref, is_exact_retry)."""
        if not isinstance(scope, Scope) or not token(arrival_id) or not token(claim_key):
            raise ValueError("invalid arrival coordinates")
        if not (valid_tick(effective_from) and (effective_until is None or
                                                (valid_tick(effective_until) and effective_from < effective_until))):
            raise ValueError("invalid effective interval")
        if type(text) is not str or not 0 < len(text.encode("utf-8")) <= MAX_BODY:
            raise ValueError("body outside bounded UTF-8 input")
        if type(requires) is not tuple or len(requires) > MAX_REQUIRED:
            raise ValueError("invalid dependency list")
        raw = text.encode("utf-8")
        if projection is not None:
            if not isinstance(projection, EvidenceProjection):
                raise ValueError("invalid producer projection")
            projection.quote(raw)
        with self._transaction(write=True):
            enrolled = self.db.execute("SELECT producer FROM scope_producers WHERE scope=?", (scope.sql,)).fetchone()
            if projection is None:
                if enrolled is not None:
                    raise ProducerNotEnrolled("producer scope requires explicit evidence metadata")
            elif enrolled is not None and enrolled["producer"] != projection.producer:
                raise ProducerNotEnrolled("producer differs from scope enrollment")
            dependencies = [self._existing_ref(scope, ref) for ref in requires]
            deps = [row["seq"] for row in dependencies]
            if len(set(deps)) != len(deps):
                raise ValueError("duplicate dependency")
            prior = self._existing_ref(scope, supersedes) if supersedes is not None else None
            parent = prior["seq"] if prior is not None else None
            if prior is not None and (prior["claim_key"], prior["effective_from"], prior["effective_until"]) != (
                    claim_key, effective_from, effective_until):
                raise ValueError("correction must target the same claim and effective interval")
            meta = {"arrival_id": arrival_id, "claim_key": claim_key, "effective_from": effective_from,
                    "effective_until": effective_until, "supersedes": parent, "requires": deps, "body_sha256": sha(raw)}
            if projection is not None:
                meta["projection"] = asdict(projection)
            intent = sha(raw_json(meta))
            seen = self.db.execute("SELECT seq,body,intent_sha256 FROM occurrences WHERE scope=? AND arrival_id=?",
                                   (scope.sql, arrival_id)).fetchone()
            if seen is not None:
                if seen["intent_sha256"] != intent or seen["body"] != raw:
                    raise ValueError("arrival already has a different canonical occurrence")
                ref = Ref(scope, seen["seq"])
                return (ref, True) if return_replay else ref
            # Source validation and compare-and-append share one writer transaction.
            # Read the single latest row only; old authorizations cannot fork a claim.
            latest_pos = self.db.execute("SELECT seq FROM occurrences WHERE scope=? AND claim_key=? "
                                         "ORDER BY seq DESC LIMIT 1", (scope.sql, claim_key)).fetchone()
            latest = self._row(scope, latest_pos["seq"]) if latest_pos is not None else None
            if projection is None:
                if (latest is not None and _projection(latest) is not None
                        or prior is not None and _projection(prior) is not None):
                    raise ValueError("producer claim cannot be amended without producer metadata")
            else:
                if latest is not None:
                    if parent != latest["seq"] or _projection(latest) is None:
                        raise ValueError("target is not the latest producer occurrence of this claim")
                    target_projection = _projection(latest)
                    if target_projection.producer != projection.producer:
                        raise ValueError("producer does not own target occurrence")
                    if (projection.kind == "source"
                            or (projection.kind == "decision") != (target_projection.kind == "decision")
                            or (projection.kind == "withdrawal" and target_projection.kind == "withdrawal")):
                        raise ValueError("incompatible producer operation")
                elif projection.kind in ("revision", "withdrawal"):
                    raise ValueError("producer operation lacks a prior occurrence")
                if (projection.kind == "decision") != bool(dependencies):
                    raise ValueError("only decisions declare nonempty prerequisites")
                for dep in dependencies:
                    source = _projection(dep)
                    if source is None or source.producer != projection.producer or source.kind == "withdrawal":
                        raise ValueError("unsupported producer prerequisite")
            tail, previous = self._last(scope)
            if projection is not None:
                if tail >= MAX_SCAN:
                    raise ValueError("producer scope exceeds reference scan limit")
                if enrolled is None:
                    if tail != 0:
                        raise ProducerNotEnrolled("legacy scope cannot be promoted to producer authority")
                    self.db.execute("INSERT INTO scope_producers VALUES (?,?)", (scope.sql, projection.producer))
            seq = tail + 1
            self.db.execute("INSERT INTO occurrences VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                            (scope.sql, seq, arrival_id, claim_key, effective_from, effective_until, parent,
                             raw_json(deps).decode(), raw, meta["body_sha256"], intent, previous,
                             _event_head(scope.sql, seq, previous, intent)))
            if projection is not None:
                self.db.execute("INSERT INTO occurrence_projections VALUES (?,?,?)",
                                (scope.sql, seq, raw_json(meta["projection"]).decode()))
            ref = Ref(scope, seq)
            return (ref, False) if return_replay else ref

    def capture(self, scope, effective_tick, known_seq=None):
        """Choose a scoped committed cutoff separately from the effective clock."""
        if not isinstance(scope, Scope) or not valid_tick(effective_tick):
            raise ValueError("invalid effective cut")
        with self._transaction():
            tail, head = self._last(scope)
            if known_seq is None:
                known_seq = tail
            elif not valid_tick(known_seq) or known_seq > tail:
                raise ValueError("unknown committed cut")
            elif known_seq != tail:
                head = ZERO if known_seq == 0 else self._row(scope, known_seq)["head"]
            return Cut(scope, known_seq, effective_tick, head)

    @staticmethod
    def _validate_request(req):
        if not isinstance(req, Request) or not isinstance(req.cut, Cut) or not isinstance(req.cut.scope, Scope):
            raise ValueError("typed request and cut required")
        cut = req.cut
        if not (valid_tick(cut.committed_seq) and valid_tick(cut.effective_tick) and
                type(cut.head_sha256) is str and HASH.fullmatch(cut.head_sha256)):
            raise ValueError("invalid cut")
        if not (type(req.roots) is tuple and 0 < len(req.roots) <= MAX_REQUIRED
                and all(token(k) for k in req.roots) and len(set(req.roots)) == len(req.roots)
                and type(req.query) is str and len(req.query.encode("utf-8")) <= 4096
                and type(req.byte_budget) is int and 0 <= req.byte_budget <= 262144
                and type(req.optional_limit) is int and 0 <= req.optional_limit <= 24):
            raise ValueError("invalid route limits or roots")

    def _prefix(self, cut):
        if cut.committed_seq > MAX_SCAN:
            raise Gap("REFERENCE_SCAN_LIMIT")
        rows = self.db.execute("""SELECT o.*, p.projection FROM occurrences o
                               LEFT JOIN occurrence_projections p USING(scope, seq)
                               WHERE o.scope=? AND o.seq<=? ORDER BY o.seq""",
                               (cut.scope.sql, cut.committed_seq)).fetchall()
        previous = ZERO
        if len(rows) != cut.committed_seq:
            raise Gap("UNKNOWN_COMMITTED_PREFIX")
        for i, row in enumerate(rows, 1):
            intent = sha(raw_json(_shape_meta(row)))
            head = _event_head(cut.scope.sql, i, previous, intent)
            if not (i == row["seq"] and previous == row["previous_head"] and intent == row["intent_sha256"]
                    and type(row["body"]) is bytes and 0 < len(row["body"]) <= MAX_BODY
                    and sha(row["body"]) == row["body_sha256"] and head == row["head"]):
                raise Gap("COMMITTED_PREFIX_MISMATCH")
            row["body"].decode("utf-8")
            previous = head
        if previous != cut.head_sha256:
            raise Gap("COMMITTED_HEAD_MISMATCH")
        return rows

    @staticmethod
    def _heads(rows, effective_tick):
        eligible = [row for row in rows if row["effective_from"] <= effective_tick and
                    (row["effective_until"] is None or effective_tick < row["effective_until"])]
        replaced = {row["supersedes"] for row in eligible}
        heads = {}
        for row in eligible:
            if row["seq"] not in replaced:
                heads.setdefault(row["claim_key"], []).append(row)
        return heads

    @staticmethod
    def _close(heads, by_seq, roots):
        done, trail = {}, set()

        def active(key):
            rows = heads.get(key, [])
            if not rows:
                raise Gap("MISSING_REQUIRED_CLAIM")
            if len(rows) != 1:
                raise Gap("AMBIGUOUS_REQUIRED_CLAIM")
            projection = _projection(rows[0])
            if projection is not None and projection.kind == "withdrawal":
                raise Gap("WITHDRAWN_REQUIRED_CLAIM")
            return rows[0]

        def visit(row):
            seq = row["seq"]
            if seq in trail:
                raise Gap("REQUIRED_DEPENDENCY_CYCLE")
            if seq in done:
                return
            if len(done) + len(trail) >= MAX_REQUIRED:
                raise Gap("REQUIRED_CLOSURE_LIMIT")
            trail.add(seq)
            for ref in json.loads(row["deps"]):
                dep = by_seq.get(ref)
                if dep is None:
                    raise Gap("MISSING_REQUIRED_OCCURRENCE")
                if active(dep["claim_key"])["seq"] != ref:
                    raise Gap("SUPERSEDED_REQUIRED_DEPENDENCY")
                visit(dep)
            trail.remove(seq)
            done[seq] = row

        for key in roots:
            visit(active(key))
        return list(done.values())

    @staticmethod
    def _evidence(row):
        body = row["body"]
        if sha(body) != row["body_sha256"]:
            raise Gap("SOURCE_BYTES_MISMATCH")
        item = {"seq": row["seq"], "claim_key": row["claim_key"], "source_sha256": row["body_sha256"],
                "start": 0, "end": len(body), "quote": body.decode("utf-8")}
        projection = _projection(row)
        if projection is None:
            return item
        if projection.kind == "withdrawal":
            raise Gap("WITHDRAWN_REQUIRED_CLAIM")
        try:
            if sha(raw_json(_shape_meta(row))) != row["intent_sha256"]:
                raise ValueError("producer provenance does not match committed intent")
            quote = projection.quote(body)
        except (TypeError, ValueError, UnicodeError):
            raise Gap("PRODUCER_PROJECTION_MISMATCH") from None
        return {**item, "start": projection.start, "end": projection.end, "quote": quote,
                "span_sha256": projection.span_sha256, "arrival_id": row["arrival_id"],
                "producer": projection.producer, "kind": projection.kind}

    def _route(self, req):
        base = {"schema": SCHEMA, "cut": asdict(req.cut), "roots": list(req.roots), "authorizes_action": False}
        try:
            rows = self._prefix(req.cut)
            heads = self._heads(rows, req.cut.effective_tick)
            required = self._close(heads, {row["seq"]: row for row in rows}, req.roots)
        except Gap as gap:
            return {**base, "status": "REQUIRED_UNAVAILABLE", "reason": str(gap), "required": [], "optional": []}
        except (TypeError, ValueError, KeyError, UnicodeError):
            return {**base, "status": "REQUIRED_UNAVAILABLE", "reason": "LOCAL_STORE_NOT_INTERPRETABLE",
                    "required": [], "optional": []}
        ids = {row["seq"] for row in required}
        # Optional context is retrieved as isolated source occurrences. A row
        # declaring a decision closure may not sneak in via the optional lane.
        optional = lexical_rank([group[0] for group in heads.values()
                                 if len(group) == 1 and group[0]["seq"] not in ids and group[0]["deps"] == "[]"
                                 and (not (projection := _projection(group[0])) or projection.kind != "withdrawal")],
                                req.query)
        packet = {**base, "status": "RESOLVED", "required": [self._evidence(row) for row in required],
                  "optional": [], "optional_truncated": bool(optional)}
        if len(raw_json(_attach_digest(packet))) > req.byte_budget:
            return {**base, "status": "REQUIRED_OVER_BUDGET", "reason": "EXACT_PACKET_BYTES",
                    "required": [], "optional": []}
        for row in optional[:req.optional_limit]:
            next_optional = packet["optional"] + [self._evidence(row)]
            candidate = {**packet, "optional": next_optional,
                         "optional_truncated": len(next_optional) < len(optional)}
            if len(raw_json(_attach_digest(candidate))) > req.byte_budget:
                break
            packet = candidate
        return _attach_digest(packet)

    def route(self, req):
        self._validate_request(req)
        with self._transaction():
            return self._route(req)

    def _remember(self, req):
        packet = self._route(req)
        if packet["status"] == "RESOLVED":
            # Store only the exact presentation sequence and immutable refs.
            index = {k: v for k, v in packet.items() if k not in ("required", "optional")}
            for lane in ("required", "optional"):
                index[lane] = [item["seq"] for item in packet[lane]]
            self.db.execute("INSERT OR IGNORE INTO decision_receipts VALUES (?,?,?)",
                            (req.cut.scope.sql, packet["receipt_sha256"], raw_json(index).decode()))
        return packet

    def remember(self, req):
        self._validate_request(req)
        with self._transaction(write=True):
            return self._remember(req)

    def route_producer_current(self, scope, producer, effective_tick, roots, query,
                               byte_budget=16384, optional_limit=3, *, archive=False):
        """Pin latest producer cut and render inside the same SQLite snapshot."""
        if not isinstance(scope, Scope) or not token(producer) or type(archive) is not bool:
            raise ValueError("invalid current route or producer")
        with self._transaction(write=archive):
            enrollment = self.db.execute("SELECT producer FROM scope_producers WHERE scope=?",
                                         (scope.sql,)).fetchone()
            if enrollment is None or enrollment["producer"] != producer:
                raise ProducerNotEnrolled("producer does not own this stored scope")
            seq, head = self._last(scope)
            req = Request(Cut(scope, seq, effective_tick, head), roots, query, byte_budget, optional_limit)
            self._validate_request(req)
            return self._remember(req) if archive else self._route(req)

    def reopen(self, scope, receipt_sha256):
        """Rehydrate the prior exact packet without re-ranking or reading latest."""
        if not isinstance(scope, Scope) or type(receipt_sha256) is not str or not HASH.fullmatch(receipt_sha256):
            raise ValueError("invalid receipt reference")
        with self._transaction():
            return self._reopen(scope, receipt_sha256, lambda seq: self._row(scope, seq))

    def _reopen(self, scope, receipt_sha256, occurrence):
        """Rehydrate in a caller-held snapshot; resolver stays within this scope."""
        row = self.db.execute("SELECT receipt FROM decision_receipts WHERE scope=? AND sha256=?",
                              (scope.sql, receipt_sha256)).fetchone()
        if row is None:
            return None
        try:
            index = json.loads(row["receipt"])
            if index.pop("receipt_sha256") != receipt_sha256 or index["cut"]["scope"] != asdict(scope):
                return None
            for lane in ("required", "optional"):
                items = [occurrence(seq) for seq in index[lane]]
                if any(item is None for item in items):
                    return None
                index[lane] = [self._evidence(item) for item in items]
            packet = _attach_digest(index)
            return packet if packet["receipt_sha256"] == receipt_sha256 else None
        except (KeyError, TypeError, ValueError, Gap):
            return None


def run_demo(path):
    query = "approval forecast opportunity"
    north, south = Scope("fictional", "north", "g1"), Scope("fictional", "south", "g1")
    with Store(path) as history:
        dep = history.append(north, "arr-dep-1", "policy", "Ceiling: 25 envelopes.")
        root = history.append(north, "arr-root-1", "decision", "Decision record with pinned basis.", requires=(dep,))
        for i in range(192):
            history.append(north, f"arr-decoy-{i}", f"decoy/{i}", "Approval forecast opportunity.")
        history.append(south, "arr-foreign", "policy", "Foreign approval forecast opportunity.")
        before = history.capture(north, 4)
        prepared = history.remember(Request(before, ("decision",), query, optional_limit=2))
        next_dep = history.append(north, "arr-dep-2", "policy", "Ceiling: 15 envelopes.", supersedes=dep)
        blocked = history.route(Request(history.capture(north, 4), ("decision",), query))
        history.append(north, "arr-root-2", "decision", "Decision record with revised pinned basis.",
                       supersedes=root, requires=(next_dep,))
        current_req = Request(history.capture(north, 4), ("decision",), query, optional_limit=2)
        repaired = history.route(current_req)
        budget_gap = history.route(Request(current_req.cut, ("decision",), query, byte_budget=64))
        archived = history.reopen(north, prepared["receipt_sha256"])
        return {"original": prepared, "superseded_dependency": blocked, "corrected": repaired,
                "budget_gap": budget_gap, "archive_unchanged": raw_json(archived) == raw_json(prepared),
                "optional_equal_text_distinct_occurrences": (
                    len(prepared["optional"]) == 2
                    and len({p["source_sha256"] for p in prepared["optional"]}) == 1
                    and len({p["seq"] for p in prepared["optional"]}) == 2),
                "single_writer_reference_only": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("command", choices=("demo",))
    parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-decision-routes-") as tmp:
        print(json.dumps(run_demo(Path(tmp) / "synthetic.sqlite"), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
