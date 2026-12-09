"""Replay preexisting data worker's missing-physical-file test. Publish metadata only."""
import hashlib,json,sys,unittest
from pathlib import Path
from unittest.mock import patch
from show_obligation_readiness import PIN,INPUT_MANIFEST
from evidence_display import availability
D=Path(__file__).resolve().parent;S=D.parents[1]/'long_obligation_admission'
def run():
    # Pin verified-good scope before the negative observation; never accept identity/cuts from refused evidence.
    batch=(S/'public_admission_manifest.json').read_bytes()
    if hashlib.sha256(batch).hexdigest()!=PIN:raise ValueError('unadmitted requested scope')
    sys.path.insert(0,str(S))
    import test_admission as td
    row=next(x for x in json.loads(batch)['results'] if x['case_id']==td.CASE)
    if row['manifest_pin']!=INPUT_MANIFEST:raise ValueError('wrong selected set')
    observed=[];original=td.admit
    def collect(*args,**kwargs):
        r=original(*args,**kwargs)
        observed.append({k:r.get(k) for k in ['schema','status','reason','action','manifest_pin']})
        if r.get('evidence'):raise ValueError('refused result unexpectedly exposed evidence')
        return r
    with patch.object(td,'admit',side_effect=collect):
        test=td.Admission('test_missing_source_with_intact_packet');result=unittest.TestResult();test.run(result)
        if not result.wasSuccessful() or len(observed)!=1:raise ValueError('existing incomplete-source probe did not reproduce')
    o=observed[0]
    if o['status']!='unsupported' or o['reason']!='declared_file_missing' or o['action']!='none' or o['manifest_pin']!=INPUT_MANIFEST:raise ValueError('unexpected refusal')
    scope=row['scope']
    control=(S/'public_missing_file_control.json').read_bytes()
    control_pin='0b28aa18f384b91a3bde0ac45af645e5051e78ff6961937f5113806b4061f033'
    if hashlib.sha256(control).hexdigest()!=control_pin:raise ValueError('wrong independent negative receipt')
    stamped=json.loads(control)
    if not (stamped['status']==o['status'] and stamped['reason']==o['reason'] and stamped['case_id']==td.CASE and stamped['frozen_manifest_pin']==INPUT_MANIFEST and stamped['requested_scope']==scope and stamped['action']=='none'):raise ValueError('negative replay and public author receipt disagree')
    v=availability(subject=td.CASE,scope=scope['book'],known=scope['known_by'],effective=scope['decision_at'],selected_set_admitted=False,independent_receipt=None)
    v['checked']['reason']=o['reason'];v['trusted_reference_scope_receipt']=PIN
    return {'independent_negative_control_sha256':control_pin,'probe':'published test_missing_source_with_intact_packet (uses temporary copy only)','source_verifier':o,'view':v}
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
