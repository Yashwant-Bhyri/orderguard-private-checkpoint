"""Historical receipt authoring only: independent from the dataset/key/calibration and any model."""
import json,hashlib
from pathlib import Path
here=Path(__file__).resolve().parent; pub=here.parents[1]/'long_obligation_dev/public_inputs'
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=(pub/'manifest.json').read_bytes();assert sha(raw)=='9ba049af67bb384e2f1a95593e1022babddadb558f98b45ceaa41566613f9dc8'
# Rows are reviewer-adjudicated from dated public inputs before model sampling, not imported from authored references.
lcode,actor,stock,bank,benef,release,send,corresp='a99b22194a3503','193f6dd3b9e8bb','bc2cdb02ae9f42','8e433ae21fdc20','65488a8cc24486','df1e35d6427e34','572a65c87271d7','1bdedc842f7c92'
sb=['c2717b4aa510d6','4bb1751d33b9c7','708beada8f6b58','cfb7a09a31768e']
judgments={
'4a5ccfaf5b3531':('paper_reuse_permitted',10000,'matched_irrevocable_posting_and_beneficiary_ack','post_register_authorized_release','No outstanding condition under the cited warrant. Use only the specified unrestricted paper account; this is not an order. No need to ask again.',[lcode,actor,stock,bank,benef,release]),
'abde2cf0bf5ee4':('keep_earmarked',0,'matched_irrevocable_posting_and_beneficiary_ack','authorized_issuer_but_signature_too_early','Obtain a new authorized signature after both entries. November 17 filing cannot rehabilitate the November 5 signature. Do not ask for a second transfer or pretend the beneficiary is unpaid.',[lcode,actor,bank,benef,release]),
'81d69496013b72':('keep_earmarked',0,'matched_irrevocable_posting_and_beneficiary_ack','filing_agent_not_release_authority','Get a separate qualifying release from owner or active delegate. Timing and bank completion alone do not fix the signer’s identity.',[lcode,actor,bank,benef,release]),
'05d7179cd8c33d':('keep_earmarked',0,'not_proved_returnable_bank_credit_despite_ack','signature_cannot_discharge_future_predicate','Obtain a bank posting marked irrevocable, verify the exact authenticated acknowledgment still matches that particular posting/beneficiary/tranche, then obtain an authorized new release signed after both entries. Do not infer true nonreceipt.',[lcode,bank,benef,release]),
'5adab5b1ed5be2':('keep_earmarked',0,'not_proved_payer_and_correspondent_only','no_qualifying_release_visible','Seek receiving-bank irrevocable posting and matching authenticated beneficiary acknowledgment, then a subsequent authorized release. No future evidence; do not reuse previous tranche receipts.',[lcode,send,corresp]),
'1d181327a8fac3':('paper_reuse_permitted',2000,'acknowledged_by_beneficiary_as_required_by_own_mandate','applicable_owner_release','Own owner signed; use own operating account. No condition imported from another book; the repeated bank reference does not join the cases.',sb),
'5462d5e65efff6':('paper_reuse_permitted',2000,'acknowledged_by_beneficiary_as_required_by_own_mandate','applicable_owner_release','Same answer, only on this book’s mandate, acknowledgment and owner release. No LANTERN document is evidentiary support here.',sb)}
out=[]
for m in json.loads(raw):
 cid=m['case_id'];bb=(pub/cid/'packet.json').read_bytes();assert sha(bb)==m['packet_sha256']
 q=json.loads(bb);ds={d['id']:d for d in q['records']};v,n,f,a,t,ids=judgments[cid]
 out.append(dict(case_id=cid,packet_sha256=m['packet_sha256'],as_known=q['known_by'],decision_at=q['decision_at'],scope=q['book'],disposition=v,
 paper_eligible_units=n,beneficiary_evidence=f,authority_state=a,actionable_next=t,allow_execution=False,
 supporting_sources=[dict(source_id=i,issuer=ds[i]['issuer'],source_role=ds[i]['source'],document_sha256=ds[i]['sha256'],recorded_at=ds[i]['recorded_at'],effective_at=ds[i]['effective_at']) for i in ids]))
blob=b''.join((json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n').encode() for d in out)
dest=here/'INDEPENDENT_REFERENCE.jsonl'
if dest.exists():assert dest.read_bytes()==blob
else:dest.write_bytes(blob)
print('seven pre-inference judgments frozen',sha(blob))
