"""Read enrolled existing paper bytes; no mock, correction append, venue adapter, transport or wallet."""
import hashlib,json,subprocess,shutil
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent/'paper_revocation_race_v1'
CASE=BASE/'cases'/'clean'
PINS={'receiver.sqlite':'d4bd8a69001a389059ee23c46a7029325965cebb6018f40327663e933cad90b2',
      'custody.json':'85106791bd8819a0e8c8676ba3c6fb1ca8db68b5d8c4291a1990f1f38038bf3d'}
def sha(x):return hashlib.sha256(x).hexdigest()
def inspect():
    if any(sha((CASE/name).read_bytes())!=pin for name,pin in PINS.items()):raise ValueError('prior closed source changed')
    # Existing independent command validates the native event chain, custody association, materialized row and head.
    a=subprocess.run([shutil.which('node'),'--no-warnings',str(BASE/'closed.mjs'),str(CASE)],capture_output=True,check=True,timeout=15)
    e=json.loads(a.stdout);rows=e['orders_for_original'];events=e['events']
    if not (e['chain_verified'] is True and len(rows)==len(events)==1 and events[0]['order_id']==rows[0]['order_id'] and
            e['physical_sha256']==PINS['receiver.sqlite'] and events[0]['hash']==e['cut']['hash'] and
            events[0]['type']==rows[0]['status']=='filled'):raise ValueError('different native observation; reassess')
    if any(sha((CASE/name).read_bytes())!=pin for name,pin in PINS.items()):raise ValueError('source changed during read')
    return {'source':{'role':'existing_authoritative_paper_order_writer','supports_linked_revisions':False},
            'source_cut_sha256':PINS['receiver.sqlite'],'custody_sha256':PINS['custody.json'],
            'read_path':'existing native closed.mjs (verified physical cut); no writes',
            'original_local_occurrence':{'order_rows':len(rows),'creation_events':len(events),'event_sequence':events[0]['seq'],
                    'event_sha256':events[0]['hash'],'native_status':rows[0]['status'],'order_units':rows[0]['quantity'],
                    'local_simulated_fill_price':rows[0]['fill_price'],'unit':e['quantity_unit'],'price_unit':e['price_unit']},
            'linked_revision_in_this_cut':None,'corrected_execution_quantity':None,'released_funds_on_correction':None,
            'untrusted_input_presented_to_actual_mutating_path':False,'second_order_across_a_real_correction_observed':False,
            'source_limit':'Bounded native order and full-fill creation. No scoped correction producer or active predecessor on this path.'}
if __name__=='__main__':print(json.dumps(inspect(),indent=2,sort_keys=True))
