"""No model call. Write only manifests, non-answer captures and the real missing-source readback."""
import shutil,subprocess,tempfile,json,sys
from pathlib import Path
import stage as builder
from protocol import h,canon,receipt
D=Path(__file__).parent.resolve()
def main():
 if h((D/'freeze.json').read_bytes())!='2f0b2920f58dbe99b5436e2cb6180d6b0c6ab17509621de67e74734022cfe2f5':raise ValueError('wrong preregistration')
 with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'all';rows=builder.stage(p);idx=(p/'custodian.json').read_bytes();pin=h(idx)
    if len(rows)!=7 or not all(x['status']=='admitted_input_only' for x in rows):raise ValueError('refused_or_missing')
    shutil.copyfile(p/'custodian.json',D/'input_manifest.json')
    subprocess.run([sys.executable,'-B',str(D/'run_capsules.py'),'--stage',str(p),'--out',str(D/'dry_run'),'--pinned-index',pin,'--mode','dry'],check=True)
    check=[json.loads(s) for s in (D/'dry_run'/'advisory.jsonl').read_text().splitlines()]
    assert len(check)==7 and all(a['assessment']['status']=='no_inference' and a['assessment']['paper_advice'] is None and not a['assessment']['dispatch'] for a in check)
    print('7 admitted packages / 7 isolated no-inference children / no submitted predictions; index:',pin)
 # Existing published removal fixture: model is never handed a source-incomplete case.
 from test_admission import Admission,CASE
 x=Admission('test_missing_source_with_intact_packet')
 try:
    tmp=x.tmp();q=x.pack(tmp);(tmp/CASE/q['records'][0]['relative_path']).unlink()
    blob,notice=builder.make(tmp,CASE)
    assert blob is None and notice['status']=='admission_refused' and notice['reason']=='declared_file_missing'
    capture=receipt('',{'records':[]},runtime_state='admission_refused')
    assert capture['paper_advice'] is None and not capture['dispatch']
    out={'ingress':notice,'worker_invoked':False,'capture':capture,'actual_fixture':'public selected record removed from a temporary copy, original preserved'}
    (D/'missing_source.json').write_bytes(canon(out)+b'\n');print('missing genuine referenced file => admission_refused / no send; receipt:',h((D/'missing_source.json').read_bytes()))
 finally:x.doCleanups()
if __name__=='__main__':main()
