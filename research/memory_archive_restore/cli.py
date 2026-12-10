"""Bounded synthetic Memory archive export and historical-only opening."""
import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import sqlite3
import stat
from tempfile import TemporaryDirectory

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native


ACK = "og.memory-archive.ack/v1"
MANIFEST = "og.memory-archive.manifest/v1"
OPERATION = "og.memory-archive.operation/v1"
IMAGE = "memory-archive.sqlite"
META = "archive.json"
RECEIPT = "archived-receipt.json"
MAX_IMAGE = 64 * 1024 * 1024
MAX_META = 8192
BOUNDARY = {"archive_only": True, "authorizes_action": False, "authorizes_resume": False,
            "authorizes_publish": False}


class Gate(Exception):
    """An explicit withheld archive operation."""


@dataclass(frozen=True)
class Acknowledgement:
    scope: routes.Scope
    producer: str
    effective_tick: int
    committed_seq: int
    head_sha256: str
    receipt_sha256: str
    file_sha256: str

    @property
    def cut(self):
        return routes.Cut(self.scope, self.committed_seq, self.effective_tick, self.head_sha256)


def _pin(value):
    return type(value) is str and routes.HASH.fullmatch(value) is not None


def _load_ack(path, pin):
    try:
        fields, actual = native._json_file(path, MAX_META)
        native._fields(fields, "schema scope producer effective_tick committed_seq head_sha256 receipt_sha256")
        native._fields(fields["scope"], "tenant book generation")
        if (not _pin(pin) or actual != pin or fields["schema"] != ACK or not routes.token(fields["producer"])
                or not routes.valid_tick(fields["effective_tick"]) or not _pin(fields["receipt_sha256"])):
            raise ValueError("invalid pin")
        front = native.Frontier(fields["committed_seq"], fields["head_sha256"])
        return Acknowledgement(routes.Scope(**fields["scope"]), fields["producer"], fields["effective_tick"],
                               front.committed_seq, front.head_sha256, fields["receipt_sha256"], actual)
    except (OSError, ValueError, TypeError):
        raise Gate("PIN_UNAVAILABLE") from None


def _file(path, cap):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as inp:
        info = os.fstat(inp.fileno())
        if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= cap:
            raise ValueError("bounded regular file required")
        raw = inp.read(cap + 1)
    if not 0 < len(raw) <= cap:
        raise ValueError("file exceeds bound")
    return raw


def _manifest(ack, image_bytes):
    return {"schema": MANIFEST, **BOUNDARY, "scope": asdict(ack.scope), "producer": ack.producer,
            "effective_tick": ack.effective_tick, "committed_seq": ack.committed_seq,
            "head_sha256": ack.head_sha256, "receipt_sha256": ack.receipt_sha256,
            "ack_sha256": ack.file_sha256, "image_sha256": routes.sha(image_bytes), "image_size": len(image_bytes),
            "contents": "whole_scoped_synthetic_snapshot_not_scrubbed"}


def _exact_receipt(image, ack):
    with native.ReadOnlyStore(image) as snapshot:
        with snapshot._transaction():
            marker = snapshot.db.execute("SELECT ack_sha256 FROM memory_archive_metadata").fetchall()
            if (len(marker) != 1 or marker[0]["ack_sha256"] != ack.file_sha256
                    or snapshot.db.execute("SELECT 1 FROM scope_producers LIMIT 1").fetchone() is not None
                    or snapshot._last(ack.scope) != (ack.committed_seq, ack.head_sha256)):
                raise ValueError("image is not the exact archive-only snapshot")
            for table in ("occurrences", "occurrence_projections", "decision_receipts"):
                foreign = snapshot.db.execute(
                    f"SELECT 1 FROM {table} WHERE scope<? OR scope>? LIMIT 1", (ack.scope.sql, ack.scope.sql)
                ).fetchone()
                if foreign is not None:
                    raise ValueError("archive contains unexpected book")
            snapshot._prefix(ack.cut)
        packet = snapshot.reopen(ack.scope, ack.receipt_sha256)
    if (packet is None or packet["receipt_sha256"] != ack.receipt_sha256 or packet["cut"] != asdict(ack.cut)
            or packet["status"] != "RESOLVED" or packet["authorizes_action"] is not False):
        raise ValueError("receipt does not match exact acknowledged scope and cut")
    return routes.raw_json(packet)


