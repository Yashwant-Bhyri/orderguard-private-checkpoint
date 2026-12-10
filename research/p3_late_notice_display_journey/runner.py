"""Non-author late historical notice display acceptance over a real fixture."""
import argparse
import asyncio
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_required_context_journey import runner as prior
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

DISPLAY = "research.p3_late_notice_offline.display"
AUDIT = "research.p3_late_notice_display_journey.audit"
INBOX = "research.memory_required_context.cli"
SCHEMA = "og.memory-late-notice.offline-view/v1"
PIN = "og.memory-late-notice.synthetic-host/v1"
REVIEWER = "og.memory-late-notice.independent-acceptance/v1"
TICK, KEY = 83, "drawer-sort"
TENANT, PRODUCER, CONSUMER = "fictional-cabinet-bindery", "cabinet-keeper", "cabinet-inspector"
A, B = (routes.Scope(TENANT, book, "g7") for book in ("casing-a", "casing-b"))
BODIES = ("État: [23 drawers]; before: [25 drawers].",
          "État: [19 drawers]; before: [23 drawers].",
          "État: [14 drawers]; before: [19 drawers].",
          "État: [8 drawers]; before: [14 drawers].")
QUOTES = ("23 drawers", "19 drawers", "14 drawers", "8 drawers")
FOREIGN = "FOREIGN_STOCK_spun_copper"
OLD_NAME, C2_NAME = "drawer-reading-1", "drawer-reading-2"
UNAVAILABLE = {"status": "current evidence unavailable"}
need, op = prior.need, prior.operator


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def sha(raw):
    return sha256(raw).hexdigest()


def stamp(path, value):
    raw = wire(value)
    with path.open("xb") as fd:
        fd.write(raw)
    return sha(raw)


def append(db, scope, index, *, archive=False):
    quote = QUOTES[index] if scope == A else FOREIGN + "-" + str(index)
    body = BODIES[index] if scope == A else "Autre: [" + quote + "]; ledger appendix."
    raw, literal = body.encode(), quote.encode()
    start = raw.index(literal)
    stem = "drawer-reading-" if scope == A else "foreign-reading-"
    e = Event(scope, PRODUCER, stem + str(index), KEY, "source" if index == 0 else "revision", body,
              Span(start, start + len(literal), sha(literal)), target_arrival_id=None if not index else stem + str(index-1))
    with Intake(db, Enrollment(scope, PRODUCER)) as writer:
        need(writer.ingest(e).status == "APPLIED", "independent fixture source input refused")
        frontier = writer.store.capture(scope, TICK)
        basis = writer.read_current(TICK, (KEY,), "", byte_budget=4096, optional_limit=0, archive=True) if archive else None
    return {"committed_seq": frontier.committed_seq, "head_sha256": frontier.head_sha256}, basis


def notice_id(spec, current):
    payload = {"schema": inbox.EVENT, "consumer": spec["consumer"], "shard": spec["shard"],
               "prior_receipt_sha256": spec["prior_receipt_sha256"], "scope_layout_sha256": spec["layout_sha256"],
               "frontier": current}
    return sha(wire(payload))


async def prepare(work, scope):
    root = work / scope.book
    root.mkdir(mode=0o700)
    predicted = root / "forecast.sqlite"
    cuts = [append(predicted, scope, i)[0] for i in range(3)]
    books, host = root / "books", root / "attested"
    books.mkdir(mode=0o700)
    host.mkdir(mode=0o700)
    book = books / "member"
    book.mkdir(mode=0o700)
    db = book / registry.WRITER
    first, basis = append(db, scope, 0, archive=True)
    need(first == cuts[0] and basis["status"] == "RESOLVED", "initial exact archive missing")
    ep = stamp(book / registry.ENROLLMENT, {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope),
                "producer": PRODUCER, "effective_tick": TICK, "roots": [KEY], "query": "", "optional_limit": 0,
                "byte_budget": 4096, "publications": cuts})
    layout_path = books / "layout.json"
    select = ["--layout", str(layout_path)]
    layout_pin = (await op.ok(work, "prepare", [*select, "--book", f"chosen:member:{ep}"], "PREPARED",
                              write=True))["layout_sha256"]
    publishing = [*select, "--layout-sha256", layout_pin, "--shard", "chosen"]
    old_pub = await prior.published(work, publishing, cuts[0])
    spec = {"schema": inbox.SUBSCRIPTION, "consumer": CONSUMER, "shard": "chosen", "layout_sha256": layout_pin,
            "prior_receipt_sha256": basis["receipt_sha256"]}
    sub, box = host / "subscription.json", host / "inbox.sqlite"
    sub_sha = stamp(sub, spec)
    subscription = inbox.load_subscription(sub, sub_sha)
    rows = []
    for step in (1, 2):
        cut, _ = append(db, scope, step)
        need(cut == cuts[step], "unexpected new independent frontier")
        old_pub = await prior.published(work, publishing, cut, old_pub)
        status = inbox.observe(box, subscription, layout_path, TICK)  # fixture setup only
        expected = {"schema": inbox.EVENT, "event_id": notice_id(spec, cut), "reason": "REQUIRED_EVIDENCE_CHANGED",
                    "invalidated_frontier": cut, "observed_effective_tick": TICK, "delivery_state": "PENDING"}
        need(status["status"] == "INVALIDATION_QUEUED" and status["event"] == expected, "fixture notice not exact")
        rows.append(expected)
    ack = inbox.acknowledge(box, subscription, rows[-1]["event_id"])  # fixture setup only
    rows[-1] |= {"delivery_state": "ACKNOWLEDGED"}
    need(ack["status"] == "INVALIDATION_ACKNOWLEDGED" and ack["event"] == rows[-1], "fixture initial ACK not exact")
    body = {"schema": PIN, "scope": asdict(scope), "layout_sha256": layout_pin, "subscription_sha256": sub_sha,
            "consumer": CONSUMER, "shard": "chosen", "prior_receipt_sha256": basis["receipt_sha256"],
            "review": KEY, "effective_tick": TICK, "earlier_cut": cuts[1], "later_cut": cuts[2]}
    pin_path = host / "display.json"
    pin_hash = stamp(pin_path, body)
    spec_paths = {"pin": pin_path, "pin-sha256": pin_hash, "layout": layout_path, "subscription": sub, "inbox": box,
                  "tenant": scope.tenant, "book": scope.book, "generation": scope.generation, "review": KEY,
                  "notice-id": rows[0]["event_id"]}
    return {"flags": spec_paths, "body": body, "rows": rows, "sub_pin": sub_sha, "layout_pin": layout_pin,
            "db": db, "pub": book / registry.PUBLICATION, "scope": scope, "cuts": cuts, "host": host}


