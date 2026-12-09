"""Offline custodian packaging. Whitelist contents; do not sync the project or expose its directories."""
import argparse,json,shutil,tempfile,sys,subprocess
from pathlib import Path
import stage
from protocol import h,canon
D=Path(__file__).resolve().parent;LOCK='2f0b2920f58dbe99b5436e2cb6180d6b0c6ab17509621de67e74734022cfe2f5';INDEX='8847752d35fd2a9123470678764b6ab483209bcf01a32bc80085ed2a5c79f8e0'
def export(p):
 if h((D/'freeze.json').read_bytes())!=LOCK:raise ValueError('predictor changed')
 lock=json.loads((D/'freeze.json').read_bytes());p.mkdir(mode=0o700,parents=False,exist_ok=False);app=p/'app';app.mkdir()
 for fn,sha in lock['predictor'].items():
    if Path(fn).name!=fn or h((D/fn).read_bytes())!=sha:raise ValueError('bad bundle input')
    shutil.copyfile(D/fn,app/fn)
 shutil.copyfile(D/'freeze.json',app/'freeze.json');stage.stage(p/'stage')
 if h((p/'stage/custodian.json').read_bytes())!=INDEX:raise ValueError('frozen index changed')
 return app
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--destination',type=Path);a.add_argument('--prove-no-repo',action='store_true');p=a.parse_args()
 if p.prove_no_repo:
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)/'bundle';app=export(root);cmd=[sys.executable,'-B',str(app/'run_capsules.py'),'--stage',str(root/'stage'),'--out',str(root/'observed'),'--pinned-index',INDEX,'--mode','dry']
        subprocess.run(cmd,cwd=root,check=True,capture_output=True,env={'PATH':'/usr/bin:/bin','LANG':'C','HOME':str(root)})
        o=json.loads((root/'observed/seal.json').read_bytes());print(json.dumps({'raw_capture_matches':o['raw_sha256']==json.loads((D/'dry_run/seal.json').read_text())['raw_sha256'],'cases':o['planned'],'bundle_root_files':sorted(x.name for x in root.iterdir()),'controller_code_files':sorted(f.name for f in app.iterdir()),'single_inference_mount_whitelist':['infer_one.py','protocol.py','task.md','one_case/input.json','approved_checkpoint_cache'],'model_predictions':0},sort_keys=True))
 elif p.destination:export(p.destination);print('portable staged runner created; no inference performed')
 else:a.error('specify --destination new-empty-path or --prove-no-repo')
