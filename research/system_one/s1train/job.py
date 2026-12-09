"""One run_job.sh job that drives up to two lanes, one per selected card. The host allows one job at a time, and we use at most 2 cards.

    run_job.sh inputs/s1train/job.py --plan inputs/s1train/plan_X.json

A plan looks like {"lanes": [[cmd, cmd, ...], [cmd, ...]]}. Each cmd is a list of strings. "{T}" expands to the s1train input
dir, "{O}" to the output dir, and "{PY_TRAIN}" / "{PY_GEN}" to the two virtual environments. Each lane runs its commands in
order on its own card. A failed command stops its lane only. The job ends when every lane has finished.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

W = Path(os.environ["ORDERGUARD_WORKSPACE"])
T = W / "inputs" / "s1train"
O = W / "outputs" / "s1train"
SUBS = {"{T}": str(T), "{O}": str(O), "{PY_TRAIN}": str(W / "venv_g1/bin/python"), "{PY_GEN}": str(W / "venv_vllm/bin/python"),
        "{HUB}": str(W / "hf_home/hub")}


def expand(cmd):
    out = []
    for c in cmd:
        for k, v in SUBS.items():
            c = c.replace(k, v)
        out.append(c)
    return out


def lane(i, card, cmds, status):
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=card, PYTHONPATH=str(T), VLLM_WORKER_MULTIPROC_METHOD="spawn", HF_HUB_OFFLINE="1",
               VLLM_RPC_BASE_PATH="/tmp/og_s1_rpc")   # zmq ipc paths must be < 108 chars; the workspace TMPDIR is too long
    for j, cmd in enumerate(cmds):
        cmd = expand(cmd)
        t0 = time.time()
        log = O / "logs" / f"lane{i}_{j:02d}.log"
        print(f"[lane {i} card {card}] start {j}: {' '.join(cmd)[:300]}", flush=True)
        with log.open("w") as f:
            rc = subprocess.run(cmd, cwd=T, env=env, stdout=f, stderr=subprocess.STDOUT).returncode
        print(f"[lane {i} card {card}] done {j} rc={rc} in {(time.time() - t0) / 60:.1f} min (log {log.name})", flush=True)
        status.append((i, j, rc))
        if rc != 0:
            print(f"[lane {i}] stopping after failure; tail:\n" + "".join(log.read_text().splitlines(True)[-25:]), flush=True)
            return


def queue_lane(i, card, qdir, idle_min, status):
    """Pull task files from qdir/pending (oldest first) and run each task's cmds in order on this card.
    A task is {"name": ..., "cmds": [[...], ...]}. Files move to running/, then done/ or failed/. The lane exits after
    idle_min minutes with nothing pending, or when qdir/STOP exists, so idle cards are given back to other users."""
    pend, run, done, fail = (qdir / d for d in ("pending", "running", "done", "failed"))
    for d in (pend, run, done, fail):
        d.mkdir(parents=True, exist_ok=True)
    idle_since = time.time()
    while not (qdir / "STOP").exists():
        tasks = sorted(pend.glob("*.json"))
        claimed = None
        for t in tasks:
            dst = run / f"{t.stem}.lane{i}.json"
            try:
                t.rename(dst)                  # atomic: only one lane wins a task
                claimed = dst
                break
            except FileNotFoundError:
                continue
        if claimed is None:
            if time.time() - idle_since > idle_min * 60:
                print(f"[lane {i}] idle {idle_min} min; exiting", flush=True)
                return
            time.sleep(15)
            continue
        sub = []
        try:
            task = json.loads(claimed.read_text())
            if not isinstance(task, dict) or not isinstance(task.get("name"), str):
                raise ValueError("missing task identity")
            cmds = task.get("cmds")
            if not isinstance(cmds, list) or not cmds or not all(isinstance(c, list) and c and all(isinstance(a, str) for a in c) for c in cmds):
                raise ValueError("missing command list")
            lane(f"{i}-{task['name']}", card, cmds, sub)
            ok = len(sub) == len(cmds) and all(rc == 0 for _, _, rc in sub)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            # Retain the task and report its terminal failure without treating an unrun
            # command as a model answer. Only the class is suitable for this diagnostic.
            print(f"[lane {i}] task could not run: {type(exc).__name__}", flush=True)
            sub.append((i, "task_error", 1))
            ok = False
        status.extend(sub)
        claimed.rename((done if ok else fail) / claimed.name)
        idle_since = time.time()


def assigned_cards(raw):
    """A wrapper assignment, not an independent assertion of hardware idleness.

    Do not fall back to device 0. Off/empty, malformed, repeated or >2 tokens are
    not assignments under the local job contract. Accept full GPU UUIDs as well
    as the decimal physical ids used by run_job.sh.
    """
    if not isinstance(raw, str):
        return None
    cards = [c.strip() for c in raw.split(",")]
    if not 1 <= len(cards) <= 2 or len(set(cards)) != len(cards):
        return None
    token = r"(?:0|[1-9][0-9]*|GPU-[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})"
    if not all(re.fullmatch(token, c) for c in cards):
        return None
    # Mixed numbering and UUIDs could alias one device; the lab emits one scheme.
    if len({c.startswith("GPU-") for c in cards}) > 1 or len({c.lower() for c in cards}) != len(cards):
        return None
    return cards


def run_threads(target, args, status):
    def wrapped(a):
        try:
            target(*a, status)
        except Exception as exc:
            # Thread.join does not otherwise propagate a worker exception.
            print(f"lane failed outside normal command completion: {type(exc).__name__}", flush=True)
            status.append((a[0], "lane_error", 1))
    ts = [threading.Thread(target=wrapped, args=(a,)) for a in args]
    for t in ts:
        t.start()
    for t in ts:
        t.join()


def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan")
    mode.add_argument("--queue", help="queue dir: lanes pull tasks from <queue>/pending")
    ap.add_argument("--idle-min", type=float, default=20)
    ap.add_argument("--cpu-only", action="store_true", help="explicit local CPU work: one lane, CUDA_VISIBLE_DEVICES empty in its child (not a hardware sandbox)")
    a = ap.parse_args()
    cards = [""] if a.cpu_only else assigned_cards(os.environ.get("CUDA_VISIBLE_DEVICES"))
    if cards is None:
        print("not admitted: no valid assigned GPU; no task claimed or run", file=sys.stderr, flush=True)
        return 75  # temporary unavailability; never success, never automatic retry here
    if a.plan:
        lanes = json.loads(Path(a.plan).read_text())["lanes"]
        if not lanes or len(lanes) > len(cards):
            ap.error("plan must have 1..number of assigned lanes")
    (O / "logs").mkdir(parents=True, exist_ok=True)
    if not a.cpu_only:
        os.makedirs("/tmp/og_s1_rpc", exist_ok=True)
    status = []
    if a.queue:
        run_threads(queue_lane, [(i, c, Path(a.queue), a.idle_min) for i, c in enumerate(cards)], status)
        failed_cmds = sum(1 for _, step, rc in status if isinstance(step, int) and rc != 0)
        worker_errors = sum(1 for _, step, rc in status if isinstance(step, str) and rc != 0)
        if worker_errors:
            print("queue runner had", worker_errors, "task or lane errors", flush=True)
        print("queue runner finished;", failed_cmds, "failed commands", flush=True)
        return 1 if failed_cmds or worker_errors else 0
    # A one-lane plan may use both assigned GPUs. Explicit CPU mode always gets one blank lane.
    lane_cards = [",".join(cards)] if len(lanes) == 1 else cards
    run_threads(lane, [(i, lane_cards[i], cmds) for i, cmds in enumerate(lanes)], status)
    bad = [s for s in status if s[2] != 0]
    print("job finished;", "failures: " + str(bad) if bad else "all commands ok", flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
