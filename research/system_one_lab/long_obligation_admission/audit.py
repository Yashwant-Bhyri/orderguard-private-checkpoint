"""Read only the original PUBLIC case folders. Persist verdict-free admission summaries and their commitment."""
import json,hashlib
from pathlib import Path
from admission import admit,ORIGINAL_MANIFEST_PIN,sha
B=Path(__file__).parent
PUB=B.parent/'long_obligation_dev'/'public_inputs'
def canon(q):return json.dumps(q,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()+b'\n'
def run():
 b=(PUB/'manifest.json').read_bytes();assert sha(b)==ORIGINAL_MANIFEST_PIN
 mm=json.loads(b);assert len(mm)==7
 full=[];brief=[];pending=0;n=0
 for s in mm:
  r=admit(PUB,s['case_id'],ORIGINAL_MANIFEST_PIN);assert r['status']=='admitted_selected_set'
  full.append(r);br={k:v for k,v in r.items() if k!='evidence'};br['normalized_receipt_sha256']=sha(canon(r));brief.append(br)
  pending+=sum(e['temporal_class']=='known_not_yet_effective' for e in r['evidence']);n+=len(r['evidence'])
 return {'schema':'og.selected-public-evidence.batch/v1','manifest_pin':ORIGINAL_MANIFEST_PIN,'results':brief},n,pending
if __name__=='__main__':
 b,n,p=run();f=B/'public_admission_manifest.json';f.write_bytes(canon(b))
 print('admitted case packets:',len(b['results']),'selected source occurrences:',n,'known-before-effective occurrences:',p,'batch SHA256:',sha(f.read_bytes()))
