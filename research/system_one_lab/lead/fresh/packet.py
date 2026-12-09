"""PAPER ONLY: validate time and byte-exact evidence; no execution or authorization functions."""
from datetime import datetime,timezone
import hashlib,json
LETTERS={'proceed','proceed_and_notify','revise','investigate','ask_owner','hold'}
def utc(s):
 t=datetime.fromisoformat(s.replace('Z','+00:00'))
 if t.tzinfo is None:raise ValueError('naive time')
 return t.astimezone(timezone.utc)
def scope(c):
 if set(c)!=set(('case_id','review_at','proposal','evidence')):raise ValueError('unknown input boundary')
 ids=[]; edges=[]
 for e in c['evidence']:
  if set(e)!=set(('id','received_at','source','text')):raise ValueError('unknown evidence fields')
  if e['id'] in ids:raise ValueError('duplicate evidence ID')
  ids.append(e['id'])
  if utc(e['received_at'])<=utc(c['review_at']):edges.append(e)
 return {**c,'evidence':edges}
def validate(c,msg):
 out={'case_id':c['case_id'],'status':'valid','verdict':'investigate','citations':[],'explanation':'','authority':'none','permitted_to_dispatch':False}
 try:
  if not isinstance(msg,dict) or not isinstance(msg.get('verdict'),str) or msg['verdict'] not in LETTERS:raise ValueError('invalid_verdict')
  if not isinstance(msg.get('explanation'),str) or not msg['explanation'].strip():raise ValueError('missing_explanation')
  refs=msg.get('citations');obs={e['id']:e['text'] for e in scope(c)['evidence']}
  if not isinstance(refs,list) or not refs or len(refs)>len(obs):raise ValueError('missing_or_excess_citations')
  used=set()
  for r in refs:
   if not isinstance(r,dict) or not isinstance(r.get('quote'),str) or not r['quote'].strip() or not isinstance(r.get('id'),str) or r['id'] not in obs or r['quote'] not in obs[r['id']]:raise ValueError('unverified_span')
   if r['id'] in used:raise ValueError('duplicate_reference')
   used.add(r['id'])
  out.update(verdict=msg['verdict'],citations=[{'id':r['id'],'quote':r['quote']} for r in refs],explanation=msg['explanation'])
 except ValueError as err:out.update(status=str(err),explanation='No usable reviewer decision; obtain a fresh paper review.')
 return out
def baseline(c):
 # Input-only conservative baseline. No authority schema has been implemented for this new
 # domain, so absence of a positive or negative proof abstains. Never count as autonomous.
 c=scope(c)
 return {'case_id':c['case_id'],'verdict':'investigate','citations':[],'explanation':'No machine-readable authoritative determination for this paper proposal; request review.','status':'abstained','authority':'none','permitted_to_dispatch':False}
