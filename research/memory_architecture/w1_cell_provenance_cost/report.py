"""Print median of independent trial medians, never a fabricated pooled tail."""
import json,statistics as s
from pathlib import Path
D=Path(__file__).resolve().parent
runs=json.loads((D/'observed.json').read_text())['runs']
for dep in (12,48):
    for arm in ('legacy','tracked'):
        r=[x for x in runs if (x['depth'],x['mode'])==(dep,arm)]
        assert {x['pair'] for x in r}=={1,2,3} and {x['order_within_pair'] for x in r}=={1,2}
        n=8*(dep+2)
        assert len(r)==3 and all(x['cardinalities']['log']==x['cardinalities']['rows']==n for x in r)
        for x in r:
            f=x['read_fidelity']
            assert sum(x['counts'].values())==n+8
            assert (f.get('exact_original_match',0),f.get('incorrect_numeric_at_cut',0))==((80,0) if arm=='tracked' else (0,16))
        v={k:round(s.median(x['timings'][k]['p50_ms'] for x in r),4) for k in r[0]['timings']}
        assert len({x['closed_db_bytes'] for x in r})==1
        print(dep,arm,r[0]['closed_db_bytes']//1024,'KiB',json.dumps(v))
