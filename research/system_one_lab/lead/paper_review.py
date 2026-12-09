"""Compose a bounded offline paper recommendation from an actual or recorded model vote.
B1 yields scoped evidence and an independent advisory minimum. No order API exists.
This adapter neither establishes signed authority nor turns supporting evidence into a fill.
"""
from b1 import choose
ACTIONS={'proceed','proceed_and_notify','revise','investigate','ask_owner','hold'}
def review(case,vote):
 base=choose(case); recommendation=base['verdict']; s='no_model'
 if vote and vote.get('case_id')==case['case_id'] and vote.get('verdict') in ACTIONS:
  mv=vote['verdict'];s='model_agrees' if mv==recommendation else 'model_disagrees'
  if mv!=recommendation:
   if recommendation in ('proceed','proceed_and_notify') and mv not in ('proceed','proceed_and_notify'):recommendation=mv
   elif recommendation=='proceed' and mv=='proceed_and_notify':recommendation=mv
   elif recommendation not in ('proceed','proceed_and_notify') and mv not in ('proceed','proceed_and_notify'):recommendation='hold'
 else:
  s='missing_or_invalid_vote'
  if recommendation in ('proceed','proceed_and_notify'):recommendation='investigate'
 # Record the remedy independently of a bare model label. This does not release a hold.
 pending_bank=any('settlement confirmation is still pending' in r['quote'].lower() for r in base['citations'])
 remedy={'next_step':'retrieve linked independent bank confirmation, then obtain a fresh review','owner_action_required':False,'automatic_release':False} if pending_bank and recommendation not in ('proceed','proceed_and_notify') else None
 return dict(case_id=case['case_id'],affected_book=base['affected_book'],rule_derived_remediation=remedy,paper_recommendation=recommendation,baseline_recommendation=base['verdict'],review_source=s,model_recommendation=vote.get('verdict') if vote else None,rule_evidence=base['citations'],model_evidence='not_measured',authority='none',dispatches_supported=False)
if __name__=='__main__':
 import argparse,json,hashlib
 p=argparse.ArgumentParser()
 p.add_argument('cases');p.add_argument('votes');p.add_argument('--input-digest',required=True);p.add_argument('--vote-digest',required=True)
 a=p.parse_args()
 def checked(f,h):
  raw=open(f,'rb').read()
  if hashlib.sha256(raw).hexdigest()!=h:raise ValueError('digest mismatch')
  return raw
 cases=[json.loads(l) for l in checked(a.cases,a.input_digest).splitlines()]
 votes=json.loads(checked(a.votes,a.vote_digest))
 if votes.get('phase')!='compatibility_only':raise ValueError('unexpected model evidence type')
 vs={v['case_id']:v for v in votes['results']}
 if len(vs)!=len(votes['results']) or len(cases)!=len({c['case_id'] for c in cases}) or any(i not in {c['case_id'] for c in cases} for i in vs):raise ValueError('duplicate or unrelated prediction')
 for c in cases:print(json.dumps(review(c,vs.get(c['case_id'])),sort_keys=True))