def _sync_directory(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _install(target, image, manifest, receipt=None):
    """Only create a new destination and create the completeness marker last."""
    try:
        target.mkdir(mode=0o700)
    except FileExistsError:
        raise Gate("DESTINATION_EXISTS") from None
    files = [(IMAGE, image)]
    if receipt is not None:
        files.append((RECEIPT, receipt))
    files.append((META, manifest))
    created = []
    try:
        for name, data in files:
            path = target / name
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o400)
            created.append(path)
            with os.fdopen(fd, "wb") as out:
                out.write(data)
                out.flush()
                os.fsync(out.fileno())
        _sync_directory(target)
        _sync_directory(target.parent)
    except OSError:
        # On a caught failure remove only files we created and never another
        # directory's preexisting data. A hard-killed export is never resumed.
        for path in reversed(created):
            try:
                path.unlink()
            except OSError:
                pass
        try:
            target.rmdir()
        except OSError:
            pass
        raise Gate("DESTINATION_UNAVAILABLE") from None


def _destination(path):
    if not path.name or path.name in (".", ".."):
        raise Gate("DESTINATION_UNAVAILABLE")
    parent = path.parent.resolve(strict=True)
    target = parent / path.name
    if os.path.lexists(target):
        raise Gate("DESTINATION_EXISTS")
    return target


def _report(status, **extra):
    return {"schema": OPERATION, "status": status, **BOUNDARY, **extra}


def export_archive(layout, shard_id, ack, destination):
    try:
        binding = registry.resolve(layout, shard_id)
    except registry.ShardUnavailable:
        raise Gate("SOURCE_UNAVAILABLE") from None
    if (binding.enrollment.scope != ack.scope or binding.enrollment.producer != ack.producer
            or binding.enrollment.effective_tick != ack.effective_tick):
        raise Gate("SOURCE_SCOPE_MISMATCH")
    target = _destination(destination)

    with TemporaryDirectory(prefix=".og-memory-archive-export-", dir=target.parent) as temp:
        path = Path(temp) / IMAGE
        with native.ReadOnlyStore(binding.db_path) as original, original._transaction():
            if not registry.snapshot_validator(layout, binding)(original):
                raise Gate("SOURCE_UNAVAILABLE")
            expected = (ack.committed_seq, ack.head_sha256)
            try:
                published = native.load_publication(binding.publication_path, binding.enrollment)
            except (OSError, ValueError, TypeError):
                raise Gate("SOURCE_FRONTIER_CHANGED") from None
            if (original._last(ack.scope) != expected
                    or (published.committed_seq, published.head_sha256) != expected):
                raise Gate("SOURCE_FRONTIER_CHANGED")
            original._prefix(ack.cut)
            saved = original.db.execute("SELECT receipt FROM decision_receipts WHERE scope=? AND sha256=?",
                                        (ack.scope.sql, ack.receipt_sha256)).fetchone()
            if saved is None or json.loads(saved["receipt"]).get("cut") != asdict(ack.cut):
                raise Gate("SOURCE_RECEIPT_UNAVAILABLE")
            size = original.db.execute("PRAGMA page_count").fetchone()[0]
            page = original.db.execute("PRAGMA page_size").fetchone()[0]
            if size * page > MAX_IMAGE:
                raise Gate("SOURCE_UNAVAILABLE")
            # SQLite owns consistent copying while the source read cut is held.
            # The staging DB is never the notebook's real writer.
            copy = sqlite3.connect(path, isolation_level=None)
            try:
                original.db.backup(copy)
            finally:
                copy.close()
        archive_db = sqlite3.connect(path, isolation_level=None)
        try:
            archive_db.executescript("""BEGIN IMMEDIATE;
                DELETE FROM scope_producers;
                CREATE TABLE memory_archive_metadata(ack_sha256 TEXT NOT NULL);
            """)
            archive_db.execute("INSERT INTO memory_archive_metadata VALUES (?)", (ack.file_sha256,))
            archive_db.commit()
        finally:
            archive_db.close()
        try:
            _exact_receipt(path, ack)
        except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, routes.Gap):
            raise Gate("SOURCE_RECEIPT_UNAVAILABLE") from None
        image = _file(path, MAX_IMAGE)
        meta = routes.raw_json(_manifest(ack, image))
        _install(target, image, meta)

    return _report("EXPORTED", manifest_sha256=routes.sha(meta), image_sha256=routes.sha(image),
                   receipt_sha256=ack.receipt_sha256)


