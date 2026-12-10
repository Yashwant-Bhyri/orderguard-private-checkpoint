"""Host selects one source-backed Memory shard outside its read-only MCP session."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from ..memory_native_tool import server as native
from ..memory_publication import publisher
from .registry import ShardUnavailable, load_layout, resolve, snapshot_validator


def read_shard(layout, shard_id):
    try:
        binding = resolve(layout, shard_id)
    except ShardUnavailable:
        return native.envelope("SHARD_UNAVAILABLE")
    return native.read_current(binding.db_path, binding.enrollment, binding.publication_path,
                               validate_snapshot=snapshot_validator(layout, binding))


def publish_shard(layout, shard_id, target, **kwargs):
    try:
        binding = resolve(layout, shard_id)
    except ShardUnavailable:
        return publisher.Result("SHARD_UNAVAILABLE")
    return publisher.publish(binding.db_path, binding.enrollment, binding.publication_path, target,
                             validate_snapshot=snapshot_validator(layout, binding), **kwargs)


def mcp_for(layout, shard_id):
    binding = resolve(layout, shard_id)
    return native.server(binding.db_path, binding.enrollment, binding.publication_path,
                         read=lambda: read_shard(layout, shard_id))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for name in ("mcp", "publish"):
        cmd = sub.add_parser(name, allow_abbrev=False)
        cmd.add_argument("--layout", type=Path, required=True)
        cmd.add_argument("--layout-sha256", required=True)
        cmd.add_argument("--shard", required=True)
        if name == "publish":
            cmd.add_argument("--sequence", type=int, required=True)
            cmd.add_argument("--head-sha256", required=True)
            prev = cmd.add_mutually_exclusive_group(required=True)
            prev.add_argument("--initialize", action="store_true")
            prev.add_argument("--previous-sha256")
    a = p.parse_args(argv)
    try:
        layout = load_layout(a.layout, a.layout_sha256)
        if a.action == "mcp":
            mcp_for(layout, a.shard).run(transport="stdio")
            return 0
        result = publish_shard(layout, a.shard, native.Frontier(a.sequence, a.head_sha256),
                               expected_previous_sha256=a.previous_sha256, initialize=a.initialize)
    except (ShardUnavailable, ValueError):
        print("native Memory shard: host enrollment unavailable", file=sys.stderr)
        return 2
    print(json.dumps(asdict(result), sort_keys=True))
    return 0 if result.status in ("PUBLISHED", "ALREADY_PUBLISHED") else 2


if __name__ == "__main__":
    raise SystemExit(main())
