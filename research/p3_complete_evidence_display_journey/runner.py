"""Independent bindery replay of the pinned author two-span display CLI."""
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
from ..memory_required_context_journey import runner as stock
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

CLI = "research.p3_complete_evidence_offline.display"
AUDIT = "research.p3_complete_evidence_display_journey.audit"
INBOX = "research.memory_required_context.cli"
SCHEMA = "og.memory-complete-evidence.offline-view/v1"
PIN = "og.memory-complete-evidence.synthetic-host/v1"
OBS = "og.memory-complete-evidence.independent-review/v1"
A, B = (routes.Scope("fictional-bindery", name, "g3") for name in ("blue-table", "side-table"))
TICK, OWNER, CONSUMER = 107, "fictional-bindery-steward", "fictional-assembly-operator"
ROOT, LEAF, DECOY, ANCHOR = "alignment-review", "primary-shim-measure", "practice-shim", "drying-worksheet"
ROOT_TEXT = "Åudit: [set tray layout B]; note [layout A]."
LEAF_TEXT = "État: [left shim 4 mm]; spare [4 mm]."
ROOT_QUOTE, LEAF_QUOTE = "set tray layout B", "left shim 4 mm"
OTHER = "FOREIGN SIDE TABLE folio"
ROOT_ID, LEAF_ID, DECOY_ID = "root-layout-b", "leaf-measure-current", "optional-practice-note"
UNAVAILABLE = {"status": "current evidence unavailable"}
need, op = stock.need, stock.operator


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def stamp(path, value):
    raw = wire(value)
    with path.open("xb") as fd:
        fd.write(raw)
    return sha(raw)


def make_event(scope, ident, key, kind, body, snippet, *, target=None, requires=()):
    encoded, literal = body.encode(), snippet.encode()
    start = encoded.index(literal)
    return Event(scope, OWNER, ident, key, kind, body, Span(start, start + len(literal), sha(literal)),
                 requires=requires, target_arrival_id=target)


def stage(db, scope, step, *, suppress_leaf=False, archive=False):
    foreign = scope == B
    root, leaf = ((OTHER + " root", OTHER + " left measurement") if foreign else (ROOT_QUOTE, LEAF_QUOTE))
    def emit(ident, key, kind, body, snippet, **spec):
        e = make_event(scope, ident, key, kind, body, snippet, **spec)
        need(writer.ingest(e).status == "APPLIED", "independent synthetic append refused")

    with Intake(db, Enrollment(scope, OWNER)) as writer:
        if step == 0:
            emit("leaf-measure-old", LEAF, "source", "Early shim: 6 mm.", "6 mm")
            emit("root-layout-old", ROOT, "decision", "Hold tray layout A.", "Hold tray layout A",
                 requires=("leaf-measure-old",))
            emit(DECOY_ID, DECOY, "source", "Maquette: [" + leaf + "]; unrelated practice only.", leaf)
            emit("visual-anchor", ANCHOR, "source", "Binding cover dry.", "Binding cover dry")
        elif step == 1:
            emit(LEAF_ID, LEAF, "revision", LEAF_TEXT if not foreign else "Elsewhere: [" + leaf + "].", leaf,
                 target="leaf-measure-old")
        elif step == 2:
            emit(ROOT_ID, ROOT, "decision", ROOT_TEXT if not foreign else "Elsewhere: [" + root + "].", root,
                 target="root-layout-old", requires=(LEAF_ID,))
            if suppress_leaf:
                emit("withdraw-calibration", LEAF, "withdrawal", "Alignment measurement withdrawn.",
                     "withdrawn", target=LEAF_ID)
        elif step == 3:
            emit("root-layout-future", ROOT, "decision", "Åudit: [set tray layout C].", "set tray layout C",
                 target=ROOT_ID, requires=(LEAF_ID,))
        else:
            raise ValueError("invalid fixture stage")
        cut = writer.store.capture(scope, TICK)
        original = writer.read_current(TICK, (ROOT,), "", byte_budget=4096, optional_limit=0,
                                       archive=True) if archive else None
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}, original


def notice_id(spec, current):
    return sha(wire({"schema": inbox.EVENT, "consumer": spec["consumer"], "shard": spec["shard"],
                     "prior_receipt_sha256": spec["prior_receipt_sha256"], "scope_layout_sha256": spec["layout_sha256"],
                     "frontier": current}))