def file_state(root):
    filemap = {}
    for p in root.rglob("*"):
        meta = p.lstat()
        if p.is_dir():
            filemap[p] = ("directory", meta.st_dev, meta.st_ino, meta.st_mode, meta.st_mtime_ns)
        elif p.is_file():
            filemap[p] = ("file", meta.st_dev, meta.st_ino, meta.st_mode, meta.st_mtime_ns, sha(p.read_bytes()))
        else:
            raise RuntimeError("unexpected fixture inode class")
    return filemap


async def cli(work, module, argv, *, audit=False):
    async with prior.child(work, ["-m", module, *argv], write=False) as child:
        out, err = await asyncio.wait_for(child.communicate(), 15)
        need(child.returncode == 0 and out and bool(err) is audit, "isolated stock CLI failed")
    return json.loads(out), json.loads(err) if audit else None


def opts(values):
    return [p for name, value in values.items() for p in ("--" + name, str(value))]


def current_for(fixture):
    layout = registry.load_layout(fixture["flags"]["layout"], fixture["layout_pin"])
    return entrypoints.read_shard(layout, "chosen")


def oracle(f):
    returned = current_for(f)
    packet = returned["packet"]
    cut = {**f["cuts"][2], "scope": asdict(A), "effective_tick": TICK}
    need(returned["status"] == "RESOLVED" and packet["cut"] == cut and packet["roots"] == [KEY]
         and packet["optional"] == [] and len(packet["required"]) == 1, "independent stock C2 proof missing")
    body, quote = BODIES[2].encode("utf-8"), QUOTES[2].encode("utf-8")
    need(body[8:18] == quote, "frozen independently labeled byte coordinates changed")
    expected_span = {"arrival_id": C2_NAME, "claim_key": KEY, "seq": cut["committed_seq"], "producer": PRODUCER,
                     "source_sha256": sha(body), "span_sha256": sha(quote), "start": 8, "end": 18, "quote": QUOTES[2]}
    need({k: packet["required"][0][k] for k in expected_span} == expected_span and
         packet["receipt_sha256"] == sha(wire({k: v for k, v in packet.items() if k != "receipt_sha256"})),
         "current read did not match independent exact occurrence and digest")
    c1 = f["rows"][0]
    notice = {"label": "historical and pending", "id": c1["event_id"],
              "cut": {**f["cuts"][1], "effective_tick": TICK}, "historical_relative_to": f["cuts"][2],
              "authorizes_action": False}
    return notice, {"status": "verified for this read", "cut": cut, "span": expected_span,
                    "receipt_sha256": packet["receipt_sha256"]}


