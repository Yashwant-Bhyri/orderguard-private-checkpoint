"""Read one local source + claimed fact list from stdin; no cache, model, or network.
Input: {"text": "...", "facts": [{"name":..., "value":..., "unit":..., "period":..., "entity":..., "quote":...}]}
Output: the actual T24 downstream fact projection and its attached admission receipt.
"""
from pathlib import Path
import json
import sys

T24 = Path(__file__).resolve().parent
sys.path.insert(0, str(T24.parents[1]))
from og_s1.extract import Fact
from common import apply_facts


def unique(pairs):
    result = {}
    for key,val in pairs:
        if key in result:
            raise ValueError("ambiguous duplicate field")
        result[key] = val
    return result


def main():
    try:
        data = json.load(sys.stdin, object_pairs_hook=unique)
        text, rows = data["text"],data["facts"]
        if not isinstance(text,str) or not isinstance(rows,list) or any(not isinstance(row,dict) for row in rows):
            raise ValueError("expected text and a list of fact objects")
        facts = [Fact.from_dict(row) for row in rows]
        doc = apply_facts({"documents":[{"text":text}]},{text:facts})["documents"][0]
        print(json.dumps({"facts":doc["facts"], "admission":doc["fact_admission"]},indent=2,allow_nan=False))
    except (TypeError,ValueError,KeyError,OverflowError):
        print("Input could not be decoded unambiguously; no admission emitted.",file=sys.stderr)
        return 2
    return 0


if __name__=="__main__":
    raise SystemExit(main())
