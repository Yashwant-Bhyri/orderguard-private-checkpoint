"""The clock: how much time has passed, what should be done by now, what is late, and where effort should go.

One small JSON file per goal. Code answers every question fresh from it, so no alarm can be missed or rung twice.

    python3 clock.py <state.json> status            # what a person or an agent should read first
    python3 clock.py <state.json> add "<what>" --due 2026-12-08T18:00 [--every 24] [--check "<command that passes when done>"] [--weight 3]
    python3 clock.py <state.json> done <id> --proof "<file, or words>"      # with --check, the check must pass; a recurring duty moves to its next due
    python3 clock.py <state.json> beat <name>       # "I'm alive": a heartbeat that stops is news
    python3 clock.py <state.json> expect <name> --every 2      # how often that heartbeat should come
    python3 clock.py <state.json> spend <amount> <unit>        # tokens, sessions, GPU hours, money
    python3 clock.py <state.json> budget <unit> <limit per day>
"""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path


def now() -> datetime:
    return datetime.now(timezone.utc)


def parse(s: str) -> datetime:
    t = datetime.fromisoformat(s)
    return t if t.tzinfo else t.astimezone()


def ago(d: timedelta) -> str:
    h = d.total_seconds() / 3600
    return f"{h * 60:.0f} min" if abs(h) < 1 else f"{h:.1f} h" if abs(h) < 48 else f"{h / 24:.1f} days"


