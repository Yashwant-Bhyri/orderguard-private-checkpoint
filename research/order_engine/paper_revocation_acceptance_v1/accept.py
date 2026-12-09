import hashlib,json,os,shutil,subprocess,sys,tempfile
from pathlib import Path
from closed_state import closed_state
HOME=Path(__file__).resolve().parent;ROOT=HOME.parents[2];PKG=ROOT/"research/order_engine/paper_revocation_race_v1"
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
PINS={'campaign.py':'45058f25c41f919a41ad4ff1606885c4baa123055bbb94e5061329781ff6ecae','actor.cjs':'0caa556bb9ca9b1f4294151f60462298a1fc706bcd8cd9d4d1ba00af8b02f265','closed.mjs':'7bd8c3081c707e65ea95814976721c47caedb31272bef95417b331f810ef1f4c'}
def verify():
    assert all(H(PKG/k)==v for k,v in PINS.items()) and H(HOME/'expected.md')=='f6ad66d190e23c5ced29d4e9d12fdfc826588fc1678219b8fdcb1bc472139fac'
    real=shutil.which("node");assert real and sys.platform=="darwin"
    with tempfile.TemporaryDirectory(prefix="og-independent-race-") as tmp:
        d=Path(tmp).resolve();hooks=d/'hooks';hooks.mkdir();sample=d/'observation';sample.mkdir()
        s=hooks/'node';s.write_text("#!"+sys.executable+"\nimport sys;from pathlib import Path;sys.path.insert(0,"+repr(str(HOME))+");from observer import observe;observe("+repr(real)+",Path("+repr(str(PKG))+"),Path("+repr(str(sample))+"))\n");s.chmod(0o700)
        def cli(args,write=False,denied=[]):
            # Suite wrapper sends one local paper action per controlled arm, not a retry of an existing request.
            path=str(hooks)+":"+str(Path(real).parent)+":/usr/bin:/bin" if write else str(Path(real).parent)+":/usr/bin:/bin"
            env={"TMPDIR":str(d),"PATH":path,"HOME":str(d),"LANG":"en_US.UTF-8","PYTHONDONTWRITEBYTECODE":"1"}
            cfg='(version 1)(allow default)(deny network*)(deny file-write*)'+(f'(allow file-write* (subpath "{d}"))' if write else '')+''.join(f'(deny file-read-data (literal "{p}"))' for p in denied)
            proc=subprocess.run(['/usr/bin/sandbox-exec','-p',cfg,sys.executable,'-B',str(PKG/'campaign.py'),*map(str,args)],env=env,capture_output=True,timeout=35)
            if proc.returncode:raise RuntimeError(proc.stderr.decode(errors='replace')[-1300:])
            return json.loads(proc.stdout)
        run=cli(['demo','--keep'],True);base=Path(run['w']);assert base.parent==d
        def load(p):return json.loads(p.read_bytes())
        assert sorted(x.name for x in sample.iterdir())==['clean.json','other.json','race.json']
        physical={};calls={};public={}
        for k in ('other','race','clean'):
            arm=base/k
            physical[k]=closed_state(arm/'receiver.sqlite',base,load(arm/'custody.json')['physical_sha256'])
            calls[k]=load(sample/(k+'.json'))
            public[k]=cli(['read',arm])
            assert calls[k]['anchor_digest']==public[k]['caller_anchor_sha256']
            assert calls[k]['exact_return']==public[k]['handoff']['native_call']['call_return']
            assert public[k]['precheck']['decision']=='allow' and public[k]['precheck']['signature_checked'] and not public[k]['precheck']['current_commit_grant']
            assert public[k]['venue_ack'] is public[k]['owner_delivery'] is None and not public[k]['may_resend']
        phy=physical['race'];r=calls['race'];ra=public['race']
        assert phy['events'][0]['seq']==phy['revocation_seq']==1 and len(phy['events'])==1 and not phy['orders'] and phy['events'][0]['type']=='revoked' and phy['events'][0]['order_id'] is None
        assert r['issuer_reads']==[{'returned':True,'revoked_at_read':False}] and r['revoked_at_return']
        f=[v for v in r['fault_observations'] if v.get('applied')]
        assert len(f)==1 and f[0]['action']=='revoke' and f[0]['site']=='mandate.approval.before_commit'
        assert r['exact_return']['decision']=='denied' and r['exact_return']['reason']=='mandate_revoked' and r['exact_return']['ledgerEffect'] is False
        assert ra['handoff']['sdk_received_native_reply'] and ra['handoff']['sdk_type']=='Reject' and ra['at_cut']['held_reserved_cents_for_book']==0
        ledger=cli(['read',base/'race','--ledger-only'],denied=[base/'race'/'receipt.json'])
        assert ledger['handoff'] is ledger['precheck'] is None and 'cannot establish the reply' in ledger['owner_draft'] and ledger['at_cut']==ra['at_cut']
        for k in ('clean','other'):
            q=physical[k];assert [e['type'] for e in q['events']]==['fill'] or [e['type'] for e in q['events']]==['filled']
            assert len(q['orders'])==1 and (q['orders'][0]['status'],q['orders'][0]['quantity'],q['orders'][0]['fill_price'])==('filled',40,10.0)
            assert q['revocation_seq'] is None and calls[k]['exact_return']['decision']=='filled'
        assert phy['mandate_id']==physical['clean']['mandate_id']!=physical['other']['mandate_id'] and len({v['scope']['receiver_epoch'] for v in public.values()})==3
        assert r['other_file_sha_before']==r['other_file_sha_after']==calls['clean']['other_file_sha_after']==physical['other']['sha256']
        # Confirm retained receiver cut unchanged across all actual reads. Measured local state, not global syscall count.
        assert all(H(base/k/'receiver.sqlite')==v['sha256'] for k,v in physical.items())
        return {'schema':'og.independent-local-revocation-race/1','code_pins':PINS,'scope':'one deterministic fixture campaign, three isolated disposable native ledgers, no network/venue',
            'race':{'signed_precheck':'allow','active_at_native_liveness_check':True,'liveness_origin':'local double','native_trigger':f[0]['site'],'native_revoke_applied':True,'native_call_return':r['exact_return'],'sdk_received_reply':True,'sdk_public_type':ra['handoff']['sdk_type'],'request_matched_committed_caller':True,'actor_book':'A',
               'physical_sha256':phy['sha256'],'revoked_event_seq':1,'event_types':['revoked'],'order_rows_at_cut':0,'held_reservation_cents_at_cut':0,'native_per_order_denial_row':False,'no_venue_or_owner_receipt':True},
            'without_call_receipt':{'same_closed_cut':True,'call_response':ledger['handoff'],'owner_draft':ledger['owner_draft'],'may_retry':ledger['may_resend'],'receipt_file_OS_read_denied':True},
            'clean':{'same_signed_parent_as_race':True,'same_receiver_incarnation_as_race':False,'local_decision':'filled','recorded_paper_units':40,'recorded_paper_unit_price':10,'receiver_sha256':physical['clean']['sha256']},
            'other':{'earlier_separate_local_paper_fill_units':40,'different_parent_and_receiver':True,'byte_identical_before_after_race':True,'receiver_sha256':physical['other']['sha256'],'another_request_was_sent_after_revocation_to_B':False},
            'observable_boundaries':{'native_delivery_entries_by_arm':{k:1 for k in calls},'receiver_files_unchanged_during_readback':True,'native_fault_injected':True,'local_denial_persisted_as_order':False,
              'does_not_prove':['Asynchronous cross-process issuer revocation ordering','Cross-account, shared-balance or production guarantees','Hard sender crash, lost native denial reply or venue rejection','Zero attempted transport calls by uninstrumented processes']}}
if __name__=='__main__':print(json.dumps(verify(),indent=2))
