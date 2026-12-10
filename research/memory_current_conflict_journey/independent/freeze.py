"""Pure fixture generator. No imports from OrderGuard. Run once prior to review observations."""
import hashlib,json
from pathlib import Path
def h(b):return hashlib.sha256(b).hexdigest()
inputs=[
 ('parcel-cap/charter','charter','Note de dépôt: calendrier de classe C.','classe C','tenant/orchard/lychee'),
 ('parcel-cap/guide','guide','Résumé: créneau 27 cageots.\nÉtiquette: créneau 27 cageots.','créneau 27 cageots','tenant/orchard/lychee'),
 ('parcel-cap/oral','oral','仮記録: 31 caisses.\n確認: 仮記録: 31 caisses.','仮記録: 31 caisses','tenant/orchard/lychee'),
 ('parcel-cap/next','next','Facture de correction: 33 caisses.','33 caisses','tenant/orchard/lychee')]
records=[]
for sid,rev,body,q,book in inputs:
    b=body.encode();u=q.encode();start=b.rindex(u);records.append(dict(source_id=sid,revision=rev,book=book,source=body,source_sha256=h(b),expected_quote=q,start=start,end=start+len(u),span_sha256=h(u)))
obj=dict(pin='2f02fa432619bfb3af8ecde907672c2b0eced87b',book='tenant/orchard/lychee',stream='fictional/receiving/lychee-v2',claim='parcel-cap',effective=11,write_cut=4,records=records,
 expectation={'current_conflict':'AMBIGUOUS_EVIDENCE; evidence null; no action','static_pair':['guide','oral'],'static_never_current':True,'if_unbound':'unsupported at current; zero quotes as current; no winner','observer_writes':0,'observer_retry_publish':0,'controls':'missing, unreadable export, wrong scope, dependency absent, one-byte-over budget: all-or-none diagnostic no current quotes; do not return verified counts','writer_order':'after preparing static pair/initial current read, child commits single next source. Fresh current must reject old publication. Old export remains historical. Fixture publishes newly enrolled still-disputed guide+next at cut 5; operative field must stay empty.'})
p=Path(__file__).with_name('frozen.json')
if p.exists():raise SystemExit('already frozen')
p.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
