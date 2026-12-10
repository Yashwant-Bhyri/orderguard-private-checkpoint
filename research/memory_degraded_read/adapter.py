"""Explicit opt-in synthetic current-read adapter. No enrollment, publish or write API."""
import argparse
from pathlib import Path
import sqlite3

from ..memory_book_shards import registry as reg
from ..memory_native_tool import server as native
from ..memory_operator_explain.inspect_layout import inspect_host

# A diagnostic is not an evidence grant: only attempt the *native* read below.
ELIGIBLE = frozenset(("PHYSICAL_ROUTES_MATCH", "OTHER_WRITER_DISPLACED"))

def _bound(manifest, pin, shard_id):
    state, layout = inspect_host(manifest, pin, shard_id)
    if state not in ELIGIBLE or layout is None or layout.sha256 != pin:
        raise reg.ShardUnavailable("route unavailable")
    spec = next((s for s in layout.specs if s.shard_id == shard_id), None)
    if spec is None:
        raise reg.ShardUnavailable("route unavailable")
    directory = layout.root / spec.directory
    db = directory / reg.WRITER
    if (reg._identity(directory, directory=True) != spec.directory_identity
            or reg._identity(db) != spec.writer_identity
            or reg._identity(directory / reg.LOCK) != spec.lock_identity):
        raise reg.ShardUnavailable("route unavailable")
    enrolled = native.load_enrollment(directory / reg.ENROLLMENT, spec.enrollment_sha256)
    if (enrolled.scope, enrolled.producer) != (spec.scope, spec.producer):
        raise reg.ShardUnavailable("route unavailable")
    return reg.Binding(spec, db, directory / reg.PUBLICATION, enrolled)

def read(manifest, pin, shard_id):
    deny = lambda: native.envelope("SHARD_UNAVAILABLE")
    try:
        bound = _bound(manifest, pin, shard_id)
        def check(store):
            # Native invokes this under the actual read transaction; establish the
            # selected physical writer, opened SQLite path AND logical ownership.
            if _bound(manifest, pin, shard_id) != bound:
                return False
            opened = next((r["file"] for r in store.db.execute("PRAGMA database_list") if r["name"]=="main"), "")
            return (Path(opened) == bound.db_path
                    and reg._identity(bound.db_path) == bound.spec.writer_identity
                    and reg._scope_only(store, bound.spec.scope, bound.spec.producer))
        # This unmodified implementation checks enrolled publication + active head
        # and dependency closure; the opt-in adapter never constructs an answer.
        answer = native.read_current(bound.db_path, bound.enrollment, bound.publication_path, validate_snapshot=check)
        return answer if _bound(manifest, pin, shard_id) == bound else deny()
    except (OSError, ValueError, TypeError, sqlite3.Error):
        return deny()

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--layout", type=Path, required=True)
    parser.add_argument("--layout-sha256", required=True)
    parser.add_argument("--shard", required=True)
    args = parser.parse_args()
    # The upstream server registers the original no-argument tool, not a new
    # request schema. Its callback handles even unavailable startup routes.
    call = lambda: read(args.layout, args.layout_sha256, args.shard)
    native.server(None, None, None, read=call).run(transport="stdio")

if __name__ == "__main__":
    main()
