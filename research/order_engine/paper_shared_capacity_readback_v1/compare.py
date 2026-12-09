"""The operator chooses ONE pool. Verify two custody-pinned cuts, then separately bind actual per-original local returns."""
from pathlib import Path
import json
from pinned import checked,obj,need,Unknown,unknown
from read_pool import read
from returns import attach
ORIG={'pool-P':('p-red','p-blue'),'pool-Q':('q-green',)}
def audit(source,pin_for_manifest,pool,include_returns=True,*,include_arithmetic=False):
    try:
        need(pool in ORIG,'unsupported_scoped_case')
        pins=obj(checked(source/'pins.json',pin_for_manifest,128*1024));args=dict(key_path=source/'issuer.pem',key_sha=pins['issuer.pem'],
            policy_path=source/'enrollment.json',policy_sha=pins['enrollment.json'])
        def look(fn):
            x=read(pool,db_path=source/fn,db_sha=pins[fn],**args)
            if x['status']!='observed_scoped_local_charges':raise Unknown(x['reason'])
            return x
        before,end=look('opening.sqlite'),look('paper.sqlite')
        need(before['scope']==end['scope'] and before['source_cut']['signed_enrollment_sha256']==end['source_cut']['signed_enrollment_sha256']
             and before['ceiling_minor']==end['ceiling_minor'],'different_owner_or_generation_across_cuts')
        opening_rows={k:v for k,v in before['originals'].items() if v['charged_minor']}
        need(all(end['originals'].get(k)==v for k,v in opening_rows.items()),'opening_original_changed')
        new=ORIG[pool];need(all(k in end['originals'] and k not in opening_rows for k in new),'nominated_original_unavailable')
        other={k for k,v in end['originals'].items() if v['charged_minor']} - opening_rows.keys()-set(new)
        need(not other,'other_charges_in_declared_local_window')
        need(before['charged_minor']+sum(end['originals'][k]['charged_minor'] for k in new)==end['charged_minor'],'opening_effects_do_not_reconcile')
        originals={k:end['originals'][k] for k in new}
        fits={}
        for k,r in originals.items():
            limit=end['per_original_fixture_limits'][k]
            child_at_open=sum(o['charged_minor'] for o in opening_rows.values() if o['mandate_id']==r['mandate_id'])
            n=r['requested_minor']
            fits[k]=(n<=limit['order_cap_minor'] and n+child_at_open<=limit['child_cap_minor'] and n+before['charged_minor']<=end['ceiling_minor'])
        combined=before['charged_minor']+sum(r['requested_minor'] for r in originals.values())<=end['ceiling_minor']
        if include_returns:
            for k in new:
                label='returns/'+k+'.json'
                # No inference if the separate named return is missing. Keep a valid economic observation.
                try:
                    v=obj(checked(source/label,pins[label],32768));end=attach(end,v)
                except (Unknown,KeyError,OSError,TypeError,ValueError):continue
            originals={k:end['originals'][k] for k in new}
        end.pop('per_original_fixture_limits',None)
        return {**end,**({'fits_individually_at_opening_by_capacity_arithmetic_only':fits,'all_requests_fit_jointly_at_opening':combined} if include_arithmetic else {}),'originals':originals,'opening_source_cut':before['source_cut'],'opening_charged_minor':before['charged_minor'],
                'nominal_combined_requested_minor':sum(r['requested_minor'] for r in originals.values()),
                'charged_between_pinned_cuts_minor':end['charged_minor']-before['charged_minor'],
                'simultaneity_proved_by_this_read':False,'presentation_scope':'only this pool; no other owner data'}
    except Unknown as e:return unknown(str(e))
    except (OSError,ValueError,KeyError,TypeError):return unknown('case_source_unavailable')
