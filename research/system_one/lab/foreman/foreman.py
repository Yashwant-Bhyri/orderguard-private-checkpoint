"""DeepSeek runs a goal by itself, in rounds, on OpenCode, with its own team of sub-agents.

    python3 lab/foreman/foreman.py start <name> --goal GOAL.md      # sets up state/<name>/ and a workspace, then loops until state/<name>/STOP exists
    python3 lab/foreman/foreman.py status <name>

Each round is a fresh OpenCode session (nothing depends on its memory). It sees: the goal, the clock, the lead's new notes (INBOX.md), the end of its own
log, and its open questions. It decides the next steps, sends workers and reviewers (OpenCode sub-agents, in parallel), checks the results itself, and
records them through ./fm. Only a passing check or a real file closes a duty. Rounds come when something is due, the lead writes, or every 20 minutes
while work is open; never more than the day's budget. It cannot run git, reach outside its workspace, or use the GPU except through the lab's queue.
The lead reads its log and the workspace's diff, and writes in INBOX.md.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME))
from clock import Clock, now, parse  # noqa: E402

ROOT = HOME.parents[1]
sys.path.insert(0, str(ROOT))
MODEL = "opencode-go/deepseek-v4.1-flash"

ROUND = """You are the foreman. You run the goal below by yourself, in rounds, for days. You start each round fresh: everything that matters is written here or in the
workspace. You have a team: launch `worker` sub-agents for pieces of work (several at once when the pieces don't depend on each other, each with a precise brief:
which files, what done looks like, how to check it), and a `reviewer` on each result before you accept it. You decide; they do. Check the important things yourself.

