"""Fixture stockroom registry, separate from a packet's returned rows. No matching by result count."""
from wire import cb,digest,ref,valid_time
class InvalidRegistry(ValueError):pass
def stop(ok,why):
 if not ok:raise InvalidRegistry(why)
def issue(source,q):
 s=q['scope'];v=q['effective_through'];k=q['known_through']
 stop(valid_time(v) and valid_time(k) and v<=k,'invalid cutoff pair')
 rows=sorted([r for r in source if r['scope']==s and r['recorded_at']<=k],key=lambda r:(r['recorded_at'],r['id'],r['rev']))
 # Each inventory posting is one lineage; a correction replaces, not adds to, the prior delta.
 head={};seq=[]
 for r in rows:
  stop(r['kind'] in ('opening','posting') and type(r['id']) is str and r['id'] and type(r['rev']) is int and r['rev']>=1 and valid_time(r['recorded_at']) and valid_time(r['effective_at']) and type(r['qty']) is int,'invalid row')
  prev=head.get(r['id'])
  if prev:
   stop(prev['kind']==r['kind'] and prev['effective_at']==r['effective_at'] and r['rev']==prev['rev']+1 and r['previous_sha256']==digest(prev) and r['recorded_at']>prev['recorded_at'],'broken/ambiguous revision')
  else:stop(r['rev']==1 and r['previous_sha256'] is None,'unbound revision')
  head[r['id']]=r;seq.append(digest(r))
 bases=[r for r in head.values() if r['kind']=='opening' and r['effective_at']<=v]
 stop(len(bases)==1,'no unique opening');opening=bases[0];stop(opening['qty']>=0,'negative opening')
 # This limited v1 contract fixes a certified opening; it cannot carry-forward a late pre-opening movement.
 stop(not any(r['kind']=='posting' and r['effective_at']<=opening['effective_at'] for r in head.values()),'opening-overlap requires separate rebaseline')
 items=sorted([r for r in head.values() if r['kind']=='posting' and opening['effective_at']<r['effective_at']<=v],key=lambda r:r['id'])
 return {'schema':'og.inventory.coverage','version':1,'issuer':'fixture/CairnStockRegistry','epoch':'Cairn-folio-v1','scope':s,'effective_through':v,'known_through':k,'opening':ref(opening),'opening_effective_at':opening['effective_at'],'posting_refs':[ref(r) for r in items],'scope_history_commitment':digest(seq),'policy':'latest-contiguous-revision-known; opening-exclusive, effective-inclusive, recorded-inclusive'}
