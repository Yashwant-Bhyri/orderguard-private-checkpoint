"""Read only public IC1 coverage examples. This does not open the separate obligation corpus."""
from pathlib import Path
import hashlib,subprocess,json,sys
from evidence_display import inventory
D=Path(__file__).resolve().parent;R=D.parents[1]/'inventory_coverage_dev'
names=['01-complete','06-after-revision-complete','03-equal-count-wrong-scope-same-id-and-quantity']
for name in names:
    trusted=R/'frozen/trusted'/(name+'.json');returned=R/'frozen/returned'/(name+'.json')
    caller=json.loads(trusted.read_bytes())
    p=subprocess.run([sys.executable,'-B',str(R/'verify.py'),'--trusted-query',str(trusted),'--returned',str(returned)],capture_output=True)
    if p.returncode not in (0,2):raise RuntimeError('verifier did not finish')
    o=json.loads(p.stdout)
    if (p.returncode==0)!=(o.get('status')=='verified_complete'):raise ValueError('verifier receipt discrepancy')
    print(json.dumps({'demo':name,'view':inventory(caller['query'],caller['pinned_receipt_sha256'],o)},sort_keys=True,ensure_ascii=False))
