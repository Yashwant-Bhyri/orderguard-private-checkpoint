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


def validate_observations(observed):
    if not isinstance(observed, dict):
        raise ValueError("observations must be keyed by role")
    for value in observed.values():
        if isinstance(value, str) and value in LIVE_STATES:
            continue
        if (
            isinstance(value, dict)
            and value.keys() == {"state", "task", "pin", "attempt"}
            and value["state"] == "busy"
            and isinstance(value["task"], str) and value["task"].strip()
            and isinstance(value["pin"], str) and SHA.fullmatch(value["pin"])
            and isinstance(value["attempt"], str) and value["attempt"].strip()
        ):
            continue
        raise ValueError("invalid observed status or busy attempt identity")


def matches_active_attempt(task, observation):
    return (
        task["state"] == "active"
        and isinstance(observation, dict)
        and observation["task"] == task["id"]
        and observation["pin"] == task.get("pin")
        and observation["attempt"] == task.get("attempt")
    )


def plan(queue, observed):
    tasks = queue["tasks"]
    by_id = {t["id"]: t for t in tasks}
    if len(by_id) != len(tasks):
        raise ValueError("duplicate task ID")
    validate_observations(observed)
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
        if not matches_active_attempt(t, observed.get(t["role"])):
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
    try:
        result = plan(json.loads(args.queue.read_text()), json.loads(args.observed.read_text()))
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
