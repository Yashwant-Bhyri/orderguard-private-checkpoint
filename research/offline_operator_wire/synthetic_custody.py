"""Disposable single-slot private custody model. No channel, identity service or public effect."""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from threading import Condition, Lock

OBS_LIMIT, TEARDOWN_LIMIT = 1024 * 1024, 64 * 1024
_CHUNK = 8192
_MAGIC = b"OG-DISPOSABLE-PAIR-v1\n"


class Withheld(ValueError):
    """No bytes returned. Neither an application outcome nor an instruction to retry."""


def _need(ok):
    if not ok:
        raise Withheld("unconfirmed")


@dataclass(frozen=True)
class Member:
    length: int
    sha256: str


@dataclass(frozen=True)
class Seal:
    run: str
    case: str
    sender: str
    reviewer: str
    observations: Member
    teardown: Member


def _seal(s):
    _need(type(s) is Seal)
    for name in (s.run, s.sender, s.reviewer):
        _need(type(name) is str and re.fullmatch(r"[A-Za-z0-9_.:/-]{1,128}", name))
    _need(s.sender != s.reviewer and type(s.case) is str and s.case in ("healthy", "lag", "foreign"))
    for m, limit in ((s.observations, OBS_LIMIT), (s.teardown, TEARDOWN_LIMIT)):
        _need(type(m) is Member and type(m.length) is int and 0 < m.length <= limit)
        _need(type(m.sha256) is str and re.fullmatch(r"[a-f0-9]{64}", m.sha256))
    return _MAGIC + sha256(json.dumps(asdict(s), sort_keys=True, separators=(",", ":")).encode()).digest()


def _read(f, n):
    # Caller has already limited n. Only finite immutable-offer/synthetic file inputs here.
    buf = bytearray()
    while len(buf) < n:
        part = f.read(min(_CHUNK, n - len(buf)))
        _need(part)
        buf.extend(part)
    return bytes(buf)


def _strict_document(raw):
    # Hooks run inside every nested object/array; decoded key equality also catches escapes.
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            _need(key not in obj)
            obj[key] = value
        return obj

    def not_json(_):
        raise Withheld("unconfirmed")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=not_json)


def _members(s, obs, end):
    for content, member in ((obs, s.observations), (end, s.teardown)):
        _need(len(content) == member.length and sha256(content).hexdigest() == member.sha256)
    a, b = _strict_document(obs), _strict_document(end)
    _need(type(a) is dict and type(b) is dict)
    _need(a.get("schema") == "og.private-observations/v2" and a.get("state") == "observations_only"
          and a.get("teardown_receipt_sha256") == s.teardown.sha256)
    _need(b.get("schema") == "og.synthetic-teardown-observation/v1")
    _need(all(x.get("run") == s.run and x.get("case") == s.case for x in (a, b)))
    # Deliberately no inference about clean teardown, acceptance, or success.


def _offered(f, member):
    # Closed-world substitute for an authenticated, finalized message. No sockets/file objects
    # or user-defined read callbacks: this model cannot establish EOF on live transports.
    _need(type(f) is io.BytesIO and f.tell() == 0)
    raw = _read(f, member.length)
    _need(f.read(1) == b"")
    return raw


def _marker(path):
    # No overwrite or removal. A dead sender cannot open a successor on this slot.
    with path.open("xb"):
        pass


class _Lifetime:
    """Do not follow a stale capability to a recreated pathname after fixture cleanup."""
    def __init__(self):
        self.cv, self.open, self.active = Condition(), True, 0

    @contextmanager
    def hold(self):
        with self.cv:
            _need(self.open)
            self.active += 1
        try:
            yield
        finally:
            with self.cv:
                self.active -= 1
                self.cv.notify_all()

    def close(self):
        with self.cv:
            self.open = False
            self.cv.wait_for(lambda: self.active == 0)


class _Sender:
    def __init__(self, root, seal, lock, lifetime):
        self._root, self._s, self._lock, self._life = root, seal, lock, lifetime

    def offer(self, peer, observations_stream, teardown_stream, *, loss_at=None):
        """Test-only interruption seam. Normal return is None, never a delivery/acceptance ACK."""
        with self._life.hold():
            return self._offer(peer, observations_stream, teardown_stream, loss_at)

    def _offer(self, peer, observations_stream, teardown_stream, loss_at):
        try:
            _need(type(peer) is str and peer == self._s.sender)
            _need(loss_at in (None, "before_commit", "after_commit"))
            with self._lock:
                _need(not (self._root / "cancelled").exists())
                _marker(self._root / "spent")
            s = self._s
            obs = _offered(observations_stream, s.observations)
            end = _offered(teardown_stream, s.teardown)
            _members(s, obs, end)
            # Single final name, one commit point. Staging is never visible through reader().
            staged = self._root / "staged"
            with staged.open("xb") as f:
                f.write(_seal(s) + obs + end)
                f.flush()
            try:
                with self._lock:
                    _need(not (self._root / "cancelled").exists() and loss_at != "before_commit")
                    os.link(staged, self._root / "pair")  # no replace, same disposable filesystem
                _need(loss_at != "after_commit")
            finally:
                staged.unlink()
        except (OSError, ValueError, RecursionError):
            raise Withheld("unconfirmed") from None

    def cancel(self, peer):
        try:
            _need(type(peer) is str and peer == self._s.sender)
            with self._life.hold(), self._lock:
                _marker(self._root / "cancelled")
        except OSError:
            raise Withheld("unconfirmed") from None


class _Reader:
    def __init__(self, trusted_slot_root, lifetime):
        self._root, self._life = trusted_slot_root, lifetime

    def reopen(self, peer, expected_seal):
        """New open, independent seal and previously authenticated peer; expose both or neither."""
        try:
            header = _seal(expected_seal)
            _need(type(peer) is str and peer == expected_seal.reviewer)
            with self._life.hold(), (self._root / "pair").open("rb") as f:
                _need(_read(f, len(header)) == header)
                obs = _read(f, expected_seal.observations.length)
                end = _read(f, expected_seal.teardown.length)
                _need(f.read(1) == b"")
            _members(expected_seal, obs, end)
            return obs, end
        except (OSError, ValueError, RecursionError):
            raise Withheld("unconfirmed") from None


class DisposableSlot:
    """Test backend only. Create a fresh private tempdir, never accept an existing sink path."""
    def __init__(self, seal):
        _seal(seal)
        self._s, self._lock, self._life = seal, Lock(), _Lifetime()

    def __enter__(self):
        _need(not hasattr(self, "_tmp"))
        self._tmp = TemporaryDirectory(prefix="og-synthetic-custody-")
        self._root = Path(self._tmp.name)
        return self

    def __exit__(self, *exc):
        self._life.close()
        self._tmp.cleanup()

    def sender(self):
        return _Sender(self._root, self._s, self._lock, self._life)

    def reader(self):
        return _Reader(self._root, self._life)

    def offer(self, *args, **kwargs):
        return self.sender().offer(*args, **kwargs)

    def cancel(self, peer):
        return self.sender().cancel(peer)