class Clock:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.s = json.loads(self.path.read_text()) if self.path.exists() else {"start": now().isoformat(), "duties": [], "beats": {}, "expect": {}, "spend": {}, "budget": {}}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.s, indent=1))
        tmp.replace(self.path)

    def add(self, what: str, due: str, every: float | None = None, check: str | None = None, weight: int = 1, why: str = "") -> str:
        i = f"D{len(self.s['duties']) + 1}"
        self.s["duties"].append({"id": i, "what": what, "why": why, "due": parse(due).isoformat(), "every_h": every, "check": check, "weight": weight, "state": "open",
                                 "added": now().isoformat(), "log": []})
        self.save()
        return i

    def duty(self, i: str) -> dict:
        d = next((d for d in self.s["duties"] if d["id"] == i), None)
        if not d:
            raise SystemExit(f"no duty {i}")
        return d

    def done(self, i: str, proof: str, cwd: str | None = None) -> str:
        """Only evidence closes a duty: a check that passes, or a file that exists. Words alone are logged but close nothing that has a check."""
        d = self.duty(i)
        if d["check"]:
            r = subprocess.run(d["check"], shell=True, cwd=cwd, capture_output=True, text=True, timeout=1800)
            if r.returncode:
                d["log"].append(f"{now().isoformat()[:16]} check failed: {(r.stdout + r.stderr)[-300:]}")
                self.save()
                return f"not done: its check failed:\n{(r.stdout + r.stderr)[-1500:]}"
        elif not (proof and (Path(cwd or ".", proof).exists() or len(proof.split()) >= 6)):
            return "not done: give a file that shows it, or say in a sentence what shows it"
        d["log"].append(f"{now().isoformat()[:16]} done: {proof}")
        if d["every_h"]:
            nxt = parse(d["due"]) + timedelta(hours=d["every_h"])      # this period is done, early or late
            while nxt <= now():
                nxt += timedelta(hours=d["every_h"])
            d["due"] = nxt.isoformat()
            self.save()
            return f"{i} done; next due {d['due'][:16]}"
        d["state"], d["done_at"] = "done", now().isoformat()
        self.save()
        return f"{i} done"

    def beat(self, name: str) -> None:
        self.s["beats"][name] = now().isoformat()
        self.save()

    def status(self, at: datetime | None = None) -> str:
        t = at or now()
        start = parse(self.s["start"])
        open_ = [d for d in self.s["duties"] if d["state"] == "open"]
        late = sorted((d for d in open_ if parse(d["due"]) <= t), key=lambda d: -d["weight"] * (t - parse(d["due"])).total_seconds())
        soon = sorted((d for d in open_ if t < parse(d["due"]) <= t + timedelta(hours=24)), key=lambda d: d["due"])
        later = [d for d in open_ if parse(d["due"]) > t + timedelta(hours=24)]
        done = [d for d in self.s["duties"] if d["state"] == "done"]
        out = [f"Now {t.astimezone().strftime('%a %d %b %H:%M %Z')}. {ago(t - start)} since this goal started. {len(done)} duties done, {len(open_)} open."]
        last = max((parse(d["due"]) for d in self.s["duties"] if not d["every_h"]), default=None)
        if last and last > start:
            share_time = min(1, (t - start) / (last - start))
            share_done = len(done) / max(1, len([d for d in self.s["duties"] if not d["every_h"]]))
            out.append(f"Time used: {share_time:.0%} of the way to the last deadline; work done: {share_done:.0%}." + (" BEHIND." if share_done + 0.1 < share_time else ""))
        if late:
            out.append("LATE, most costly first:\n" + "\n".join(f"  {d['id']} {d['what']} (due {ago(t - parse(d['due']))} ago, weight {d['weight']})" for d in late))
        if soon:
            out.append("Due in the next 24 h:\n" + "\n".join(f"  {d['id']} {d['what']} (in {ago(parse(d['due']) - t)})" for d in soon))
        if later:
            out.append(f"Later: {len(later)} duties, next {min(later, key=lambda d: d['due'])['due'][:16]}.")
        silent = [(n, every) for n, every in self.s["expect"].items() if t - parse(self.s["beats"].get(n, self.s["start"])) > timedelta(hours=1.5 * every)]
        if silent:
            out.append("SILENT (expected but not heard from): " + ", ".join(f"{n} (last {ago(t - parse(self.s['beats'][n])) + ' ago' if n in self.s['beats'] else 'never'})" for n, _ in silent))
        day = t.date().isoformat()
        for unit, lim in self.s["budget"].items():
            used = self.s["spend"].get(day, {}).get(unit, 0)
            out.append(f"Budget today: {used:g} of {lim:g} {unit}" + (" -- OVER" if used > lim else ""))
        return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("state")
    ap.add_argument("cmd", choices=["status", "add", "done", "beat", "expect", "spend", "budget", "list"])
    ap.add_argument("rest", nargs="*")
    ap.add_argument("--due")
    ap.add_argument("--every", type=float)
    ap.add_argument("--check")
    ap.add_argument("--weight", type=int, default=1)
    ap.add_argument("--why", default="")
    ap.add_argument("--proof", default="")
    a = ap.parse_args()
    c = Clock(a.state)
    if a.cmd == "status":
        print(c.status())
    elif a.cmd == "list":
        print("\n".join(f"{d['id']} [{d['state']}] {d['what']} | due {d['due'][:16]}{' every ' + str(d['every_h']) + ' h' if d['every_h'] else ''}{' | check: ' + d['check'] if d['check'] else ''}" for d in c.s["duties"]))
    elif a.cmd == "add":
        print(c.add(" ".join(a.rest), a.due or now().isoformat(), a.every, a.check, a.weight, a.why))
    elif a.cmd == "done":
        print(c.done(a.rest[0], a.proof or " ".join(a.rest[1:])))
    elif a.cmd == "beat":
        c.beat(a.rest[0])
    elif a.cmd == "expect":
        c.s["expect"][a.rest[0]] = a.every or 1
        c.save()
    elif a.cmd == "spend":
        day = now().date().isoformat()
        c.s["spend"].setdefault(day, {})
        c.s["spend"][day][a.rest[1]] = c.s["spend"][day].get(a.rest[1], 0) + float(a.rest[0])
        c.save()
    elif a.cmd == "budget":
        c.s["budget"][a.rest[0]] = float(a.rest[1])
        c.save()


if __name__ == "__main__":
    main()
