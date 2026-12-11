"""Invented in-memory inputs only. Never open fixture, case, DB, or plan paths."""
from dataclasses import replace
from hashlib import sha256
import json
import stat
import unittest
from unittest.mock import patch

from .plan import Case, Refused, Role, Sealed, build_pair


def raw(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def h(data):
    return sha256(data).hexdigest()


def freeze(obj, *, line=False):
    b = raw(obj) + (b"\n" if line else b"")
    return Sealed(b, h(b))


def case(label, lag, *, base_inode=None):
    """An explicit false host, declared observations and UTF-8 source oracles."""
    sc = {"tenant": "inert-workshop", "book": label, "generation": "r1"}
    root = "/inert-do-not-open/case-" + label
    loc = "/inert-do-not-open/custody/" + label + ".plan"
    run_id, review, leaf_key, who = "inert-run-" + label, "spacing-check", "depth", "lab-curator"
    tick = 507
    start = base_inode if base_inode is not None else (400 if lag else 100)
    files = {"writer": h(("invented-writer-" + label).encode()), "jobs": h(("invented-job-" + label).encode()),
             "inbox": h(("invented-inbox-" + label).encode())}
    prefix, heads, previous = [], {}, "0" * 64
    for i in range(1, 9 if lag else 7):
        intent = h(f"frozen fictional {label} intent {i}".encode())
        heads[i] = h(raw([raw(sc).decode(), i, previous, intent]))
        prefix.append({"seq": i, "previous_head": previous, "intent_sha256": intent, "head": heads[i]})
        previous = heads[i]

    def front(seq):
        return {"committed_seq": seq, "head_sha256": heads[seq]}

    originals = {}

    def proof(seq, value):
        specs = ((seq - 1, "source-" + str(seq), leaf_key, value, "revision"),
                 (seq, "root-" + str(seq), review, "Review steel spacers", "decision"))
        rows = []
        for idx, key, claim, quote, kind in specs:
            lead = "Étude β: "
            whole = lead + quote + " / note " + str(idx)
            originals[key] = whole
            at = len(lead.encode())
            rows.append({"seq": idx, "arrival_id": key, "claim_key": claim, "producer": who, "kind": kind,
                         "start": at, "end": at + len(quote.encode()), "quote": quote,
                         "source_sha256": h(whole.encode()), "span_sha256": h(quote.encode())})
        proof = {"schema": "orderguard.decision-memory.route/v1", "status": "RESOLVED", "authorizes_action": False,
                 "cut": {"scope": sc, **front(seq), "effective_tick": tick}, "roots": [review], "required": rows,
                 "optional": [], "optional_truncated": False}
        return {**proof, "receipt_sha256": h(raw(proof))}

    past, current = proof(4, "depth 39 mm"), proof(6, "depth 31 mm")
    current_pin, old_pin = current["receipt_sha256"], past["receipt_sha256"]
    e = freeze({"schema": "og.memory-native-tool.enrollment/v1", "scope": sc, "producer": who,
                "effective_tick": tick, "roots": [review], "query": "", "byte_budget": 4096, "optional_limit": 0,
                "publications": [front(x) for x in ((2, 4, 6, 8) if lag else (2, 4, 6))]})
    dirs = (".", "home", "producer", "producer/source", "producer/source/one", "producer/host", "view")
    writer, lock = "producer/source/one/writer.sqlite", "producer/source/one/publication.json.lock"
    locs = (*dirs, writer, lock)
    ids = {path: {"device": 7, "inode": start+i} for i, path in enumerate(locs)}
    lay = freeze({"schema": "og.memory-book-shards.layout/v1", "root_identity": ids["producer/source"],
                  "shards": [{"scope": sc, "producer": who, "shard_id": "bench", "directory": "one",
                              "directory_identity": ids["producer/source/one"], "writer_identity": ids[writer],
                              "lock_identity": ids[lock], "enrollment_sha256": e.sha256}]})
    sub = freeze({"schema": "og.memory-required-context.subscription/v1", "consumer": "fixture-reader",
                  "shard": "bench", "layout_sha256": lay.sha256, "prior_receipt_sha256": h(b"fictional C1 receipt")})
    pointer = freeze({"schema": "og.memory-native-tool.publication/v1", "enrollment_sha256": e.sha256, **front(6)})
    attest = freeze({"schema": "og.review-job-pickup.frontier/v1", "scope": sc, "shard": "bench",
                     "layout_sha256": lay.sha256, "effective_tick": tick, **front(6)})
    event_schema = "og.memory-required-context.event/v1"
    notice_id = h(raw({"schema": event_schema, "consumer": "fixture-reader", "shard": "bench",
                       "prior_receipt_sha256": h(b"fictional C1 receipt"), "scope_layout_sha256": lay.sha256,
                       "frontier": front(6)}))
    notice = {"schema": event_schema, "event_id": notice_id, "invalidated_frontier": front(6),
              "observed_effective_tick": tick, "reason": "REQUIRED_EVIDENCE_CHANGED", "delivery_state": "PENDING"}
    job_id = label + "-job"
    ids_out = {"scope": sc, "review": review, "job_id": job_id, "notice_id": notice_id}
    relation = {"job_id": job_id, "sibling_id": label + "-other", "completed_receipt_sha256": old_pin}
    pickup = freeze({"schema": "og.review-job-pickup.enrollment/v1", **ids_out, "dependency": leaf_key, "shard": "bench",
                     "layout_path": "source/layout.json", "layout_sha256": lay.sha256,
                     "subscription_path": "host/sub.json", "subscription_sha256": sub.sha256,
                     "jobs_path": "host/jobs.sqlite", "inbox_path": "host/inbox.sqlite",
                     "frontier_path": "host/c3.json", "jobs_binding_sha256": h(raw(relation)),
                     "effective_tick": tick, "pending": front(6), "completion": front(4),
                     "completed_receipt_sha256": old_pin, "evidence_receipt_sha256": current_pin})
    observation = freeze({"schema": "og.offline-operator.prep-source-observation/v1", "root": root,
                          "scope": sc, "shard": "bench", "layout_sha256": lay.sha256, "effective_tick": tick,
                          "writer_path": writer, "file_digests": files, "journal_mode_rows": [["delete"]],
                          "prefix": prefix, "retained_c3_pointer_sha256": pointer.sha256, "job_binding": relation,
                          "pending_row": [notice_id, 6, heads[6], current_pin], "notice": notice,
                          "historical_receipt": past, "current_receipt": current, "source_text": originals,
                          "stock_read": {"schema": "og.memory-native-tool.read/v1",
                                         "status": "PUBLICATION_LAG" if lag else "RESOLVED",
                                         "authorizes_action": False, "packet": None if lag else current}})
    if lag:
        status, owned, recent = "CURRENT_EVIDENCE_UNAVAILABLE", {"message": "current evidence unavailable"}, []
    else:
        status, owned, recent = "VERIFIED_PICKUP", {"current_cut": current["cut"]}, current["required"]
    own = {"status": status, "job_id": job_id, "notice_id": notice_id, "job_status": "pending",
           "authorizes_action": False, **owned}
    pickup_wire = {**own} if lag else {**own, "current_proof": current, "changed_source": recent[0],
                                     "historical_completion": {"status": "historical", "receipt": past}}
    expected_view = {"schema": "og.system-one-pickup-view/v1", **pickup_wire, **ids_out, "evidence_only": True}
    if not lag:
        expected_view["source_byte_ranges_independently_checked"] = True
    display = {"schema": "og.system-one-recipient.display/v1", **own, **ids_out, "evidence_only": True}
    if not lag:
        display["required"] = recent
    pipes = {"pickup": freeze(pickup_wire, line=True), "system_one": freeze(expected_view), "display": freeze(display)}
    receive = freeze({"schema": "og.system-one-pickup-receive.enrollment/v1", **ids_out, "producer": who,
                      "dependency": leaf_key, "wire_sha256": pipes["pickup"].sha256,
                      "historical_cut": past["cut"], "current_cut": current["cut"],
                      "historical_receipt_sha256": old_pin, "current_receipt_sha256": current_pin,
                      "source_text": {} if lag else originals})
    terminal = freeze({"schema": "og.system-one-recipient.enrollment/v1", **ids_out, "run_id": run_id,
                       "status": status, "wire_sha256": pipes["system_one"].sha256,
                       "current_cut": None if lag else current["cut"], "required": recent,
                       "source_text": {row["arrival_id"]: originals[row["arrival_id"]] for row in recent}})
    roles = {"pickup": Role("producer/pickup.json", pickup), "system_one": Role("view/receive.json", receive),
             "recipient": Role("view/recipient.json", terminal), "layout": Role("producer/source/layout.json", lay),
             "frontier": Role("producer/host/c3.json", attest), "pointer": Role("producer/source/one/publication.json", pointer),
             "memory_enrollment": Role("producer/source/one/enrollment.json", e),
             "subscription": Role("producer/host/sub.json", sub)}
    meta = lambda dev, ino, kind, checksum: [dev, ino, kind, 1410000, 740, 730, 1, checksum]
    census = {path: meta(7, ids[path]["inode"], stat.S_IFDIR | 0o700, None) for path in dirs}
    census.update({writer: meta(7, ids[writer]["inode"], stat.S_IFREG | 0o600, files["writer"]),
                   lock: meta(7, ids[lock]["inode"], stat.S_IFREG | 0o600, h(b"")),
                   "producer/host/jobs.sqlite": meta(7, start+30, stat.S_IFREG | 0o600, files["jobs"]),
                   "producer/host/inbox.sqlite": meta(7, start+31, stat.S_IFREG | 0o600, files["inbox"])})
    for i, role in enumerate(roles.values(), 40):
        census[role.path] = meta(7, start+i, stat.S_IFREG | 0o600, role.blob.sha256)
    return Case(root, loc, run_id, roles, pipes, observation, freeze(census))


def observed(item, **replacements):
    return replace(item, observed=freeze({**json.loads(item.observed.raw), **replacements}))


class InertPrep(unittest.TestCase):
    def setUp(self):
        self.h, self.l = case("healthy", False), case("lag", True)

    def test_two_canonical_v3_outputs_and_no_io(self):
        with patch("builtins.open", side_effect=AssertionError("materializer touched a file")), \
                patch("pathlib.Path.open", side_effect=AssertionError("materializer touched a path")):
            one, two = build_pair(self.h, self.l)
        for item, data, frontier in ((self.h, one, 6), (self.l, two, 8)):
            got, observation = json.loads(data), json.loads(item.observed.raw)
            self.assertEqual(got, {"schema": "og.offline-operator.single-review-plan/v3", "root": item.root,
                                  "run_id": item.run_id,
                                  **{n: [item.roles[n].path, item.roles[n].blob.sha256]
                                     for n in ("pickup", "system_one", "recipient")},
                                  "frontier_sha256": item.roles["frontier"].blob.sha256,
                                  "pointer_sha256": item.roles["pointer"].blob.sha256,
                                  "pins": {n: v.sha256 for n, v in item.wires.items()},
                                  "source": {"effective_tick": 507, "writer_seq": frontier,
                                             "writer_head": observation["prefix"][-1]["head"]},
                                  "inventory_sha256": item.census.sha256})
            self.assertEqual(data, raw(got))
            self.assertLessEqual(len(data), 32768)
        self.assertNotEqual(json.loads(one)["pointer_sha256"], json.loads(two)["pointer_sha256"])

    def test_rehashed_old_v1_plan_or_third_foreign_case_not_admitted(self):
        previous = freeze({"schema": "og.whole-handoff.plan/v1", "root": "/inert", "arms": []})
        with self.assertRaises(Refused):
            build_pair(previous, self.l)
        with self.assertRaises(TypeError):
            build_pair(self.h, self.l, self.h)

    def test_bad_role_pin_census_stability_is_not_independent_pin(self):
        value = self.h.roles["system_one"]
        changed = replace(value, blob=replace(value.blob, sha256="0" * 64))
        with self.assertRaises(Refused):
            build_pair(replace(self.h, roles={**self.h.roles, "system_one": changed}), self.l)
        census = json.loads(self.h.census.raw)
        census["."][3] += 1
        with self.assertRaises(Refused):
            build_pair(replace(self.h, census=Sealed(raw(census), self.h.census.sha256)), self.l)
        with self.assertRaises(Refused):
            build_pair(replace(self.h, census=freeze({k: r for k, r in census.items() if k != "home"})), self.l)

    def test_actual_mode_rows_and_no_wal_or_shm_in_census(self):
        for value in ([["wal"]], "delete", True, [["delete"], ["wal"]]):
            with self.subTest(journal=value), self.assertRaises(Refused):
                build_pair(self.h, observed(self.l, journal_mode_rows=value))
        for suffix in ("-wal", "-SHM"):
            census = json.loads(self.l.census.raw)
            row = census["producer/source/one/writer.sqlite"].copy()
            row[1] += 1000
            census["producer/source/one/writer.sqlite" + suffix] = row
            with self.assertRaises(Refused):
                build_pair(self.h, replace(self.l, census=freeze(census)))

    def test_lag_ancestor_pointer_stock_null_and_pending_bindings_are_distinct_checks(self):
        lag = json.loads(self.l.observed.raw)
        broken = lag["prefix"]
        broken[-1]["previous_head"] = "0" * 64
        for mutation in ({"prefix": broken}, {"retained_c3_pointer_sha256": "a" * 64},
                         {"stock_read": {**lag["stock_read"], "packet": lag["current_receipt"]}},
                         {"pending_row": [lag["notice"]["event_id"], 8, "a" * 64, "b" * 64]},
                         {"notice": {**lag["notice"], "delivery_state": "ACKNOWLEDGED"}},
                         {"effective_tick": False}, {"source_text": {}}):
            with self.subTest(field=next(iter(mutation))), self.assertRaises(Refused):
                build_pair(self.h, observed(self.l, **mutation))

    def test_case_roots_ids_and_physical_identity_do_not_alias(self):
        with self.assertRaises(Refused):
            build_pair(self.h, case("other-lag", True, base_inode=100))
        inside = self.l.root + "/outside-first-but-in-second"
        with self.assertRaises(Refused):
            build_pair(replace(self.h, plan_path=inside), self.l)
        with self.assertRaises(Refused):
            build_pair(self.h, replace(self.l, run_id=self.h.run_id))

    def test_exact_independently_reviewed_frames_exclude_lf_stripped_pickup_and_public_card(self):
        for name, bits in (("pickup", self.h.wires["pickup"].raw[:-1]),
                           ("system_one", self.h.wires["system_one"].raw + b"\n"),
                           ("display", raw({"kind": "evidence", "headline": "Pending"}))):
            with self.subTest(name=name), self.assertRaises(Refused):
                build_pair(replace(self.h, wires={**self.h.wires, name: Sealed(bits, h(bits))}), self.l)
