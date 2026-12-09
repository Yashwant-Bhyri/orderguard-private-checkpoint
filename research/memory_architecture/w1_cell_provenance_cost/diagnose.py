"""Post-hoc trace counts: separate disposable runs, no recorded timing used."""
import json,tempfile
from run import one
out=[]
for depth in (12,48):
    for arm in ('tracked','legacy'):
        with tempfile.TemporaryDirectory(prefix='og-cost-trace-') as td:
            out.append(one(td,arm,depth,diagnose=True)['diagnostic'])
for depth in (12,48):
    b=[x for x in out if x['depth']==depth]
    assert len(b)==2 and b[0]['pre_backdate_business_rows_sha256']==b[1]['pre_backdate_business_rows_sha256']
print(json.dumps(out,indent=2))
