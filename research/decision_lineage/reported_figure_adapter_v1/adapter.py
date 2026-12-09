"""Read one enrolled annual reported-revenue measure from the repository, offline."""
import argparse,hashlib,json,re,sqlite3,sys,threading
from contextlib import contextmanager
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'python'))
from orderguard_verify.finance.truth_store import TruthStore
DB=ROOT/'data/verify/truth.db'
DB_PIN='cf2f04c88714ca57712e7805301c3dbb154015eb67c582f81de47e920266addf'
SCOPE=('AAPL','revenue','FY2024')
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
@contextmanager
def read_source():
    if any(Path(str(DB)+s).exists() for s in ['-wal','-shm','-journal']) or h(DB)!=DB_PIN:raise ValueError('UNRECOGNIZED_CLOSED_SOURCE')
    # TruthStore.__init__ opens a writable DB and runs schema DDL; replace only opening,
    # preserve native versions(), _rows(), Snapshot and verifier semantics.
    s=object.__new__(TruthStore);s.path=str(DB);s.lock=threading.RLock()
    s.db=sqlite3.connect(DB.as_uri()+'?mode=ro&immutable=1',uri=True);s.db.row_factory=sqlite3.Row
    try:
        s.db.execute('PRAGMA query_only=ON')
        yield s
    finally:
        s.db.close()
        if h(DB)!=DB_PIN:raise ValueError('SOURCE_CHANGED')
def lookup(store,cut):
    rows=store.versions(*SCOPE,as_of=cut,include_future=False)
    if not rows:return {'result':'NO_VISIBLE_FILING_IN_PINNED_STORE','cut':cut.isoformat(),'fact':None}
    r=rows[0]
    # Refuse two potentially different revisions on the latest recorded day; no intraday order is known here.
    if sum(s.as_of==r.as_of for s in rows)!=1:raise ValueError('AMBIGUOUS_PUBLICATION_DAY')
    source=re.fullmatch(r'SEC EDGAR (10-K(?:/A)?) \((RevenueFromContractWithCustomerExcludingAssessedTax)\)',r.source)
    loc=re.fullmatch(r'https://www\.sec\.gov/Archives/edgar/data/(\d+)/(\d{18})/(\d{10}-\d{2}-\d{6})-index\.htm',r.source_url)
    if not (source and loc and loc[2]==loc[3].replace('-','') and r.claim_type=='fundamental' and
            (r.ticker,r.metric,r.period)==SCOPE and r.duration=='FY' and r.unit=='USD' and r.period_end and
            date.fromisoformat(r.period_end)<=date.fromisoformat(r.as_of)<=cut and
            r.value.is_integer() and abs(r.value)<2**53 and re.fullmatch('[a-f0-9]{64}',r.hash)):
        raise ValueError('UNSUPPORTED_FILING_RECORD_SHAPE')
    # A whole major-unit number exactly representable in this native REAL column. Do not infer fractions from it.
    return {'result':'VISIBLE_REPORTED_ANNUAL_FIGURE','cut':cut.isoformat(),
      'fact':{'quantity_type':'recognized_fiscal_year_revenue','entity':{'ticker':r.ticker,'cik':loc[1]},
        'value_major_units':str(int(r.value)),'currency':r.unit,'native_unit':r.unit,
        'fiscal_period':{'label':r.period,'duration':r.duration,'end_inclusive':r.period_end,'start':None},
        'reported_public_day':r.as_of,'time_precision':'filing calendar date, not intraday or local ingestion time',
        'source':{'form':source[1],'xbrl_tag':source[2],'accession':loc[3],'index_url':r.source_url,
                  'normalized_source_record_sha256':r.hash,'snapshot_db_sha256':DB_PIN},
        'revision':{'native_note':r.note,'visible_stored_value_versions':len(rows),'explicit_supersedes_record':None},
        'raw_source_byte_span':None,'audited_or_independently_authenticated':False}}
def compare_as_reported(candidate,reported):
    # Never silently contract forecast/rate/scenario dimensions to an annual period total.
    if candidate.get('quantity_type')!='recognized_fiscal_year_revenue':return 'REFUSE_NOT_REPORTED_FISCAL_YEAR_REVENUE'
    if reported is None:return 'REFUSE_NO_VISIBLE_FILING'
    for field in ('entity','fiscal_period','currency','value_major_units','source','reported_public_day'):
        if candidate.get(field)!=reported[field]:return 'REFUSE_INCOMPATIBLE_FILING_REFERENCE'
    return 'MATCHES_PINNED_REPORTED_RECORD'
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--as-known',type=date.fromisoformat,default=date(2024,11,1));a=p.parse_args()
    with read_source() as s: print(json.dumps(lookup(s,a.as_known),indent=2))
