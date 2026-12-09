"""Read a single enrolled paper risk owner at an operator-pinned SQLite cut. No economic mutation or call replay."""
from pathlib import Path
import argparse,json,sqlite3
from pinned import checked,closed_sqlite,obj,sha,need,unknown,Unknown
from physical import select
from authority import check
HERE=Path(__file__).resolve().parent
def read(pool_id,*,db_path,db_sha,key_path,key_sha,policy_path,policy_sha):
    try:
        key=checked(key_path,key_sha,65536);pol=obj(checked(policy_path,policy_sha,262144))
        with closed_sqlite(db_path,db_sha) as db:
            p,ms,rs,charges=select(db,pool_id)
            enrollment=check(db,pol,key,p,ms,rs)
            originals={}
            for k,r in sorted(rs.items()):
                m=ms[r['mandate_id']];c=charges.get(k)
                originals[k]={'caller_id':m['caller_id'],'mandate_id':r['mandate_id'],'request_hash':r['request_hash'],
                    'requested_minor':r['quantity']*r['price_minor'],'native_order_id':c['native_order_id'] if c else None,
                    'local_charge_status':'observed_native_charge_at_cut' if c else 'registered_no_native_charge_at_cut',
                    'charged_minor':c['amount_minor'] if c else 0,'local_decision':None}
            out={'schema':'og.separate-mandate-shared-capacity-read/1','status':'observed_scoped_local_charges',
                'scope':{k:p[k] for k in ('owner_id','account_id','pool_id','epoch','day','currency')},
                'minor_unit':'USD_cents','source_cut':{'physical_sha256':db_sha,'signed_enrollment_sha256':enrollment,'signer_pem_sha256':key_sha},
                'ceiling_minor':p['cap_minor'],'charged_minor':sum(c['amount_minor'] for c in charges.values()),
                'per_original_fixture_limits':{k:{'child_cap_minor':ms[r['mandate_id']]['child_cap_minor'],'order_cap_minor':ms[r['mandate_id']]['order_cap_minor']} for k,r in rs.items()},
                'originals':originals,'available_capital':None,'may_resubmit':False,'external_outcome':None,
                'scope_basis':'operator-pinned Ed25519 fixture enrollment and child grants; not venue identity or other R5 routes'}
        return out
    except Unknown as e:return unknown(str(e))
    except (sqlite3.Error,OSError,TypeError,KeyError,ValueError,IndexError,OverflowError):return unknown('closed_owner_evidence_unavailable_or_malformed')
