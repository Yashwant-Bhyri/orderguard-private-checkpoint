"""Classify injected rehearsal observations, without authenticating or collecting them."""
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256

from .member_pins import MEMBER_PINS

PROFILE = "orderguard.recorded-cut-rehearsal-consumer.v1"
REVISION = "a471adad8fcfd9b959fe8ffdf8b851dfe6a0ceb1"
ARCHIVE_DIGEST = "f162c8ca40c4c7067a0f3904822ae8a4b48ec8aba45c376e32aee519646a78e7"
ARCHIVE_SIZE = 81920
RECEIPT_DIGEST = "a7b3b6fbd7ccdf72825ce34ef5b2fd33b32a3e3a35505e1420281fc6ad34d210"
RECEIPT_SIZE = 411
ENTRY_DIGEST = "357a663876b87dccb83d0995928865c9951469e7224c5844fcf7d5aed95ba179"
CLOSURE_DIGEST = "866a936e61843d4c770819d07667ac523ae3d389d54f7ca0857aea17d57563bb"
_HEX = frozenset("0123456789abcdef")


class Verdict(str, Enum):
    UNVERIFIED = "unverified"
    FIXTURE_MATCH = "historical-fixture-correspondence"
    SYNTHETIC_REPLAY = "observed-synthetic-replay"
    REFUSAL = "observed-synthetic-refusal"


@dataclass(frozen=True)
class Invocation:
    profile: str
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


@dataclass(frozen=True)
class Archive:
    reviewer: str
    invocation: str
    revision: str
    object_id: str
    digest: str
    size: int
    tick: int


@dataclass(frozen=True)
class Extraction:
    reviewer: str
    invocation: str
    archive_object: str
    extraction: str
    immutable_image: str
    members: tuple[tuple[str, str, int, str], ...]
    no_competing_writer: bool
    tick: int


@dataclass(frozen=True)
class Start:
    reviewer: str
    invocation: str
    archive_object: str
    extraction: str
    immutable_image: str
    process: str
    node: str
    startup: str
    entry_digest: str
    closure_digest: str
    tick: int


@dataclass(frozen=True)
class Stream:
    reviewer: str
    invocation: str
    process: str
    stream: str
    raw: bytes
    natural_eof: bool
    complete: bool
    tick: int


@dataclass(frozen=True)
class Wait:
    reviewer: str
    invocation: str
    process: str
    normal_exit: bool
    code: int
    tick: int


@dataclass(frozen=True)
class Replay:
    archive: Archive
    before: Extraction
    start: Start
    stdout: Stream
    stderr: Stream
    wait: Wait
    after: Extraction


def _identity(value):
    return type(value) is str and len(value) == 64 and all(c in _HEX for c in value)


def _number(value):
    return type(value) is int and value >= 0


def _exact(values, pins):
    return len(values) == len(pins) and all(type(v) is type(p) and v == p for v, p in zip(values, pins))


def _invocation(inv):
    if type(inv) is not Invocation or not _exact((inv.profile,), (PROFILE,)):
        return False
    binding = (inv.invocation, inv.reviewer, inv.archive_object, inv.extraction, inv.process,
               inv.stdout_stream, inv.stderr_stream)
    return (all(_identity(v) for v in (*binding, inv.node, inv.startup))
            and len(set(binding)) == len(binding)
            and _number(inv.not_before) and _number(inv.not_after) and inv.not_before < inv.not_after)


def _archive(inv, archive):
    return (type(archive) is Archive and _number(archive.tick)
            and _exact((archive.reviewer, archive.invocation, archive.revision, archive.object_id,
                        archive.digest, archive.size),
                       (inv.reviewer, inv.invocation, REVISION, inv.archive_object,
                        ARCHIVE_DIGEST, ARCHIVE_SIZE)))


def _extraction(inv, observed):
    return (type(observed) is Extraction and _number(observed.tick) and observed.no_competing_writer is True
            and _identity(observed.immutable_image)
            and _exact((observed.reviewer, observed.invocation, observed.archive_object, observed.extraction),
                       (inv.reviewer, inv.invocation, inv.archive_object, inv.extraction))
            and type(observed.members) is tuple and len(observed.members) == len(MEMBER_PINS)
            and all(type(member) is tuple and len(member) == len(pin) and _exact(member, pin)
                    for member, pin in zip(observed.members, MEMBER_PINS)))


def _start(inv, before, start):
    return (type(start) is Start and _number(start.tick)
            and _exact((start.reviewer, start.invocation, start.archive_object, start.extraction,
                        start.immutable_image, start.process, start.node, start.startup,
                        start.entry_digest, start.closure_digest),
                       (inv.reviewer, inv.invocation, inv.archive_object, inv.extraction,
                        before.immutable_image, inv.process, inv.node, inv.startup,
                        ENTRY_DIGEST, CLOSURE_DIGEST)))


def _stream(inv, stream, pin, limit):
    return (type(stream) is Stream and _number(stream.tick)
            and _exact((stream.reviewer, stream.invocation, stream.process, stream.stream),
                       (inv.reviewer, inv.invocation, inv.process, pin))
            and type(stream.raw) is bytes and len(stream.raw) <= limit
            and stream.natural_eof is True and stream.complete is True)


def _wait(inv, wait):
    return (type(wait) is Wait and _number(wait.tick) and _number(wait.code)
            and wait.normal_exit is True
            and _exact((wait.reviewer, wait.invocation, wait.process),
                       (inv.reviewer, inv.invocation, inv.process)))


def _fixture(raw):
    return (type(raw) is bytes and len(raw) == RECEIPT_SIZE and raw.endswith(b"\n")
            and raw.count(b"\n") == 1 and sha256(raw).hexdigest() == RECEIPT_DIGEST)


def classify(invocation=None, replay=None, *, checked_at=None, saved=None):
    """Return one diagnostic enum, never execution or evidence freshness authority.

    Matching saved bytes alone prove correspondence. A partial or mismatched
    modeled observation cannot be repaired with saved bytes. Observation
    authenticity and permitted Node/startup identity are external assumptions.
    """
    if replay is None:
        if invocation is None and checked_at is None and _fixture(saved):
            return Verdict.FIXTURE_MATCH
        return Verdict.UNVERIFIED
    if (not _invocation(invocation) or type(replay) is not Replay or not _number(checked_at)
            or not _archive(invocation, replay.archive)
            or not _extraction(invocation, replay.before)
            or not _extraction(invocation, replay.after)
            or replay.before.immutable_image != replay.after.immutable_image
            or not _start(invocation, replay.before, replay.start)
            or not _stream(invocation, replay.stdout, invocation.stdout_stream, RECEIPT_SIZE)
            or not _stream(invocation, replay.stderr, invocation.stderr_stream, 0)
            or not _wait(invocation, replay.wait)):
        return Verdict.UNVERIFIED

    terminals = (replay.stdout.tick, replay.stderr.tick, replay.wait.tick)
    if not (invocation.not_before <= replay.archive.tick < replay.before.tick < replay.start.tick
            < min(terminals) <= max(terminals) < replay.after.tick <= checked_at < invocation.not_after):
        return Verdict.UNVERIFIED
    if replay.wait.code == 0 and _fixture(replay.stdout.raw):
        return Verdict.SYNTHETIC_REPLAY
    if replay.wait.code == 2 and replay.stdout.raw == b"":
        return Verdict.REFUSAL
    return Verdict.UNVERIFIED
