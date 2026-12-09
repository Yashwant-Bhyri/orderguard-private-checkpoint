#!/usr/bin/env python3
"""Reproducible acceptance; CLI boundary only. No import of candidate or reference generator."""
import argparse,json,pathlib,re,subprocess,sys,tempfile
from score import D,PIN,check,digest,frozen,inputs
CANDIDATE=D.parent/'w1_integrated_harness/harness.py'
def clean_run_metadata(obj):
 if isinstance(obj,dict):return {k:clean_run_metadata(v) for k,v in obj.items() if k!='elapsed_ns'}
 if isinstance(obj,list):return [clean_run_metadata(v) for v in obj]
 return obj
def run(out):
 frozen();sh=digest(CANDIDATE.read_bytes());all_results=[]
 for case in ('capacity','evidence_closed','identity'):
  t,l=inputs(case);obs1=None;d= D/('frozen' if case=='capacity' else 'supplemental')
  for i in (1,2):
   c=subprocess.run([sys.executable,'-B',str(CANDIDATE),str(d/(case+'.tape.jsonl'))],capture_output=True,timeout=15)
   if c.returncode:raise RuntimeError(f'{case}: candidate returned {c.returncode}: '+repr(c.stderr[:180]))
   obs=[json.loads(row) for row in c.stdout.splitlines()];sc=check(t,l,obs)
   if i==1:
    obs1=clean_run_metadata(obs)
    if out:(out/(case+'.jsonl')).write_bytes(c.stdout)
   else:matches=obs1==clean_run_metadata(obs)
  incorrect={err['seq'] for err in sc['failures']}
  verdict_failures={err['seq'] for err in sc['failures'] if err['check']=='verdict'}
  all_results.append(dict(case=case,runner_exit=0,semantic_replay_match=matches,
      all_assertions_pass=sc['pass'],decision_traces=len(l),dispositions_matching=len(l)-len(verdict_failures),fully_matching_decisions=len(l)-len(incorrect),
      failure_checks=sc['failures'],wire_rows=len(t)))
 if digest(CANDIDATE.read_bytes())!=sh:raise RuntimeError('candidate changed during run')
 result=dict(oracle_manifest=PIN,supplemental_manifest=digest((D/'supplemental/SHA256.json').read_bytes()),candidate_entrypoint_sha256=sh,
      scorer_sha256=digest((D/'score.py').read_bytes()),python=sys.version.split()[0],run_kind='cold subprocess per repetition, warm OS; no model, broker or API',cases=all_results)
 if out:(out/'report.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2))
 return int(not all(r['all_assertions_pass'] and r['semantic_replay_match'] for r in all_results))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--save',help='new folder basename inside this acceptance directory, never overwrites');a=p.parse_args()
 out=None
 if a.save:
  if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,50}',a.save):p.error('new simple directory name required')
  out=D/a.save;out.mkdir()
 sys.exit(run(out))
