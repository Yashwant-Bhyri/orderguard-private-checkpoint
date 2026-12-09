"""Consume ONLY the integrity-pinned, metadata-only data-worker receipt. Never open dossier contents."""
import hashlib,json
from pathlib import Path
from evidence_display import availability
D=Path(__file__).resolve().parent;PIN='01fe21afe3962b0f3539116171bcfcf7289b642272d0c67e79105ba2026c1afc'
INPUT_MANIFEST='9ba049af67bb384e2f1a95593e1022babddadb558f98b45ceaa41566613f9dc8'
def views(b,admitted):
    if admitted!=PIN or hashlib.sha256(b).hexdigest()!=PIN:raise ValueError('unadmitted_coverage_attestation')
    x=json.loads(b)
    if x.get('schema')!='og.selected-public-evidence.batch/v1' or x.get('manifest_pin')!=INPUT_MANIFEST:raise ValueError('wrong_coverage_boundary')
    ids=set()
    for r in x['results']:
        if r['case_id'] in ids or r['manifest_pin']!=INPUT_MANIFEST or r['schema']!='og.selected-public-evidence.admission/v1' or r['action']!='none':raise ValueError('receipt_identity_or_authority_changed')
        ids.add(r['case_id']);scope=r['scope']
        result=availability(subject=r['case_id'],scope=scope['book'],known=scope['known_by'],effective=scope['decision_at'],
             selected_set_admitted=r['status']=='admitted_selected_set',independent_receipt=r['normalized_receipt_sha256'])
        result['coverage_report_sha256']=PIN;result['public_input_manifest_sha256']=INPUT_MANIFEST;yield result
if __name__=='__main__':
    # This file consists of scope, cutoffs, statuses and hashes, not the case documents.
    b=(D.parents[1]/'long_obligation_admission/public_admission_manifest.json').read_bytes()
    for a in views(b,PIN):print(json.dumps(a,sort_keys=True))