async def run(work):
    (work / "home").mkdir(mode=0o700)
    target, foreign = [await prepare(work, scope) for scope in (A, B)]
    notice, current = oracle(target)
    # Enroll a semantically wrong ID binding in the test fixture so the
    # actual binding path is exercised even if all CLI strings match that pin.
    forged = target["host"] / "wrong-generation.json"
    wrong_pin = stamp(forged, target["body"] | {"scope": asdict(A) | {"generation": "g8"}})
    stock_reads, displays = 0, {}
    safe_ids = {target["rows"][0]["event_id"]: "C1", target["rows"][1]["event_id"]: "C2",
                foreign["rows"][0]["event_id"]: "FOREIGN-C1", foreign["rows"][1]["event_id"]: "FOREIGN-C2"}
    need(len(safe_ids) == 4, "distinct fixture identities collided")
    absent = sha(b"independent drawer notice absent")
    need(absent not in safe_ids, "absent notice is actually present")

    async def inventory(f):
        nonlocal stock_reads
        stock_reads += 1
        flags = f["flags"]
        result, _ = await cli(work, INBOX, ["inbox", *opts({"subscription": flags["subscription"],
                                   "subscription-sha256": f["sub_pin"], "inbox": flags["inbox"]})])
        need(result["schema"] == inbox.RESULT and result["status"] == "INBOX" and
             result["events"] == f["rows"] and result["authorizes_action"] is result["authorizes_reuse"] is False,
             "separate inbox was not exactly frozen pending/acknowledged")
        return [{"id_alias": safe_ids[r["event_id"]], "seq": r["invalidated_frontier"]["committed_seq"],
                 "delivery_state": r["delivery_state"]} for r in result["events"]]

    async def separate_inventory():
        return {"selected_book": await inventory(target), "foreign_book": await inventory(foreign)}

    async def display(case, extra, desired_notice, desired_current, *, allowed=True, audit=True):
        src = target["flags"] | extra
        before = file_state(work)
        result, counts = await cli(work, AUDIT if audit else DISPLAY, opts(src), audit=audit)
        need(file_state(work) == before, f"{case}: observer changed fixture files or directory identities")
        expected = {"schema": SCHEMA, "synthetic_offline": True, "authorizes_action": False,
                    "atomic_observation": False, "notice": desired_notice, "current": desired_current}
        need(result == expected, f"{case}: independently expected notice/current fields or authority mismatched")
        raw = wire(result)
        need(not any(x.encode() in raw for x in (FOREIGN, B.book, foreign["rows"][0]["event_id"],
                    foreign["rows"][1]["event_id"], target["rows"][1]["event_id"], QUOTES[1])),
             f"{case}: disclosed foreign or alternate notice/quote")
        if audit:
            need(counts == {"fresh_reads": int(allowed), "inventory_reads": int(allowed),
                            "sqlite_connections_read_only": 2 * int(allowed)},
                 f"{case}: current/inbox sampling or socket-free read-only SQLite expectations changed")
        redact = dict(result)
        if result["notice"]:
            redact["notice"] = result["notice"] | {"id": safe_ids[result["notice"]["id"]]}
        if result["current"] == current:
            redact["current"] = result["current"] | {"receipt_sha256": "independently-verified-host-C2-receipt"}
        displays[case] = {"operator_output_with_dynamic_ids_redacted": redact, "isolated_cli_trace": counts}
        return result

    before = await separate_inventory()
    positive = await display("fresh_c2", {}, notice, current)
    need(await display("direct_cli_control", {}, notice, current, audit=False) == positive,
         "direct isolated CLI and profile wrapper differ")
    for case, extra in (("malformed_id", {"notice-id": "not-a-digest"}),
                        ("missing_id", {"notice-id": absent}),
                        ("real_foreign_id", {"notice-id": foreign["rows"][0]["event_id"]}),
                        ("acknowledged_selected", {"notice-id": target["rows"][1]["event_id"]}),
                        ("foreign_inbox", {"inbox": foreign["flags"]["inbox"]})):
        await display(case, extra, None, current)
    for case, extra in (("wrong_tenant", {"tenant": "unbound-cabinet"}),
                        ("wrong_book", {"book": B.book}), ("wrong_review", {"review": "drawer-assemble"}),
                        ("wrong_generation", {"generation": "g8"}),
                        ("wrong_generation_pinned", {"pin": forged, "pin-sha256": wrong_pin, "generation": "g8"}),
                        ("foreign_layout", {"layout": foreign["flags"]["layout"]})):
        await display(case, extra, None, UNAVAILABLE, allowed=False)
    after_c2 = await separate_inventory()
    need(after_c2 == before, "inbox state changed during C2 display")

    pointer = target["pub"].read_bytes()
    c3, _ = append(target["db"], A, 3)
    need(c3["committed_seq"] == target["cuts"][2]["committed_seq"] + 1
         and target["pub"].read_bytes() == pointer, "did not create actual C3 lag outside observation")
    lag = current_for(target)
    need(lag["status"] == "PUBLICATION_LAG" and lag["packet"] is None, "stock C3-lag control has current proof")
    await display("publication_lag", {}, notice, UNAVAILABLE)
    after_lag = await separate_inventory()
    need(after_lag == before, "inbox state changed during unavailable display")
    return {"schema": REVIEWER, "fixture_independent": True, "actual_display_invocations": len(displays),
            "standalone_operator_output": displays, "separate_stock_inventories": {"before": before,
                        "after_fresh": after_c2, "after_lag": after_lag}, "stock_inventory_invocations": stock_reads,
            "independent_stock_source_controls": ["RESOLVED", "PUBLICATION_LAG"],
            "same_scope_exact_c2_span_verified": True, "all_observer_storage_bytes_and_identities_unchanged": True,
            "observer_ack_record_publish_retry_offer_write": False, "authorizes_action": False,
            "atomic_observation": False, "synthetic_offline": True}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-late-notice-independent-") as root:
        result = asyncio.run(run(Path(root).resolve()))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
