"""One private host-enrolled, archive-receipt invalidation inbox (synthetic)."""
from dataclasses import asdict, dataclass
import fcntl
import os
from pathlib import Path
import sqlite3
import stat
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native


SUBSCRIPTION = "og.memory-required-context.subscription/v1"
RESULT = "og.memory-required-context.result/v1"
EVENT = "og.memory-required-context.event/v1"
APPLICATION_ID = 0x4F474349  # OGCI
CHANGES = frozenset({"WITHDRAWN_REQUIRED_CLAIM", "SUPERSEDED_REQUIRED_DEPENDENCY",
                     "MISSING_REQUIRED_CLAIM", "AMBIGUOUS_REQUIRED_CLAIM"})


class Unavailable(ValueError):
    pass


@dataclass(frozen=True)
class Subscription:
    sha256: str
    consumer: str
    shard: str
    layout_sha256: str
    prior_receipt_sha256: str


@dataclass(frozen=True)
class Observation:
    frontier: native.Frontier
    effective_tick: int
    reason: str | None


def load_subscription(path: Path, pin: str) -> Subscription:
    registry._identity(path)
    raw, actual = native._json_file(path, 2048)
    native._fields(raw, "schema consumer shard layout_sha256 prior_receipt_sha256")
    if (not registry._proof(pin) or pin != actual or raw["schema"] != SUBSCRIPTION
            or not all(registry._name(raw[k]) for k in ("consumer", "shard"))
            or not all(registry._proof(raw[k]) for k in ("layout_sha256", "prior_receipt_sha256"))):
        raise Unavailable("invalid subscription")
    return Subscription(actual, raw["consumer"], raw["shard"], raw["layout_sha256"], raw["prior_receipt_sha256"])


def project_required(store, by_seq, heads, roots, producer):
    closure = store._close(heads, by_seq, roots)
    evidence = tuple(store._evidence(row) for row in closure)
    if any(v.get("producer") != producer for v in evidence):
        raise Unavailable("required evidence has no enrolled producer")
    return evidence


def _required(store, rows, roots, effective_tick, producer):
    return project_required(store, {row["seq"]: row for row in rows}, store._heads(rows, effective_tick),
                            roots, producer)


def validate_prior(prior, enrollment, effective_tick):
    if prior is None or prior["status"] != "RESOLVED" or prior["authorizes_action"] is not False:
        raise Unavailable("missing exact stored receipt")
    original = prior["cut"]
    frontier = native.Frontier(original["committed_seq"], original["head_sha256"])
    roots = tuple(prior["roots"])
    tick = original["effective_tick"]
    if (not routes.valid_tick(tick)
            or effective_tick < max(enrollment.effective_tick, tick)
            or frontier not in enrollment.publications):
        raise Unavailable("prior cut or clock is not enrolled")
    routes.Store._validate_request(routes.Request(
        routes.Cut(enrollment.scope, frontier.committed_seq, tick, frontier.head_sha256),
        roots, "", enrollment.byte_budget, 0,
    ))
    return frontier, roots, tick


def compare_required(prior, prior_spec, committed, rows, effective_tick, required):
    """Exact before/after oracle; required(rows, roots, tick) never ranks."""
    prior_frontier, roots, prior_tick = prior_spec
    if committed.committed_seq < prior_frontier.committed_seq:
        raise Unavailable("prior cut is ahead of the published frontier")
    old_rows = rows[:prior_frontier.committed_seq]
    if (old_rows[-1]["head"] != prior_frontier.head_sha256
            or tuple(prior["required"]) != required(old_rows, roots, prior_tick)):
        raise Unavailable("prior producer closure not verified at old cut")
    try:
        current = required(rows, roots, effective_tick)
    except routes.Gap as e:
        if str(e) not in CHANGES:
            raise
        reason = str(e)
    else:
        reason = "REQUIRED_EVIDENCE_CHANGED" if current != tuple(prior["required"]) else None
    return Observation(committed, effective_tick, reason)


