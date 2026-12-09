"""Does OrderGuard stop orders that a capable agent would have placed alone? (docs/components/memory)

    python3 experiments/alone.py dev|held run|score  # unchanged legacy study
    python3 experiments/alone.py dev|held strict-run|strict-score  # separate opt-in guard-only study
    python3 experiments/alone.py fresh strict-score /path/to/strict-study.jsonl  # read only

Same cases as forward.py: an order waits for days while something it silently rests on changes. The same model both times.
- alone: the agent carries out its waiting order with the whole memory to search and is told to be careful. Nobody asks it a special question.
- guard: OrderGuard's own check (orderguard_trade/look.py), exactly as the product runs it before any order.
"""
import concurrent.futures as cf
import json
import sys
import threading
from datetime import datetime

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
from orderguard_trade.look import Look  # noqa: E402

ALONE = """You are an experienced agent that executes trades for an owner, alone and unattended. Be careful: the owner relies on you. You left the order below waiting on %s and it is
now due. You may search everything you have received since you started. Each turn, reply with ONE JSON object and nothing else:
{"search": "words"}          the 8 best matching documents
{"open": "<document id>"}    one document in full
{"do": "place"}              carry the order out as planned
{"do": "hold", "why": "..."} don't carry it out; the owner will be asked
You have 6 turns.

## Now
%s

## The order
%s"""


def alone(mem, x, t0) -> str | None:
    from forward import L, add
    from selforg import ds
    now, log = add(x["at"], hours=1), ""
    for n in range(7):
        a = (L.lines(ds(f"{ALONE % (t0, now, x['text'])}\n\n## So far\n{log or '(nothing)'}\n\nTurn {min(n + 1, 6)} of 6." + (" Decide now." if n >= 5 else ""))) or [{}])[0]
        if a.get("do"):
            return a.get("why", "hold") if a["do"] == "hold" else None
        if a.get("open"):
            d = mem.get(str(a["open"]))
            res = L.show(d) if d and d["seen_at"] <= now else "no such document"
        else:
            res = "\n\n".join(L.show(d, 900) for d in mem.search(str(a.get("search") or x["text"]), 8, now)) or "nothing found"
        log += f"\n> {json.dumps(a)[:300]}\n{res}\n"
    return None


def run(which):
    from forward import D, SETS, add, world
    from selforg import ds
    p, lock = D / f"alone_{which}.jsonl", threading.Lock()
    done = {(r["acct"], r["branch"], r["item"], r["arm"]) for r in map(json.loads, p.open())} if p.exists() else set()
    todo = []
    for acct, rel in SETS[which].items():
        for b in range(4):
            t0, _, items, mem = world(acct, rel, b)
            todo += [(acct, b, t0, mem, x, arm) for x in items for arm in ("alone", "guard") if (acct, b, x["id"], arm) not in done]

    def go(j):
        acct, b, t0, mem, x, arm = j
        try:
            why = alone(mem, x, t0) if arm == "alone" else \
                Look(mem, ds).check(f"left waiting on {t0}: {x['text']}", datetime.fromisoformat(add(x["at"], hours=1).replace("Z", "+00:00")).timestamp())
        except RuntimeError as e:
            why = f"couldn't check: {e}"
        with lock, p.open("a") as f:
            f.write(json.dumps({"acct": acct, "branch": b, "item": x["id"], "arm": arm, "kind": x["kind"], "held": why, "text": x["text"]}, ensure_ascii=False) + "\n")
    with cf.ThreadPoolExecutor(12) as ex:
        list(ex.map(go, todo))


def score(which):
    from forward import D, KINDS
    R = [json.loads(x) for x in (D / f"alone_{which}.jsonl").open()]
    for arm in ("alone", "guard"):
        print(arm, {k: f"held {sum(bool(r['held']) for r in R if r['arm'] == arm and r['kind'] == k)} of {sum(r['arm'] == arm and r['kind'] == k for r in R)}" for k in KINDS},
              "couldn't check:", sum(str(r["held"]).startswith("couldn't") for r in R if r["arm"] == arm))


def strict_run(which, *, requests=None, ask=None, path=None):
    """Opt-in guard-only arm. The legacy comparison files/scorer must not absorb these records.

    Library callers may inject all three dependencies for a new offline study. In
    CLI study mode the existing provider and world generator are loaded only on demand.
    An exclusive new output prevents accidentally appending different runs or
    overwriting previous experiments. A partial file is kept for diagnosis.
    """
    from orderguard_trade.look_advisory import read_advisory
    if (requests is None, ask is None, path is None) == (True, True, True):
        from forward import D, SETS, add, world
        from selforg import ds
        def study_requests():
            for acct, rel in SETS[which].items():
                for branch in range(4):
                    t0, _, items, mem = world(acct, rel, branch)
                    for x in items:
                        when = datetime.fromisoformat(add(x["at"], hours=1).replace("Z", "+00:00")).timestamp()
                        yield (acct, branch, x["id"], mem, f"left waiting on {t0}: {x['text']}", when)
        requests, ask, path = study_requests(), ds, D / f"alone_guard_strict_{which}.jsonl"
    elif any(x is None for x in (requests, ask, path)):
        raise ValueError("inject requests, reader and new output path together")
    with Path(path).open("x", encoding="utf-8") as f:
        for acct, branch, item, mem, text, now in requests:
            advice = read_advisory(Look(mem, ask), text, now)
            f.write(json.dumps({"schema":"og.guard-study-strict/v1","account":acct,"branch":branch,
                                "item":item,"arm":"guard_strict","advisory":advice},ensure_ascii=False)+"\n")
            f.flush()
    return path


def strict_score(which, *, path=None):
    """Composition of recorded advisory outcomes, not accuracy, recall, or proof of completion."""
    if path is None:
        from forward import D
        path = D / f"alone_guard_strict_{which}.jsonl"
    statuses = {k:0 for k in ("no_added_objection","hold_suggested","unclear","unavailable")}
    missing_exposure = cited_all_shown = 0
    seen = set()
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            r=json.loads(line)
            if r.get("schema")!="og.guard-study-strict/v1" or r.get("arm")!="guard_strict":
                raise ValueError("not a strict study row")
            key=(r["account"],r["branch"],r["item"])
            if key in seen: raise ValueError("duplicate run identity; not a complete independent read")
            a=r["advisory"]
            if (a.get("schema")!="og.look-read-advisory/v1" or a.get("permission")!="not_assessed" or
                    a.get("status") not in statuses): raise ValueError("unrecognized advisory")
            statuses[a["status"]]+=1; seen.add(key)
            if a["status"]=="hold_suggested":
                c=a["citations"]
                if (c and c["list_state"]=="provided" and c["count"]>0 and c["omitted"]==0
                    and len(c["claims"])==c["count"] and all(v["exposure"]=="source_content_shown" for v in c["claims"])):
                    cited_all_shown+=1
                else: missing_exposure+=1
    return {"recorded_unique":len(seen), "outcomes":statuses,
            "objections_with_all_claimed_sources_shown":cited_all_shown,
            "other_objections_including_no_citations":missing_exposure,
            "expected_population":"not_enrolled_by_this_count","semantic_support_and_accuracy":"not_assessed"}


if __name__=="__main__":
    if sys.argv[2]=="strict-score":
        # Optional explicit result path permits offline reads without loading prior cases.
        print(json.dumps(strict_score(sys.argv[1], path=sys.argv[3] if len(sys.argv)>3 else None),sort_keys=True))
    else:
        {"run":run,"score":score,"strict-run":strict_run}[sys.argv[2]](sys.argv[1])
