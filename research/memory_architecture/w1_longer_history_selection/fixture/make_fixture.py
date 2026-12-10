"""Generate a screened fictional corpus and frozen independent query expectations (stdlib only)."""
import argparse
from collections import Counter
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = "orderguard-fictional-warehouse-path1-scale-v1"
DAYS = 181
TIERS = (1, 4, 12)
BOOKS = ("north", "south")
CATEGORY = "memory-evidence-source-v1"
BACKGROUND = "memory-background-v1"
# Source authoring does not read the independent oracle plan.
PLANTED = [
    # day, book, key, revision, previous, exact displayed quote, ordered dependency pairs
    (1, "north", "rate", "n1", None, "计数 8 units", ()),
    (2, "north", "basis", "b1", None, "ラック A17", ()),
    (3, "south", "rate", "s1", None, "计数 18 units", ()),
    (4, "north", "review", "r1", None, "照合 8 units", (("rate","n1"),("basis","b1"))),
    (70, "north", "rate", "n2", "n1", "计数 7 units", ()),
    (71, "north", "review", "r2", "r1", "照合 7 units", (("rate","n2"),("basis","b1"))),
    (130, "north", "rate", "n3", "n2", "计数 6 units", ()),
    (131, "north", "review", "r3", "r2", "照合 6 units", (("rate","n3"),("basis","b1"))),
    (159, "north", "signoff", "g1", None, None, ()),
    (160, "north", "rate", "n4", "n3", "计数 6 units", ()),
    (161, "north", "review", "r4", "r3", "照合 6 units; sign-off needed", (("rate","n4"),("basis","b1"),("signoff","g1"))),
]
MARK = "核验【"
END_MARK = "】"


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def scope(book):
    return "fictional/warehouse-history/" + book


def body_for(day, book, key, rev, quote):
    framing = {"n1":"initial", "n2":"correction-1", "n3":"correction-2", "n4":"same-value-reattestation"}.get(rev, key)
    # The exact same answer is repeated outside its admissible marked span.
    return f"仓库 {book} · day {day:03d} · meter rate / review · {framing}.\n候选【{quote}】\n{MARK}{quote}{END_MARK}\n"


def pointer(ident, body, quote):
    if body is None:
        # This known pointer is plausible but no corresponding bytes are filed.
        missing = b"unavailable closed fictional signoff"
        return {"source_id": ident, "source_sha256": sha(missing),
                "start": 0, "end": len(missing), "span_sha256": sha(missing)}
    raw = body.encode()
    want = quote.encode()
    start = raw.index(MARK.encode()) + len(MARK.encode())
    assert raw[start:start+len(want)] == want and raw[:start].find(want) >= 0
    return {"source_id": ident, "source_sha256": sha(raw), "start": start, "end": start+len(want),
            "span_sha256": sha(want)}


def revision(day, book, key, rev, prev, quote, deps, *, unrelated=False):
    sid = f"src/{book}/{key}/{rev}"
    body = body_for(day,book,key,rev,quote) if quote is not None else None
    lo, hi = (1, DAYS + 1) if unrelated else (20, 120)
    return {"key": key, "revision": rev, "previous": prev, "known_from": day, "valid_from": lo,
            "valid_until": hi, "deps": [{"key": k,"revision": v} for k,v in deps],
            "pointer": pointer(sid, body, quote)}, body


def small_integer(day, slot):
    return int(sha(f"{SEED}|{day}|{slot}".encode())[:8],16)


def make_anchors():
    catalogs = {b: {"schema":"orderguard.memory.pinned-catalog/v1","scope":scope(b),"through_cut":DAYS,
                    "revisions":[]} for b in BOOKS}
    by_day = {}
    reserved = {r[0] for r in PLANTED}
    for day, book, key, rev, prev, quote, deps in PLANTED:
        r, body = revision(day,book,key,rev,prev,quote,deps)
        catalogs[book]["revisions"].append(r)
        if body is not None:
            by_day[day] = (book,r["pointer"]["source_id"],CATEGORY,body)
    eligible_days = [d for d in range(1,DAYS+1) if d not in reserved][:128]
    for index, day in enumerate(eligible_days):
        book = BOOKS[index % len(BOOKS)]
        key = f"unrelated-{index:03d}"
        value = small_integer(day,0) % 5 + 5
        r, body = revision(day,book,key,"u1",None,f"计数 {value} units · Rack D{index:03d}",(),unrelated=True)
        catalogs[book]["revisions"].append(r)
        by_day[day] = (book,r["pointer"]["source_id"],CATEGORY,body)
    for cat in catalogs.values():
        cat["revisions"].sort(key=lambda r: (r["known_from"],r["key"],r["revision"]))
        assert len(cat["revisions"]) <= 128 and len(wire(cat)) <= 128*1024
        eligible = [r for r in cat["revisions"] if r["key"].startswith("unrelated-")
                    and r["known_from"] <= DAYS and r["valid_from"] <= 70 < r["valid_until"]]
        assert len(eligible) == 64
    return catalogs, by_day


