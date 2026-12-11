"""Standalone stdlib-only check of an externally sealed, inert package tree."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import PurePosixPath
import re
import stat
import sys

SCHEMA = "og.offline-operator.package-tree/v1"
MAX_MANIFEST_BYTES = 3 * 1024 * 1024
MAX_ENTRIES = 8192
MAX_FILE_BYTES = 32 * 1024 * 1024
MAX_TREE_BYTES = 512 * 1024 * 1024
MAX_DEPTH = 32
CHUNK = 64 * 1024
NAME = re.compile(r"[A-Za-z0-9_.-]{1,128}")
SHA256 = re.compile(r"[a-f0-9]{64}")
REFUSED = {"status": "PACKAGE_TREE_UNVERIFIED"}


class Unverified(ValueError):
    """Externally sealed package cannot be established."""


def require(ok):
    if not ok:
        raise Unverified("package seal unavailable")


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return type(value) is str and SHA256.fullmatch(value) is not None


def unique_fields(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def physical_syntax(value):
    # Lexical only: do not resolve or stat the untrusted root before the seal.
    raw = os.fspath(value)
    require(type(raw) is str and "\0" not in raw and len(raw.encode("utf-8")) <= 4096)
    path = PurePosixPath(raw)
    require(path.is_absolute() and path.parts[0] == "/" and len(path.parts) <= 65
            and ".." not in path.parts and str(path) == raw)
    return path


def member_path(value):
    require(type(value) is str)
    if value == ".":
        return ()
    parts = tuple(value.split("/"))
    require(1 <= len(parts) <= MAX_DEPTH and all(NAME.fullmatch(p) and p not in {".", ".."} for p in parts))
    return parts


def nofollow_dir(path):
    """Open each absolute physical path component from a no-follow fd."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
    fd = os.open("/", flags)
    try:
        for component in path.parts[1:]:
            new = os.open(component, flags, dir_fd=fd)
            os.close(fd)
            fd = new
        return fd
    except BaseException:
        os.close(fd)
        raise


def view(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def file_fd(dir_fd, name):
    st = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1)
    fd = os.open(name, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=dir_fd)
    try:
        require(view(os.fstat(fd)) == view(st))
        return fd, st
    except BaseException:
        os.close(fd)
        raise


def read_sealed_manifest(path, expected):
    parent = nofollow_dir(path.parent)
    try:
        fd, first = file_fd(parent, path.name)
        with os.fdopen(fd, "rb") as stream:
            require(0 < first.st_size <= MAX_MANIFEST_BYTES)
            raw = stream.read(MAX_MANIFEST_BYTES + 1)
            require(view(os.fstat(fd)) == view(first)
                    and view(os.stat(path.name, dir_fd=parent, follow_symlinks=False)) == view(first))
    finally:
        os.close(parent)
    require(len(raw) == first.st_size
            and hmac.compare_digest(hashlib.sha256(raw).hexdigest(), expected))
    manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
    require(canonical(manifest) == raw)
    return manifest


def interpret(manifest):
    require(type(manifest) is dict and set(manifest) == {"schema", "entries"} and manifest["schema"] == SCHEMA)
    rows = manifest["entries"]
    require(type(rows) is list and 1 <= len(rows) <= MAX_ENTRIES)
    entries, children, folded = {}, {}, set()
    last, total, files = "", 0, 0
    for row in rows:
        require(type(row) is dict and set(row) >= {"path", "kind", "mode"})
        name, kind, mode = row["path"], row["kind"], row["mode"]
        relative = member_path(name)
        require(name > last and name.casefold() not in folded and type(mode) is int and 0 <= mode <= 0o777)
        last = name
        folded.add(name.casefold())
        if kind == "directory":
            require(set(row) == {"path", "kind", "mode"})
            children[relative] = set()
        else:
            require(kind == "file" and set(row) == {"path", "kind", "mode", "size", "sha256"}
                    and type(row["size"]) is int and 0 <= row["size"] <= MAX_FILE_BYTES and digest(row["sha256"]))
            total += row["size"]
            files += 1
            require(total <= MAX_TREE_BYTES)
        entries[relative] = row
    require(() in children)
    for relative in entries:
        if relative:
            parent, name = relative[:-1], relative[-1]
            require(parent in children)
            children[parent].add(name)
    return entries, children, total, files


