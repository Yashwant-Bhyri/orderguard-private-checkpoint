"""One enrolled paper caller, no sibling or pool totals in any returned field."""
import argparse,importlib.util,json
from pathlib import Path
D=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('og.capacity_owner_projection',D/'ingress.py')
I=importlib.util.module_from_spec(spec);spec.loader.exec_module(I)

def _projected_native_evidence(scope_packet, *, original, caller, mandate, scope, expected_scope_cut, local_return=None):
    """Only call after the published whole-run receipts and query enrollment have been admitted.
    A physical read with NO call return is a legitimate limited view, not a fabricated denial.
    """
    I.need(scope_packet['status']=='observed_scoped_local_charges' and scope_packet['schema']=='og.separate-mandate-shared-capacity-read/1' and
           scope_packet['may_resubmit'] is False and scope_packet['external_outcome'] is None and
           scope_packet['available_capital'] is None and scope_packet['minor_unit']=='USD_cents' and scope_packet['scope']==scope and
           scope['currency']=='USD' and scope_packet['source_cut']['physical_sha256']==expected_scope_cut)
    r=scope_packet['originals'][original]
    I.need(r['caller_id']==caller and r['mandate_id']==mandate and r['local_decision'] is None)
    n=r['charged_minor'];I.need(type(n) is int and n>=0 and n== (r['requested_minor'] if r['local_charge_status']=='observed_native_charge_at_cut' else 0))
    I.need((r['local_charge_status']=='registered_no_native_charge_at_cut' and r['native_order_id'] is None and n==0) or
           (r['local_charge_status']=='observed_native_charge_at_cut' and type(r['native_order_id']) is str and n>0))
    reply=earlier=None
    if local_return is not None:
        a=local_return;t=a['scope']
        I.need(a['source']=='local PaperLedgerStore.commit return' and a['original']==original and a['caller']==caller and a['mandate']==mandate and
               a['intent_hash']==r['request_hash'] and a['charge_minor']==r['requested_minor'] and
               a['enrollment_hash']==scope_packet['source_cut']['signed_enrollment_sha256'] and 
               all(t[k]==scope[j] for k,j in [('owner','owner_id'),('account','account_id'),('pool','pool_id'),('epoch','epoch'),('day','day'),('currency','currency')]) and
               a['preview']['individually_eligible'] is True and a['venue_ack'] is None)
        earlier=True
        if a['native_kind']=='inserted' and n>0 and a['charged_by_this_call_minor']==n and a['reason'] is None:reply='committed_to_paper_book'
        elif a['native_kind']=='budget-exceeded' and a['reason']=='shared_ceiling' and n==0 and a['charged_by_this_call_minor']==0:reply='denied_by_capacity'
        else:raise ValueError('unadmitted native reply')
    return I.owner_fact({**I.unavailable(),'status':'observed_scoped_paper_charge','source_verified':True,
                       'draft':I.wording(earlier,reply,n),'earlier_check':'individually_eligible' if earlier else None,
                       'observed_final_reply':reply,'local_amount_charged_at_cut':{'minor_units':n,'currency':'USD'}})

NATIVE=D.parents[2]/'order_engine/paper_shared_capacity_v1/observed'
READER=D.parents[2]/'order_engine/paper_shared_capacity_readback_v1'
RUN_PIN="0fdf2a030dcf174575a31fb6eaa1bde3d716e63d5eecd2c878a9d893280907a6"
ENROLLMENT="5c325352fa9bfb63f42e3b9c5069f2f5976f350eebc1e19d56cf2c2e9173b970"
# Local demonstration bindings: a separate user-facing service would first authenticate
# its caller and select their enrollment, not let them supply any of these identifiers.
SLOTS={"demo-red":("p-red","caller-red","red"),"demo-blue":("p-blue","caller-blue","blue")}
SCOPE=dict(owner_id="owner-P",account_id="account-P",pool_id="pool-P",epoch="P-1",day="2031-03-04",currency="USD")

BOOK_PIN="fe1db063856f058657074536aa4e05ac577e15391cb15a3f8fce088b0086a6b4"

def selected_evidence_read(book_bytes,*,slot,ledger_only=False,expected_caller=None,manifest=None,return_loader=None):
    try:
        original,caller,mandate=SLOTS[slot]
        if expected_caller is not None and expected_caller!=caller:return I.unavailable()
        I.need(manifest is not None)
        pins=I.read_bytes(manifest,RUN_PIN)
        b=I.read_bytes(book_bytes,BOOK_PIN)
        I.need(b['source_cut']['physical_sha256']==pins['paper.sqlite'] and
               b['opening_source_cut']['physical_sha256']==pins['opening.sqlite'] and
               b['source_cut']['signed_enrollment_sha256']==ENROLLMENT and
               b['source_cut']['signer_pem_sha256']==pins['issuer.pem'])
        r=None
        if not ledger_only:
            label=f'returns/{original}.json'
            # The separate return can be missing. Keep scoped physical evidence
            # while withholding any claim about the original call or earlier check.
            try:r=I.read_bytes(return_loader(label),pins[label])
            except (TypeError,ValueError,OSError,KeyError):r=None
        return _projected_native_evidence(b,original=original,caller=caller,mandate=mandate,scope=SCOPE,
                                          expected_scope_cut=pins['paper.sqlite'],local_return=r)
    except (ValueError,OSError,TypeError,AttributeError,KeyError):return I.unavailable()

def read(slot,*,ledger_only=False,expected_caller=None):
    try:
        # Fail before loading the pool report for a foreign selector. Only one
        # original's separately observed call can be loaded by this display.
        if slot not in SLOTS or (expected_caller is not None and SLOTS[slot][1]!=expected_caller):return I.unavailable()
        return selected_evidence_read((READER/'pool-P-physical.json').read_bytes(),slot=slot,ledger_only=ledger_only,
               expected_caller=expected_caller,manifest=(NATIVE/'pins.json').read_bytes(),return_loader=lambda label:(NATIVE/label).read_bytes())
    except (ValueError,OSError,TypeError,AttributeError,KeyError):return I.unavailable()
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('slot',choices=tuple(SLOTS))
    a.add_argument('--expected-caller');a.add_argument('--ledger-only',action='store_true')
    print(json.dumps(read(**vars(a.parse_args())),ensure_ascii=False,sort_keys=True,indent=2))