async def prepare(work, label, scope, *, suppress_leaf=False):
    root = work / label
    root.mkdir(mode=0o700)
    predicted = root / "forecast.sqlite"
    cuts = [stage(predicted, scope, i, suppress_leaf=suppress_leaf)[0] for i in range(3)]
    books, host = root / "books", root / "host"
    books.mkdir(mode=0o700)
    host.mkdir(mode=0o700)
    member = books / "member"
    member.mkdir(mode=0o700)
    db = member / registry.WRITER
    first, archived = stage(db, scope, 0, archive=True)
    need(first == cuts[0] and archived["status"] == "RESOLVED" and
         [item["claim_key"] for item in archived["required"]] == [LEAF, ROOT] and not archived["optional"],
         "independent C0 archive lacks exact two-item required closure")
    ep = stamp(member / registry.ENROLLMENT, {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope),
                "producer": OWNER, "effective_tick": TICK, "roots": [ROOT], "query": "", "optional_limit": 0,
                "byte_budget": 4096, "publications": cuts})
    layout = books / "layout.json"
    selected = ["--layout", str(layout)]
    prep = await op.ok(work, "prepare", [*selected, "--book", f"bindery:member:{ep}"], "PREPARED", write=True)
    lp = prep["layout_sha256"]
    publishing = [*selected, "--layout-sha256", lp, "--shard", "bindery"]
    predecessor = await stock.published(work, publishing, cuts[0])
    specification = {"schema": inbox.SUBSCRIPTION, "consumer": CONSUMER, "shard": "bindery", "layout_sha256": lp,
                     "prior_receipt_sha256": archived["receipt_sha256"]}
    sub, bank = host / "subscription.json", host / "inbox.sqlite"
    sub_pin = stamp(sub, specification)
    subscription = inbox.load_subscription(sub, sub_pin)
    expected = []
    for step in (1, 2):
        cut, _ = stage(db, scope, step, suppress_leaf=suppress_leaf)
        need(cut == cuts[step], "source mutation did not match planned cut")
        predecessor = await stock.published(work, publishing, cut, predecessor)
        outcome = inbox.observe(bank, subscription, layout, TICK)  # fixture setup
        reason = ("SUPERSEDED_REQUIRED_DEPENDENCY" if step == 1 else
                  "WITHDRAWN_REQUIRED_CLAIM" if suppress_leaf else "REQUIRED_EVIDENCE_CHANGED")
        row = {"schema": inbox.EVENT, "event_id": notice_id(specification, cut), "reason": reason,
               "invalidated_frontier": cut, "observed_effective_tick": TICK, "delivery_state": "PENDING"}
        need(outcome["status"] == "INVALIDATION_QUEUED" and outcome["event"] == row, "unexpected exact notice fixture")
        expected.append(row)
    ack = inbox.acknowledge(bank, subscription, expected[1]["event_id"])  # setup, not observer
    expected[1] |= {"delivery_state": "ACKNOWLEDGED"}
    need(ack["status"] == "INVALIDATION_ACKNOWLEDGED" and ack["event"] == expected[1], "setup ACK was not exact")
    host_doc = {"schema": PIN, "scope": asdict(scope), "layout_sha256": lp, "subscription_sha256": sub_pin,
                "consumer": CONSUMER, "shard": "bindery", "prior_receipt_sha256": archived["receipt_sha256"],
                "review": ROOT, "required_dependency": LEAF, "effective_tick": TICK,
                "earlier_cut": cuts[1], "later_cut": cuts[2]}
    hp = host / "review-pin.json"
    cli = {"pin": hp, "pin-sha256": stamp(hp, host_doc), "layout": layout, "subscription": sub, "inbox": bank,
           "tenant": scope.tenant, "book": scope.book, "generation": scope.generation, "review": ROOT,
           "notice-id": expected[0]["event_id"]}
    return {"opts": cli, "rows": expected, "cuts": cuts, "scope": scope, "db": db,
            "publication": member / registry.PUBLICATION, "layout_pin": lp, "sub_pin": sub_pin,
            "host": host, "host_doc": host_doc}


def read_current(f):
    layout = registry.load_layout(f["opts"]["layout"], f["layout_pin"])
    return entrypoints.read_shard(layout, "bindery")


def read_snapshot(f):
    return routes.Cut(f["scope"], f["cuts"][2]["committed_seq"], TICK, f["cuts"][2]["head_sha256"])


def evidence_bytes(key, role, ident, seq, body, quote, start, end):
    whole, span = body.encode(), quote.encode()
    need(whole[start:end] == span, "frozen source byte interval does not match")
    return {"role": role, "claim_key": key, "arrival_id": ident, "producer": OWNER, "seq": seq,
            "source_sha256": sha(whole), "span_sha256": sha(span), "start": start, "end": end, "quote": quote}


