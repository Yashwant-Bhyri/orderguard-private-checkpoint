"""Check archived native report/operand provenance and changed/equal-number corrections. No fixture seeding."""
import hashlib,json,sqlite3,subprocess,sys
from pathlib import Path
from compare import BR,D,CACHE,CACHE_SHA,EVIDENCE,CAPTURE_SHA,pinned,compare,bridge
IMAGE='09e32c0643449f6e0c1bdd47d61eb33bef78329ea95b5b2b5f692c92abada576'
def run():
    assert __debug__
    historical=pinned(EVIDENCE,CAPTURE_SHA);old_capture=json.loads(historical)
    cache=pinned(CACHE,CACHE_SHA)
    def archived_display():
        # Use the existing public file reader in a fresh process at the ORIGINAL bound; preserve full body for comparison.
        return subprocess.check_output([sys.executable,'-B',str(BR/'bridge.py'),'Alpha','--day','7','--cached',str(CACHE)],timeout=10)
    first=archived_display()
    reused=subprocess.run([sys.executable,'-B',str(BR/'bridge.py'),'Alpha','--day','8','--cached',str(CACHE)],capture_output=True,timeout=10)
    old_as_current=json.loads(reused.stdout)
    assert reused.returncode==2 and old_as_current['status']=='WITHHELD' and old_as_current['value_cents'] is None

    alpha=compare('Alpha',7,8);renewal=compare('Alpha',5,7);beta=compare('Beta',7,8)
    old=old_capture['alpha_days_5_7_8'][1]
    assert (alpha['earlier']['cents'],alpha['earlier']['receipt'])==(old[0],old[3])==(15000,'sha256:f64f8fd27967f9d6de390a5355d12ad754f5b23fc936a487ff1dfcb7abd6baf9')
    assert alpha['status']=='revised_amount' and alpha['later']['cents']==19200 and alpha['change_cents']==4200
    assert renewal['status']=='same_amount_reverified_on_new_evidence' and renewal['change_cents']==0
    assert beta['status']=='same_amount_and_evidence' and beta['earlier']['cents']==beta['later']['cents']==15000
    assert beta['earlier']['computation']==beta['later']['computation'] and beta['earlier']['receipt']!=beta['later']['receipt'] # cut-specific envelope
    assert set(alpha['changed_fields'])==set(renewal['changed_fields'])=={'cents_per_copy'}
    assert alpha['unchanged_field_versions']==renewal['unchanged_field_versions']
    # Recheck native words at exact UTF-8 byte intervals in the pre-existing physical database; different documents may have identical spans.
    db=BR/'fixture/tracked.sqlite';pinned(db,IMAGE)
    c=sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True);c.execute('pragma query_only=on')
    try:
        for view in [alpha,renewal]:
            for op in view['changed_fields']['cents_per_copy'].values():
                table=c.execute('select n,hash,title,body from log where id=?',(op['source'],)).fetchall()
                assert len(table)==1 and table[0][:2]==(op['source_commit'],op['source_log_hash'])
                field,lo,hi,digest=op['utf8_span'];data=table[0][{'title':2,'body':3}[field]].encode()[lo:hi]
                assert data.decode('utf-8')==op['words'] and hashlib.sha256(data).hexdigest()==digest
    finally:c.close()
    assert renewal['changed_fields']['cents_per_copy']['earlier']['words']==renewal['changed_fields']['cents_per_copy']['later']['words']
    stale=bridge.make('tracked','Alpha',5)[0];ids=[o['id'] for o in stale['receipt']['operands']]
    # Rebind the genuine old operands to the NEW day field in memory to rule out rejecting only because the header date differs.
    fake,_=bridge.b.build(bridge.contract(7),ids,stale['nodes'])
    assert bridge.b.reopen(bridge.b.enc(fake),{bridge.RULE:bridge.contract(7)},stale['nodes'],expected_type=bridge.R,expected_unit=bridge.U)['value']==15000
    try:bridge.show({'receipt':fake,'nodes':stale['nodes']},'tracked','Alpha',7)
    except ValueError as e:assert str(e)=='DOES_NOT_MATCH_ENROLLED_NATIVE_FIELD_SUPPLIERS_AT_THIS_CUT';refusal=str(e)
    else:raise AssertionError('renewal with same cents falsely accepted')
    assert pinned(CACHE,CACHE_SHA)==cache and pinned(EVIDENCE,CAPTURE_SHA)==historical and archived_display()==first
    pinned(db,IMAGE)
    def display(r):return {'status':r['status'],'earlier_cents':r['earlier']['cents'],'later_cents':r['later']['cents'],
                           'change_cents':r['change_cents'],'changed_fields':list(r['changed_fields'])}
    return {'prior_retained_receipt_sha256':CACHE_SHA,'prior_fixture_report_sha256_unchanged':CAPTURE_SHA,
            'reopened_earlier_display_bytes_plain_sha256':hashlib.sha256(first).hexdigest(),
            'older_archive_offered_as_current':old_as_current['status'],'affected_quote':display(alpha),'identical_numeric_renewal':display(renewal),'independent_job':display(beta),
            'equal_value_outdated_proof_at_matching_cut':refusal,'owner_delivery':'not_established'}
if __name__=='__main__':print(json.dumps(run(),indent=2))
