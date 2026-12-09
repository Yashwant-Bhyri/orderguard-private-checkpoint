from datetime import date
import json,sys,subprocess
from adapter import ROOT,lookup,read_source,compare_as_reported,h
from orderguard_verify.core.models import Claim
from orderguard_verify.finance.verifier import verify
with read_source() as s:
    first=lookup(s,date(2024,11,1));before=lookup(s,date(2024,10,31));r=first['fact']
    assert before['fact'] is None and r['value_major_units']=='391035000000'
    assert r['source']['accession']=='0000320193-24-000123' and r['source']['normalized_source_record_sha256']=='bc54d4547e793eccafd53b0b79b426c5dcfdc6c7ed001102685c924854ded70c'
    assert compare_as_reported(r,r)=='MATCHES_PINNED_REPORTED_RECORD'
    def no_model(*a,**k):raise AssertionError('no model permitted')
    c=Claim(id='typed-check',type='fundamental',text='AAPL FY2024 revenue was USD 391035000000.',subject='AAPL',attribute='revenue',period='FY2024',value=391035000000,unit='USD')
    native=verify(c,date(2024,11,1),s,ask=no_model)
    assert native.label=='confirmed' and len(native.evidence)==1 and native.evidence[0].hash==r['source']['normalized_source_record_sha256']
# Concrete equal-value red control: same issuer/currency and number, but the supplied value is a scenario rate.
collision={'quantity_type':'annualized_run_rate','entity':r['entity'],'currency':r['currency'],
           'value_major_units':r['value_major_units'],'fiscal_period':None,'synthetic':True}
refusal=compare_as_reported(collision,r)
assert refusal=='REFUSE_NOT_REPORTED_FISCAL_YEAR_REVENUE'
# Reuse the other lane's actual CLI, not a second month-times-twelve implementation.
comp=ROOT/'research/decision_lineage/nonorder_plan_v1/review.py'
dep=json.loads(subprocess.check_output([sys.executable,'-B',str(comp),'--json'],text=True))
rate=dep['previous']['rate']; fy=dep['previous']['fy24']
assert rate['value']==fy['value']==120000000 and rate['recognized_fiscal_period'] is None
comp_refusal=compare_as_reported(rate,r);assert comp_refusal==refusal
manifest=ROOT/'data/verify/native/filings_manifest.json'
assert h(manifest)=='eff81f12deee358e837657ca4be6dea5860e770f1f0125b7490060f82b0368f7'
m,=[m for m in json.loads(manifest.read_text())['AAPL'] if m['filed']==r['reported_public_day'] and m['report_date']==r['fiscal_period']['end_inclusive'] and r['source']['accession'].replace('-','') in m['url']]
plain=ROOT/'data/verify/native/filings/AAPL'/m['file']
print(json.dumps({'positive':first,'day_before':before,'native_figure_check':{'label':native.label,'reason':native.reason,'scope':'relative to this same stored record, not independent evidence'},'same_value_plan_control':{'candidate':collision,'result':refusal},'companion_actual_plan_control':{'plan_id':rate['id'],'plan_kind':rate['quantity_type'],'synthetic_filed_id':fy['id'],'both_amount_minor_units':rate['value'],'entity':rate['scope']['entity'],'result':comp_refusal},'source_access':{'pinned_truth_db':'reopened; no schema initialization or writes','filing_manifest_file':m['file'],'accession_matched_manifest_url':m['url'],'manifest_html_sha256_not_verified_against_document':m['sha256_html'],'expected_local_plaintext_exists':plain.is_file(),'exact_quote_or_source_span':None,'source_record_hash_preimage':'not retained in the SQLite snapshot; not recomputed'}},indent=2))
