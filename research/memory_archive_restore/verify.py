"""One offline CLI export/open of an independently acknowledged synthetic snapshot."""
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_book_shards.entrypoints import publish_shard, read_shard
from ..memory_book_shards.verify import fixture
from ..memory_native_tool import server as native
from ..memory_source_intake.intake import Enrollment, Event, Intake
from ..memory_source_intake.verify import selected
from .cli import ACK, IMAGE, META, OPERATION, RECEIPT


def need(ok, why):
    if not ok:
        raise RuntimeError(why)


def call(command, args, status, code):
    got = subprocess.run([sys.executable, "-B", "-m", "research.memory_archive_restore.cli",
                          command, *map(str, args)], capture_output=True, timeout=20)
    need(got.returncode == code and not got.stderr, f"{command} did not exit {code}: {got.stdout!r}")
    response = json.loads(got.stdout)
    need(response["schema"] == OPERATION and response["status"] == status
         and response["archive_only"] is True and response["authorizes_resume"] is False
         and response["authorizes_publish"] is False and response["authorizes_action"] is False
         and b"seed trays" not in got.stdout and b"required" not in got.stdout,
         f"{command}: unexpected status, evidence, or authority")
    return response


def run(root):
    a = routes.Scope("fictional-archive", "fir", "north-1")
    b = routes.Scope(a.tenant, "fern", "south-1")
    first, first_pin = fixture(root, "north", a, 25)
    other, other_pin = fixture(root, "south", b, 91)
    manifest = root / "layout.json"
    bound_metadata = routes.raw_json(registry.make_layout(root, {"north": ("north", first_pin),
                                                                "south": ("south", other_pin)}))
    manifest.write_bytes(bound_metadata)
    layout_pin = routes.sha(bound_metadata)
    layout = registry.load_layout(manifest, layout_pin)
    north, south = (registry.resolve(layout, s) for s in ("north", "south"))
    for name, front in (("north", first), ("south", other)):
        need(publish_shard(layout, name, front, expected_previous_sha256=None, initialize=True).status == "PUBLISHED",
             "source publication missing")

    def acknowledge(bound, path):
        scope, producer = bound.spec.scope, bound.spec.producer
        with Intake(bound.db_path, Enrollment(scope, producer)) as writer:
            packet = writer.read_current(3, ("review",), optional_limit=0, archive=True)
        need(packet["status"] == "RESOLVED", "ack source lacked exact previously observed packet")
        raw = routes.raw_json({"schema": ACK, "producer": producer, **packet["cut"],
                               "receipt_sha256": packet["receipt_sha256"]})
        path.write_bytes(raw)
        return routes.sha(raw), routes.raw_json(packet)

    ack = root / "north-ack.json"
    foreign_ack = root / "south-ack.json"
    ack_pin, expected = acknowledge(north, ack)
    foreign_pin, _ = acknowledge(south, foreign_ack)
    before_db = north.db_path.read_bytes()
    sibling = read_shard(layout, "south")
    source = ["--layout", manifest, "--layout-sha256", layout_pin, "--shard", "north"]
    auth = ["--ack", ack, "--ack-sha256", ack_pin]
    south_auth = ["--ack", foreign_ack, "--ack-sha256", foreign_pin]
    exported_dir = root / "archive"
    exported = call("export", source + auth + ["--destination", exported_dir], "EXPORTED", 0)
    exported_image = (exported_dir / IMAGE).read_bytes()
    exported_meta = (exported_dir / META).read_bytes()
    need(routes.sha(exported_image) == exported["image_sha256"]
         and routes.sha(exported_meta) == exported["manifest_sha256"]
         and before_db == north.db_path.read_bytes(), "archive export touched source or handed out wrong pins")

    target = root / "never-export"
    call("export", source + south_auth + ["--destination", target], "SOURCE_SCOPE_MISMATCH", 2)
    need(not target.exists(), "wrong scope created destination")
    _ = call("export", source + auth + ["--destination", exported_dir], "DESTINATION_EXISTS", 2)
    need((exported_dir / IMAGE).read_bytes() == exported_image, "export overwrote immutable image")
    with Intake(north.db_path, Enrollment(a, north.spec.producer)) as writer:
        text = "Fictional revised limit: 15 seed trays."
        e = Event(a, north.spec.producer, "after-export", "limit", "revision", text, selected(text, text),
                  target_arrival_id="source-north")
        need(writer.ingest(e).status == "APPLIED", "live writer did not advance")
    call("export", source + auth + ["--destination", target], "SOURCE_FRONTIER_CHANGED", 2)
    need(not target.exists() and read_shard(layout, "north")["status"] == "PUBLICATION_LAG",
         "old export was mistaken for current after writer advance")
    retained = ["--manifest-sha256", exported["manifest_sha256"], "--image-sha256", exported["image_sha256"]]
    restored = root / "restore"
    reopened = call("open", auth + retained + ["--archive", exported_dir, "--destination", restored],
                    "ARCHIVE_OPENED", 0)
    need(reopened["receipt_sha256"] == exported["receipt_sha256"] and (restored / RECEIPT).read_bytes() == expected
         and (restored / IMAGE).read_bytes() == exported_image, "archive did not preserve exact observed receipt/image")
    bad = root / "never-open"
    missing = root / "missing-image"
    missing.mkdir()
    (missing / META).write_bytes(exported_meta)
    for pointer, args in ((exported_dir, south_auth + retained),
                          (exported_dir, auth + ["--manifest-sha256", "7"*64, "--image-sha256", exported["image_sha256"]]),
                          (missing, auth + retained)):
        _ = call("open", args + ["--archive", pointer, "--destination", bad], "ARCHIVE_VERIFICATION_FAILED", 2)
        need(not bad.exists(), "invalid archive opened or created destination")
    call("open", auth + retained + ["--archive", exported_dir, "--destination", restored], "DESTINATION_EXISTS", 2)
    no_current = native.read_current(restored / IMAGE, north.enrollment, north.publication_path)
    need(no_current["status"] == "SCOPED_WRITER_UNAVAILABLE" and no_current["packet"] is None,
         "restored image could serve the old writer's current evidence")

    fake = root / "no-live-reattach"
    fake.mkdir()
    shutil.copyfile(restored / IMAGE, fake / registry.WRITER)
    shutil.copyfile(north.db_path.parent / registry.ENROLLMENT, fake / registry.ENROLLMENT)
    (fake / registry.LOCK).touch()
    try:
        registry.make_layout(root, {"not-a-writer": ("no-live-reattach", first_pin)})
    except (registry.ShardUnavailable, ValueError):
        pass
    else:
        raise RuntimeError("archive could be attached as a writer")
    need(read_shard(layout, "south") == sibling and manifest.read_bytes() == bound_metadata,
         "archive opening changed live layout or sibling")
    return {"schema": "og.memory-archive.dev-observation/v1", "source_export_same_pinned_cut": first.committed_seq,
            "receipt_reopened_exact": True, "image_copy_exact": True, "whole_image_not_scrubbed": True,
            "no_live_producer_enrollment": True, "current_reader_refused_archive": True, "live_attach_refused": True,
            "no_overwrite": True, "wrong_scope_missing_image_wrong_pin_refused": True,
            "old_source_export_refused_after_later_commit": True, "live_layout_and_sibling_unchanged": True}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-memory-archive-verify-") as tmp:
        print(json.dumps(run(Path(tmp).resolve()), indent=2, sort_keys=True))