def open_archive(archive, ack, expected_manifest_sha256, expected_image_sha256, destination):
    if not _pin(expected_manifest_sha256) or not _pin(expected_image_sha256):
        raise Gate("PIN_UNAVAILABLE")
    target = _destination(destination)
    try:
        if not stat.S_ISDIR(archive.lstat().st_mode):
            raise ValueError("invalid archive source")
        meta = _file(archive / META, MAX_META)
        if routes.sha(meta) != expected_manifest_sha256:
            raise ValueError("archive manifest pin mismatch")
        image = _file(archive / IMAGE, MAX_IMAGE)
        if routes.sha(image) != expected_image_sha256 or meta != routes.raw_json(_manifest(ack, image)):
            raise ValueError("archive image or independent ack mismatch")
        # Verify the exact copied bytes, not the source path that may now
        # differ. A failed verification creates no selected restore directory.
        with TemporaryDirectory(prefix=".og-memory-archive-open-", dir=target.parent) as tmp:
            copy = Path(tmp) / IMAGE
            copy.write_bytes(image)
            receipt = _exact_receipt(copy, ack)
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, routes.Gap):
        raise Gate("ARCHIVE_VERIFICATION_FAILED") from None
    _install(target, image, meta, receipt)
    return _report("ARCHIVE_OPENED", manifest_sha256=expected_manifest_sha256, image_sha256=expected_image_sha256,
                   receipt_sha256=ack.receipt_sha256)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="command", required=True)
    for command in ("export", "open"):
        k = sub.add_parser(command, allow_abbrev=False)
        k.add_argument("--ack", type=Path, required=True)
        k.add_argument("--ack-sha256", required=True)
        k.add_argument("--destination", type=Path, required=True)
        if command == "export":
            k.add_argument("--layout", type=Path, required=True)
            k.add_argument("--layout-sha256", required=True)
            k.add_argument("--shard", required=True)
        else:
            k.add_argument("--archive", type=Path, required=True)
            k.add_argument("--manifest-sha256", required=True)
            k.add_argument("--image-sha256", required=True)
    a = p.parse_args(argv)
    try:
        ack = _load_ack(a.ack, a.ack_sha256)
        if a.command == "export":
            layout = registry.load_layout(a.layout, a.layout_sha256)
            outcome = export_archive(layout, a.shard, ack, a.destination)
        else:
            outcome = open_archive(a.archive, ack, a.manifest_sha256, a.image_sha256, a.destination)
    except Gate as e:
        outcome = _report(str(e))
    except (OSError, ValueError, TypeError, KeyError, sqlite3.Error, routes.Gap):
        outcome = _report("SOURCE_UNAVAILABLE" if a.command == "export" else "ARCHIVE_VERIFICATION_FAILED")
    print(json.dumps(outcome, sort_keys=True))
    return 0 if outcome["status"] in ("EXPORTED", "ARCHIVE_OPENED") else 2


if __name__ == "__main__":
    raise SystemExit(main())
