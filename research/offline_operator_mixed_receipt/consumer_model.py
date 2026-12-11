"""Pure synthetic mixed receipt classification, not an observer or launcher."""
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256


class Verdict(str, Enum):
    UNVERIFIED = "unverified"
    FIXTURE_MATCH = "historical-fixture-correspondence"
    SYNTHETIC_REPLAY = "observed-synthetic-replay"
    REFUSAL = "observed-synthetic-refusal"


@dataclass(frozen=True, slots=True)
class Member:
    path: str
    kind: str
    size: int
    digest: str


@dataclass(frozen=True, slots=True)
class Package:
    revision: str
    archive_digest: str
    archive_size: int
    members: tuple[Member, ...]
    receipt_digest: str
    receipt_size: int


@dataclass(frozen=True, slots=True)
class Invocation:
    invocation: str
    reviewer: str
    archive_object: str
    extraction: str
    process: str
    stdout_stream: str
    stderr_stream: str
    node: str
    startup: str
    not_before: int
    not_after: int


@dataclass(frozen=True, slots=True)
class Archive:
    reviewer: str
    revision: str
    object_id: str
    raw: bytes
    tick: int


@dataclass(frozen=True, slots=True)
class Extraction:
    reviewer: str
    invocation: str
    archive_object: str
    extraction: str
    immutable_image: str
    members: tuple[Member, ...]
    no_competing_writer: bool
    tick: int


@dataclass(frozen=True, slots=True)
class Start:
    reviewer: str
    invocation: str
    revision: str
    archive_object: str
    extraction: str
    immutable_image: str
    process: str
    node: str
    startup: str
    entry_digest: str
    tick: int


@dataclass(frozen=True, slots=True)
class Stream:
    reviewer: str
    invocation: str
    process: str
    stream: str
    raw: bytes
    natural_eof: bool
    complete: bool
    tick: int


@dataclass(frozen=True, slots=True)
class Wait:
    reviewer: str
    invocation: str
    process: str
    normal_exit: bool
    code: int
    tick: int


@dataclass(frozen=True, slots=True)
class Replay:
    archive: Archive
    before: Extraction
    start: Start
    stdout: Stream
    stderr: Stream
    wait: Wait
    after: Extraction


_HEX = frozenset("0123456789abcdef")
_ENTRY = "research/offline_operator_mixed_receipt/verify_and_run.mjs"
_CLOSURE = "research/offline_operator_mixed_receipt/closure.json"
_SAVED = "research/offline_operator_mixed_receipt/expected_fixture_receipt.json"
_MAX_MEMBER = 1048576
_MAX_RECEIPT = 4096


def _hex(v, n=64):
    return type(v) is str and len(v) == n and all(c in _HEX for c in v)


def _number(v):
    return type(v) is int and v >= 0


def _member(v):
    return (type(v) is Member and type(v.path) is str and v.path.startswith("research/")
            and len(v.path) <= 240 and v.path.isascii() and v.path.isprintable() and "\\" not in v.path
            and all(p not in ("", ".", "..") for p in v.path.split("/"))
            and type(v.kind) is str and v.kind == "regular"
            and _number(v.size) and v.size <= _MAX_MEMBER and _hex(v.digest))


def _members(values):
    if type(values) is not tuple or len(values) != 12 or not all(_member(v) for v in values):
        return False
    paths = [v.path for v in values]
    names = set(paths)
    if paths != sorted(names) or not all(name in names for name in (_ENTRY, _CLOSURE, _SAVED)):
        return False
    for path in paths:
        parent = path.rpartition("/")[0]
        while parent:
            if parent in names:
                return False
            parent = parent.rpartition("/")[0]
    return True


def _package(p):
    return (type(p) is Package and _hex(p.revision, 40) and _hex(p.archive_digest)
            and _number(p.archive_size) and 1 <= p.archive_size <= 12 * _MAX_MEMBER and _members(p.members)
            and _hex(p.receipt_digest) and _number(p.receipt_size) and 1 <= p.receipt_size <= _MAX_RECEIPT
            and any(m.path == _SAVED and (m.digest, m.size) == (p.receipt_digest, p.receipt_size)
                    for m in p.members))


def _pin(inv):
    if type(inv) is not Invocation:
        return False
    identities = (inv.invocation, inv.reviewer, inv.archive_object, inv.extraction, inv.process,
                  inv.stdout_stream, inv.stderr_stream, inv.node, inv.startup)
    return (all(_hex(x) for x in identities) and len(set(identities[:7])) == 7
            and _number(inv.not_before) and _number(inv.not_after) and inv.not_before < inv.not_after)


