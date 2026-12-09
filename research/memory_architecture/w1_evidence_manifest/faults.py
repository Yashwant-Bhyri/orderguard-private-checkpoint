"""Run four black-box CLI controls in temporary subdirectories of an explicit working root."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from demo import fresh,b

def main(base):
    expected={"corrupted_digest":"artifact_digest_mismatch","false_promotion":"boundary_promotion_or_mismatch",
              "summary_inflation":"claims_do_not_match_distinct_counts","missing_as_zero":"timing_summary_false_precision"}
    results={}
    for name,why in expected.items():
        with tempfile.TemporaryDirectory(dir=base) as tmp:
            fixture=Path(tmp)/"fixture";pin=fresh(fixture)
            if name=="corrupted_digest":
                f=fixture/"effects.jsonl";f.write_bytes(f.read_bytes()+b" ")
            else:
                f=fixture/"manifest.json";m=json.loads(f.read_bytes())
                if name=="false_promotion":m["boundary"]="integrated"
                if name=="summary_inflation":m["counts"]["committed_economic_effects"]=m["counts"]["offered"]
                if name=="missing_as_zero":m["timing"]["queue"].update(measured=2,missing=0)
                f.write_bytes(b(m))
            sub=subprocess.run([sys.executable,"-B",str(Path(__file__).resolve().with_name("check.py")),"--root",str(fixture),"--policy-sha256",pin],
                               stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=10,check=False)
            result=json.loads(sub.stdout)
            results[name]={"cli_exit":sub.returncode,"result":result}
    print(json.dumps(results,indent=2,sort_keys=True))
    return 0 if all(v["cli_exit"]==1 and v["result"]=={"integrity_pass":False,"error":expected[k]} for k,v in results.items()) else 1

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True)
    sys.exit(main(p.parse_args().root))
