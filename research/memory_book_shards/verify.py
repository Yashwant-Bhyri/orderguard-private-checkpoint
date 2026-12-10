"""One local scoped routing workflow through lookup, read and durable publication."""
from contextlib import contextmanager
from pathlib import Path
import json
import os
import shutil
import tempfile

from ..decision_memory_routes import routes
from ..memory_native_tool import server as native
from ..memory_source_intake.intake import Enrollment, Event, Intake
from ..memory_source_intake.verify import selected
from . import registry
from .entrypoints import publish_shard, read_shard


def need(test, message):
    if not test:
        raise RuntimeError(message)


def ingest(work, scope, producer, name, amount):
    quote = str(amount) + " seed trays."
    line = "Synthetic annual review."
    with Intake(work, Enrollment(scope, producer)) as writer:
        for event in (Event(scope, producer, "source-" + name, "limit", "source", quote, selected(quote, quote)),
                      Event(scope, producer, "review-" + name, "review", "decision", line,
                            selected(line, line), requires=("source-" + name,))):
            need(writer.ingest(event).status == "APPLIED", "synthetic source not admitted")
        cut = writer.store.capture(scope, 3)
    return native.Frontier(cut.committed_seq, cut.head_sha256)


def fixture(root, name, scope, amount):
    directory = root / name
    directory.mkdir()
    dB = directory / registry.WRITER
    producer = "publisher-" + name
    frontier = ingest(dB, scope, producer, name, amount)
    (directory / registry.LOCK).touch(mode=0o600, exist_ok=False)
    config = routes.raw_json({"schema": native.ENROLLMENT_SCHEMA, "scope": scope.__dict__, "producer": producer,
                              "effective_tick": 3, "roots": ["review"], "query": "", "optional_limit": 0,
                              "byte_budget": 16384, "publications": [frontier.__dict__]})
    (directory / registry.ENROLLMENT).write_bytes(config)
    return frontier, routes.sha(config)


@contextmanager
def alternate(path, install):
    backup = path.with_name(path.name + ".held")
    path.rename(backup)
    try:
        install(path, backup)
        yield
    finally:
        path.unlink(missing_ok=True)
        backup.rename(path)


def run(root):
    a = routes.Scope("fictional", "fir", "generation-1")
    b = routes.Scope("fictional", "fern", "generation-2")
    first, first_pin = fixture(root, "north", a, 25)
    second, second_pin = fixture(root, "south", b, 91)
    config = registry.make_layout(root, {"north": ("north", first_pin), "south": ("south", second_pin)})
    manifest_path = root / "layout.json"
    raw = routes.raw_json(config)
    manifest_path.write_bytes(raw)
    pin = routes.sha(raw)
    try:
        registry.load_layout(manifest_path, "2" * 64)
    except registry.ShardUnavailable:
        pass
    else:
        raise RuntimeError("mismatched manifest bytes accepted")
    layout = registry.load_layout(manifest_path, pin)
    north, south = (registry.resolve(layout, name) for name in ("north", "south"))
    need(north.spec.writer_identity != south.spec.writer_identity and north.spec.lock_identity != south.spec.lock_identity,
         "same physical source writer or publisher lock")
    receipts = {}
    for name, target in (("north", first), ("south", second)):
        out = publish_shard(layout, name, target, expected_previous_sha256=None, initialize=True)
        need(out.status == "PUBLISHED" and out.publication_sha256, f"{name} not published")
        receipts[name] = out.publication_sha256

    def quote(name, text):
        received = read_shard(layout, name)
        need(received["status"] == "RESOLVED" and received["packet"]["required"][0]["quote"] == text
             and received["authorizes_action"] is False, f"wrong {name} read")
        return received

    def bad(name, target, receipt):
        read = read_shard(layout, name)
        got = publish_shard(layout, name, target, expected_previous_sha256=receipt)
        need(read["status"] == got.status == "SHARD_UNAVAILABLE" and read["packet"] is None, "unsafe alias or route")

    original, sibling = quote("north", "25 seed trays."), quote("south", "91 seed trays.")
    bad("unregistered", first, receipts["north"])
    missing = read_shard(layout, "NORTH")
    need(missing["status"] == "SHARD_UNAVAILABLE" and missing["packet"] is None, "route alias")

    duplicate = json.loads(raw)
    duplicate["shards"][1]["scope"] = duplicate["shards"][0]["scope"]
    duplicate_path = root / "duplicate.json"
    duplicate_raw = routes.raw_json(duplicate)
    duplicate_path.write_bytes(duplicate_raw)
    try:
        registry.load_layout(duplicate_path, routes.sha(duplicate_raw))
    except registry.ShardUnavailable:
        pass
    else:
        raise RuntimeError("duplicate logical generation accepted")

    controls = {}
    for control, path, install in (
        ("same_writer", north.db_path, lambda dst, _: os.link(south.db_path, dst)),
        ("same_pointer", north.publication_path, lambda dst, _: os.link(south.publication_path, dst)),
        ("same_lock", north.publication_path.with_name(registry.LOCK),
         lambda dst, _: os.link(south.publication_path.with_name(registry.LOCK), dst)),
        ("symlink_writer", north.db_path, lambda dst, _: dst.symlink_to(south.db_path)),
        ("new_inode_same_bytes", north.db_path, lambda dst, old: shutil.copyfile(old, dst)),
    ):
        with alternate(path, install):
            bad("north", first, receipts["north"])
        controls[control] = True
    need(quote("north", "25 seed trays.") == original and quote("south", "91 seed trays.") == sibling,
         "physical identity restoration changed inbound packet")

    # #17 deliberately permits wider local multi-scope writers. A well-formed
    # foreign write therefore tests the added shard snapshot policy, not just
    # JSON parsing or file aliases. Only north becomes unavailable.
    extra = routes.Scope(a.tenant, a.book, "foreign-generation")
    ingest(north.db_path, extra, "other-source", "foreign", 11)
    bad("north", first, receipts["north"])
    need(quote("south", "91 seed trays.") == sibling, "foreign data in north blocked south")
    need(all(routes.sha(x.publication_path.read_bytes()) == receipts[name]
             for name, x in (("north", north), ("south", south))), "failed operations moved publication")
    return {"schema": "og.memory-book-shards.dev-observation/v1", "independent_routes": 2,
            "north_quote": original["packet"]["required"][0]["quote"], "south_quote": sibling["packet"]["required"][0]["quote"],
            "bad_layout_pin_refused": True, "duplicate_scope_refused": True, "unknown_and_case_alias_refused": True,
            "physical_alias_and_migration_controls": controls, "foreign_generation_in_writer_withheld": True,
            "unrelated_shard_read_exact_after_collision": True, "publication_bytes_unchanged": True}


def main():
    with tempfile.TemporaryDirectory(prefix="og-book-shards-") as tmp:
        print(json.dumps(run(Path(tmp).resolve()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