def verify_tree(root, entries, children):
    root_fd = nofollow_dir(root)
    try:
        anchored = os.fstat(root_fd)
        device = anchored.st_dev
        observed = set()

        def check_entry(s, row, kind):
            require(s.st_dev == device and stat.S_IMODE(s.st_mode) == row["mode"])
            identity = (s.st_dev, s.st_ino)
            require(identity not in observed)
            observed.add(identity)
            if kind == "file":
                require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_size == row["size"])
            else:
                require(stat.S_ISDIR(s.st_mode))

        def inspect_file(dir_fd, name, spec):
            fd, first = file_fd(dir_fd, name)
            with os.fdopen(fd, "rb") as stream:
                check_entry(first, spec, "file")
                count = spec["size"]
                h = hashlib.sha256()
                while count:
                    chunk = stream.read(min(CHUNK, count))
                    require(bool(chunk))
                    h.update(chunk)
                    count -= len(chunk)
                require(not stream.read(1) and hmac.compare_digest(h.hexdigest(), spec["sha256"])
                        and view(os.fstat(fd)) == view(first))
            require(view(os.stat(name, dir_fd=dir_fd, follow_symlinks=False)) == view(first))

        def inspect_dir(fd, relative, first):
            check_entry(first, entries[relative], "directory")
            expected = set(children[relative])
            with os.scandir(fd) as contents:
                for item in contents:
                    name = item.name
                    require(name in expected)
                    expected.remove(name)
                    path = (*relative, name)
                    if entries[path]["kind"] == "file":
                        inspect_file(fd, name, entries[path])
                        continue
                    original = os.stat(name, dir_fd=fd, follow_symlinks=False)
                    require(stat.S_ISDIR(original.st_mode))
                    child_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC,
                                       dir_fd=fd)
                    try:
                        require(view(os.fstat(child_fd)) == view(original))
                        inspect_dir(child_fd, path, original)
                    finally:
                        os.close(child_fd)
                    require(view(os.stat(name, dir_fd=fd, follow_symlinks=False)) == view(original))
            require(not expected and view(os.fstat(fd)) == view(first))

        inspect_dir(root_fd, (), anchored)
        require(len(observed) == len(entries))
        # One more point-in-time name-to-root check. This does not seal future imports.
        final_fd = nofollow_dir(root)
        try:
            require(view(os.fstat(final_fd)) == view(anchored))
        finally:
            os.close(final_fd)
    finally:
        os.close(root_fd)


def verify(root_path, manifest_path, expected_manifest_sha256):
    """Check by name only; never launch or import a verified member."""
    try:
        require(digest(expected_manifest_sha256))
        root = physical_syntax(root_path)
        manifest = physical_syntax(manifest_path)
        bootstrap = PurePosixPath(os.path.abspath(__file__))
        require(root != PurePosixPath("/") and not manifest.is_relative_to(root)
                and not bootstrap.is_relative_to(root))
        entries, children, size, files = interpret(read_sealed_manifest(manifest, expected_manifest_sha256))
        verify_tree(root, entries, children)
        return {"status": "PACKAGE_TREE_VERIFIED", "entries": len(entries),
                "directories": len(children), "files": files, "file_bytes": size}
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError, AttributeError):
        raise Unverified("package seal unavailable") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--manifest-sha256", required=True)
    opts = parser.parse_args()
    try:
        result = verify(opts.root, opts.manifest, opts.manifest_sha256)
        status = 0
    except Unverified:
        result, status = REFUSED, 2
    sys.stdout.buffer.write(canonical(result) + b"\n")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
