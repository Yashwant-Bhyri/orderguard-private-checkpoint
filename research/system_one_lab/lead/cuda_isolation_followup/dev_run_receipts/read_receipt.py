"""Offline collection check. A started job or outer exit alone is not a generation."""
from pathlib import Path
import hashlib,json,re,sys
D=Path(__file__).resolve().parent;C=D.parent/'dev_checkpoint_capsule';sys.path.insert(0,str(C));from contract import check_success
PIN='ef3ae977bec682c8cf70b87a9cede62385aa21b8d0f2be0125c2dc51256c0d4b'
def check():
 assert hashlib.sha256((C/'upload.sha256').read_bytes()).hexdigest()==PIN
 log=(D/'wrapper.log').read_text();lines=log.splitlines();assert 'upload.sha256: OK' in lines
 assert all(s.split()[1]+': OK' in lines for s in (C/'upload.sha256').read_text().splitlines())
 assert 'num_gpus=1' in lines and 'job_exit_status=0' in lines
 selected=next(int(l.split('=')[1]) for l in lines if l.startswith('selected_physical_gpus='))
 assert re.search(fr'gpu {selected}: other_processes=0 mean_util=0% over 16 samples',log)
 b=(D/'receipt.txt').read_bytes();lines=b.splitlines();assert len(lines)==2
 mark=lines[0].decode();o=json.loads(lines[1])
 if mark=='done/job.lane0.json':
    assert 'queue runner finished; 0 failed commands' in log and o['status']=='generation_received'
    assert check_success(o['raw_receipt'])==o
    result={'accepted_generation':True,'raw_answer':o['raw_receipt']['model_result']['raw'],'semantic_control_matches':o['semantic_control_matches'],'boundary_checks':len(o['raw_receipt']['checks']),'loaded_revision':o['committed_model_revision']}
 else:
    assert mark=='failed/job.lane0.json' and 'queue runner finished; 1 failed commands' in log and o.get('raw_answer_accepted') is False
    result={'accepted_generation':False,'failure':o}
 return {'scope':'single independent-from-seven fictional DEV prompt','selected_card':selected,'raw_receipt_sha256':hashlib.sha256(b).hexdigest(),'inner_queue':mark,'wrapper_closed':True,'upload_manifest_sha256':PIN,'outcome':result,'seven_cases_run':0}
if __name__=='__main__':print(json.dumps(check(),sort_keys=True))
