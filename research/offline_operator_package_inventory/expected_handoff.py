"""Offline expected-side handoff; no stock reads, observations, or launch authority."""
import json
import sys

from .fixture_manifest import manifest_bytes
from .logical_fixture_oracle import digest, wire

SCHEMA = "orderguard.expected-side-handoff/v1"
PURPOSE_MANIFEST_REVISION = "11d9d5e27e5f903eb0abdcb9ee775b3d59d1a102"


def _head(cut):
    return {key: cut[key] for key in ("seq", "head_sha256")}


def _receipt(cut):
    return {key: cut[key] for key in ("receipt_sha256", "full_packet_sha256")}


def artifact_bytes():
    """Express expected comparisons from the pinned oracle, not observed results."""
    frozen = manifest_bytes()
    manifest = json.loads(frozen)
    complete, lag = manifest["lanes"]
    complete_c3 = complete["cuts"][2]
    lag_c3, lag_c4 = lag["cuts"][2:]
    return wire({
        "schema": SCHEMA,
        "classification": "expected_only_not_observed",
        "purpose_manifest_revision": PURPOSE_MANIFEST_REVISION,
        "purpose_manifest_sha256": digest(frozen),
        "purpose_manifest": manifest,
        "expected_comparisons": [
            {
                "lane": "complete",
                "scope": complete["scope"],
                "writer_cut": _head(complete_c3),
                "published_cut": _head(complete_c3),
                "reply_tag": "RESOLVED",
                "current_receipt_pins": _receipt(complete_c3),
                "retained_archive_receipt_pins": None,
            },
            {
                "lane": "lag",
                "scope": lag["scope"],
                "writer_cut": _head(lag_c4),
                "published_cut": _head(lag_c3),
                "reply_tag": "PUBLICATION_LAG",
                "current_receipt_pins": None,
                "retained_archive_receipt_pins": _receipt(lag_c3),
            },
        ],
        "requires_separate_observation": [
            "stock_pointer_frontier_and_publication_identity",
            "actual_writer_cut_reply_and_receipt",
            "legal_sqlite_inventory_and_clean_reopen",
            "enrollment_host_cleanup_custody_and_review",
            "explicit_prep_and_separate_run_decisions",
        ],
    })


def verify_artifact(raw, expected_sha256):
    """Compare to a separately enrolled detached pin and exact local canonical bytes."""
    return (type(raw) is bytes and type(expected_sha256) is str
            and len(expected_sha256) == 64
            and all(c in "0123456789abcdef" for c in expected_sha256)
            and raw == artifact_bytes() and digest(raw) == expected_sha256)


def main(argv=None, stdin=None, stdout=None):
    argv = sys.argv[1:] if argv is None else argv
    stdin = sys.stdin.buffer if stdin is None else stdin
    stdout = sys.stdout.buffer if stdout is None else stdout
    if argv == ["emit"]:
        stdout.write(artifact_bytes())
        return 0
    if len(argv) == 2 and argv[0] == "verify":
        offered = stdin.read(len(artifact_bytes()) + 1)
        return 0 if verify_artifact(offered, argv[1]) else 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