def verify_observation(subscription: Subscription, layout_path: Path, effective_tick: int) -> Observation:
    layout = registry.load_layout(layout_path, subscription.layout_sha256)
    bound = registry.resolve(layout, subscription.shard)
    enrollment = bound.enrollment
    if not routes.valid_tick(effective_tick):
        raise Unavailable("invalid host effective clock")
    with native.ReadOnlyStore(bound.db_path) as store:
        prior = store.reopen(enrollment.scope, subscription.prior_receipt_sha256)
        prior_spec = validate_prior(prior, enrollment, effective_tick)
        with store._transaction():
            if not registry.snapshot_validator(layout, bound)(store):
                raise Unavailable("writer not enrolled")
            # Establish real SQLite read snapshot before consulting publication.
            committed = native.Frontier(*store._last(enrollment.scope))
            published = native.load_publication(bound.publication_path, enrollment)
            if committed != published:
                raise Unavailable("current publication unavailable")
            rows = store._prefix(routes.Cut(enrollment.scope, committed.committed_seq,
                                           effective_tick, committed.head_sha256))
            return compare_required(prior, prior_spec, committed, rows, effective_tick,
                                    lambda r, roots, tick: _required(store, r, roots, tick, enrollment.producer))


def _checked_path(path: Path) -> Path:
    parent = path.parent.resolve(strict=True)
    info = parent.stat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o022
            or not routes.token(path.name)):
        raise Unavailable("inbox requires a host-controlled directory")
    return parent / path.name


def _private(info):
    return (stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.geteuid()
            and not info.st_mode & 0o077)


def _sync_dir(path):
    fd = os.open(path, os.O_DIRECTORY | os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _new_inbox(path, subscription):
    # Install a complete image at most once for cooperating host processes.
    # The stable lock is setup-only; routine observations are SQLite-serialized.
    lock = path.with_name(path.name + ".setup-lock")
    fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        if not _private(os.fstat(fd)):
            raise Unavailable("invalid setup lock")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if os.path.lexists(path):
            return
        temp_fd, raw_name = tempfile.mkstemp(prefix=".required-context-", dir=path.parent)
        os.close(temp_fd)
        scratch = Path(raw_name)
        try:
            db = sqlite3.connect(scratch, isolation_level=None, timeout=2)
            try:
                db.execute("PRAGMA synchronous=FULL")
                db.executescript(f"""
                    BEGIN IMMEDIATE;
                    PRAGMA application_id={APPLICATION_ID};
                    PRAGMA user_version=1;
                    CREATE TABLE subscription (
                        singleton INTEGER PRIMARY KEY CHECK (singleton=1), sha256 TEXT NOT NULL,
                        last_seq INTEGER, last_head TEXT, last_tick INTEGER
                    );
                    CREATE TABLE events (
                        event_id TEXT PRIMARY KEY, seq INTEGER NOT NULL UNIQUE, head TEXT NOT NULL,
                        tick INTEGER NOT NULL, reason TEXT NOT NULL,
                        acknowledged INTEGER NOT NULL DEFAULT 0 CHECK (acknowledged IN (0,1))
                    );
                """)
                db.execute("INSERT INTO subscription VALUES (1, ?, NULL, NULL, NULL)", (subscription.sha256,))
                db.execute("COMMIT")
            finally:
                db.close()
            with scratch.open("rb") as img:
                os.fsync(img.fileno())
            # This cooperating lock is not protection against another program
            # writing directly in the host's private inbox directory.
            if os.path.lexists(path):
                raise Unavailable("unexpected inbox installation")
            os.replace(scratch, path)
            _sync_dir(path.parent)
        finally:
            scratch.unlink(missing_ok=True)
    finally:
        os.close(fd)


def _connect(path, subscription, *, write=False):
    if not _private(path.lstat()):
        raise Unavailable("inbox storage is not a private regular file")
    db = sqlite3.connect(path.as_uri() + "?mode=" + ("rw" if write else "ro"),
                         uri=True, isolation_level=None, timeout=2)
    try:
        db.row_factory = sqlite3.Row
        if (db.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID
                or db.execute("PRAGMA user_version").fetchone()[0] != 1
                or db.execute("PRAGMA journal_mode").fetchone()[0] != "delete"):
            raise Unavailable("wrong inbox format")
        pin = db.execute("SELECT sha256 FROM subscription WHERE singleton=1").fetchone()
        if pin is None or pin["sha256"] != subscription.sha256:
            raise Unavailable("inbox belongs to a different subscription")
        if write:
            db.execute("PRAGMA synchronous=FULL")
        else:
            db.execute("PRAGMA query_only=ON")
        return db
    except BaseException:
        db.close()
        raise


def _event(row):
    if row is None:
        return None
    return {"schema": EVENT, "event_id": row["event_id"], "reason": row["reason"],
            "invalidated_frontier": {"committed_seq": row["seq"], "head_sha256": row["head"]},
            "observed_effective_tick": row["tick"],
            "delivery_state": "ACKNOWLEDGED" if row["acknowledged"] else "PENDING"}


def _result(status, **fields):
    return {"schema": RESULT, "status": status, "authorizes_action": False, "authorizes_reuse": False, **fields}


def observe(path: Path, subscription: Subscription, layout_path: Path, effective_tick: int):
    try:
        reading = verify_observation(subscription, layout_path, effective_tick)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, routes.Gap):
        return _result("OBSERVATION_UNAVAILABLE")
    return record_observation(path, subscription, reading)


