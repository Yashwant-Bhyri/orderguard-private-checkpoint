"""Check only the pinned Git objects and preserved offline handoff receipts."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = "b5d13b3a52f78b4233ff9dbf0c206af14af7f06f"
SCHEMA = "og.system-one-offline-handoff-package/v1"
COMMITS = {
    "pickup_and_receiver_review": "9b0976c5e62ba2e9e998c902cf4cc2f759fff5f8",
    "portable_author": "e55e0e53075e1a4cc5615ad0a6abacf585fdcabe",
    "portable_review": "ea8aabe14b8aff16261e735df0bcaa81842b4a85",
    "callback_author": "00493f5773a625eaa45c8f36e25d17fe6f41948c",
    "callback_review": "7289165c628251eac8df0df22ca018711d04c6ef",
    "composed_author": "0bf939d6a50643bb47d067b40e6280b96719783a",
    "composed_review_package_base": BASE,
}
OBJECTS = {
    "pickup_source": ("composed_author", "research/p3_review_job_pickup/read.py"),
    "stock_native_source": ("composed_author", "research/memory_native_tool/server.py"),
    "stock_shard_entrypoint": ("composed_author", "research/memory_book_shards/entrypoints.py"),
    "system_one_receiver": ("composed_author", "research/system_one_pickup_receive/receive.py"),
    "portable_recipient": ("portable_author", "research/system_one_recipient_stdio/recipient.py"),
    "portable_gold": ("portable_review", "research/system_one_recipient_stdio_journey/gold.json"),
    "portable_receipt": ("portable_review", "research/system_one_recipient_stdio_journey/observed.json"),
    "callback_launcher": ("callback_author", "research/system_one_recipient_opencode/run.py"),
    "callback_adapter": ("callback_author", "research/system_one_recipient_opencode/adapter.mjs"),
    "callback_bridge": ("callback_author", "research/system_one_recipient_opencode/bridge.py"),
    "callback_tool": ("callback_author", "research/system_one_recipient_opencode/tool.py"),
    "callback_host_scaffold": ("callback_author", "research/memory_architecture/native_compaction_next_request_v1/probe.py"),
    "callback_gold": ("callback_review", "research/opencode_recipient_callback_journey/gold.json"),
    "callback_receipt": ("callback_review", "research/opencode_recipient_callback_journey/observed.json"),
    "composed_launcher": ("composed_author", "research/system_one_whole_handoff/run.py"),
    "composed_stock_witness": ("composed_author", "research/system_one_whole_handoff/witness.py"),
    "composed_independent_fixture": ("composed_review_package_base", "research/p4_continuous_delivery_independent/fixture.py"),
    "composed_independent_runner": ("composed_review_package_base", "research/p4_continuous_delivery_independent/runner.py"),
    "composed_receipt": ("composed_review_package_base", "research/p4_continuous_delivery_independent/observed.json"),
}
COMPOSED_SHA256 = "51038edf52fce84bcc64dce939981309c8c50ee0831041cf496668df6511565a"
FIXTURE_BLOB = "a178a5bc17772482e85bcebb8cda718d3d9fe778"
HOST = {
    "path": "/opt/homebrew/bin/opencode", "version": "1.18.18",
    "sha256": "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422",
    "verified_by_package": False,
}
GIT_ENV = {
    "PATH": "/usr/bin:/bin", "LC_ALL": "C", "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_NOSYSTEM": "1", "GIT_OPTIONAL_LOCKS": "0", "GIT_NO_LAZY_FETCH": "1",
    "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": "",
}


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def bounded(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as f:
        s = os.fstat(f.fileno())
        need(stat.S_ISREG(s.st_mode) and 0 < s.st_size <= 131072, "INVALID_LOCAL_INPUT")
        data = f.read(131073)
        need(len(data) == s.st_size, "INVALID_LOCAL_INPUT")
    return data


def unique(items):
    result = dict(items)
    need(len(result) == len(items), "AMBIGUOUS_JSON")
    return result


def decode(data):
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def canon(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def oid(kind, raw):
    return hashlib.sha1(f"{kind} {len(raw)}\0".encode() + raw).hexdigest()


def verify(git_dir, expected_manifest, override):
    manifest = decode(bounded(HERE / "manifest.json"))
    need(canon(manifest) == canon(decode(bounded(expected_manifest))), "INDEPENDENT_MANIFEST_MISMATCH")
    need(set(manifest) == {"schema", "commits", "objects", "host_binary", "reported_counts"}
         and manifest["schema"] == SCHEMA and set(manifest["commits"]) == set(COMMITS)
         and set(manifest["objects"]) == set(OBJECTS), "MANIFEST_SHAPE_MISMATCH")

    def git(kind, spec):
        result = subprocess.run(
            ["/usr/bin/git", "--no-pager", "--no-replace-objects", "--git-dir", str(git_dir),
             "cat-file", kind, spec],
            cwd=HERE, env=GIT_ENV, input=b'', capture_output=True,
            timeout=10, check=False,
        )
        need(result.returncode == 0 and not result.stderr and bool(result.stdout), "FIXED_GIT_OBJECT_UNAVAILABLE")
        return result.stdout

    for role, commit in COMMITS.items():
        raw = git("commit", commit)
        parents = [line[7:].decode("ascii") for line in raw.split(b"\n\n", 1)[0].splitlines()
                   if line.startswith(b"parent ")]
        need(oid("commit", raw) == commit and manifest["commits"][role] == {"id": commit, "parents": parents},
             "COMMIT_OR_PARENT_MISMATCH")

    verified = {}
    for name, (role, path) in OBJECTS.items():
        raw = git("blob", COMMITS[role] + ":" + path)
        need(manifest["objects"][name] == {"commit_role": role, "path": path, "git_blob": oid("blob", raw),
                                           "sha256": sha(raw)}, "FROZEN_OBJECT_MISMATCH")
        verified[name] = raw
    need(oid("blob", verified["composed_independent_fixture"]) == FIXTURE_BLOB, "WRONG_INDEPENDENT_FIXTURE")
    need(manifest["host_binary"] == HOST and b'HOST_PIN="' + HOST["sha256"].encode()
         + b'"' in verified["callback_launcher"], "RECORDED_HOST_PIN_MISMATCH")
    original = verified["composed_receipt"]
    need(sha(original) == COMPOSED_SHA256, "WRONG_FROZEN_COMPOSED_RECEIPT")
    if override is not None:
        need(bounded(override) == original, "COMPOSED_RECEIPT_BYTES_CHANGED")

    portable, callback, composed = (decode(verified[name + "_receipt"])
                                    for name in ("portable", "callback", "composed"))
    need(all(r["verdict"] == "PASS" for r in (portable, callback, composed)), "RECEIPT_NOT_PASSED")
    need(portable["candidate_sha"] == COMMITS["portable_author"]
         and portable["candidate_source_sha256"] == sha(verified["portable_recipient"])
         and portable["accepted_upstream_source_sha256"] == sha(verified["system_one_receiver"])
         and portable["frozen_gold_sha256"] == sha(verified["portable_gold"])
         and callback["author_candidate"] == COMMITS["callback_author"]
         and callback["frozen_fixture_sha256"] == sha(verified["callback_gold"])
         and composed["base"] == COMMITS["callback_review"]
         and composed["candidate"] == COMMITS["composed_author"]
         and composed["candidate_source_sha256"] == sha(verified["composed_launcher"]),
         "CROSS_RECEIPT_SOURCE_MISMATCH")
    need(len(portable["recipient"]) == 11 and len(callback["cases"]) == 9
         and set(composed["arms"]) == {"complete", "lag"}
         and composed["actual_composed_candidate_invocations"] == 1
         and composed["arms"]["complete"]["status"] == "VERIFIED_PICKUP"
         and composed["arms"]["lag"]["status"] == "CURRENT_EVIDENCE_UNAVAILABLE"
         and composed["arms"]["lag"]["stock_status"] == "PUBLICATION_LAG"
         and composed["arms"]["lag"]["current_ranges"] == []
         and composed["denied_operation_attempt_counts"] is None
         and callback["no_direct_zero_attempt_access_trace_claimed"] is True,
         "RECEIPT_BOUNDARY_MISMATCH")
    counts = {
        "portable": {"recipient_processes": portable["actual_recipient_processes"],
                     "upstream_processes": portable["actual_upstream_processes"]},
        "callback": {"frozen_frame_arms": callback["actual_outer_launches"],
                     "native_processes": callback["actual_native_procs"],
                     "tool_calls": callback["actual_native_tool_calls"],
                     "callback_observations": callback["actual_native_callback_observations"],
                     "recipient_children": callback["actual_recipient_children"]},
        "composed": {"actual_launcher_invocations": 1, "actual_arms": len(composed["arms"]),
                     "callbacks_per_arm": 2},
        "denied_operation_attempt_counts": None,
    }
    need(all(a["callbacks"] == 2 for a in composed["arms"].values())
         and canon(counts) == canon(manifest["reported_counts"]), "REPORTED_COUNTS_MISMATCH")
    return {"status": "FROZEN_RECEIPTS_VERIFIED", "commits_checked": len(COMMITS),
            "git_blobs_checked": len(OBJECTS), "composed_receipt_sha256": sha(original),
            "reported_counts": counts, "runtime_executed": False, "host_binary_checked": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--git-dir", type=Path, required=True, help="absolute path to local Git metadata")
    parser.add_argument("--expected-manifest", type=Path, required=True, help="separately formed expectation")
    parser.add_argument("--composed-receipt", type=Path, help="optional local copy of the entire composed receipt")
    args = parser.parse_args()
    try:
        need(args.git_dir.is_absolute() and args.git_dir.is_dir(), "LOCAL_GIT_DIRECTORY_REQUIRED")
        result = verify(args.git_dir, args.expected_manifest, args.composed_receipt)
    except (OSError, TypeError, KeyError, AttributeError, RecursionError, subprocess.SubprocessError):
        print("handoff package withheld: unable to verify fixed objects and inputs", file=sys.stderr)
        return 2
    except ValueError as exc:
        code = str(exc)
        clean = code if code.isascii() and code.replace("_", "").isalpha() and code.isupper() else "INVALID_JSON_OR_PIN"
        print(f"handoff package withheld: {clean}", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
