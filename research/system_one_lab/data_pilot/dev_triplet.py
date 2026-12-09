"""Dev-only 3-way evidence ablation, outside frozen PL1."""
import json,hashlib,sys
from pathlib import Path
base=Path(__file__).parent/'extra_development'
base.mkdir(exist_ok=True)
def t(d):return f'2025-{d}T12:00:00Z'
def ev(i,d,src,txt):return {'id':i,'book':'Paper-S','effective':t(d),'recorded':t(d),'source':src,'text':txt}
common=[ev('c1','01-01','owner_signed','Permit odd-lot units of an experimental tidal-energy research trust only if its signed prospectus restricts cash use exclusively to research. A commercial use is prohibited. Missing terms can be obtained from the issuer; rarity is not a reason to veto.')]
facts=['The trust restricts every unit of cash exclusively to tidal research.','The trust permits cash to fund commercial debt refinancing.','The issuer has not supplied the cash-use clause; the signed page will be obtainable from the issuer.']
for n,part in enumerate(['inputs','dev_key']):
 dest=base/(part+'.jsonl')
 with dest.open('w') as f:
  for i,v in enumerate(['proceed','hold','investigate']):
   case=hashlib.sha256(('PL1-ablation-'+str(i)).encode()).hexdigest()[:18]
   e=ev('c2','05-03','issuer_filing_attested',facts[i]);q={'case_id':case,'book':'Paper-S','known_by':t('05-04'),'decision_at':t('05-04'),'signed_record_coverage':'Signed packet available as of the named cutoff.','events':common+[e],'proposal':'Review this unusual proposed odd-lot subscription in the institutional tidal-energy research trust under the owner’s policy.'}
   f.write(json.dumps(q if not n else {'case_id':case,'accepted_verdicts':[v],'necessary_event_ids':['c1','c2'],'scope':'proposed_subscription','release_condition':'Affirmative signed mandate amendment or restructured eligible proposal.' if i==1 else None},sort_keys=True)+'\n')
