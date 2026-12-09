"""Public historical miss and compatibility consequences. Not a blind score."""
import hashlib,json,subprocess,sys
from pathlib import Path
D=Path(__file__).resolve().parent;old=D.parent/'paper_intent_router_missing_evidence_v1/router.py'
def run(p,qs):
    return json.loads(subprocess.check_output([sys.executable,"-I","-B",str(p),*qs]))
def compare():
    cases={
        'latest_then_earliest':['What did the Ash source propose in the latest inbox?','What did the source propose in the earliest recorded inbox?'],
        'explicit_pair':['Ash: source proposal at the latest cut?','Compare the earliest and latest source proposals in the named inbox.'],
        'calendar_time_not_in_the_registry':['Ash: the latest source proposal?','What did the inbox contain before the owner called?'],
        'deliberate_cold_start_cost':['Ash source proposal?','Latest captured cut?'],
        'two_local_receiver_reads':['Maple: compare both enrolled snapshots of the local receiver.'],
    }
    return {'status':'disclosed problem and locally authored illustrative checks only',
     'cases':{k:{'turns':qs,'previous':run(old,qs),'temporal':run(D/'router.py',qs)} for k,qs in cases.items()}}
if __name__=='__main__':print(json.dumps(compare(),indent=2,ensure_ascii=False))
