"""Emit only accepted inert plan bytes for the standalone synthetic rehearsal."""
import json
from pathlib import Path
import sys

from ..offline_operator_package_inventory.prep_verify import BOOTSTRAP, ENTRY, SCHEMA
from ..offline_operator_pure_join.compose import asset_name, prepare_synthetic_pair
from ..offline_operator_pure_join.oracle import LANES, digest, json_bytes, lane_material


def approval(pins):
    src = "inert:/source"
    return {
        "schema": SCHEMA, "stage": "PREP",
        "nomination": {
            "entry_path": ENTRY, "entry_origin": src + "/" + ENTRY,
            "entry_sha256": "7fc3c3a4610f1d8b35aa38811355ca031ff3c6945d9866521190c87d49ec2e2f",
            "bootstrap_path": BOOTSTRAP, "bootstrap_origin": src + "/" + BOOTSTRAP,
            "bootstrap_sha256": "db8a1fd2df5d0b7ffa7977705e0e3b31eddd8be7402ecf54f268edac7eedafa6",
        },
        "host_profile": {"identity": "fictional_kiln", "architecture": "inert_arch", "policy_sha256": "c" * 64},
        "interpreter": {"origin": "inert:/stdlib/python", "sha256": "1" * 64, "abi": "inert-abi",
                        "stdlib_sha256": "2" * 64,
                        "sqlite": {"origin": "inert:/stdlib/sqlite", "sha256": "3" * 64, "journal_mode": "DELETE"}},
        "dependencies": [],
        "search_roots": [{"origin": "inert:/stdlib", "role": "runtime", "sha256": "2" * 64},
                         {"origin": src, "role": "source", "sha256": "4" * 64}],
        "assets": [{"origin": asset_name(lane), "mode": "READ", "sha256": pins[lane]["asset"]} for lane in LANES],
        "command": {"entry": ENTRY, "operation": "prepare_fake_healthy_lag", "dispatch": "injected_only", "children": []},
        "expected_plans": {lane + "_sha256": pins[lane]["plan"] for lane in LANES},
    }


def main():
    pins = json.loads(Path(__file__).with_name("pins.json").read_bytes())
    approved = json_bytes(approval(pins))
    observed = json_bytes(approval(pins))  # Separate injected synthetic facts, not host measurement.
    signed = {
        lane: (json_bytes(lane_material(lane)), pins[lane]["tag"]) for lane in LANES
    }
    pair = prepare_synthetic_pair(approved, digest(approved), read_facts=lambda: observed, read_envelope=signed.__getitem__)
    frames = []
    for lane in LANES:
        payload = getattr(pair, lane)
        if not 0 < len(payload) <= 4096 or digest(payload) != pins[lane]["plan"]:
            raise ValueError("synthetic pure plan does not match fixed rehearsal pin")
        frames.append(f"OG-PREP-REHEARSAL/1 {lane} {len(payload)}\n".encode("ascii") + payload + b"\n")
    sys.stdout.buffer.write(b"".join(frames))


if __name__ == "__main__":
    main()
