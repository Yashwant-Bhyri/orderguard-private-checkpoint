"""Which evidence changed since a saved paper planning calculation? Read only; never edits a report."""
from pathlib import Path
import argparse,hashlib,json,sys
D=Path(__file__).resolve().parent
BR=D.parents[1]/"memory_architecture/w1_cell_calc_bridge"
sys.path.insert(0,str(BR))
import bridge
CACHE=BR/'fixture/cache-alpha-day7.json'
EVIDENCE=BR/'observed.json'
CACHE_SHA='e4869cf9e84b62c36aaae478fbe4489e2aba612bb76570fc22f49cb059fa2008'
CAPTURE_SHA='20b44b2c807470b641d3636d97e3f14a9fdc5f78b4cee8be4b317272927e466e'
def need(ok,why):
    if not ok:raise ValueError(why)
def pinned(path,sha):
    b=path.read_bytes();need(hashlib.sha256(b).hexdigest()==sha,'ARCHIVE_BYTES_CHANGED');return b
def frame(job,day):
    saved=(job,day)==('Alpha',7)
    packet=json.loads(pinned(CACHE,CACHE_SHA),object_pairs_hook=bridge.b.unique) if saved else bridge.make('tracked',job,day)[0]
    display=bridge.show(packet,'tracked',job,day)
    return display,('separately_pinned_prior_receipt' if saved else 'reconstructed_from_pinned_native_evidence')
def same_source(a,b):
    # A renewed quote with identical words, bytes and integer is still a different evidence version.
    return a['id']==b['id']
def info(o):
    src=o['source'];s=src['supplier'];q=src['span']
    return {'field':o['field'],'operand_version':o['id'],'value':o['read']['value'],'source':s['source_id'],
            'source_commit':s['source_n'],'source_log_hash':s['source_log_hash'],'attesting_row':s['attesting_row_id'],
            'utf8_span':[q['field'],q['start_byte'],q['end_byte'],q['span_sha256']],'words':q['quote']}
def compare(job,earlier,later):
    need(earlier<later,'EXPECT_TWO_INCREASING_CUTS')
    old,origin=frame(job,earlier)
    new,_=frame(job,later)
    need((old['job'],old['unit'],old['measure'])==(new['job'],new['unit'],new['measure']),'INCOMPARABLE_RECEIPTS')
    olds={x['field']:x for x in old['operands']};news={x['field']:x for x in new['operands']}
    need(set(olds)==set(news)=={'copies','cents_per_copy'},'MANDATORY_OPERANDS_CHANGED')
    delta={k:{'earlier':info(a),'later':info(news[k])} for k,a in olds.items() if not same_source(a,news[k])}
    if new['value_cents']!=old['value_cents']:
        need(bool(delta),'AMOUNT_MOVED_WITHOUT_OPERAND_VERSION');status='revised_amount'
    else:status='same_amount_reverified_on_new_evidence' if delta else 'same_amount_and_evidence'
    old_amount=old['value_cents'];new_amount=new['value_cents']
    return {'job':job,'scope':bridge.SCOPE,'unit':old['unit'],'measure':old['measure'],'status':status,'prior_proof_origin':origin,
            'earlier':{'seen_cut':old['requested_seen_at'],'cents':old_amount,'receipt':old['receipt_id'],'computation':old['computed_node_id']},
            'later':{'seen_cut':new['requested_seen_at'],'cents':new_amount,'receipt':new['receipt_id'],'computation':new['computed_node_id']},
            'change_cents':new_amount-old_amount,'changed_fields':delta,'unchanged_field_versions':{k:a['id'] for k,a in olds.items() if k not in delta},
            'limits':'Estimate for the planned copies at the cited unit quote before tax/fees. Not an approval, invoice or authenticated owner communication.'}
def main():
    p=argparse.ArgumentParser();p.add_argument('job',choices=('Alpha','Beta'));p.add_argument('--before',type=int,required=True);p.add_argument('--after',type=int,required=True);a=p.parse_args()
    try:r=compare(a.job,a.before,a.after)
    except (ValueError,OSError,TypeError,KeyError) as e:
        print(json.dumps({'status':'withheld','reason':str(e),'verified_estimate':None}));return 2
    print(json.dumps(r,indent=2));return 0
if __name__=='__main__':raise SystemExit(main())
