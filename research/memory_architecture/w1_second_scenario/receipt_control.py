"""Predeclared marginal control derived from original frozen tape, with no oracle changes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, hashlib, json, sys
from verify import F,HERE,NAMES,freeze_audit,mutations,require,rows,run_cli,score,stable

def encode(rs):
    return b''.join((json.dumps(r,sort_keys=True,separators=(',',':'))+'\n').encode() for r in rs)
def fixture():
    ans={}
    for n in NAMES:
        rs=rows(F/(n+'.tape.jsonl'))
        prev=rs[8].copy(); prior_echo=rs[20].copy()
        require(prev['id']=='receiver-1' and prior_echo['id']=='delayed-partial','IDs as specified')
        require({k:v for k,v in prev.items() if k not in ('id','seq')}=={k:v for k,v in prior_echo.items() if k not in ('id','seq')},'receipt contents differ beyond identity')
        rs[20]['id']=prev['id']
        ans[n]=rs
    return ans

def check(cli):
    fx=freeze_audit();cases=fixture(); outcomes={}
    with TemporaryDirectory() as tmp:
        for n,rs in cases.items():
            tape=Path(tmp)/(n+'.tape.jsonl');tape.write_bytes(encode(rs))
            exp=rows(F/(n+'.expected.jsonl'))
            x=run_cli(cli,tape);y=run_cli(cli,tape);problems=score(rs,exp,x)
            stable_twice=stable(x)==stable(y)
            outcomes[n]=dict(tape_digest=hashlib.sha256(tape.read_bytes()).hexdigest(),hand_decisions=len(exp),
                individually_matched=sum(not score([t],[e],[o]) for t,o in zip(rs,x) if t['op']=='decision' for e in exp if e['seq']==t['seq']),
                stable_replay=stable_twice,errors=problems,
                mutations_detected=mutations(rs,exp,x) if n=='regranted' and not problems else [],
                ricochet=dict(id_control_seq=21,status=x[20]['status'],reason=x[20]['reason'],post_cutover_seq=28,verdict=x[27]['verdict'],reserved=x[27]['reserved_cents']))
    return {'fixture_manifest_verified':fx['frozen_sha256_verified'],'edit':{'seq':21,'field':'id','before':'delayed-partial','after':'receiver-1'},
            'unchanged_oracle':True,'cases':outcomes,'pass':all(not x['errors'] and x['stable_replay'] for x in outcomes.values())}
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--cli',type=Path,required=True);a.add_argument('--report',type=Path)
    args=a.parse_args();r=check(args.cli);s=json.dumps(r,indent=2,sort_keys=True)+'\n'
    if args.report:args.report.write_text(s)
    print(s,end='');sys.exit(0 if r['pass'] else 1)