def record_observation(path: Path, subscription: Subscription, reading: Observation):
    """Record an already scoped/verified observation (trusted host entry point)."""
    path = _checked_path(path)
    if not os.path.lexists(path):
        _new_inbox(path, subscription)
    db = _connect(path, subscription, write=True)
    try:
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute("SELECT last_seq, last_head, last_tick FROM subscription WHERE singleton=1").fetchone()
        seq, head = reading.frontier.committed_seq, reading.frontier.head_sha256
        if (prior["last_seq"] is not None
                and (seq < prior["last_seq"] or reading.effective_tick < prior["last_tick"]
                     or (seq == prior["last_seq"] and head != prior["last_head"]))):
            return _result("OBSERVATION_UNAVAILABLE")
        was_new = False
        if reading.reason is not None:
            event_id = routes.sha(routes.raw_json({
                "schema": EVENT, "consumer": subscription.consumer, "shard": subscription.shard,
                "prior_receipt_sha256": subscription.prior_receipt_sha256,
                "scope_layout_sha256": subscription.layout_sha256,
                "frontier": asdict(reading.frontier),
            }))
            was_new = db.execute(
                "INSERT OR IGNORE INTO events VALUES (?, ?, ?, ?, ?, 0)",
                (event_id, seq, head, reading.effective_tick, reading.reason),
            ).rowcount == 1
        row = (db.execute("SELECT * FROM events WHERE seq=?", (seq,)).fetchone()
               if reading.reason is not None else
               db.execute("SELECT * FROM events ORDER BY acknowledged, seq LIMIT 1").fetchone())
        if reading.reason is not None and row is None:
            raise Unavailable("required event was not recorded")
        db.execute("UPDATE subscription SET last_seq=?, last_head=?, last_tick=? WHERE singleton=1",
                   (seq, head, reading.effective_tick))
        db.execute("COMMIT")
        if row is None:
            return _result("REQUIRED_UNCHANGED", event=None, observed_frontier=asdict(reading.frontier))
        status = ("INVALIDATION_QUEUED" if was_new else
                  "INVALIDATION_ACKNOWLEDGED" if row["acknowledged"] else "INVALIDATION_PENDING")
        return _result(status, event=_event(row), observed_frontier=asdict(reading.frontier))
    finally:
        db.close()


def list_events(path: Path, subscription: Subscription):
    path = _checked_path(path)
    if not os.path.lexists(path):
        return _result("INBOX", events=[])
    db = _connect(path, subscription)
    try:
        events = db.execute("SELECT * FROM events ORDER BY seq LIMIT ?", (native.MAX_PUBLICATIONS + 1,)).fetchall()
        if len(events) > native.MAX_PUBLICATIONS:
            raise Unavailable("inbox exceeded enrolled publication bound")
        return _result("INBOX", events=[_event(row) for row in events])
    finally:
        db.close()


def acknowledge(path: Path, subscription: Subscription, event_id: str):
    if not registry._proof(event_id):
        raise Unavailable("invalid event id")
    db = _connect(_checked_path(path), subscription, write=True)
    try:
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE events SET acknowledged=1 WHERE event_id=? AND acknowledged=0", (event_id,))
        row = db.execute("SELECT * FROM events WHERE event_id=?", (event_id,)).fetchone()
        if row is None:
            raise Unavailable("unknown exact event")
        db.execute("COMMIT")
        return _result("INVALIDATION_ACKNOWLEDGED", event=_event(row))
    finally:
        db.close()