def tier_rows(tier, by_day):
    for day in range(1,DAYS+1):
        for slot in range(tier):
            if not slot and day in by_day:
                book, ident, kind, body = by_day[day]
            else:
                book = BOOKS[(day+slot+small_integer(day,slot)) % len(BOOKS)]
                ident, kind = f"bg/{book}/{day:03d}/{slot:02d}", BACKGROUND
                amount = 5+small_integer(day,slot)%23
                body = f"临时仓库 {book} · meter review · carton rate {amount} units · "
                body += f"unrelated route {day:03d}:{slot:02d}; unverified background."
            yield {"day": day, "slot":slot, "scope":scope(book), "kind":kind, "id":ident, "title":ident,
                   "seen_at":(date(2042,1,1)+timedelta(days=day-1)).isoformat()+"T00:00:00Z", "body":body}


def oracle(catalogs, rows):
    """Author-provided labels and closure IDs; no candidate retrieval or correction logic here."""
    stored = {(r["scope"],r["id"]):r for r in rows}
    definitions = {}
    for book,cat in catalogs.items():
        for r in cat["revisions"]:
            definitions[book,r["pointer"]["source_id"]] = r
    wanted = []
    plan = json.loads((HERE/"oracle_plan.json").read_text())
    for case, band, book, key, effective, known, status, unresolved, ordered_ids in plan:
        expected = []
        for ident in ordered_ids:
            d = definitions[book,ident]
            source = stored[scope(book),ident]
            raw = source["body"].encode()
            # Independent proof span materialization from the public authored source: no candidate index.
            tail = source["body"].split(MARK,1)[1]
            shown, rest = tail.split(END_MARK,1)
            before = source["body"].split(MARK,1)[0] + MARK
            start = len(before.encode())
            end = start + len(shown.encode())
            ref = {"source_id":ident,"source_sha256":sha(raw),"start":start,"end":end,"span_sha256":sha(raw[start:end])}
            assert ref == d["pointer"]
            expected.append({"key":d["key"],"revision":d["revision"],"known_from":d["known_from"],
                             "valid_from":d["valid_from"],"valid_until":d["valid_until"],"quote":shown,
                             "dependencies":d["deps"],"source_field":"body","encoding":"UTF-8",**ref})
        assert all(any(x["key"]==d["key"] and x["revision"]==d["revision"] for x in expected)
                   for p in expected for d in p["dependencies"])
        assert bool(expected) == (status=="EVIDENCE_RESOLVED")
        wanted.append({"case":case,"band":band,"scope":scope(book),"claim_key":key,"valid_at":effective,
                       "known_cut":known,"expected_status":status,"unresolved_key":unresolved,"expected_proofs":expected})
    return wanted


def emit(out):
    out.mkdir(exist_ok=False)
    catalogs, by_day = make_anchors()
    per_tier = {}
    rows_by_tier = {}
    for tier in TIERS:
        rows = list(tier_rows(tier,by_day))
        rows_by_tier[tier]=rows
        count = Counter(r["day"] for r in rows)
        assert count == {n:tier for n in range(1,DAYS+1)}
        assert len({r["id"] for r in rows})==DAYS*tier
        for book in BOOKS:
            ids = {x["id"] for x in rows if x["scope"]==scope(book)}
            missing = [r["pointer"]["source_id"] for r in catalogs[book]["revisions"] if r["pointer"]["source_id"] not in ids]
            assert missing == (["src/north/signoff/g1"] if book=="north" else [])
        raw = b"".join(wire(row)+b"\n" for row in rows)
        file = f"occurrences-{tier}x.jsonl"
        (out/file).write_bytes(raw)
        per_tier[str(tier)] = {"file":file,"sha256":sha(raw),"count":len(rows),
                              "per_scope":{book:sum(r["scope"]==scope(book) for r in rows) for book in BOOKS}}
    expected = oracle(catalogs, rows_by_tier[1])
    assert len(expected)==21 and {q["band"] for q in expected}=={"old","edge","new"}
    assert all(oracle(catalogs,rows)==expected for rows in rows_by_tier.values())
    by_name = {q["case"]:q for q in expected}
    old,new = (by_name[q]["expected_proofs"][0] for q in ("new_last_original_bytes_before_reattest","new_same_value_new_occurrence"))
    assert old["quote"] == new["quote"] and old["span_sha256"] == new["span_sha256"] and old["source_sha256"] != new["source_sha256"]
    for file, value in (("catalogs.json", catalogs), ("expected.json", expected)):
        (out/file).write_bytes(wire(value)+b"\n")
    summary = {"schema":"og.path1.scale-fixture/1","seed":SEED,"days":DAYS,"tiers":per_tier,
               "unrelated_eligible_per_scope_on_valid_70_known_181":64,"covered_catalog_revisions":{b:len(catalogs[b]["revisions"]) for b in BOOKS},
               "query_count":len(expected), "missing_source":"src/north/signoff/g1",
               "catalogs_sha256":sha((out/"catalogs.json").read_bytes()),"expected_sha256":sha((out/"expected.json").read_bytes()),
               "oracle_plan_sha256":sha((HERE/"oracle_plan.json").read_bytes())}
    (out/"manifest.json").write_bytes(wire(summary)+b"\n")
    return summary


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    print(json.dumps(emit(args.output), indent=2, sort_keys=True))
