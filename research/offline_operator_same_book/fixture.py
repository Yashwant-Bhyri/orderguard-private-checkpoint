"""Emit one framed fictional observation; never query or publish to Memory."""
import json
import sys

SCOPE = {
    "tenant": "storybook",
    "book": "reed-harbor",
    "generation": "g2",
    "shard": "west",
    "review": "pontoon-register",
    "request": "current-depth-and-mooring",
    "effective_tick": 611,
    "writer_seq": 8,
    "writer_head": "e4670bbabd86b7304830488b3fd3bdc7431e6ce6f7e6e4ce6e756df084cb1826d",
}
OLD = "e7ecbde159038bd964b8ebd27563b3dd747c8d4fad3fbaa61f4d7fda3da12588f"
NEW = "c262329379d7f2869a62c3480b7f82d065c14ab4d155907add40988af5e4942bd"
ARCHIVE = [
    {"start": 3, "end": 15, "quote": "OLD-DEPTH 4m"},
    {"start": 6, "end": 17, "quote": "OLD-MOOR 17"},
]
CURRENT = [
    {"start": 3, "end": 15, "quote": "NEW-DEPTH 5m"},
    {"start": 6, "end": 17, "quote": "NEW-MOOR 23"},
]


def observation(label):
    if label not in {"lag", "current", "stale", "sibling"}:
        raise ValueError("unsupported synthetic fixture label")
    return {
        "scope": {**SCOPE, **({"book": "reed-harbor-sibling"} if label == "sibling" else {})},
        "publication": {
            "sequence": 6 if label in {"lag", "stale"} else 8,
            "pointer": OLD if label in {"lag", "stale"} else NEW,
        },
        "required": None if label == "lag" else ARCHIVE if label == "stale" else CURRENT,
    }


def main():
    if len(sys.argv) != 2:
        raise SystemExit("expected exactly one fixture label")
    label = sys.argv[1]
    raw = json.dumps(observation(label), ensure_ascii=True, separators=(",", ":")).encode("ascii")
    # Both negative controls use the same fresh recheck envelope label.
    phase = "lag" if label == "lag" else "current"
    sys.stdout.buffer.write(f"OG-SAME-BOOK/1 {phase} {len(raw)}\n".encode("ascii") + raw + b"\n")


if __name__ == "__main__":
    main()
