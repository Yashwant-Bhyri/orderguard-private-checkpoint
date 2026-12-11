"""Build only the exact reviewed-source synthetic Node rehearsal capsule."""

import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

FIRST = "research/offline_operator_mixed_receipt/"
ROOT = Path(__file__).resolve().parents[2]
EXTRAS = {
    FIRST + "closure.json": "b35716cd9d789109f757de87fe02feb8625483fca971c7c5d3609f3d06f9bc7d",
    FIRST + "verify_and_run.mjs": "5403b49210bfc1aa0597f3ad4c8c82761618f6db4e6f395bde0092ab2a6c396d",
}


def pinned(path, expected):
    source = ROOT / path
    if source.is_symlink() or not source.is_file():
        raise ValueError("not a regular source file")
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("unexpected source bytes")
    return data


def archive_bytes():
    contents = {path: pinned(path, digest) for path, digest in EXTRAS.items()}
    manifest = json.loads(contents[FIRST + "closure.json"])
    for item in manifest["files"]:
        name = item["path"]
        if name in contents or not name.startswith("research/") or ".." in Path(name).parts:
            raise ValueError("unexpected member")
        contents[name] = pinned(name, item["sha256"])

    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        for name in sorted(contents):
            data = contents[name]
            member = tarfile.TarInfo(name)
            member.type, member.mode, member.size = tarfile.REGTYPE, 0o644, len(data)
            archive.addfile(member, io.BytesIO(data))
    return output.getvalue()


def main():
    if len(sys.argv) != 2:
        return 2
    try:
        data = archive_bytes()
        with Path(sys.argv[1]).open("xb") as out:
            out.write(data)
    except (OSError, ValueError, KeyError, TypeError):
        return 2
    print(hashlib.sha256(data).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
