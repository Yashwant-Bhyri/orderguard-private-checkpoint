"""Focused checks for the follow-up admission delta; no fixture or stock calls."""
from dataclasses import replace
import json
from pathlib import PurePosixPath
import stat
import unittest
from unittest.mock import patch

from .plan import Refused, build_pair
from .test_inert import case, freeze


def relocated(item, suffix, *, change_pickup):
    """Move one sealed fictitious file; distinguish pickup routes from census paths."""
    roles = dict(item.roles)
    census = json.loads(item.census.raw)
    old = "producer/host/inbox.sqlite" if change_pickup else roles["recipient"].path
    target = "producer/" + suffix if change_pickup else "view/" + suffix
    child = PurePosixPath(target)
    node = census.pop(old)
    for i, parent in enumerate(reversed(child.parents)):
        if str(parent) not in census:
            census[str(parent)] = [7, 950 + i, stat.S_IFDIR | 0o700, 1410000, 740, 730, 1, None]
    census[target] = node
    if change_pickup:
        pick = roles["pickup"]
        contents = json.loads(pick.blob.raw)
        contents["inbox_path"] = suffix
        new = freeze(contents)
        roles["pickup"] = replace(pick, blob=new)
        census[pick.path][-1] = new.sha256
    else:
        roles["recipient"] = replace(roles["recipient"], path=target)
    return replace(item, census=freeze(census), roles=roles)


def modes(item, *, inode_mode, parent_mode):
    census = json.loads(item.census.raw)
    census["producer/host/inbox.sqlite"][2] = stat.S_IFREG | inode_mode
    census["producer/host"][2] = stat.S_IFDIR | parent_mode
    return replace(item, census=freeze(census))


class AdmissionDelta(unittest.TestCase):
    def setUp(self):
        self.h, self.l = case("negative-space-c3", False), case("negative-space-c4", True)

    def test_fixed_tick_on_each_self_consistent_case(self):
        for which, tick in ((0, 508), (1, 508), (0, 507.0), (1, True)):
            with self.subTest(which=which, tick=tick), self.assertRaises(Refused):
                items = [self.h, self.l]
                items[which] = case("negative-space-c3" if which == 0 else "negative-space-c4", bool(which), tick=tick)
                build_pair(*items)
        with patch("builtins.open", side_effect=AssertionError("unexpected file access")), \
                patch("pathlib.Path.open", side_effect=AssertionError("unexpected path access")):
            self.assertEqual([json.loads(x)["source"]["effective_tick"] for x in build_pair(self.h, self.l)],
                             [507, 507])

    def test_stock_pickup_path_boundary_six_vs_seven(self):
        six = relocated(self.h, "host/a/b/c/d/inbox.sqlite", change_pickup=True)
        seven = relocated(self.h, "host/a/b/c/d/e/inbox.sqlite", change_pickup=True)
        self.assertEqual(len(build_pair(six, self.l)), 2)
        with self.assertRaises(Refused):
            build_pair(seven, self.l)

    def test_outer_census_and_recipient_path_are_not_pickup_paths(self):
        deep = relocated(self.h, "a/b/c/d/e/f/g/recipient.json", change_pickup=False)
        out = json.loads(build_pair(deep, self.l)[0])
        self.assertEqual(out["recipient"][0], "view/a/b/c/d/e/f/g/recipient.json")

    def test_inbox_file_private_but_parent_need_not_be_owner_only(self):
        self.assertEqual(len(build_pair(modes(self.h, inode_mode=0o600, parent_mode=0o755), self.l)), 2)
        for mode in (0o640, 0o604, 0o601):
            with self.subTest(file_mode=oct(mode)), self.assertRaises(Refused):
                build_pair(modes(self.h, inode_mode=mode, parent_mode=0o700), self.l)

    def test_inbox_parent_not_group_or_other_writable(self):
        for mode in (0o720, 0o702):
            with self.subTest(parent_mode=oct(mode)), self.assertRaises(Refused):
                build_pair(self.h, modes(self.l, inode_mode=0o600, parent_mode=mode))
