"""Read-only operator transcript for #11's fixed, public fictional evidence enrollment."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import system_one_read as gate

ROLE='evidence-reviewer'
SCOPE='fictional/joined-evidence/paper-work'
KEYS=['purpose/appendix','purpose/root']
# These are host-side, previously frozen packet expectations, never discovered from a replay.
STAGES=(
    ('prior',3,'RESOLVED','ecaccb1e128e31a535043c6229b1234e6d113aa4d55f55f03ab95691ab3dae38'),
    ('lag',5,'UNAVAILABLE','32190a55c509c81f8f058a0751cbbd30b178943ecc527ce8b27d56d48838dd97'),
    ('corrected',5,'RESOLVED','b9a1b5a17da3b97863d8ac42350148bdb9c1cba1816f2f434c14bc8c1bdce2ed'),
)
def read_bounded(path,max_bytes):
    with path.open('rb') as f: b=f.read(max_bytes+1)
    gate.need(len(b)<=max_bytes)
    return b
def render(folder,role,scope,valid_at,prior_cut,later_cut,through):
    gate.need((role,scope,valid_at,prior_cut,later_cut)==(ROLE,SCOPE,46,3,5)
              and through in ('prior','lag','corrected'))
    enrolled={'scope':scope,'claim_key':'purpose/root','valid_at':valid_at,'required_keys':KEYS}
    rows=[]
    for name,cut,status,pin in STAGES:
        raw=read_bounded(folder/(name+'.packet'),gate.MAX_WIRE)
        originals=gate.parse(read_bounded(folder/(name+'.sources'),gate.MAX_ENROLLMENT))
        gate.need(isinstance(originals,dict) and all(gate.token(k) and isinstance(v,str) for k,v in originals.items()))
        view=gate.consume(raw,dict(enrolled,known_cut=cut),pin,source_bytes={k:v.encode() for k,v in originals.items()})
        gate.need(view['status']==status and view['evidence_only'] and view['authorizes_action'] is False)
        if status=='RESOLVED':
            gate.need(view['source_byte_ranges_independently_checked'] is True)
            evidence=view['spans']
        else:
            gate.need('spans' not in view)
            evidence=None
        rows.append({'observation':{'prior':'archived_read','lag':'later_read','corrected':'later_reread'}[name],
                     'known_cut':cut,'status':status,'evidence':evidence})
        if through==name: break
    return {'schema':'orderguard.paper-operator-evidence-transcript/v1','role':role,'scope':scope,'valid_at':valid_at,
            'evidence_only':True,'authorizes_action':False,'owner_intent':'not_established',
            'meaning_of_last_observation':'last enrolled read shown; not wall-clock freshness',
            'observations':rows}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inputs',type=Path,required=True,help='host-selected directory with fixed #11 paper packet/source pairs')
    p.add_argument('--role',required=True);p.add_argument('--scope',required=True)
    for k in ('valid-at','previous-cut','later-cut'):p.add_argument('--'+k,type=int,required=True)
    p.add_argument('--through',choices=['prior','lag','corrected'],required=True)
    a=p.parse_args()
    try: payload=gate.canon(render(a.inputs,a.role,a.scope,a.valid_at,a.previous_cut,a.later_cut,a.through))
    except (ValueError,TypeError,OSError,KeyError,RecursionError,OverflowError):
        print('operator transcript withheld: full enrolled evidence not verified',file=sys.stderr);return 2
    sys.stdout.buffer.write(payload);return 0
if __name__=='__main__': raise SystemExit(main())
