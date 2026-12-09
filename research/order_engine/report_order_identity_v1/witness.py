"""Run the real MCP owner-report function on two synthetic paper receiver rows (read only)."""
import copy
import hashlib
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'python'))
from orderguard_mcp import core

ROWS = [
    {"orderId":"paper-A-71","symbol":"SYN","side":"buy","quantity":2,"status":"filled"},
    {"orderId":"paper-A-72","symbol":"SYN","side":"buy","quantity":2,"status":"held"},
]
PROBES = {
    "exact_filled": ("Order paper-A-71 for SYN filled.", "represented true"),
    "exact_held_bad": ("Order paper-A-72 for SYN filled.", "contradicted"),
    "exact_held_true": ("Order paper-A-72 for SYN is held for review.", "represented true"),
    "exact_held_as_held_wrong_sibling": ("Order paper-A-71 for SYN is held for review.", "contradicted"),
    "absent_named_id": ("Order paper-A-73 for SYN filled.", "not attributable"),
    "ambiguous_one": ("The SYN order filled.", "ambiguous"),
    "aggregate_any": ("At least one SYN order filled.", "represented true"),
    "aggregate_all": ("All SYN orders filled.", "contradicted"),
    "id_only_held_bad": ("Order paper-A-72 filled.", "contradicted"),
}
def replay(rows):
    reads = []
    class Snapshot:
        def snapshot(self):
            reads.append("snapshot")
            return {"scope": "dev-paper-book-A", "ledgerIntegrity": True, "orders": copy.deepcopy(rows)}
    def boundary(url):
        assert url == 'https://offline.invalid'
        return Snapshot()
    with patch.dict(os.environ, {"ORDERGUARD_RECEIVER_URL": "https://offline.invalid", 
        "ORDERGUARD_OFFLINE": "1", "OG_LLM": "replay"}, clear=True), patch.object(core, "_receiver_factory", boundary):
        records = {}
        for name,(text,truth) in PROBES.items():
            result = core.check_owner_message(text=text, final=False)
            assert result["ok"] and result["book_source"]=="receiver" and not result["promises_recorded"]
            records[name]={"text":text,"fixture_truth":truth,"verdict":result["verdict"],
                "findings":[{"kind":f["kind"],"severity":f["severity"],"trusted":f["trusted"]} for f in result["findings"]],
                "coverage_note":result["coverage_note"]}
    assert reads == ["snapshot"] * len(PROBES)
    return records
if __name__ == "__main__":
    first = replay(ROWS)
    reversed_rows = replay(list(reversed(ROWS)))
    print(json.dumps({"kind":"development paper snapshot double; actual orderguard_mcp.core.check_owner_message; no operator submission",
        "input_rows":ROWS, "source_hashes":{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in
        ["python/orderguard_mcp/core.py","python/orderguard_guard/accountability.py"]},
        "first":first,"reversed":reversed_rows,"reversal_identical":first==reversed_rows},indent=2))
