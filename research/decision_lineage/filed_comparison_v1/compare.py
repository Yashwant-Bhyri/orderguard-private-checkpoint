"""A first reported-figure receipt consumer. Offline and specific to two enrolled fiscal totals."""
import argparse,json,sys
from datetime import date
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/'reported_figure_adapter_v1'),str(HERE.parent/'shared_receipt_v1')]
import adapter as source
import binding as shared
R='magnitude-of-filed-fy-revenue-change/1'; ACT='recognized_fiscal_year_revenue'
DIFF='absolute_change_in_reported_fiscal_year_revenue'; U='USD_whole_major_units'
def stamp(body):return {'id':shared.cid(body),**body}
def req(ok,reason):
    if not ok:raise ValueError(reason)
def leaves(cut):
    with source.read_source() as db:
        now=source.lookup(db,cut)['fact']
        if not now:raise ValueError('NO_VISIBLE_FY2024_REPORTED_FIGURE')
        prior=db.versions('AAPL','revenue','FY2023',as_of=cut,include_future=False)
    if not prior:raise ValueError('NO_VISIBLE_FY2023_REPORTED_FIGURE')
    r=prior[0];scope={'entity':now['entity'],'currency':now['currency'],'xbrl_tag':now['source']['xbrl_tag'],'native_claim_type':'fundamental'}
    req(now['quantity_type']==ACT and now['fiscal_period']['duration']=='FY' and now['source']['form']=='10-K' and now['native_unit']=='USD','UNSUPPORTED_LATER_ANNUAL_FIGURE')
    req(sum(x.as_of==r.as_of for x in prior)==1,'AMBIGUOUS_REVISION_DAY')
    accession='0000320193-23-000106'
    req((r.claim_type,r.ticker,r.metric,r.period,r.duration,r.unit)==('fundamental',scope['entity']['ticker'],'revenue','FY2023','FY','USD')
        and r.source==f"SEC EDGAR 10-K ({scope['xbrl_tag']})"
        and r.source_url==f"https://www.sec.gov/Archives/edgar/data/{scope['entity']['cik']}/{accession.replace('-','')}/{accession}-index.htm"
        and r.value.is_integer() and abs(r.value)<2**53 and date.fromisoformat(r.period_end)<=date.fromisoformat(r.as_of)<=cut,
        'INCOMPATIBLE_PRIOR_FILING')
    def leaf(val,period,pub,form,acc,url,rhash,note):
        return stamp({'kind':'snapshot_fact','quantity_type':ACT,'unit':U,'scope':scope,'value':val,'fiscal_period':period,'filing_public_day':pub,
                      'source':{'form':form,'accession':acc,'index_url':url,'source_record_sha256':rhash,'closed_native_db_sha256':source.DB_PIN,'note':note},
                      'provenance':'locally pinned normalized record, not independently authenticated','source_byte_span':None})
    a=now['source']
    return [leaf(int(now['value_major_units']),now['fiscal_period'],now['reported_public_day'],a['form'],a['accession'],a['index_url'],a['normalized_source_record_sha256'],now['revision']['native_note']),
            leaf(int(r.value),{'label':r.period,'duration':r.duration,'end_inclusive':r.period_end,'start':None},r.as_of,'10-K',accession,r.source_url,r.hash,r.note)]
def contract(cut):
    def timing(xs):
        p,q=[x['fiscal_period'] for x in xs]
        req((p['label'],q['label'])==('FY2024','FY2023') and p['duration']==q['duration']=='FY' and
            date.fromisoformat(q['end_inclusive'])<date.fromisoformat(p['end_inclusive'])<=cut and
            all(date.fromisoformat(x['filing_public_day'])<=cut for x in xs),'INCOMPATIBLE_FISCAL_PERIOD_OR_KNOWLEDGE_CUT')
        return {'clock':'repository_filing_public_calendar_date','known_bound':max(x['filing_public_day'] for x in xs),'requested_as_known_day':cut.isoformat(),
                'effective_meaning':'as-reported consecutive fiscal-year totals; no equal-week or constant-pace assumption','effective_coordinates':[p,q]}
    def calc(xs):
        a,b=xs
        req(all(type(x['value']) is int and x['kind']=='snapshot_fact' and x['source']['form']=='10-K' for x in xs),'EXPECTED_ANNUAL_FILING_FACTS')
        return stamp({'kind':'checked_computation','rule':R,'scope':a['scope'],'inputs':[a['id'],b['id']],'input_types':[ACT,ACT],
                      'value':abs(a['value']-b['value']),'quantity_type':DIFF,'unit':U})
    return shared.Contract(R,'absolute-integer-difference/1',((ACT,U),(ACT,U)),(DIFF,U),(),timing,calc)
def make(cut):
    ls=leaves(cut);nodes={v['id']:v for v in ls}
    bound,_=shared.build(contract(cut),[v['id'] for v in ls],nodes)
    return {'format':'filed-change-cache/1','receipt':bound,'nodes':nodes}
def display(packet,cut,requested):
    req(packet.get('format')=='filed-change-cache/1','UNSUPPORTED_CACHE_FORMAT')
    c=contract(cut)
    # Untrusted cached operands are verified before they can be shown; then independently
    # reproduce from the currently enrolled local sources to refuse self-consistently re-keyed data.
    bound=shared.reopen(shared.enc(packet['receipt']),{R:c},packet['nodes'],expected_type=requested,expected_unit=U)
    fresh=make(cut)
    req(shared.enc(bound)==shared.enc(fresh['receipt']),'CACHE_DOES_NOT_MATCH_ENROLLED_SOURCE_VERSIONS_OR_CUT')
    n=fresh['nodes'];xs=[n[o['id']] for o in bound['operands']]
    return {'result':'VERIFIED_AGAINST_PINNED_LOCAL_FIGURES','as_known':cut.isoformat(),'requested_measure':requested,'value_major_USD':bound['value'],'receipt_id':bound['id'],
            'direction':'increase' if xs[0]['value']>xs[1]['value'] else ('decrease' if xs[0]['value']<xs[1]['value'] else 'unchanged'),
            'operands':[{k:x[k] for k in ('id','value','source','fiscal_period','filing_public_day')} for x in xs],
            'origin':'two locally pinned 10-K-derived records; not independently authenticated','period_adjustment':'none; this is not per-week-normalized growth or actual revenue for a single FY'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['make','show']);p.add_argument('cache',type=Path,nargs='?')
    p.add_argument('--as-known',type=date.fromisoformat,default=date(2024,11,1));p.add_argument('--requested',default=DIFF,choices=[DIFF,ACT,'annualized_run_rate'])
    a=p.parse_args()
    try:
        if a.action=='make':
            req(a.cache is None,'make writes only to stdout');print(json.dumps(make(a.as_known),indent=2))
        else:
            req(a.cache is not None and a.cache.stat().st_size<48000,'EXPECTED_BOUNDED_CACHE_FILE')
            obj=json.loads(a.cache.read_bytes(),object_pairs_hook=shared.unique)
            print(json.dumps(display(obj,a.as_known,a.requested),indent=2))
        return 0
    except (ValueError,OSError,KeyError,TypeError) as e:
        print(json.dumps({'result':'REFUSED','reason':str(e),'value_major_USD':None}));return 2
if __name__=='__main__':raise SystemExit(main())
