"""Pure two-case clean SQLite-family inventory gate; never opens a database."""
from dataclasses import dataclass
from enum import Enum
import json
import stat

from .prep_pair_model import (
    Asset, FreshOpen, Gate, LaneKey, OpenedAsset, PairOracle, _id, _key, evaluate,
)


FAMILIES = ("forecast.sqlite", "sources/reservoir/writer.sqlite",
            "host/inbox.sqlite", "host/jobs.sqlite")
LOCKS = ("sources/reservoir/publication.json.lock", "host/inbox.sqlite.setup-lock")
SUFFIXES = ("-journal", "-wal", "-shm")
SIDECARS = tuple(sorted(db + suffix for db in FAMILIES for suffix in SUFFIXES))
_MAX_CENSUS = 65536
_MAX_MEMBERS = 256


class Presence(Enum):
    ABSENT = "absent"
    PRESENT = "present"
    UNKNOWN = "unknown"


class ReadState(Enum):
    CLEAN = "clean-read"
    RECOVERY_REQUIRED = "recovery-required"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class LanePolicy:
    key: LaneKey
    legal_names: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Policy:
    pair: str
    attempt: str
    window: str
    observer: str
    lanes: tuple[LanePolicy, LanePolicy]


@dataclass(frozen=True, slots=True)
class Entry:
    relative: str
    device: int
    inode: int
    file_kind: str
    digest: str | None


@dataclass(frozen=True, slots=True)
class Absence:
    relative: str
    before: Presence
    after: Presence


@dataclass(frozen=True, slots=True)
class Read:
    entry: Entry
    open_mode: str
    query_only: bool
    journal_mode: str
    state: ReadState


@dataclass(frozen=True, slots=True)
class Observation:
    key: LaneKey
    pair: str
    attempt: str
    window: str
    observer: str
    reopen_event: str
    complete_inventory: bool
    entries_before: tuple[Entry, ...]
    entries_after: tuple[Entry, ...]
    absences: tuple[Absence, ...]
    reads: tuple[Read, ...]


def _path(path):
    return (type(path) is str and 1 <= len(path) <= 256 and path.isascii() and path.isprintable()
            and "\\" not in path and (path == "." or all(p not in ("", ".", "..") for p in path.split("/"))))


def _natural(value):
    return type(value) is int and value >= 0


def _entry(row):
    return (type(row) is Entry and _path(row.relative) and _natural(row.device) and _natural(row.inode)
            and type(row.file_kind) is str
            and ((row.file_kind == "regular" and _id(row.digest))
                 or (row.file_kind == "directory" and row.digest is None)))


def _legal(names):
    if (type(names) is not tuple or not 5 <= len(names) <= _MAX_MEMBERS
            or not all(_path(name) for name in names)):
        return False
    if names != tuple(sorted(set(names))) or "." not in names or not set(FAMILIES) <= set(names):
        return False
    # Fixed role boundary, independent even of a freshly matched census
    # or a purported policy listing the forbidden SQLite sidecars.
    return not any(name.endswith(SUFFIXES)
                   or (".sqlite" in name.rsplit("/", 1)[-1] and name not in FAMILIES and name not in LOCKS)
                   or (name.endswith(".lock") and name not in LOCKS)
                   for name in names)


