"""Trusted verify-only entry point; it never adds the candidate to imports."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import PurePosixPath
import stat
import sys

VERIFIER_SHA256 = "237519fe8ff48f38d2b30d96a3a894f721a4a9cb4b653fbe3583f72cc20d5273"
MAX_VERIFIER = 64 * 1024


def _path(raw):
    if type(raw) is not str or not 0 < len(os.fsencode(raw)) <= 4096 or "\0" in raw:
        raise ValueError
    path = PurePosixPath(raw)
    if path.anchor != "/" or len(path.parts) > 65 or ".." in path.parts or str(path) != raw:
        raise ValueError
    return path


def _directory(path):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY | os.O_CLOEXEC
    fd = os.open("/", flags)
    try:
        for component in path.parts[1:]:
            child = os.open(component, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def _read_checker(parent):
    fd = _directory(parent)
    try:
        own = os.stat("bootstrap.py", dir_fd=fd, follow_symlinks=False)
        if not stat.S_ISREG(own.st_mode) or own.st_nlink != 1 or own.st_mode & 0o022:
            raise ValueError
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
        checker = os.open("verify.py", flags, dir_fd=fd)
        with os.fdopen(checker, "rb") as source:
            info = os.fstat(checker)
            if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_mode & 0o022
                    or not 0 < info.st_size <= MAX_VERIFIER):
                raise ValueError
            raw = source.read(MAX_VERIFIER + 1)
        if len(raw) != info.st_size or not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), VERIFIER_SHA256):
            raise ValueError
        return raw
    finally:
        os.close(fd)


def check(root, manifest, manifest_sha256):
    if not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError
    boot = _path(__file__)
    target = _path(root)
    if boot.name != "bootstrap.py" or boot.is_relative_to(target):
        raise ValueError
    checker = boot.with_name("verify.py")
    raw = _read_checker(checker.parent)
    # Execute the exact independently approved snapshot, not a second path
    # read or import. The checker uses only stdlib and never loads the candidate.
    scope = {"__name__": "_orderguard_verified_tree_checker", "__file__": str(checker)}
    exec(compile(raw, str(checker), "exec", dont_inherit=True), scope)
    return scope["verify"](root, manifest, manifest_sha256)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--root", required=True)
    p.add_argument("--manifest", required=True)
    p.add_argument("--manifest-sha256", required=True)
    a = p.parse_args()
    try:
        result = check(a.root, a.manifest, a.manifest_sha256)
        rc = 0
    except (OSError, ValueError, TypeError, AttributeError, RecursionError):
        result = {"status": "PACKAGE_TREE_UNVERIFIED"}
        rc = 2
    sys.stdout.buffer.write(json.dumps(result, sort_keys=True, separators=(",", ":")).encode("ascii") + b"\n")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
