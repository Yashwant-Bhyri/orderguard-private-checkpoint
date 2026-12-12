"""Disposable synthetic private-ACK spend store; no presentation is recorded."""
from contextlib import closing
from dataclasses import asdict
import os
from pathlib import Path
from secrets import token_hex
import sqlite3
import stat

from ..offline_operator_independent_cli.entry import fields, is_digest
from ..offline_operator_same_job_fixture.journey import canonical, need, raw
from ..offline_operator_wire.reviewer_ack import ReceiptOffer

STATE = "og.synthetic-private-ack-spend-state/v1"
ACK = "og.synthetic-fresh-private-ack/v1"


def path_of(text):
    need(type(text) is str)
    p = Path(text)
    need(p.is_absolute() and p.parent != p and ".." not in p.parts and str(p) == text)
    return p


def identity(p):
    st = p.lstat()
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_uid == os.geteuid() and not st.st_mode & 0o077)
    return st.st_dev, st.st_ino


def readwrite(path):
    return sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, isolation_level=None, timeout=3)


def _configure(db):
    db.execute("PRAGMA synchronous=FULL")
    need(db.execute("PRAGMA journal_mode").fetchone() == ("delete",)
         and db.execute("PRAGMA synchronous").fetchone() == (2,))


def provision(db_absolute_path, expected_sha256, offer_sha256):
    """Create once for a new fictional slot, never call from admission or recovery."""
    p = path_of(str(db_absolute_path))
    need(is_digest(expected_sha256) and is_digest(offer_sha256))
    fd = os.open(p, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    dev, ino = identity(p)
    config = dict(schema=STATE, path=str(p), device=dev, inode=ino, nonce=token_hex(32),
                  expected_sha256=expected_sha256, offer_sha256=offer_sha256)
    with closing(readwrite(p)) as db:
        _configure(db)
        db.execute("BEGIN IMMEDIATE")
        db.execute("""CREATE TABLE lifetime (singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    pinned BLOB NOT NULL, ack BLOB)""")
        db.execute("INSERT INTO lifetime VALUES(1,?,NULL)", (raw(config),))
        db.commit()
    need(identity(p) == (dev, ino))
    return config


def _bound(config):
    fields(config, "schema path device inode nonce expected_sha256 offer_sha256")
    p = path_of(config["path"])
    dev, ino = config["device"], config["inode"]
    need(config["schema"] == STATE and type(dev) is int and type(ino) is int and dev > 0 and ino > 0
         and all(is_digest(config[key]) for key in ("nonce", "expected_sha256", "offer_sha256"))
         and identity(p) == (dev, ino))
    return p


def _connection(config):
    p = _bound(config)
    db = readwrite(p)
    try:
        need(identity(p) == (config["device"], config["inode"]))
        _configure(db)
        return db
    except BaseException:
        db.close()
        raise


def ack_bytes(offer):
    need(type(offer) is ReceiptOffer)
    record = raw(dict(schema=ACK, **asdict(offer)))
    inspect_ack(record)
    return record


def inspect_ack(data):
    need(type(data) is bytes and 0 < len(data) <= 1024)
    o = fields(canonical(data), "schema run_id length digest challenge")
    need(o["schema"] == ACK and type(o["run_id"]) is str and 0 < len(o["run_id"]) <= 128
         and type(o["length"]) is int and 0 < o["length"] <= 1024 * 1024
         and is_digest(o["digest"]) and is_digest(o["challenge"]))
    return o


def _select(db, config):
    rows = db.execute("SELECT singleton,pinned,ack FROM lifetime").fetchall()
    need(len(rows) == 1 and rows[0][:2] == (1, raw(config)))
    ack = rows[0][2]
    if ack is not None:
        inspect_ack(ack)
    return ack


def seen(config):
    with closing(_connection(config)) as db:
        return _select(db, config)


def spend(config, ack):
    """Commit exact original ACK metadata once. On uncertainty, never read a pair."""
    inspect_ack(ack)
    with closing(_connection(config)) as db:
        db.execute("BEGIN IMMEDIATE")
        need(_select(db, config) is None)
        r = db.execute("UPDATE lifetime SET ack=? WHERE singleton=1 AND ack IS NULL", (ack,))
        need(r.rowcount == 1)
        db.commit()
    # The transport doesn't proceed after a lost/failed commit response or
    # an unavailable readback, even if an actual spend was durable.
    need(seen(config) == ack)
