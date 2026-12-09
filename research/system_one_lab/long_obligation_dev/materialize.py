"""Rebuild model-facing exports (no labels) and optionally produce frozen finite-reader calibration."""
import argparse,json
from pathlib import Path
from compile import packet,cb,H
def main(base,out,cal=None):
 if out.exists() and any(out.iterdir()):raise ValueError('empty public folder required')
 if cal and cal.exists() and any(cal.iterdir()):raise ValueError('empty calibration folder required')
 qs=json.loads((base/'custody/reviews.json').read_bytes());stats=[];pred=[]
 for v in qs:
  p,s=packet(base,v['case_id'],out/v['case_id']);stats.append(s)
  if cal:
   from finite_reader import assess
   pred.append({'case_id':v['case_id'],'prediction':assess(p)})
 (out/'manifest.json').write_bytes(cb(stats)+b'\n')
 if cal:
  cal.mkdir(parents=True,exist_ok=True);b=b''.join(cb(y)+b'\n' for y in pred)
  (cal/'predictions.jsonl').write_bytes(b);(cal/'predictions.sha256').write_text(H(b)+'\n')
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('public_dir',type=Path);ap.add_argument('--calibration-dir',type=Path);a=ap.parse_args();main(a.base,a.public_dir,a.calibration_dir)
