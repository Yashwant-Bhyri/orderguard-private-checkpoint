from dataclasses import replace
from hashlib import sha256
import json
import stat
import unittest

from .prep_pair_model import Gate, evaluate
from .prep_sqlite_members import (
    Absence, Entry, FAMILIES, LOCKS, LanePolicy, Observation, Policy, Presence, Read,
    ReadState, SIDECARS, evaluate_with_sqlite,
)
from .test_prep_pair_model import fixture, pin


def bytes_for(rows):
    return json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()


def build(lane, inode_base, extra=None):
    names = {".", "host", "sources", "sources/reservoir", *FAMILIES, *LOCKS}
    if extra is not None:
        names.add(extra)
    dirs = {".", "host", "sources", "sources/reservoir"}
    rows, entries = {}, []
    for i, relative in enumerate(sorted(names), start=1):
        directory = relative in dirs
        digest = None if directory else pin(f"{lane} bytes {relative}")
        kind = "directory" if directory else "regular"
        inode = inode_base + i
        rows[relative] = [13, inode, (stat.S_IFDIR | 0o700) if directory else (stat.S_IFREG | 0o600),
                          18, 900, 901, 1, digest]
        entries.append(Entry(relative, 13, inode, kind, digest))
    return rows, tuple(entries)


class SQLiteTests(unittest.TestCase):
    def setUp(self):
        self.base = fixture()
        self.legal, self.obs, self.rows = [], [], []
        for index, opened in enumerate(self.base["opens"]):
            rows, entries = build(opened.key.lane, index * 1000)
            self.rows.append(rows)
            self.install_sealed_census(index, rows)
            self.legal.append(LanePolicy(opened.key, tuple(sorted(rows))))
            lookup = {row.relative: row for row in entries}
            self.obs.append(Observation(opened.key, opened.pair, opened.attempt, opened.window,
                                        opened.opener, opened.stamp.event, True, entries, entries,
                                        tuple(Absence(p, Presence.ABSENT, Presence.ABSENT) for p in SIDECARS),
                                        tuple(Read(lookup[p], "ro", True, "delete", ReadState.CLEAN) for p in FAMILIES)))
        oracle = self.base["oracle"]
        self.policy = Policy(oracle.pair, oracle.attempt, oracle.window, oracle.opener, tuple(self.legal))

    def install_sealed_census(self, index, rows):
        raw = bytes_for(rows)
        oracle, opens = self.base["oracle"], self.base["opens"]
        pin_lane, open_lane = oracle.lanes[index], opens[index]
        assets, members = list(pin_lane.assets), list(open_lane.members)
        census_pin = sha256(raw).hexdigest()
        plan_raw = bytes_for({"synthetic_inventory_sha256": census_pin})
        plan_pin = sha256(plan_raw).hexdigest()
        for position, body, digest in ((0, plan_raw, plan_pin), (1, raw, census_pin)):
            assets[position] = replace(assets[position], length=len(body), digest=digest)
            members[position] = replace(members[position], raw=body)
        new_pin, new_open = replace(pin_lane, assets=tuple(assets)), replace(open_lane, members=tuple(members))
        lanes, observed = list(oracle.lanes), list(opens)
        lanes[index], observed[index] = new_pin, new_open
        self.base.update(oracle=replace(oracle, lanes=tuple(lanes)), opens=tuple(observed))
        if self.base["expected_decision"].key == open_lane.key:
            for field in ("expected_decision", "supplied_decision"):
                self.base[field] = replace(self.base[field], plan_digest=plan_pin)

    def check(self, **changes):
        return evaluate_with_sqlite(**(dict(policy=self.policy, sqlite_observations=tuple(self.obs)) | self.base | changes))

    def test_exact_healthy_and_lag_allow_named_non_sqlite_locks_and_pass_old_gate(self):
        self.assertIs(evaluate(**self.base), Gate.NEXT_EXISTING_GATE)
        self.assertIs(self.check(), Gate.NEXT_EXISTING_GATE)

    def test_every_family_each_resealed_journal_and_sidecar_holds_both(self):
        for index in (0, 1):
            for sidecar in SIDECARS:
                with self.subTest(index=index, sidecar=sidecar):
                    lane = self.obs[index]
                    rows, members = build(lane.key.lane, index * 1000, sidecar)
                    self.install_sealed_census(index, rows)
                    # The same raw contaminated tree and new trusted digest
                    # satisfy the legacy byte-binding gate, not just a stale hash.
                    self.assertIs(evaluate(**self.base), Gate.NEXT_EXISTING_GATE)
                    changed = replace(lane, entries_before=members, entries_after=members,
                                      absences=tuple(replace(a, before=Presence.PRESENT, after=Presence.PRESENT)
                                                     if a.relative == sidecar else a for a in lane.absences))
                    observations = self.obs[:]
                    observations[index] = changed
                    self.assertIs(self.check(sqlite_observations=tuple(observations)), Gate.HOLD_PREP)
                    # Explicit SQLite family policy still denies a bogus sidecar name
                    # even if the synthetic caller also alters offered policy.
                    legal = self.legal[:]
                    legal[index] = replace(legal[index], legal_names=tuple(sorted(rows)))
                    self.assertIs(self.check(policy=replace(self.policy, lanes=tuple(legal)),
                                             sqlite_observations=tuple(observations)), Gate.HOLD_PREP)
            self.install_sealed_census(index, self.rows[index])

    def test_undeclared_regular_member_resealed_with_no_sqlite_suffix(self):
        rows, members = build("lag", 1000, "host/unexpected.txt")
        self.install_sealed_census(1, rows)
        self.assertIs(evaluate(**self.base), Gate.NEXT_EXISTING_GATE)
        seen = replace(self.obs[1], entries_before=members, entries_after=members)
        self.assertIs(self.check(sqlite_observations=(self.obs[0], seen)), Gate.HOLD_PREP)

    def test_missing_explicit_absence_and_unknown_after_open_hold_pair(self):
        lag = self.obs[1]
        ambiguous = replace(lag.absences[0], after=Presence.UNKNOWN)
        for marks in (lag.absences[1:], (ambiguous, *lag.absences[1:])):
            self.assertIs(self.check(sqlite_observations=(self.obs[0], replace(lag, absences=marks))), Gate.HOLD_PREP)

    def test_same_case_but_wrong_database_identity_or_recovery_prevents_both(self):
        healthy = self.obs[0]
        for first in (replace(healthy.reads[0], state=ReadState.RECOVERY_REQUIRED),
                      replace(healthy.reads[0], open_mode="rw"), replace(healthy.reads[0], query_only=False),
                      replace(healthy.reads[0], journal_mode="wal"),
                      replace(healthy.reads[0], entry=replace(healthy.reads[0].entry, inode=8000))):
            seen = replace(healthy, reads=(first, *healthy.reads[1:]))
            self.assertIs(self.check(sqlite_observations=(seen, self.obs[1])), Gate.HOLD_PREP)

    def test_wrong_lane_reopen_event_or_incomplete_inventory_not_clean(self):
        h, l = self.obs
        failures = (replace(l, key=h.key), replace(l, reopen_event=h.reopen_event),
                    replace(l, complete_inventory=False), replace(l, entries_after=l.entries_after[:-1]),
                    replace(l, observer=pin("wrong reader")), replace(l, attempt=pin("wrong attempt")))
        for seen in failures:
            self.assertIs(self.check(sqlite_observations=(h, seen)), Gate.HOLD_PREP)
        self.assertIs(self.check(sqlite_observations=(h,)), Gate.HOLD_PREP)

    def test_separate_current_decision_still_required(self):
        self.assertIs(self.check(supplied_decision=None), Gate.HOLD_RUN_DECISION)
