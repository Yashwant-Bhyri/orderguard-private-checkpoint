"""Host-enrolled bounded cohort observation, one scoped prefix per group."""
from collections import OrderedDict
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
import re
import sqlite3

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox


ENROLLMENT = "og.memory-context-cohort.enrollment/v1"
RESULT = "og.memory-context-cohort.result/v1"
MAX_CONSUMERS = 512
MAX_FILE = 262144
NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}\.(json|sqlite)")
UNAVAILABLE = (OSError, ValueError, KeyError, TypeError, sqlite3.Error, routes.Gap)


@dataclass(frozen=True)
class Member:
    subscription: inbox.Subscription
    inbox_path: Path


def _filename(value, suffix):
    if type(value) is not str or not NAME.fullmatch(value) or not value.endswith(suffix):
        raise inbox.Unavailable("expected a local cohort filename")
    return value


def load_cohort(path: Path, pin: str):
    """Validate every configuration role and independent host pin before observation."""
    registry._identity(path)
    raw, actual = native._json_file(path, MAX_FILE)
    native._fields(raw, "schema layout_sha256 consumers")
    if (not registry._proof(pin) or pin != actual or raw["schema"] != ENROLLMENT
            or not registry._proof(raw["layout_sha256"])
            or type(raw["consumers"]) is not list or not 1 <= len(raw["consumers"]) <= MAX_CONSUMERS):
        raise inbox.Unavailable("invalid exact cohort enrollment")
    paths, consumers, members = {path.name.casefold()}, set(), []
    for item in raw["consumers"]:
        native._fields(item, "subscription subscription_sha256 inbox")
        sub_name, inbox_name = _filename(item["subscription"], ".json"), _filename(item["inbox"], ".sqlite")
        roles = {sub_name.casefold(), inbox_name.casefold()}
        if paths & roles:
            raise inbox.Unavailable("cohort joins must have unique private roles")
        paths.update(roles)
        target = inbox._checked_path(path.parent / inbox_name)
        pin = inbox.load_subscription(path.parent / sub_name, item["subscription_sha256"])
        consumer = (pin.consumer.casefold(), pin.shard.casefold())
        if pin.layout_sha256 != raw["layout_sha256"] or consumer in consumers:
            raise inbox.Unavailable("invalid or duplicate scoped consumer")
        consumers.add(consumer)
        members.append(Member(pin, target))
    # Inbox setup and SQLite rollback journal use suffixes distinct from the
    # allowed filenames. Runtime private-identity checks stay in inbox storage.
    return raw["layout_sha256"], tuple(members)


def _group_snapshot(layout, shard, members, tick, scan):
    """All replays are against this one scoped, validated snapshot and row map."""
    bound = registry.resolve(layout, shard)
    enrollment = bound.enrollment
    with native.ReadOnlyStore(bound.db_path) as store, store._transaction():
        if not registry.snapshot_validator(layout, bound)(store):
            raise inbox.Unavailable("writer not enrolled")
        current = native.Frontier(*store._last(enrollment.scope))
        if current != native.load_publication(bound.publication_path, enrollment):
            raise inbox.Unavailable("current publication unavailable")
        # scan() counts and executes the actual Store._prefix call.
        rows = scan(store, routes.Cut(enrollment.scope, current.committed_seq, tick, current.head_sha256))
        by_seq = {row["seq"]: row for row in rows}

        @lru_cache(maxsize=8)
        def prepared(sequence, effective):
            selected = rows[:sequence]
            return {row["seq"]: row for row in selected}, store._heads(selected, effective)

        def required(selected, roots, effective):
            visible, heads = prepared(len(selected), effective)
            return inbox.project_required(store, visible, heads, roots, enrollment.producer)

        @lru_cache(maxsize=64)
        def revalidate(receipt_pin):
            try:
                prior = store._reopen(enrollment.scope, receipt_pin, by_seq.get)
                spec = inbox.validate_prior(prior, enrollment, tick)
                return inbox.compare_required(prior, spec, current, rows, tick, required)
            except UNAVAILABLE:
                return None

        # Capture only redacted verdicts. Never put receipt or source bytes in
        # the cohort result, and release the writer snapshot before inbox IO.
        return current, [revalidate(m.subscription.prior_receipt_sha256) for m in members]


def _base(status, groups=(), consumers=(), prefix_scans=0):
    return {"schema": RESULT, "status": status, "groups": list(groups),
            "prefix_scans": prefix_scans, "consumers": list(consumers),
            "authorizes_action": False, "authorizes_reuse": False}


def _entry(member, outcome):
    return {"consumer": member.subscription.consumer, "shard": member.subscription.shard,
            **{k: outcome[k] for k in ("status", "event", "observed_frontier") if k in outcome}}


def observe(cohort_path: Path, cohort_pin: str, layout_path: Path, tick: int):
    if not routes.valid_tick(tick):
        return _base("REFUSED")
    try:
        layout_pin, members = load_cohort(cohort_path, cohort_pin)
        layout = registry.load_layout(layout_path, layout_pin)
        if not {member.subscription.shard for member in members} <= {spec.shard_id for spec in layout.specs}:
            raise inbox.Unavailable("cohort includes a route not pinned by the layout")
    except UNAVAILABLE:
        return _base("REFUSED")
    by_shard = OrderedDict()
    for position, member in enumerate(members):
        by_shard.setdefault(member.subscription.shard, []).append((position, member))
    groups, outcomes = [], [None] * len(members)
    total = 0
    complete = True
    for shard, indexed in by_shard.items():
        calls = 0

        def scan(store, cut):
            nonlocal calls
            calls += 1
            return store._prefix(cut)

        frontier = None
        try:
            frontier, decisions = _group_snapshot(layout, shard, [m for _, m in indexed], tick, scan)
        except UNAVAILABLE:
            decisions = [None] * len(indexed)
        valid = 0
        for (position, member), decision in zip(indexed, decisions, strict=True):
            if decision is None:
                output = {"status": "OBSERVATION_UNAVAILABLE"}
            else:
                try:
                    output = inbox.record_observation(member.inbox_path, member.subscription, decision)
                except UNAVAILABLE:
                    output = {"status": "REFUSED"}
            if output["status"] not in ("OBSERVATION_UNAVAILABLE", "REFUSED"):
                valid += 1
            outcomes[position] = _entry(member, output)
        all_valid = valid == len(indexed)
        complete &= all_valid
        total += calls
        groups.append({"shard": shard, "status": ("GROUP_UNAVAILABLE" if frontier is None
                                                 else "GROUP_OBSERVED" if all_valid else "GROUP_PARTIAL"),
                       "subscriptions": len(indexed), "prefix_scans": calls,
                       "observed_frontier": None if frontier is None else asdict(frontier)})
    return _base("COHORT_OBSERVED" if complete else "COHORT_PARTIAL", groups, outcomes, total)
