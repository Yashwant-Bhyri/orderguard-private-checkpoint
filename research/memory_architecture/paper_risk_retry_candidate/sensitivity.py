"""Verify the suites reject six predeclared unsafe or unusable variants, in disposable copies only."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

suite=Path(__file__).resolve().parent
variants=[
    ('reconsider_old_denial', 'return "REPLAY_"+row[3]', 'return "ALLOW" if row[3]=="DENY" and sum(self.snapshot(b)[:2])+q<=1000 else "REPLAY_"+row[3]', 'test_retry.Retry.test_deny_free_reopen_replay_then_deliberate_new_id'),
    ('deny_everything',"'DENY' if pos+res+q>cap","'DENY' if True",'test_recon.Recon.test_independent_frozen_tape'),
    ('approve_over_cap','if pos+res+q>cap','if pos+res+q>cap+90','test_recon.Recon.test_independent_frozen_tape'),
    ('accept_unverified_release','if fixture_authority is not True:', 'if False:', 'test_recon.Recon.test_authority_terminal_negative_positive_pair_across_reopen'),
    ('discard_fills_reported_at_cancel','(cumulative,kind!=\'PARTIAL\',b,i)', "(f if kind=='CANCELED' else cumulative,kind!='PARTIAL',b,i)",'test_recon.Recon.test_independent_frozen_tape'),
    ('count_review_wait_as_reservation',"{'ALLOW','RESERVED_AWAITING_RELEASE'}","{'ALLOW','RESERVED_AWAITING_RELEASE','AWAITING_REVIEW_UNRESERVED'}",'test_recon.Recon.test_review_hold_is_not_a_reservation_nor_an_approval')]
for name,before,after,case in variants:
    with tempfile.TemporaryDirectory() as tmp:
        src=(suite/'candidate.py').read_text()
        if src.count(before)!=1:raise SystemExit(f"variant not applicable: {name}")
        (Path(tmp)/'candidate.py').write_text(src.replace(before,after))
        for fn in ('test_retry.py','test_recon.py'):
            shutil.copy(suite/fn,tmp)
        p=subprocess.run([sys.executable,'-B','-m','unittest',case],cwd=tmp,
            env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,text=True,timeout=15)
        if p.returncode!=1 or 'Ran 1 test' not in p.stderr or 'FAILED (failures=1)' not in p.stderr:
            raise SystemExit(f"did not reject expected variant: {name}\n{p.stderr}")
        print(f'{name}: rejected by {case}')
