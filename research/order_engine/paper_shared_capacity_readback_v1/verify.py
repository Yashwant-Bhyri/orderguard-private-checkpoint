"""Local black-box contrasts for evidence source binding; no producer calls, writes, database copying or new originals."""
from cli import *
from compare import audit
from pinned import checked,obj,Unknown
from returns import attach
def main():
    p=audit(SOURCE,PIN,'pool-P',False,include_arithmetic=True);q=audit(SOURCE,PIN,'pool-Q',False,include_arithmetic=True)
    assert (p['opening_charged_minor'],p['charged_minor'],q['opening_charged_minor'],q['charged_minor'])==(2000,8000,500,7000)
    assert p['fits_individually_at_opening_by_capacity_arithmetic_only']=={'p-red':True,'p-blue':True}
    assert p['all_requests_fit_jointly_at_opening'] is False and q['all_requests_fit_jointly_at_opening'] is True
    assert sorted(p['originals'])==['p-blue','p-red'] and list(q['originals'])==['q-green']
    assert all(x['local_decision'] is None for s in (p,q) for x in s['originals'].values())
    assert (p['originals']['p-red']['charged_minor'],p['originals']['p-blue']['charged_minor'])==(6000,0)
    # The sealed return is real, but a third owner's receipt must not explain the absent P charge.
    pins=obj(checked(SOURCE/'pins.json',PIN,131072));row=lambda name:obj(checked(SOURCE/f'returns/{name}.json',pins[f'returns/{name}.json'],65536))
    try:attach(p,row('q-green'))
    except Unknown as e:assert str(e)=='wrong_scope_return'
    else:raise AssertionError('foreign-owner reply used')
    assert attach(p,row('p-blue'))['originals']['p-blue']['local_decision']['native_kind']=='budget-exceeded'
    assert audit(SOURCE,'0'*64,'pool-P')['status']=='unknown' and audit(SOURCE,PIN,'another-pool')['status']=='unknown'
    return {'verified':'signed pool, child delegation, signed original, native row/cut and separate typed return','missing_return_means_no_decision':True,'unrelated_return_rejected':True,'swapped_source_pin_rejected':True,'contents_restricted_to_selected_pool':True}
if __name__=='__main__':print(json.dumps(main(),indent=2))
