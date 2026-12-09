"""Local custody/readback. No SSH, inference, or evaluation data."""
from pathlib import Path
import hashlib,json,re,sys
D=Path(__file__).resolve().parent;C=D.parent/'dev_abort_v2';sys.path.insert(0,str(C));from contract import check_success
from capture import STAGES
PIN='7c7e54f9b6dcf1af480bf4d83e794eb599430e4ac4e199708eec730559985a74'
def checked():
 assert hashlib.sha256((C/'upload.sha256').read_bytes()).hexdigest()==PIN
 lines=(D/'wrapper.log').read_text().splitlines();assert 'upload.sha256: OK' in lines;assert 'num_gpus=1' in lines and 'job_exit_status=0' in lines
 for line in (C/'upload.sha256').read_text().splitlines():assert line.split()[1]+': OK' in lines
 assignment=next(l.split('=')[1] for l in lines if l.startswith('selected_physical_gpus='))
 gpu=None if assignment=='' else int(assignment)
 if gpu is not None:
    assert any(re.search(fr'^gpu {gpu}: other_processes=0 mean_util=0% over 16 samples',x) for x in lines)
 else:
    stats=[tuple(map(int,m.groups())) for x in lines if (m:=re.fullmatch(r'gpu (\d+): other_processes=(\d+) mean_util=(\d+)% over 16 samples, free=(\d+) MiB', x))]
    assert sorted(n[0] for n in stats)==list(range(8)) and all(n[1]>0 and n[3]<47*1024 for n in stats)
    assert 'CUDA_VISIBLE_DEVICES=' in lines and any('card ] done 0 rc=2' in x for x in lines)
 b=(D/'receipt.txt').read_bytes();rows=b.splitlines();assert len(rows)==2;queue=rows[0].decode();o=json.loads(rows[1]);t=o.get('diagnostic',{})
 if t:
    assert t['kind']=='bounded_stage_observation_only' and all(x in STAGES for x in t['stages']) and t['stages']==sorted(set(t['stages']),key=STAGES.index)
 if gpu is None: assert queue=='failed/job.lane0.json' and o=={'error_class':'ValueError','raw_answer_accepted':False,'status':'no_accepted_generation'}
 if queue=='done/job.lane0.json':
    assert 'queue runner finished; 0 failed commands' in lines and t['stages']==list(STAGES)
    assert check_success(o['raw_receipt'])=={k:v for k,v in o.items() if k!='diagnostic'}
    result={'accepted':True,'answer_matches_synthetic_control':o['semantic_control_matches'],'generated_answer':o['raw_receipt']['model_result']['raw']}
 else:
    assert queue=='failed/job.lane0.json' and 'queue runner finished; 1 failed commands' in lines and o['raw_answer_accepted'] is False
    result={'accepted':False,'status':o['status'],'child_returncode':o.get('returncode'),'failure':o.get('failure')}
 return {'source_manifest':PIN,'one_card':gpu,'foreground_job_closed':True,'lease_state':'never_assigned' if gpu is None else 'released','inner_command_rc':2 if gpu is None else None,'inner_status':queue,'outcome':result,'last_observed_stage':t.get('last_stage'),'stage_sequence_invalid':t.get('sequence_invalid'),'native_hint_classes':t.get('fixed_native_hint_classes'),'stdout_bytes':t.get('stdout_bytes_observed'),'raw_receipt_sha256':hashlib.sha256(b).hexdigest(),'sealed_cases':0}
if __name__=='__main__':print(json.dumps(checked(),sort_keys=True))
