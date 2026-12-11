"""Write an allowlisted, reproducible tar of the reviewed synthetic rehearsal."""
import argparse
import hashlib
import io
from pathlib import Path
import subprocess
import tarfile

BASE = "1f033531f85d5c93b9406af8026ed2544f18f6c3"
# Exact runtime data and transitive local source, intentionally excluding tests,
# stock setup, credentials, Git metadata, and every working-tree byte.
FILES = (
    "research/offline_operator_materializer/plan.py",
    "research/offline_operator_package_inventory/prep_entry.py",
    "research/offline_operator_package_inventory/prep_verify.py",
    "research/offline_operator_pure_join/compose.py",
    "research/offline_operator_pure_join/oracle.py",
    "research/offline_operator_rehearsal/pins.json",
    "research/offline_operator_rehearsal/produce.py",
    "research/offline_operator_rehearsal/rehearse.mjs",
    "research/offline_operator_status/nonverified.mjs",
    "research/offline_operator_status/pane_join.mjs",
    "research/offline_operator_wire/browser_intake.mjs",
    "research/offline_operator_wire/public_publish.mjs",
    "research/offline_operator_wire/surface.mjs",
    "research/offline_process_supervision/barrier.mjs",
)
GUIDE = b"""OrderGuard: synthetic rehearsal only

Extract into an empty directory and run:
  node research/offline_operator_rehearsal/rehearse.mjs

Needs installed Node and standard-library Python 3; no Git, MCP or vendor
packages are required to run the extracted rehearsal. The fixture tags
use HMAC-SHA256 with a deliberately public test key, not asymmetric signing.
The real Python pipe and in-memory presentation are exercised; publication
lag and child/stock supervision facts are injected. The two fixtures are
separate synthetic books, not a measured same-book transition.
This is not a release package, browser proof, cold start, or permission.
SHA256SUMS records the included bytes; it is not a signature.
"""


def git(root, *args):
    return subprocess.run(["git", "--no-replace-objects", "-C", root, *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def capsule(root):
    members = {}
    for path in FILES:
        row = git(root, "ls-tree", BASE, "--", path).decode("ascii").strip()
        metadata, _, actual = row.partition("\t")
        if not metadata.startswith("100644 blob ") or actual != path:
            raise ValueError("capsule member is not a pinned regular source file: " + path)
        members[path] = git(root, "cat-file", "blob", BASE + ":" + path)
    members["README.txt"] = GUIDE
    members["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n" for name, data in sorted(members.items())
    ).encode("ascii")
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w", format=tarfile.USTAR_FORMAT) as bundle:
        for name, data in sorted(members.items()):
            member = tarfile.TarInfo(name)
            member.size = len(data)
            member.mode = 0o644
            bundle.addfile(member, io.BytesIO(data))
    return out.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="new tar path, never overwritten")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    data = capsule(root)
    with args.archive.open("xb") as out:
        out.write(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
