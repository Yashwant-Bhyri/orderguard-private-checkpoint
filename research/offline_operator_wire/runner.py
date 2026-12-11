"""Opt-in candidate for one pre-enrolled offline synthetic review."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from unittest.mock import patch

from research.offline_operator_failure.failure import Reason, Stage
from .boundary import BoundaryFailure, WirePins, deliver_one
from .presentation import public_launch_failure
from .scratch import bind as bind_scratch, fixture_temp_parents, launcher_dir, scoped_call
from .terminal import terminal_result

PLAN_SCHEMA = "og.offline-operator.single-review-plan/v3"
WITNESS = "research.offline_operator_wire.lineage"
PIN = re.compile("[0-9a-f]{64}")
PACKAGE_FILES = {
    "research/p3_review_job_pickup/read.py": "b2b9575828be5bda692b0fc3f3aeeb848995126c9eb2d6e1cfc3b78e07b804f6",
    "research/system_one_pickup_receive/receive.py": "af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52",
    "research/system_one_recipient_opencode/run.py": "30b9343062971fe89542bad04357de75b3c97f630d009c8f546d8627e7392b97",
    "research/system_one_recipient_opencode/scoped_run.py": "21a1382235e94b9904d5df4481230264d3a6ab9bff9bf953fcdde08fda3318da",
    "research/system_one_whole_handoff/run.py": "2535ba72cdc23d79176d055e9dd5b31bb051ac681496a1eed7bc16ce28fd4238",
}
ROOT = Path(__file__).resolve().parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok):
    if not ok:
        raise BoundaryFailure("LAUNCH_INPUT_UNVERIFIED")


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def read_plan(path, expected):
    require(type(expected) is str and PIN.fullmatch(expected))
    with path.open("rb") as handle:
        raw = handle.read(32769)
    require(0 < len(raw) <= 32768 and sha(raw) == expected)
    p = json.loads(raw)
    require(type(p) is dict and raw == wire(p) and p.keys() == {
        "schema", "root", "run_id", "pickup", "system_one", "recipient",
        "frontier_sha256", "pointer_sha256", "pins", "source", "inventory_sha256",
    } and p["schema"] == PLAN_SCHEMA)
    require(type(p["run_id"]) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}", p["run_id"]))
    require(type(p["pins"]) is dict and p["pins"].keys() == {"pickup", "system_one", "display"})
    require(all(type(v) is str and PIN.fullmatch(v) for v in (
        p["frontier_sha256"], p["pointer_sha256"], p["inventory_sha256"], *p["pins"].values(),
    )))
    src = p["source"]
    require(type(src) is dict and src.keys() == {"writer_seq", "writer_head", "effective_tick"})
    require(type(src["writer_seq"]) is int and src["writer_seq"] > 0
            and type(src["writer_head"]) is str and PIN.fullmatch(src["writer_head"])
            and type(src["effective_tick"]) is int and src["effective_tick"] >= 0)
    return p


def sealed_inventory(root, expected_digest, inspect):
    """Compare pre-child observed tree to the externally supplied plan pin."""
    require(type(expected_digest) is str and PIN.fullmatch(expected_digest))
    observed = inspect(root)
    require(type(observed) is dict and bool(observed) and sha(wire(observed)) == expected_digest)
    return observed


def compose(pins, pickup, system_one, callback, enrollment, run_id, *, require_raw=False):
    """Drive one selected job; testable with inert stages, no wrapper fallback."""
    public = None

    def receive(frame):
        nonlocal public
        actual = callback(frame)
        body, public = terminal_result(frame, run_id, enrollment, actual, require_raw=require_raw)
        return body

    deliver_one(pins, pickup, system_one, receive)
    return {"kind": "evidence", **public}


def run(plan_path, plan_sha, *, scratch_base, scratch_dev, scratch_ino):
    # All actual process work lives after the CLI gate and independent pin.
    p = read_plan(plan_path, plan_sha)
    require(sys.platform == "darwin" and sys.version_info >= (3, 11))
    root = Path(p["root"]).resolve(strict=True)
    approved_scratch = bind_scratch(scratch_base, scratch_dev, scratch_ino, (root, plan_path, ROOT))
    require(any(root != base and root.is_relative_to(base) for base in fixture_temp_parents()))
    require(not root.is_symlink() and (root / "home").is_dir() and not (root / "home").is_symlink())
    require(all(sha((ROOT / k).read_bytes()) == digest for k, digest in PACKAGE_FILES.items()))
    from research.system_one_recipient_opencode import scoped_run as transport
    from research.system_one_whole_handoff import run as helpers

    before = sealed_inventory(root, p["inventory_sha256"], helpers.info)
    files = {name: helpers.item(root, p[name], 131072) for name in ("pickup", "system_one", "recipient")}
    pp, pick = files["pickup"]
    sp, s1 = files["system_one"]
    rp, recip = files["recipient"]
    pickup, s1, enrollment = map(json.loads, (pick, s1, recip))
    require(len({pp, sp, rp}) == 3 and pp.parent != root
            and not sp.is_relative_to(pp.parent) and not rp.is_relative_to(pp.parent))
    require(all(pickup[k] == s1[k] == enrollment[k] for k in ("scope", "review", "job_id", "notice_id"))
            and enrollment["run_id"] == p["run_id"]
            and s1["wire_sha256"] == p["pins"]["pickup"]
            and enrollment["wire_sha256"] == p["pins"]["system_one"])
    scope = enrollment["scope"]

    def stable():
        require(helpers.info(root) == before)

    try:
        def get_pickup():
            stable()
            obs_raw, _ = helpers.stock(root, pp.parent, WITNESS, [pp])
            obs = json.loads(obs_raw)
            require(obs["verified_prefix"] is True
                    and all(obs[key] == value for key, value in p["source"].items())
                    and obs["pointer_sha256"] == p["pointer_sha256"]
                    and obs["published_seq"] == pickup["pending"]["committed_seq"]
                    and obs["published_head"] == pickup["pending"]["head_sha256"])
            status = enrollment["status"]
            if status == "VERIFIED_PICKUP":
                require(obs["status"] == "RESOLVED" and obs["writer_seq"] == obs["published_seq"]
                        and obs["writer_head"] == obs["published_head"]
                        and obs["receipt_sha256"] == pickup["evidence_receipt_sha256"])
            else:
                require(status == "CURRENT_EVIDENCE_UNAVAILABLE" and obs["status"] == "PUBLICATION_LAG"
                        and obs["writer_seq"] > obs["published_seq"] and obs["packet_present"] is False
                        and obs["receipt_sha256"] is None)
            stable()
            raw, _ = helpers.stock(root, pp.parent, helpers.UP, [
                "--enrollment", pp, "--enrollment-sha256", p["pickup"][1],
                "--frontier-sha256", p["frontier_sha256"], "--tenant", scope["tenant"],
                "--book", scope["book"], "--generation", scope["generation"],
                "--job-id", enrollment["job_id"], "--review", enrollment["review"],
            ])
            stable()
            return raw

        with launcher_dir(approved_scratch) as private:
            scratch = Path(private)
            def get_view(raw):
                fp = scratch / "actual-pickup"
                fp.write_bytes(raw)
                with fp.open("rb", buffering=0) as fd:
                    fp.unlink()
                    require(os.pread(fd.fileno(), len(raw) + 1, 0) == raw and fd.tell() == 0)
                    result, _ = helpers.stock(root, sp, helpers.S1, [
                        "--enrollment", sp, "--enrollment-sha256", p["system_one"][1],
                    ], fd)
                    require(fd.tell() == len(raw))
                stable()
                return result

            def get_callback(raw):
                fp = scratch / "actual-system-one"
                fp.write_bytes(raw)
                # Reuse the pinned transport/containment; supply only the distinct
                # single-review callback assets that retain the actual child bytes.
                callback_assets = Path(__file__).resolve().parent / "callback"
                with patch.object(transport.host, "run", helpers.host_with_denial(root)), \
                        patch.object(transport, "HERE", callback_assets):
                    receipt = scoped_call(approved_scratch, transport.run, fp, p["pins"]["system_one"], rp,
                                          p["recipient"][1], p["run_id"], "deliver")
                stable()
                return receipt

            return compose(WirePins(**p["pins"]), get_pickup, get_view, get_callback, enrollment, p["run_id"], require_raw=True)
    finally:
        stable()


class Args(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("invalid invocation")


def main(argv=None):
    try:
        parser = Args(allow_abbrev=False)
        parser.add_argument("--offline-synthetic", action="store_true", required=True)
        parser.add_argument("--plan", required=True, type=Path)
        parser.add_argument("--plan-sha256", required=True)
        parser.add_argument("--scratch-base", required=True, type=Path, help="trusted parent: exact physical case directory")
        parser.add_argument("--scratch-dev", required=True, type=int, help="trusted parent: pinned st_dev")
        parser.add_argument("--scratch-ino", required=True, type=int, help="trusted parent: pinned st_ino")
        args = parser.parse_args(argv)
        if sys.platform != "darwin" or sys.version_info < (3, 11):
            result = public_launch_failure(Stage.PREFLIGHT, Reason.UNSUPPORTED_HOST)
        else:
            result = run(args.plan, args.plan_sha256, scratch_base=args.scratch_base,
                         scratch_dev=args.scratch_dev, scratch_ino=args.scratch_ino)
    except subprocess.TimeoutExpired:
        result = public_launch_failure(Stage.EXECUTION, Reason.TIMEOUT)
    except BoundaryFailure as error:
        reason = Reason.CHILD_EXIT_WITHOUT_VALIDATED_RESULT if error.args == ("TERMINAL_RESULT_UNVERIFIED",) else None
        result = public_launch_failure(Stage.EXECUTION, reason)
    except (OSError, ValueError, ImportError, RuntimeError, TypeError, KeyError, OverflowError, RecursionError):
        result = public_launch_failure(Stage.EXECUTION, None)
    frame = wire(result) + b"\n"
    # The intake decodes one exact UTF-8 frame, regardless of the host locale.
    # A partial/failed write must never be paired with a successful exit.
    try:
        out = sys.stdout.buffer
        if out.write(frame) != len(frame):
            return 2
        out.flush()
    except OSError:
        return 2
    return 2 if result["kind"] == "launch_failure" else 0


if __name__ == "__main__":
    raise SystemExit(main())
