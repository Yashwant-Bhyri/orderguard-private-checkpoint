"""Publish an exact locally enrolled Memory writer frontier; synthetic only."""
import argparse
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import fcntl
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
from tempfile import mkstemp
import time

from ..decision_memory_routes import routes
from ..memory_native_tool.server import (
    Enrollment, Frontier, PUBLICATION_SCHEMA, load_enrollment, load_publication_record,
)


@dataclass(frozen=True)
class Result:
    status: str
    publication_sha256: str | None = None
    committed_seq: int | None = None
    head_sha256: str | None = None


class PublisherBusy(Exception):
    pass


def _raw(enrollment, target):
    return routes.raw_json({"schema": PUBLICATION_SCHEMA, "enrollment_sha256": enrollment.sha256,
                            **asdict(target)})


def _digest(data):
    return hashlib.sha256(data).hexdigest()


@contextmanager
def _publisher_lock(path, timeout):
    # Keep this inode stable across replacements, restarts and happy-path exit.
    lock = path.with_name(path.name + ".lock")
    fd = os.open(lock, os.O_RDWR | os.O_CREAT | os.O_NONBLOCK | os.O_NOFOLLOW, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("invalid publication lock")
        limit = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError as err:
                remaining = limit - time.monotonic()
                if remaining <= 0:
                    raise PublisherBusy from err
                time.sleep(min(remaining, 0.025))
        yield
    finally:
        os.close(fd)


@contextmanager
def _writer_snapshot(db_path, timeout):
    db_path = db_path.resolve(strict=True)
    if not stat.S_ISREG(db_path.stat().st_mode):
        raise ValueError("writer is not a regular file")
    store = object.__new__(routes.Store)
    # This existing writer connection deliberately takes SQLite's reserved
    # writer lock. No application SQL mutates the database, and no DDL runs.
    store.db = sqlite3.connect(db_path.as_uri() + "?mode=rw", uri=True, isolation_level=None, timeout=timeout)
    try:
        store.db.row_factory = sqlite3.Row
        if store.db.execute("PRAGMA journal_mode").fetchone()[0] != "delete":
            raise ValueError("only DELETE journal mode is in scope")
        store.db.execute("BEGIN IMMEDIATE")
        yield store
    finally:
        try:
            store.db.rollback()
        finally:
            store.db.close()


def _sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish(db_path: Path, enrollment: Enrollment, publication_path: Path, target: Frontier, *,
            expected_previous_sha256: str | None, initialize=False, before_replace=None,
            lock_timeout=2.0, validate_snapshot=None) -> Result:
    """CAS-publish the enrolled current frontier; never infer a new cut.

    The optional before_replace callback is an offline fault-injection seam.
    It runs after temp file sync, behind both locks, before the atomic rename.
    """
    if (not isinstance(enrollment, Enrollment) or not isinstance(target, Frontier)
            or type(initialize) is not bool or type(lock_timeout) not in (int, float)
            or not 0 <= lock_timeout <= 5 or before_replace is not None and not callable(before_replace)
            or validate_snapshot is not None and not callable(validate_snapshot)
            or (initialize and expected_previous_sha256 is not None)
            or (not initialize and (type(expected_previous_sha256) is not str
                                     or not routes.HASH.fullmatch(expected_previous_sha256)))):
        return Result("INVALID_REQUEST")
    if target not in enrollment.publications:
        return Result("TARGET_NOT_ENROLLED")
    raw = _raw(enrollment, target)
    desired = _digest(raw)
    replaced = False
    try:
        path = publication_path.parent.resolve(strict=True) / publication_path.name
        with _publisher_lock(path, lock_timeout):
            seen, seen_sha256 = None, None
            try:
                seen, seen_sha256 = load_publication_record(path, enrollment)
                # The producer accepts only its canonical, exact pointer bytes;
                # the legacy opt-in reader can still parse a host-authored file.
                if seen_sha256 != _digest(_raw(enrollment, seen)):
                    return Result("PUBLICATION_UNAVAILABLE")
            except FileNotFoundError:
                if not initialize:
                    return Result("PUBLICATION_UNAVAILABLE")
            except (OSError, ValueError, TypeError):
                return Result("PUBLICATION_UNAVAILABLE")
            if seen is not None:
                if target.committed_seq < seen.committed_seq:
                    return Result("PUBLICATION_REGRESSION")
                if seen != target and (initialize or seen_sha256 != expected_previous_sha256):
                    return Result("PREVIOUS_PUBLICATION_MISMATCH")

            with _writer_snapshot(db_path, lock_timeout) as store:
                if validate_snapshot is not None and not validate_snapshot(store):
                    return Result("SHARD_UNAVAILABLE")
                scope = enrollment.scope
                owner = store.db.execute("SELECT producer FROM scope_producers WHERE scope=?",
                                         (scope.sql,)).fetchone()
                if owner is None or owner["producer"] != enrollment.producer:
                    return Result("SCOPED_WRITER_UNAVAILABLE")
                if store._last(scope) != (target.committed_seq, target.head_sha256):
                    return Result("FRONTIER_CHANGED")
                if seen is not None:
                    old = store._row(scope, seen.committed_seq)
                    if old is None or old["head"] != seen.head_sha256:
                        return Result("PUBLICATION_MISMATCH")
                try:
                    store._prefix(routes.Cut(scope, target.committed_seq, enrollment.effective_tick,
                                             target.head_sha256))
                except (routes.Gap, ValueError, TypeError, KeyError):
                    return Result("FRONTIER_UNVERIFIED")
                if seen == target:
                    # Resume after lost acknowledgement; do not replace the
                    # exact bytes again. Sync file and directory before ack.
                    try:
                        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
                        try:
                            os.fsync(fd)
                        finally:
                            os.close(fd)
                        _sync_directory(path.parent)
                    except OSError:
                        return Result("PUBLICATION_ACK_UNKNOWN")
                    return Result("ALREADY_PUBLISHED", desired, target.committed_seq, target.head_sha256)

                # fsync replacement data first; then atomically replace directory
                # entry and fsync directory. Old readers retain old immutable fd.
                scratch = None
                try:
                    fd, scratch = mkstemp(prefix="." + path.name + ".", suffix=".pending", dir=path.parent)
                    with os.fdopen(fd, "wb") as file:
                        file.write(raw)
                        file.flush()
                        os.fsync(file.fileno())
                    if before_replace is not None:
                        before_replace()
                    os.replace(scratch, path)
                    replaced = True
                    _sync_directory(path.parent)
                finally:
                    if scratch is not None and not replaced:
                        try:
                            os.unlink(scratch)
                        except FileNotFoundError:
                            pass
                return Result("PUBLISHED", desired, target.committed_seq, target.head_sha256)
    except PublisherBusy:
        return Result("PUBLISHER_BUSY")
    except sqlite3.Error as err:
        if replaced:
            return Result("PUBLICATION_ACK_UNKNOWN")
        if (getattr(err, "sqlite_errorcode", 0) & 0xFF) in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            return Result("WRITER_BUSY")
        return Result("SCOPED_WRITER_UNAVAILABLE")
    except (OSError, ValueError, TypeError):
        return Result("PUBLICATION_ACK_UNKNOWN" if replaced else "PUBLICATION_WRITE_FAILED")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--enrollment", type=Path, required=True)
    p.add_argument("--enrollment-sha256", required=True)
    p.add_argument("--publication", type=Path, required=True)
    p.add_argument("--sequence", type=int, required=True)
    p.add_argument("--head-sha256", required=True)
    previous = p.add_mutually_exclusive_group(required=True)
    previous.add_argument("--initialize", action="store_true")
    previous.add_argument("--previous-sha256")
    a = p.parse_args(argv)
    try:
        enrollment = load_enrollment(a.enrollment, a.enrollment_sha256)
        target = Frontier(a.sequence, a.head_sha256)
    except (OSError, ValueError, TypeError):
        result = Result("INVALID_REQUEST")
    else:
        result = publish(a.db, enrollment, a.publication, target, expected_previous_sha256=a.previous_sha256,
                         initialize=a.initialize)
    print(json.dumps(asdict(result), sort_keys=True))
    return 0 if result.status in ("PUBLISHED", "ALREADY_PUBLISHED") else 2


if __name__ == "__main__":
    raise SystemExit(main())