def _census(raw, legal):
    if type(raw) is not bytes or not 1 <= len(raw) <= _MAX_CENSUS:
        return None
    try:
        tree = json.loads(raw.decode("utf-8"))
        canonical = json.dumps(tree, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (ValueError, UnicodeError, RecursionError):
        return None
    # This also prevents duplicate JSON keys and alternate parse spellings.
    if type(tree) is not dict or canonical != raw or tuple(tree) != legal:
        return None
    entries = []
    for relative, info in tree.items():
        if (type(info) is not list or len(info) != 8 or not all(_natural(v) for v in info[:7])
                or info[2] > 0o177777 or info[6] < 1):
            return None
        dev, inode, mode, *_, digest = info
        kind = "regular" if stat.S_ISREG(mode) else "directory" if stat.S_ISDIR(mode) else None
        row = Entry(relative, dev, inode, kind, digest)
        if not _entry(row) or (relative in FAMILIES + LOCKS and kind != "regular"):
            return None
        entries.append(row)
    by_path = {e.relative: e for e in entries}
    if by_path["."].file_kind != "directory":
        return None
    for row in entries:
        if row.relative == ".":
            continue
        parent = by_path.get(row.relative.rpartition("/")[0] or ".")
        if parent is None or parent.file_kind != "directory":
            return None
    if len({(row.device, row.inode) for row in entries}) != len(entries):
        return None
    return tuple(entries)


def _lane(oracle, policy, opened, observation, pinned_event):
    if (type(policy) is not LanePolicy or not _key(policy.key) or not _legal(policy.legal_names)
            or type(opened) is not FreshOpen or type(opened.members) is not tuple or len(opened.members) <= 1
            or not _key(opened.key) or opened.key != policy.key
            or type(observation) is not Observation or not _key(observation.key) or observation.key != policy.key
            or not all(_id(v) for v in (observation.pair, observation.attempt, observation.window,
                                        observation.observer, observation.reopen_event))
            or (observation.pair, observation.attempt, observation.window,
                observation.observer, observation.reopen_event)
            != (oracle.pair, oracle.attempt, oracle.window, oracle.observer, pinned_event)
            or observation.complete_inventory is not True):
        return False
    census_member = opened.members[1]
    if type(census_member) is not OpenedAsset or census_member.role is not Asset.CENSUS:
        return False
    rows = _census(census_member.raw, policy.legal_names)
    if rows is None:
        return False
    for inventory in (observation.entries_before, observation.entries_after):
        if (type(inventory) is not tuple or len(inventory) != len(rows)
                or not all(_entry(row) for row in inventory) or inventory != rows):
            return False
    absences = observation.absences
    if (type(absences) is not tuple or len(absences) != len(SIDECARS)
            or any(type(v) is not Absence or type(v.relative) is not str or v.relative != name
                   or v.before is not Presence.ABSENT or v.after is not Presence.ABSENT
                   for v, name in zip(absences, SIDECARS))):
        return False
    reads = observation.reads
    if type(reads) is not tuple or len(reads) != len(FAMILIES):
        return False
    identities = {e.relative: e for e in rows}
    return all(type(v) is Read and _entry(v.entry) and v.entry == identities[name]
               and type(v.open_mode) is str and v.open_mode == "ro" and v.query_only is True
               and type(v.journal_mode) is str and v.journal_mode == "delete" and v.state is ReadState.CLEAN
               for v, name in zip(reads, FAMILIES))


def evaluate_with_sqlite(policy, sqlite_observations, oracle, cleanup, opens, order,
                         expected_decision, supplied_decision, current):
    """Require modeled independent per-case clean coverage before the old gate."""
    if (type(policy) is not Policy or type(oracle) is not PairOracle
            or not all(_id(v) for v in (policy.pair, policy.attempt, policy.window, policy.observer))
            or (policy.pair, policy.attempt, policy.window) != (oracle.pair, oracle.attempt, oracle.window)
            or not _id(oracle.opener) or policy.observer != oracle.opener
            or policy.observer in (oracle.producer, oracle.cleanup_observer, oracle.order_observer)
            or any(type(v) is not tuple or len(v) != 2 for v in (
                policy.lanes, oracle.lanes, opens, sqlite_observations))):
        return Gate.HOLD_PREP
    # Validate the immutable base pair structure before reading nested lane pins.
    from .prep_pair_model import _oracle as valid_pair_oracle
    if not valid_pair_oracle(oracle):
        return Gate.HOLD_PREP
    for expected, lane_policy, opened, observed in zip(oracle.lanes, policy.lanes, opens, sqlite_observations):
        if (type(lane_policy) is not LanePolicy or lane_policy.key != expected.key
                or not _lane(policy, lane_policy, opened, observed, expected.reopen_event)):
            return Gate.HOLD_PREP
    return evaluate(oracle, cleanup, opens, order, expected_decision, supplied_decision, current)
