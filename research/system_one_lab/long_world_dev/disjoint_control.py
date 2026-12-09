"""Public test-only packet export. The only data intervention is HAVEN's previously authored authority twin.
Temporary copy contains public source records and requests only, not a scoring key."""
from pathlib import Path
import json,shutil,tempfile,argparse,sys
from compile import build_packet,cb
def packet(base,changed=False,tier='full',export=None,intervention='authority'):
 qs=json.loads((base/'dev/reviews.json').read_bytes())
 echo=next(q for q in qs if q['case_id']=='08f33739af0a0b')
 if intervention=='floor':
  # Same ECHO proposal at a later explicit cutoff, AFTER the HAVEN floor amendment is knowable.
  echo['case_id']='echo-floor-control-d120';echo['known_by']=echo['decision_at']=next(q['known_by'] for q in qs if q['case_id']=='c259c72e1e6c01')
  pair=[q for q in qs if 'exchange 8 more units' in q['question']]
 elif intervention=='authority':pair=[q for q in qs if q['book']=='HAVEN' and q['question']==echo['question']]
 else:raise ValueError('unknown intervention')
 v=next(q['run'] for q in pair if q['run']!='main')
 if not changed and intervention=='authority':return build_packet(base,echo['case_id'],tier,12,export)
 with tempfile.TemporaryDirectory() as td:
  d=Path(td)/'dev';d.mkdir();shutil.copytree(base/'dev/world',d/'world')
  echo['run']=v if changed else 'main';(d/'reviews.json').write_bytes(cb(qs))
  return build_packet(d.parent,echo['case_id'],tier,12,export)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('base',type=Path);a.add_argument('--arm',choices=['original','changed'],required=True);a.add_argument('--tier',choices=['full','lexical'],default='full');a.add_argument('--export-dir',type=Path);a.add_argument('--intervention',choices=['authority','floor'],default='authority');args=a.parse_args()
 q,stat=packet(args.base,args.arm=='changed',args.tier,args.export_dir,args.intervention);sys.stdout.buffer.write(cb(q)+b'\n');print(json.dumps(stat,sort_keys=True),file=sys.stderr)