def expected_current(f):
    complete = read_current(f)
    got = complete["packet"]
    expected = [evidence_bytes(LEAF, "required dependency", LEAF_ID, f["cuts"][1]["committed_seq"],
                               LEAF_TEXT, LEAF_QUOTE, 8, 22),
                evidence_bytes(ROOT, "root", ROOT_ID, f["cuts"][2]["committed_seq"],
                               ROOT_TEXT, ROOT_QUOTE, 9, 26)]
    need(complete["status"] == "RESOLVED" and got["cut"] == asdict(read_snapshot(f)) and got["roots"] == [ROOT]
         and got["optional"] == [] and len(got["required"]) == 2, "stock C2 does not have complete required proof")
    for actual, oracle in zip(got["required"], expected, strict=True):
        need({k: actual[k] for k in oracle if k != "role"} == {k: v for k, v in oracle.items() if k != "role"},
             "separately derived C2 span did not match stock")
    witness = sha(wire({k: v for k, v in got.items() if k != "receipt_sha256"}))
    need(witness == got["receipt_sha256"], "actual independent stock C2 proof digest mismatch")
    return {"status": "verified for this read", "cut": got["cut"], "receipt_sha256": witness, "spans": expected}


def absence_witness(f):
    expected = read_snapshot(f)
    got = read_current(f)
    need(got["status"] == "REQUIRED_UNAVAILABLE" and got["packet"]["cut"] == asdict(expected)
         and got["packet"]["reason"] == "WITHDRAWN_REQUIRED_CLAIM"
         and got["packet"]["required"] == got["packet"]["optional"] == [],
         "aligned unavailable source control is not the intended missing required occurrence")
    with native.ReadOnlyStore(f["db"]) as store, store._transaction():
        heads = store._heads(store._prefix(expected), TICK)
        root, = heads[ROOT]
        removed, = heads[LEAF]
        raw = store._evidence(root)
        want = evidence_bytes(ROOT, "root", ROOT_ID, f["cuts"][2]["committed_seq"] - 1,
                              ROOT_TEXT, ROOT_QUOTE, 9, 26)
        need({k: raw[k] for k in want if k != "role"} == {k: v for k, v in want.items() if k != "role"}
             and json.loads(root["deps"]) == [f["cuts"][1]["committed_seq"]]
             and removed["arrival_id"] == "withdraw-calibration"
             and removed["supersedes"] == f["cuts"][1]["committed_seq"],
             "intact root and independently withdrawn required leaf not witnessed")
        unrelated = store._route(routes.Request(expected, (ANCHOR,), LEAF_QUOTE, 4096, 1))
    need(unrelated["status"] == "RESOLVED" and len(unrelated["optional"]) == 1
         and unrelated["optional"][0]["arrival_id"] == DECOY_ID and unrelated["optional"][0]["claim_key"] == DECOY
         and unrelated["optional"][0]["quote"] == LEAF_QUOTE,
         "lookalike was not independently available as optional in the same cut")
    return {"aligned_stock_proof": "REQUIRED_UNAVAILABLE", "reason": "WITHDRAWN_REQUIRED_CLAIM",
            "active_root_exact": True, "active_root_still_depends_on_withdrawn_occurrence": True,
            "optional_lookalike_independently_retrieved_at_same_cut": True}


def state(path):
    result = {}
    for p in [path, *path.rglob("*")]:
        s = p.lstat()
        extra = sha(p.read_bytes()) if p.is_file() else "directory" if p.is_dir() else None
        need(extra is not None, "unexpected fixture path type")
        result[p] = (s.st_dev, s.st_ino, s.st_mode, s.st_mtime_ns, extra)
    return result


def flags(d):
    return [part for k, v in d.items() for part in ("--" + k, str(v))]


async def cli(work, module, args, *, audit=False):
    async with stock.child(work, ["-m", module, *args], write=False) as child:
        out, err = await asyncio.wait_for(child.communicate(), 15)
        need(child.returncode == 0 and out and bool(err) is audit, "stock-isolated observer subprocess failed")
    return json.loads(out), json.loads(err) if audit else None


def notice(f):
    old = f["rows"][0]
    return {"label": "historical and pending", "id": old["event_id"],
            "cut": {**f["cuts"][1], "effective_tick": TICK}, "historical_relative_to": f["cuts"][2],
            "authorizes_action": False}


