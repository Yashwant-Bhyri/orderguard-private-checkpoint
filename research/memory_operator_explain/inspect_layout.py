"""Host-only explanation of one offline physical writer displacement; never a read permit."""
import argparse
import json
from pathlib import Path

from ..memory_book_shards import registry as r
from ..memory_native_tool import server as native

MATCH = "PHYSICAL_ROUTES_MATCH"
SELECTED = "SELECTED_WRITER_DISPLACED"
OTHER = "OTHER_WRITER_DISPLACED"
GLOBAL = "GLOBAL_OR_UNCLASSIFIED"


def _inspect(path, pin, shard):
    if not r._proof(pin) or not r._name(shard):
        raise ValueError("invalid host inputs")
    manifest_id = r._identity(path)
    raw, actual = native._json_file(path, r.MAX_LAYOUT_BYTES)
    if pin != actual:
        raise ValueError("not the host-pinned manifest")
    r._fields(raw, "schema root_identity shards")
    r._fields(raw["root_identity"], "device inode")
    entries = raw["shards"]
    if (raw["schema"] != r.LAYOUT_SCHEMA or type(entries) is not list
            or not 1 <= len(entries) <= r.MAX_SHARDS):
        raise ValueError("unsupported layout")
    specs = tuple(r._entry(item) for item in entries)
    r._safe_specs(specs)
    if not any(s.shard_id == shard for s in specs):
        raise ValueError("unknown selected route")
    root = path.parent.resolve(strict=True)
    root_id = r.Identity(**raw["root_identity"])
    if r._identity(root, directory=True) != root_id:
        raise ValueError("physical root mismatch")
    layout = r.Layout(root, root_id, specs, actual)
    # Reserve ALL original physical identities before inspecting actual members.
    # This stops any role presenting a different enrolled role's now-missing identity.
    reserved = {root_id: (None, "root")}
    for s in specs:
        for role, identity in (("dir", s.directory_identity), (r.WRITER, s.writer_identity),
                               (r.LOCK, s.lock_identity)):
            if identity in reserved:
                raise ValueError("ambiguous enrolled identity")
            reserved[identity] = (s.shard_id, role)
    if manifest_id in reserved:
        raise ValueError("manifest aliases enrolled role")
    observed = {root_id, manifest_id}

    def register(identity, owner):
        if identity in observed or (identity in reserved and reserved[identity] != owner):
            raise ValueError("ambiguous observed role")
        observed.add(identity)

    displaced = []
    for s in specs:
        directory = root / s.directory
        d = r._identity(directory, directory=True)
        if d != s.directory_identity:
            raise ValueError("directory is not enrolled")
        register(d, (s.shard_id, "dir"))
        for role in r.ROLE_NAMES:
            current = r._identity(directory / role, optional=role in (r.PUBLICATION, r.WRITER))
            if current is not None:
                register(current, (s.shard_id, role))
            if role == r.LOCK and current != s.lock_identity:
                raise ValueError("lock is not enrolled")
            if role == r.WRITER and current != s.writer_identity:
                displaced.append(s.shard_id)
        enrollment = native.load_enrollment(directory / r.ENROLLMENT, s.enrollment_sha256)
        if (enrollment.scope, enrollment.producer) != (s.scope, s.producer):
            raise ValueError("enrollment mismatch")
    if len(displaced) > 1:
        raise ValueError("multiple changed writers")
    state = MATCH if not displaced else SELECTED if displaced[0] == shard else OTHER
    return state, layout


def inspect_host(layout_path: Path, expected_sha256: str, shard_id: str) -> tuple[str, r.Layout | None]:
    """Private host bridge only: layout is for independent downstream checks, not safe for disclosure.

    MATCH is physical identity only, not publication alignment or verified evidence.
    A displacement describes the observed missing/changed writer identity; not its cause.
    No database or pointer contents opened. Assumes a trusted, quiescent POSIX layout;
    this one traversal is neither an atomic snapshot nor protection from concurrent path swaps.
    """
    try:
        return _inspect(layout_path, expected_sha256, shard_id)
    except (OSError, TypeError, ValueError, KeyError, RuntimeError, OverflowError):
        return GLOBAL, None


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--layout", type=Path, required=True)
    p.add_argument("--layout-sha256", required=True)
    p.add_argument("--shard", required=True)
    a = p.parse_args(argv)
    status, _layout = inspect_host(a.layout, a.layout_sha256, a.shard)
    print(json.dumps({"schema": "og.memory-operator.explain/v1", "status": status,
                      "authorizes_action": False, "evidence_verified": False}, sort_keys=True))
    return 0 if status == MATCH else 2


if __name__ == "__main__":
    raise SystemExit(main())