Every round:
1. Read the clock. Late and costly first. If the goal has no dated duties yet, break it into duties with deadlines and, wherever possible, a --check command
   that passes only when the duty is really done (tests, a script's output). Keep few duties, each precise.
2. Do the most valuable work you can finish in this round, through your team.
3. Check it: run the checks. Only evidence counts. Close duties with ./fm duty done, which runs their check.
4. Record: ./fm log "<what changed, what you learned, what's next>". A future round knows only what you write.
5. If only the lead can decide something, ./fm ask "<question>" and work on something else.

Rules: never run git or touch anything outside this folder. Paper trading only; no real orders or broker connections. Never write keys, passwords or personal
details into files. GPU only through ./fm gpu (the lab's queue, at most two cards). Use the web when it helps (webfetch), briefly. Don't rewrite what works;
small, tested changes. If the lead's notes disagree with the goal, the notes win.

{fm}

# The goal
{goal}

# The clock
{clock}

# New notes from the lead (they win)
{inbox}

# Your open questions to the lead
{questions}

# The end of your log
{log}"""

WORKER = """You are a worker on a small engineering team. Do exactly the piece of work in your brief, in this workspace, and nothing else. Read the code that calls
yours and match it. Small, readable changes; tests that fail without your change and pass with it. Never run git. When done, report: the files you changed, what
you ran to check it and its result, and anything you couldn't do. Don't claim what you didn't run."""

REVIEWER = """You review another agent's change against its brief. You don't see their reasoning. Read the brief, the changed files and run the checks. Report only
real problems: wrong behaviour, a check that doesn't test what it claims, a missing part of the brief, a risk. Say "no problems" if there are none."""


def config() -> dict:
    allow = ["./fm *", "python3 *", "python3.12 *", "pytest *", "PYTHONPATH=* python3 *", "uv run *", "ls *", "cat *", "head *", "tail *", "grep *", "rg *", "find *", "wc *", "diff *", "sed -n *", "sort *", "echo *", "mkdir *"]
    return {"$schema": "https://opencode.ai/config.json", "model": MODEL, "snapshot": False,
            "provider": {"opencode-go": {"options": {"apiKey": "{env:OPENCODE_API_KEY}"}}},
            "permission": {"edit": "allow", "webfetch": "allow", "external_directory": "deny", "doom_loop": "allow",
                           "bash": {"*": "deny", **{p: "allow" for p in allow}, "git *": "deny", "rm -rf *": "deny"}},
            "agent": {"worker": {"mode": "subagent", "model": MODEL, "description": "Does one precisely briefed piece of work in the workspace and reports what changed and how it was checked.", "prompt": WORKER},
                      "reviewer": {"mode": "subagent", "model": MODEL, "description": "Checks a change against its brief without seeing the author's reasoning; reports only real problems.",
                                   "prompt": REVIEWER, "permission": {"edit": "deny"}}}}


def tail(p: Path, n: int) -> str:
    return "\n".join(p.read_text().splitlines()[-n:]) if p.exists() else "nothing yet"


def run_round(st: Path, ws: Path) -> dict:
    from lab.run_lab import read_env_key
    c = Clock(st / "clock.json")
    seen = float((st / ".inbox_seen").read_text()) if (st / ".inbox_seen").exists() else 0
    inbox = (st / "INBOX.md").read_text() if (st / "INBOX.md").exists() else ""
    new = inbox if (st / "INBOX.md").exists() and (st / "INBOX.md").stat().st_mtime > seen else "(nothing new; earlier notes are in INBOX.md, read it if unsure)"
    text = ROUND.format(fm=open(HOME / "fm").read().split('"""')[1], goal=(st / "GOAL.md").read_text(), clock=c.status(), inbox=new, questions=tail(st / "QUESTIONS.md", 10), log=tail(st / "LOG.md", 40))
    env = {k: os.environ[k] for k in ("LANG", "TERM", "USER", "SHELL") if k in os.environ}
    env |= {k: v for k, v in os.environ.items() if k.lower().endswith("_proxy") or k in ("SSL_CERT_FILE", "NODE_EXTRA_CA_CERTS")}
    env |= {"HOME": str(Path.home()), "PATH": f"{ws}:/private/tmp/claude-501/devin/py/bin:/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin", "XDG_DATA_HOME": str(st / ".ocdata"), "TMPDIR": str(st / "tmp"),
            "OPENCODE_API_KEY": read_env_key("OPENCODE_API_KEY") or "", "FOREMAN_STATE": str(st), "FOREMAN_HOME": str(HOME)}
    (st / "tmp").mkdir(exist_ok=True)
    log = st / "runs" / f"{time.strftime('%Y%m%d-%H%M%S')}.jsonl"
    log.parent.mkdir(exist_ok=True)
    (st / ".inbox_seen").write_text(str(time.time()))
    t0 = time.time()
    with log.open("w") as out:
        p = subprocess.Popen(["opencode", "run", "-m", MODEL, "--dir", str(ws), "--variant", "high", "--format", "json", "--title", f"foreman round {time.strftime('%d %H:%M')}", text],
                             cwd=ws, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT)
        moved, size = time.time(), 0
        while p.poll() is None and time.time() - t0 < 3600 and time.time() - moved < 600:
            time.sleep(5)
            if log.stat().st_size != size:
                size, moved = log.stat().st_size, time.time()
        if p.poll() is None:
            p.kill()
            p.wait()
    tok, tools = 0, 0
    for line in log.open():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        tools += d.get("type") == "tool_use"
        if d.get("type") == "step_finish":
            t = d["part"]["tokens"]
            tok += t["input"] + t["output"] + t["reasoning"]
    c = Clock(st / "clock.json")
    day = now().date().isoformat()
    c.s["spend"].setdefault(day, {})
    for unit, v in (("rounds", 1), ("tokens", tok), ("minutes", (time.time() - t0) / 60)):
        c.s["spend"][day][unit] = c.s["spend"][day].get(unit, 0) + v
    c.s["beats"]["foreman"] = now().isoformat()
    c.save()
    return {"tools": tools, "tokens": tok, "minutes": round((time.time() - t0) / 60, 1), "log": str(log)}


def needed(st: Path, last: float) -> str | None:
    c = Clock(st / "clock.json")
    t = now()
    open_ = [d for d in c.s["duties"] if d["state"] == "open"]
    if (st / "INBOX.md").exists() and (st / "INBOX.md").stat().st_mtime > float((st / ".inbox_seen").read_text() if (st / ".inbox_seen").exists() else 0):
        return "the lead wrote"
    if not c.s["duties"]:
        return "no plan yet"
    if any(parse(d["due"]) <= t + timedelta(hours=1) for d in open_):
        return "a duty is due"
    if open_ and time.time() - last > 1200:
        return "work is open"
    return None


def start(name: str, goal: str | None) -> None:
    st = HOME / "state" / name
    st.mkdir(parents=True, exist_ok=True)
    if goal:
        shutil.copy(goal, st / "GOAL.md")
    ws = Path(f"/tmp/claude/foreman/{name}")
    if not ws.exists():
        raise SystemExit(f"make the workspace first (a git worktree outside the sandbox): git worktree add {ws} -b foreman/{name}")
    (ws / "opencode.json").write_text(json.dumps(config(), indent=1))
    shutil.copy(HOME / "fm", ws / "fm")
    c = Clock(st / "clock.json")
    c.s["expect"]["foreman"] = 1
    c.s["budget"].setdefault("rounds", 48)
    c.save()
    last = 0.0
    while not (st / "STOP").exists():
        c = Clock(st / "clock.json")
        lim, used = c.s["budget"].get("rounds", 48), c.s["spend"].get(now().date().isoformat(), {}).get("rounds", 0)
        why = needed(st, last) if used < lim else None
        if why:
            r = run_round(st, ws)
            last = time.time()
            with (st / "rounds.jsonl").open("a") as f:
                f.write(json.dumps({"at": now().isoformat(), "why": why, **r}) + "\n")
            print(f"{time.strftime('%H:%M')} round ({why}): {r['minutes']} min, {r['tools']} tool calls, {r['tokens']} tokens", flush=True)
            time.sleep(30)
        else:
            time.sleep(60)


def status(name: str) -> None:
    st = HOME / "state" / name
    print(Clock(st / "clock.json").status(), "\n\nLog:\n" + tail(st / "LOG.md", 15), "\n\nQuestions:\n" + tail(st / "QUESTIONS.md", 5))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["start", "status"])
    ap.add_argument("name")
    ap.add_argument("--goal")
    a = ap.parse_args()
    start(a.name, a.goal) if a.cmd == "start" else status(a.name)
