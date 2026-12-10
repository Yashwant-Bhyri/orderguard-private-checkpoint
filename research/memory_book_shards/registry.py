"""Host-pinned, one-file-per-book+generation routing for the synthetic Memory stack."""
from dataclasses import asdict, dataclass
from pathlib import Path
import re
import sqlite3
import stat

from ..memory_native_tool import server as native
from ..decision_memory_routes import routes


LAYOUT_SCHEMA = "og.memory-book-shards.layout/v1"
MAX_SHARDS = 128
MAX_LAYOUT_BYTES = 262144
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
WRITER = "writer.sqlite"
ENROLLMENT = "enrollment.json"
PUBLICATION = "publication.json"
LOCK = "publication.json.lock"
ROLE_NAMES = (WRITER, ENROLLMENT, LOCK, PUBLICATION)


class ShardUnavailable(ValueError):
    """The host's enrolled physical route cannot be established."""


@dataclass(frozen=True)
class Identity:
    device: int
    inode: int

    def __post_init__(self):
        if not all(type(v) is int and v > 0 for v in (self.device, self.inode)):
            raise ShardUnavailable("invalid enrolled file identity")


@dataclass(frozen=True)
class Spec:
    shard_id: str
    directory: str
    scope: routes.Scope
    producer: str
    enrollment_sha256: str
    directory_identity: Identity
    writer_identity: Identity
    lock_identity: Identity


@dataclass(frozen=True)
class Layout:
    root: Path
    root_identity: Identity
    specs: tuple[Spec, ...]
    sha256: str


@dataclass(frozen=True)
class Binding:
    spec: Spec
    db_path: Path
    publication_path: Path
    enrollment: native.Enrollment


def _name(v):
    return type(v) is str and TOKEN.fullmatch(v) is not None


def _proof(v):
    return type(v) is str and routes.HASH.fullmatch(v) is not None


def _identity(path, *, directory=False, optional=False):
    try:
        attr = path.lstat()
    except FileNotFoundError:
        if optional:
            return None
        raise
    if directory:
        if not stat.S_ISDIR(attr.st_mode):
            raise ShardUnavailable("layout directory is missing or linked")
    elif not stat.S_ISREG(attr.st_mode) or attr.st_nlink != 1:
        # Covers both an alias to another enrolled role and links outside the
        # layout. No symlink or hardlink is acceptable for a regular role.
        raise ShardUnavailable("layout file is nonregular, linked or aliased")
    return Identity(attr.st_dev, attr.st_ino)


def _safe_specs(specs):
    if not 1 <= len(specs) <= MAX_SHARDS:
        raise ShardUnavailable("unsupported shard count")
    ids, dirs, scopes = set(), set(), set()
    for spec in specs:
        if (not _name(spec.shard_id) or not _name(spec.directory) or not routes.token(spec.producer)
                or not _proof(spec.enrollment_sha256) or spec.shard_id.casefold() in ids
                or spec.directory.casefold() in dirs or spec.scope in scopes):
            raise ShardUnavailable("duplicate or invalid scope, route or directory")
        ids.add(spec.shard_id.casefold())
        dirs.add(spec.directory.casefold())
        scopes.add(spec.scope)


def _fields(v, names):
    if type(v) is not dict or set(v) != set(names.split()):
        raise ShardUnavailable("unexpected layout fields")


def _entry(v):
    _fields(v, "shard_id directory scope producer enrollment_sha256 directory_identity writer_identity lock_identity")
    _fields(v["scope"], "tenant book generation")
    for key in ("directory_identity", "writer_identity", "lock_identity"):
        _fields(v[key], "device inode")
    return Spec(v["shard_id"], v["directory"], routes.Scope(**v["scope"]), v["producer"], v["enrollment_sha256"],
                Identity(**v["directory_identity"]), Identity(**v["writer_identity"]), Identity(**v["lock_identity"]))


def _members(layout):
    if _identity(layout.root, directory=True) != layout.root_identity:
        raise ShardUnavailable("layout root identity changed")
    ids = {layout.root_identity}
    for spec in layout.specs:
        directory = layout.root / spec.directory
        directory_id = _identity(directory, directory=True)
        if directory_id != spec.directory_identity or directory_id in ids:
            raise ShardUnavailable("shard directory collision or migration")
        ids.add(directory_id)
        for name in ROLE_NAMES:
            current = _identity(directory / name, optional=name == PUBLICATION)
            if current is None:
                continue
            pinned = {WRITER: spec.writer_identity, LOCK: spec.lock_identity}.get(name)
            if current in ids or pinned is not None and current != pinned:
                raise ShardUnavailable("shard role collision or migration")
            ids.add(current)