def _received(p, inv, archive):
    return (type(archive) is Archive and _hex(archive.reviewer) and archive.reviewer == inv.reviewer
            and _hex(archive.revision, 40) and archive.revision == p.revision
            and _hex(archive.object_id) and archive.object_id == inv.archive_object
            and type(archive.raw) is bytes and len(archive.raw) == p.archive_size
            and sha256(archive.raw).hexdigest() == p.archive_digest and _number(archive.tick))


def _extraction(p, inv, seen):
    return (type(seen) is Extraction and all(_hex(v) for v in (
            seen.reviewer, seen.invocation, seen.archive_object, seen.extraction, seen.immutable_image))
            and (seen.reviewer, seen.invocation, seen.archive_object, seen.extraction) ==
                (inv.reviewer, inv.invocation, inv.archive_object, inv.extraction)
            and seen.no_competing_writer is True and _number(seen.tick)
            and _members(seen.members) and seen.members == p.members)


def _start(p, inv, before, child):
    return (type(child) is Start and all(_hex(v) for v in (
            child.reviewer, child.invocation, child.archive_object, child.extraction, child.immutable_image,
            child.process, child.node, child.startup, child.entry_digest))
            and _hex(child.revision, 40) and child.revision == p.revision and _number(child.tick)
            and (child.reviewer, child.invocation, child.archive_object, child.extraction,
                 child.immutable_image, child.process, child.node, child.startup) ==
                (inv.reviewer, inv.invocation, inv.archive_object, inv.extraction,
                 before.immutable_image, inv.process, inv.node, inv.startup)
            and any(m.path == _ENTRY and m.digest == child.entry_digest for m in p.members))


def _stream(inv, stream, stream_pin):
    return (type(stream) is Stream and all(_hex(v) for v in (
            stream.reviewer, stream.invocation, stream.process, stream.stream))
            and (stream.reviewer, stream.invocation, stream.process, stream.stream) ==
                (inv.reviewer, inv.invocation, inv.process, stream_pin)
            and type(stream.raw) is bytes and len(stream.raw) <= _MAX_RECEIPT
            and stream.natural_eof is True and stream.complete is True and _number(stream.tick))


def _wait(inv, wait):
    return (type(wait) is Wait and all(_hex(v) for v in (wait.reviewer, wait.invocation, wait.process))
            and (wait.reviewer, wait.invocation, wait.process) == (inv.reviewer, inv.invocation, inv.process)
            and wait.normal_exit is True and _number(wait.code) and _number(wait.tick))


def _fixture(p, raw):
    return (type(raw) is bytes and len(raw) == p.receipt_size and raw.endswith(b"\n")
            and raw.count(b"\n") == 1 and sha256(raw).hexdigest() == p.receipt_digest)


def classify(package, invocation=None, replay=None, *, checked_at=None, saved=None):
    """Return a screened enum only. All actor/effect claims are injected facts.

    Explicitly saved bytes are historical only. A supplied but incomplete
    or mismatched replay is not silently downgraded into a fresh result
    or repaired with adjacent or previously saved data.
    """
    if not _package(package):
        return Verdict.UNVERIFIED
    if replay is None:
        return Verdict.FIXTURE_MATCH if _fixture(package, saved) else Verdict.UNVERIFIED
    if (not _pin(invocation) or type(replay) is not Replay or not _number(checked_at)
            or not _received(package, invocation, replay.archive)
            or not _extraction(package, invocation, replay.before)
            or not _extraction(package, invocation, replay.after)
            or replay.before.immutable_image != replay.after.immutable_image
            or not _start(package, invocation, replay.before, replay.start)
            or not _stream(invocation, replay.stdout, invocation.stdout_stream)
            or not _stream(invocation, replay.stderr, invocation.stderr_stream)
            or not _wait(invocation, replay.wait) or replay.stderr.raw != b""):
        return Verdict.UNVERIFIED
    start, after = replay.start.tick, replay.after.tick
    terminals = (replay.stdout.tick, replay.stderr.tick, replay.wait.tick)
    if (not invocation.not_before <= replay.archive.tick < replay.before.tick < start
            or not start < min(terminals) or not max(terminals) < after <= checked_at < invocation.not_after):
        return Verdict.UNVERIFIED
    if replay.wait.code == 0 and _fixture(package, replay.stdout.raw):
        return Verdict.SYNTHETIC_REPLAY
    if replay.wait.code == 2 and replay.stdout.raw == b"":
        return Verdict.REFUSAL
    return Verdict.UNVERIFIED
