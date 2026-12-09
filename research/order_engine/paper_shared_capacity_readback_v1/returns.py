"""Optional separately pinned process return. An absent paper_orders row alone never proves why."""
from pinned import need,unknown,Unknown
def attach(view,item):
    """One scope's original only. The caller MUST pre-authenticate the local return file digest."""
    need(view['status']=='observed_scoped_local_charges','verified_local_charge_view_required')
    scope=view['scope'];seen=item['scope']
    names={'owner':'owner_id','account':'account_id','pool':'pool_id','epoch':'epoch','day':'day','currency':'currency'}
    need(all(seen[k]==scope[v] for k,v in names.items()),'wrong_scope_return')
    need(item.get('enrollment_hash')==view['source_cut']['signed_enrollment_sha256'],'wrong_enrollment_return')
    k=item['original'];need(k in view['originals'],'return_not_for_this_owner_original')
    r=view['originals'][k];need((item['caller'],item['mandate'],item['intent_hash'])==(r['caller_id'],r['mandate_id'],r['request_hash'])
                              and type(item['charge_minor']) is int and item['charge_minor']==r['requested_minor'],'mismatched_return_binding')
    kind=item['native_kind'];need(item['source']=='local PaperLedgerStore.commit return' and item.get('venue_ack') is None,'unsupported_return_source')
    if kind=='budget-exceeded':
        need(r['local_charge_status']=='registered_no_native_charge_at_cut' and item.get('reason')=='shared_ceiling' and item['charged_by_this_call_minor']==0
             and type(item['native_limit_minor']) is int and item['native_limit_minor']==view['ceiling_minor'],'unreconciled_budget_refusal')
    elif kind=='inserted':
        need(r['local_charge_status']=='observed_native_charge_at_cut' and item['charged_by_this_call_minor']==r['charged_minor'],'unreconciled_insert_return')
    else:raise Unknown('unsupported_return_kind')
    return {**view,'originals':{**view['originals'],k:{**r,'local_decision':{'native_kind':kind,'source':'separately_pinned_local_commit_return'}}}}