def load_layout(layout_path: Path, expected_sha256: str) -> Layout:
    try:
        _identity(layout_path)
        raw, actual = native._json_file(layout_path, MAX_LAYOUT_BYTES)
        if not _proof(expected_sha256) or actual != expected_sha256:
            raise ShardUnavailable("layout exact-byte pin mismatch")
        _fields(raw, "schema root_identity shards")
        _fields(raw["root_identity"], "device inode")
        if raw["schema"] != LAYOUT_SCHEMA or type(raw["shards"]) is not list:
            raise ShardUnavailable("unsupported layout")
        specs = tuple(_entry(v) for v in raw["shards"])
        _safe_specs(specs)
        # Only the explicit manifest directory establishes this host root.
        root = layout_path.parent.resolve(strict=True)
        result = Layout(root, Identity(**raw["root_identity"]), specs, actual)
        _members(result)
        return result
    except (OSError, ValueError, TypeError) as e:
        raise ShardUnavailable("layout is not authoritative") from e


def resolve(layout: Layout, shard_id: str) -> Binding:
    """Resolve only an enrolled host route; never take an arbitrary path or cut."""
    if not isinstance(layout, Layout) or not _name(shard_id):
        raise ShardUnavailable("invalid host shard route")
    spec = next((s for s in layout.specs if s.shard_id == shard_id), None)
    if spec is None:
        raise ShardUnavailable("unknown host shard route")
    try:
        _members(layout)
        directory = layout.root / spec.directory
        enrollment = native.load_enrollment(directory / ENROLLMENT, spec.enrollment_sha256)
        if enrollment.scope != spec.scope or enrollment.producer != spec.producer:
            raise ShardUnavailable("enrollment identity differs from routed book")
        return Binding(spec, directory / WRITER, directory / PUBLICATION, enrollment)
    except (OSError, ValueError, TypeError) as e:
        raise ShardUnavailable("host shard route cannot be established") from e


def _scope_only(store, scope, producer):
    owned = store.db.execute("SELECT scope,producer FROM scope_producers LIMIT 2").fetchall()
    if len(owned) != 1 or tuple(owned[0]) != (scope.sql, producer):
        return False
    # Reject even legacy or unattested rows belonging to another book, not
    # merely a second enrolled producer. Compare BINARY scope via table index.
    for table in ("occurrences", "occurrence_projections", "decision_receipts"):
        bad = store.db.execute(
            f"SELECT 1 FROM {table} WHERE scope<? OR scope>? LIMIT 1", (scope.sql, scope.sql)
        ).fetchone()
        if bad is not None:
            return False
    return True


def snapshot_validator(layout: Layout, bound: Binding):
    """Evaluate while the existing MCP or publisher SQLite transaction is live."""
    def verify(store):
        try:
            if resolve(layout, bound.spec.shard_id) != bound:
                return False
            # SQLite exposes its opened file name. Require both lexical route
            # and current physical identity, not merely same logical book data.
            on_disk = next((r["file"] for r in store.db.execute("PRAGMA database_list") if r["name"] == "main"), "")
            if Path(on_disk) != bound.db_path or _identity(bound.db_path) != bound.spec.writer_identity:
                return False
            return _scope_only(store, bound.spec.scope, bound.spec.producer)
        except (ShardUnavailable, sqlite3.Error, OSError):
            return False
    return verify


def make_layout(root: Path, specs: dict[str, tuple[str, str]]) -> dict:
    """Trusted local synthetic enrollment helper; never relocate or copy a DB."""
    if type(specs) is not dict or not 1 <= len(specs) <= MAX_SHARDS:
        raise ShardUnavailable("unsupported shard count")
    root = root.resolve(strict=True)
    root_identity = _identity(root, directory=True)
    inspected = []
    for shard_id, values in specs.items():
        if type(values) is not tuple or len(values) != 2:
            raise ShardUnavailable("invalid enroll request")
        directory, pin = values
        if not _name(shard_id) or not _name(directory) or not _proof(pin):
            raise ShardUnavailable("invalid host shard name or enrollment pin")
        current = root / directory
        directory_identity = _identity(current, directory=True)
        writer_identity = _identity(current / WRITER)
        lock_identity = _identity(current / LOCK)
        # Enrollment and existing pointer also must be uniquely linked.
        _identity(current / ENROLLMENT)
        _identity(current / PUBLICATION, optional=True)
        enrolled = native.load_enrollment(current / ENROLLMENT, pin)
        inspected.append(Spec(shard_id, directory, enrolled.scope, enrolled.producer, pin,
                              directory_identity, writer_identity, lock_identity))
    inspected = tuple(sorted(inspected, key=lambda s: s.shard_id))
    _safe_specs(inspected)
    layout = Layout(root, root_identity, inspected, "")
    _members(layout)
    # Bootstrap checks actual data too; there is no in-place legacy migration.
    for item in inspected:
        bound = resolve(layout, item.shard_id)
        with native.ReadOnlyStore(bound.db_path) as store, store._transaction():
            if not snapshot_validator(layout, bound)(store):
                raise ShardUnavailable("writer contains mixed/foreign data")
    return {"schema": LAYOUT_SCHEMA, "root_identity": asdict(root_identity),
            "shards": [asdict(spec) for spec in inspected]}