async def run(work):
    (work / "home").mkdir(mode=0o700)
    full = await prepare(work, "complete", A)
    partial = await prepare(work, "required-withdrawn", A, suppress_leaf=True)
    foreign = await prepare(work, "foreign", B)
    groups = (("complete", full), ("required-withdrawn", partial), ("foreign", foreign))
    aliases = {r["event_id"]: f"{label}-C{i + 1}" for label, f in groups for i, r in enumerate(f["rows"])}
    need(len(aliases) == 6, "fixture notices are not independently distinct")
    current = expected_current(full)
    gap = absence_witness(partial)
    read_count, outputs = 0, {}

    async def inventory():
        nonlocal read_count
        out = {}
        for label, f in groups:
            v = {k: f["opts"][k] for k in ("subscription", "inbox")} | {"subscription-sha256": f["sub_pin"]}
            result, _ = await cli(work, INBOX, ["inbox", *flags(v)])
            read_count += 1
            need(result["schema"] == inbox.RESULT and result["status"] == "INBOX" and
                 result["events"] == f["rows"] and result["authorizes_action"] is result["authorizes_reuse"] is False,
                 "separate exact inbox states changed")
            out[label] = [r | {"event_id": aliases[r["event_id"]]} for r in result["events"]]
        return out

    async def display(label, f, old, new, extra=None, *, allowed=True, audit=True):
        pre = state(work)
        got, trace = await cli(work, AUDIT if audit else CLI, flags(f["opts"] | (extra or {})), audit=audit)
        need(state(work) == pre, label + ": display modified durable fixture")
        expected = {"schema": SCHEMA, "synthetic_offline": True, "authorizes_action": False,
                    "atomic_observation": False, "notice": old, "current": new}
        need(got == expected and not any(s.encode() in wire(got) for s in (OTHER, B.book, *[r["event_id"]
                       for r in foreign["rows"]], "layout A", DECOY_ID)),
             label + ": scope, exact operator output, or two spans/fail-withhold mismatch")
        if audit:
            need(trace == {"fresh_reads": int(allowed), "inventory_reads": int(allowed),
                           "sqlite_connections_read_only": 2 * int(allowed)}, label + ": incorrect fresh reads")
        scrubbed = dict(got)
        if old:
            scrubbed["notice"] = old | {"id": aliases[old["id"]]}
        if new != UNAVAILABLE:
            scrubbed["current"] = new | {"receipt_sha256": "exact-independent-c2-receipt"}
        outputs[label] = {"operator_output_aliasing_dynamic_ids_after_check": scrubbed, "audited_counts": trace}
        return got

    before = await inventory()
    positive = await display("exact_two_required_spans", full, notice(full), current)
    need(await display("matching_direct_cli", full, notice(full), current, audit=False) == positive,
         "audited invocation and direct CLI differ")
    await display("required_leaf_withdrawn_and_optional_lookalike", partial, notice(partial), UNAVAILABLE)
    await display("real_foreign_id", full, None, current, {"notice-id": foreign["rows"][0]["event_id"]})
    await display("wrong_generation", full, None, UNAVAILABLE, {"generation": "g4"}, allowed=False)
    await display("wrong_review", full, None, UNAVAILABLE, {"review": "unrelated-review"}, allowed=False)
    await display("wrong_scope", full, None, UNAVAILABLE, {"book": B.book}, allowed=False)
    fake = full["host"] / "wrong-leaf.json"
    fake_pin = stamp(fake, full["host_doc"] | {"required_dependency": DECOY})
    await display("mismatched_independently_pinned_leaf", full, notice(full), UNAVAILABLE,
                  {"pin": fake, "pin-sha256": fake_pin})
    after_scoped = await inventory()
    need(after_scoped == before, "separate inventory changed after root/span and scope controls")

    old_pointer = full["publication"].read_bytes()
    committed, _ = stage(full["db"], A, 3)
    need(committed["committed_seq"] == full["cuts"][2]["committed_seq"] + 1
         and full["publication"].read_bytes() == old_pointer, "fixture has not entered genuine publication lag")
    lag = read_current(full)
    need(lag["status"] == "PUBLICATION_LAG" and lag["packet"] is None, "current stock lag control did not withhold")
    await display("fresh_call_at_publication_lag", full, notice(full), UNAVAILABLE)
    after_lag = await inventory()
    need(after_lag == before, "separate inventory changed in unavailable phase")

    return {"schema": OBS, "result": "PASS", "synthetic_offline": True, "authorizes_action": False,
            "atomic_observation": False, "actual_display_invocations": len(outputs),
            "stock_inventory_invocations_separate_from_display": read_count, "standalone_operator_output": outputs,
            "exact_inventories_separately_verified": {"before": before, "after_scoped": after_scoped, "after_lag": after_lag},
            "observer_byte_file_and_directory_identity_unchanged": True, "no_observer_writes_or_transports": True,
            "aligned_negative_stock_witness": gap, "newer_unpublished_control": "PUBLICATION_LAG",
            "root_only_rehashed_input_at_this_display": "NOT_EXERCISED_NO_PERMITTED_PACKET_INPUT_SEAM"}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-bindery-complete-display-") as root:
        result = asyncio.run(run(Path(root).resolve()))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
