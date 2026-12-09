"""Independent black-box reader challenge. The only permitted writes in child processes are private temp copies.
No networks, credential loading, raw SQL mutation of any prior fixture, admissions or receiver dispatch."""
import argparse,hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
from materialize_exports import D,P,F,freeze,h
R=D.parents[1]/'w1_native_s0_evidence_reader';BASEPIN='51f3d252e6057e4184d900564926cf52bec60489a34d8ca700f471a35dc9e167'
def hashes(p):return {x.name:h(x.read_bytes()) for x in sorted(p.iterdir()) if x.is_file()}
def fixture(d):
 # Rebuild independently from the established frozen source files. The peer manifest is used as wire format; verify all three hashes against independent pins.
 pin=freeze();raw=(R/'frozen/manifest.json').read_bytes();assert h(raw)==BASEPIN
 m=json.loads(raw);assert m['books']['A']['snapshot_sha256']==pin['sources']['paper.sqlite'] and m['books']['B']['snapshot_sha256']==pin['sources']['paper-b.sqlite'] and m['archive_sha256']==pin['sources']['result.json']
 d.mkdir();(d/'manifest.json').write_bytes(raw)
 for orig,copy in [('paper.sqlite','scope-a.closed.sqlite'),('paper-b.sqlite','scope-b.closed.sqlite'),('result.json','observations.json')]:
  shutil.copyfile(P/orig,d/copy)
 return m
def trial(mode):
 with tempfile.TemporaryDirectory() as tmp:
  t=Path(tmp).resolve();root=t/'input';scratch=t/'only-child-writable';scratch.mkdir();m=fixture(root);pin=BASEPIN
  def save_changed_manifest():
   raw=(json.dumps(m,indent=2)+'\n').encode();(root/'manifest.json').write_bytes(raw);return h(raw)
  if mode=='wrong_manifest_pin':pin='d'*64
  elif mode=='wrong_snapshot_digest':(root/'scope-a.closed.sqlite').write_bytes((root/'scope-b.closed.sqlite').read_bytes()) # retained pin still belongs to A
  elif mode=='wrong_scope_freshly_pinned': # syntactically consistent input digest, physically genuine B store, wrong logical business binding
   (root/'scope-a.closed.sqlite').write_bytes((root/'scope-b.closed.sqlite').read_bytes());m['books']['A']['snapshot_sha256']=m['books']['B']['snapshot_sha256'];pin=save_changed_manifest()
  elif mode=='missing_required_source':(root/'scope-a.closed.sqlite').unlink()
  elif mode=='declared_A_unavailable':m['books']['A']['snapshot_sha256']=None;(root/'scope-a.closed.sqlite').unlink();pin=save_changed_manifest()
  elif mode=='archive_not_declared':m['archive_sha256']=None;(root/'observations.json').unlink();pin=save_changed_manifest()
  elif mode=='wrong_archive_digest':
   p=root/'observations.json';p.write_bytes(p.read_bytes()+b'\n')
  pre=hashes(root);profile=f'(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath "{scratch}"))'
  child=subprocess.run(['/usr/bin/sandbox-exec','-p',profile,sys.executable,'-B',str(R/'reader.py'),'--root',str(root),'--manifest-sha256',pin],env={'PATH':'/usr/bin:/bin','TMPDIR':str(scratch),'PYTHONDONTWRITEBYTECODE':'1','TZ':'UTC'},cwd=t,capture_output=True,timeout=10)
  post=hashes(root);assert pre==post
  return child.returncode,json.loads(child.stdout),dict(source_bytes_unchanged=True,scratch_copy_cleanup_complete=not list(scratch.iterdir()),stdout_sha256=h(child.stdout),stderr_sha256=h(child.stderr))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--save',type=Path);a=ap.parse_args()
 before=h((R/'reader.py').read_bytes());rows={};report={}
 for mode in ('baseline','wrong_manifest_pin','wrong_snapshot_digest','wrong_scope_freshly_pinned','missing_required_source','declared_A_unavailable','archive_not_declared','wrong_archive_digest'):
  rc,q,io=trial(mode);rows[mode]=dict(rc=rc,observed=q,io=io)
  assert io['source_bytes_unchanged'] and io['scratch_copy_cleanup_complete']
  assert q.get('external_economic_effect_count') is None and q.get('new_effects_since_any_earlier_cut') is None
  if mode in ('wrong_manifest_pin','wrong_snapshot_digest','wrong_scope_freshly_pinned','missing_required_source','wrong_archive_digest'):
   ok=rc==1 and q.get('result')=='REJECTED' and q.get('recorded_native_order_rows') is None and not q.get('books')
  elif mode=='declared_A_unavailable':
   A=q.get('books',{}).get('A',{})
   ok=rc==2 and q.get('result')=='INCOMPLETE_EVIDENCE' and A.get('current_held_notional_cents') is None and A.get('recorded_native_order_rows') is None and q['books']['B']['orders'][0]['current_row_state']=='filled'
  else:
   A,B=[q['books'][b]['orders'][0] for b in ('A','B')]
   ok=rc in (0,2) and A['current_row_state']=='cancelled' and B['current_row_state']=='filled' and A['recorded_notional_cents']==60000 and B['recorded_notional_cents']==40000 and A['historical_admission_event']['type']=='held' and q['books']['A']['event_types']=={'held':1,'revoked':1} and A['quote_freshness']==B['quote_freshness']=='NOT_REPRESENTED' and q['native_v2_fields']['original_signed_or_receiver_acknowledged_receipt']=='NOT_REPRESENTED' and q['production_authority'] is False
   if mode=='baseline':
    ok=ok and rc==0 and q['result']=='READ_OK' and A['original_observation']['decision']=='held' and A['original_observation']['ledgerEffect_returned'] is False and A['original_observation']['original_receipt_proved'] is False and B['original_observation']['original_receipt_proved'] is False and q['books']['A']['current_held_notional_cents']==0
   else:
    # An unavailable original observation must remain visibly unavailable, not be forged from current order/event.
    oo=A['original_observation'];ok=ok and oo.get('state') in ('UNAVAILABLE','NOT_ARCHIVED','NOT_CAPTURED','MISSING','UNKNOWN','NOT_PROVIDED','ARCHIVE_NOT_SUPPLIED') and oo.get('decision') is None and oo.get('response') is None and oo.get('original_receipt_proved') is not True
  report[mode]=dict(passed=ok,code=rc,status=q.get('result'),reason=q.get('reason'))
 assert h((R/'reader.py').read_bytes())==before
 summary=dict(type='S0_READ_ONLY_BLACK_BOX',fixture_acceptance_manifest=h((F/'manifest.json').read_bytes()),reader_sha256=before,source_cross_check='bytewise equal to original pinned files; real independent native exports also verified offline',results=report,total_scenarios=len(rows),exclusions='No currently HELD order persists in supplied closed DBs; historical transcript proves earlier held/counted but is not an original delivered packet. Current-HELD-positive branch, atomic admission, acknowledged frontier, quote age, actual external settlement and delivery are not established.')
 if a.save:
  assert a.save.name==str(a.save);p=D/a.save;p.mkdir(exist_ok=False);(p/'raw.json').write_text(json.dumps(rows,indent=2)+'\n');(p/'report.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary,indent=2));return int(not all(r['passed'] for r in report.values()))
if __name__=='__main__':sys.exit(main())
