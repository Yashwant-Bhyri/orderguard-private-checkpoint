"""Plan one dispatch pass. JSON in/out; this module does not invoke workers."""
import argparse
import json
import re
from pathlib import Path

TASK_STATES = {"reserved", "active", "ready", "done", "blocked"}
SHA = re.compile(r"[0-9a-f]{40}\Z")
LIVE_STATES = {"busy", "idle", "unknown"}


def overlap(left, right):
    return left == right or left.startswith(right + "/") or right.startswith(left + "/")


def plan(queue, observed):
    tasks = queue["tasks"]
    by_id = {t["id"]: t for t in tasks}
    if len(by_id) != len(tasks):
        raise ValueError("duplicate task ID")
    if any(v not in LIVE_STATES for v in observed.values()):
        raise ValueError("invalid observed status")
    for t in tasks:
        if t["state"] not in TASK_STATES or any(d not in by_id or d == t["id"] for d in t["needs"]):
            raise ValueError("invalid task state or dependency")
        if t["state"] == "done" and not t.get("evidence"):
            raise ValueError("completed task needs an evidence reference")
        if any(not p or p.startswith("/") or set(p.split("/")) & {"", ".", ".."} for p in t["writes"]):
            raise ValueError("write domain must be a normalized relative path")
        if t["state"] == "reserved" and not SHA.fullmatch(t.get("pin", "")):
            raise ValueError("reserved dispatch needs exact base or candidate")
        review = t.get("review_of")
        if review is not None and (review not in t["needs"] or t["role"] == by_id[review]["role"]):
            raise ValueError("review must depend on a different author")

    resolved = set()
    while len(resolved) < len(tasks):
        next_ids = {t["id"] for t in tasks if t["id"] not in resolved and set(t["needs"]) <= resolved}
        if not next_ids:
            raise ValueError("cyclic task dependencies")
        resolved.update(next_ids)

    active = [t for t in tasks if t["state"] in {"reserved", "active"}]
    roles = {t["role"] for t in active}
    domains = [p for t in active for p in t["writes"]]
    if len(roles) != len(active) or any(overlap(p, q) for n, p in enumerate(domains) for q in domains[n + 1:]):
        raise ValueError("active work has conflicting reservations")
    results = {"dispatch": [], "reconcile": [], "waiting": {}, "blocked": {}}
    for t in active:
        if t["state"] == "reserved" or observed.get(t["role"], "unknown") != "busy":
            results["reconcile"].append(t["id"])
    for t in tasks:
        k = t["id"]
        if t["state"] == "blocked":
            results["blocked"][k] = t["reason"]
        if t["state"] != "ready":
            continue
        needs = [d for d in t["needs"] if by_id[d]["state"] != "done"]
        if needs:
            results["waiting"][k] = "dependencies: " + ", ".join(needs)
        elif t.get("review_of") and not SHA.fullmatch(by_id[t["review_of"]].get("candidate", "")):
            results["waiting"][k] = "review requires a verified exact candidate"
        elif t["role"] in roles:
            results["waiting"][k] = "role already reserved"
        elif observed.get(t["role"], "unknown") != "idle":
            results["waiting"][k] = "role not verified idle"
        elif any(overlap(p, taken) for p in t["writes"] for taken in domains):
            results["waiting"][k] = "write domain reserved"
        else:
            proposal = {"id": k, "role": t["role"], "gate": t["gate"]}
            if t.get("review_of"):
                proposal["pin"] = by_id[t["review_of"]]["candidate"]
            results["dispatch"].append(proposal)
            roles.add(t["role"])
            domains.extend(t["writes"])
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", type=Path)
    parser.add_argument("observed", type=Path)
    args = parser.parse_args()
    print(json.dumps(plan(json.loads(args.queue.read_text()), json.loads(args.observed.read_text())), indent=2))


if __name__ == "__main__":
    main()
