"""Synthetic host interface to local, scoped Memory preparation and operation."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import mkstemp

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native


HEALTH = "og.memory-operator.health/v1"
LAYOUT_RESULT = "og.memory-operator.layout/v1"


def _emit(v):
    print(json.dumps(v, sort_keys=True))


def _layout_result(status, **extra):
    return {"schema": LAYOUT_RESULT, "status": status, "authorizes_action": False, **extra}


def _book_specs(args):
    if not 1 <= len(args) <= registry.MAX_SHARDS:
        raise registry.ShardUnavailable("unsupported number of books")
    result, ids, dirs = {}, set(), set()
    for raw in args:
        bits = raw.split(":")
        if len(bits) != 3:
            raise registry.ShardUnavailable("expected route:directory:sha256")
        name, directory, pin = bits
        if (not registry._name(name) or not registry._name(directory) or not registry._proof(pin)
                or name.casefold() in ids or directory.casefold() in dirs):
            raise registry.ShardUnavailable("invalid or duplicate route")
        ids.add(name.casefold())
        dirs.add(directory.casefold())
        result[name] = (directory, pin)
    return result


def _sync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _preflight(root, specs):
    """Reject malformed/mixed input before creating any missing stable lock."""
    subs, seen_scopes, identities = [], set(), {registry._identity(root, directory=True)}
    for directory, pin in specs.values():
        sub = root / directory
        identity = registry._identity(sub, directory=True)
        if identity in identities:
            raise registry.ShardUnavailable("aliased directory")
        identities.add(identity)
        for name in registry.ROLE_NAMES:
            attr = registry._identity(sub / name, optional=name in (registry.LOCK, registry.PUBLICATION))
            if attr is not None:
                if attr in identities:
                    raise registry.ShardUnavailable("aliased role")
                identities.add(attr)
        enrolled = native.load_enrollment(sub / registry.ENROLLMENT, pin)
        if enrolled.scope in seen_scopes:
            raise registry.ShardUnavailable("duplicate logical scope")
        seen_scopes.add(enrolled.scope)
        with native.ReadOnlyStore(sub / registry.WRITER) as store, store._transaction():
            if not registry._scope_only(store, enrolled.scope, enrolled.producer):
                raise registry.ShardUnavailable("mixed or uninitialized source scope")
        subs.append(sub)
    return subs


def prepare(layout_path, books):
    specs = _book_specs(books)
    target = layout_path.parent.resolve(strict=True) / layout_path.name
    if not target.name or not routes.token(target.name):
        return _layout_result("PREPARE_UNAVAILABLE")
    if os.path.lexists(target):
        return _layout_result("LAYOUT_EXISTS")
    installed = False
    try:
        for directory in _preflight(target.parent, specs):
            lock = directory / registry.LOCK
            try:
                fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            except FileExistsError:
                registry._identity(lock)
            else:
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
                _sync_dir(directory)
        raw = routes.raw_json(registry.make_layout(target.parent, specs))
        if len(raw) > registry.MAX_LAYOUT_BYTES:
            return _layout_result("PREPARE_UNAVAILABLE")
        pin = routes.sha(raw)
        fd, scratch = mkstemp(prefix="." + target.name + ".", suffix=".pending", dir=target.parent)
        try:
            with os.fdopen(fd, "wb") as file:
                file.write(raw)
                file.flush()
                os.fsync(file.fileno())
            # Atomic no-overwrite publication, even with another initializer.
            # The loader refuses the link count of 2 until scratch is unlinked.
            try:
                os.link(scratch, target, follow_symlinks=False)
            except FileExistsError:
                return _layout_result("LAYOUT_EXISTS")
            installed = True
        finally:
            os.unlink(scratch)
        _sync_dir(target.parent)
        layout = registry.load_layout(target, pin)
        return _layout_result("PREPARED", layout_sha256=pin, shards=len(layout.specs))
    except (OSError, ValueError, TypeError, sqlite3.Error):
        return _layout_result("PREPARE_ACK_UNKNOWN" if installed else "PREPARE_UNAVAILABLE")


def verify(layout):
    """Validate physical routes and scope rows, not quote/evidence contents."""
    try:
        for spec in layout.specs:
            bound = registry.resolve(layout, spec.shard_id)
            with native.ReadOnlyStore(bound.db_path) as store, store._transaction():
                if not registry.snapshot_validator(layout, bound)(store):
                    return _layout_result("LAYOUT_UNAVAILABLE")
    except (OSError, ValueError, TypeError, sqlite3.Error):
        return _layout_result("LAYOUT_UNAVAILABLE")
    return _layout_result("VERIFIED", layout_sha256=layout.sha256, shards=len(layout.specs))


def _health(status, shard_id, committed=None, published=None):
    return {"schema": HEALTH, "status": status, "shard": shard_id if registry._name(shard_id) else None,
            "committed_seq": committed,
            "published_seq": published, "evidence_verified": False, "authorizes_action": False}


def health(layout, shard_id):
    try:
        bound = registry.resolve(layout, shard_id)
        with native.ReadOnlyStore(bound.db_path) as store, store._transaction():
            if not registry.snapshot_validator(layout, bound)(store):
                return _health("SHARD_UNAVAILABLE", shard_id)
            seq, head = store._last(bound.spec.scope)
            try:
                publication = native.load_publication(bound.publication_path, bound.enrollment)
            except (OSError, ValueError, TypeError):
                return _health("PUBLICATION_UNAVAILABLE", shard_id, seq)
            published = publication.committed_seq
            if (seq, head) == (published, publication.head_sha256):
                return _health("PUBLICATION_ALIGNED", shard_id, seq, published)
            if published < seq:
                # Health does not load a body or source span, even for lag.
                prior = store.db.execute("SELECT head FROM occurrences WHERE scope=? AND seq=?",
                                         (bound.spec.scope.sql, published)).fetchone()
                if prior is not None and prior["head"] == publication.head_sha256:
                    return _health("PUBLICATION_LAG", shard_id, seq, published)
            return _health("PUBLICATION_MISMATCH", shard_id, seq, published)
    except (OSError, ValueError, TypeError, sqlite3.Error):
        return _health("SHARD_UNAVAILABLE", shard_id)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for name in ("prepare", "verify", "health", "mcp", "publish"):
        cmd = sub.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--layout", type=Path, required=True)
        if name == "prepare":
            cmd.add_argument("--book", action="append", required=True, metavar="ID:DIR:ENROLLMENT_SHA256")
            continue
        cmd.add_argument("--layout-sha256", required=True)
        if name != "verify":
            cmd.add_argument("--shard", required=True)
        if name == "publish":
            cmd.add_argument("--sequence", type=int, required=True)
            cmd.add_argument("--head-sha256", required=True)
            prev = cmd.add_mutually_exclusive_group(required=True)
            prev.add_argument("--initialize", action="store_true")
            prev.add_argument("--previous-sha256")
    a = p.parse_args(argv)
    if a.action == "prepare":
        try:
            prepared = prepare(a.layout, a.book)
        except (OSError, ValueError, TypeError):
            prepared = _layout_result("PREPARE_UNAVAILABLE")
        _emit(prepared)
        return 0 if prepared["status"] == "PREPARED" else 2
    try:
        layout = registry.load_layout(a.layout, a.layout_sha256)
    except registry.ShardUnavailable:
        if a.action == "mcp":
            print("Memory operator: pinned layout unavailable", file=sys.stderr)
        else:
            _emit(_health("LAYOUT_UNAVAILABLE", a.shard) if a.action == "health"
                  else _layout_result("LAYOUT_UNAVAILABLE"))
        return 2
    if a.action == "verify":
        verified = verify(layout)
        _emit(verified)
        return 0 if verified["status"] == "VERIFIED" else 2
    if a.action == "health":
        measured = health(layout, a.shard)
        _emit(measured)
        return 0 if measured["status"] == "PUBLICATION_ALIGNED" else 3
    if a.action == "mcp":
        try:
            service = entrypoints.mcp_for(layout, a.shard)
        except registry.ShardUnavailable:
            print("Memory operator: enrolled shard unavailable", file=sys.stderr)
            return 2
        service.run(transport="stdio")
        return 0
    try:
        target = native.Frontier(a.sequence, a.head_sha256)
        result = entrypoints.publish_shard(layout, a.shard, target, initialize=a.initialize,
                                           expected_previous_sha256=a.previous_sha256)
    except ValueError:
        _emit(_layout_result("INVALID_REQUEST"))
        return 2
    _emit(asdict(result))
    return 0 if result.status in ("PUBLISHED", "ALREADY_PUBLISHED") else 2


if __name__ == "__main__":
    raise SystemExit(main())
