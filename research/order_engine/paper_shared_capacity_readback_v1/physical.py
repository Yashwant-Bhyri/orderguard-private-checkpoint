"""Bounded R5 projections scoped to one explicitly selected local paper pool, not a second ledger."""
from datetime import datetime,timezone
from pinned import need,sha,obj
from r5_state import rows_for_owner
def select(db,id):
    need(type(id) is str and id and len(id)<128,'enrolled_pool_id_required')
    pool=db.execute('SELECT pool_id,owner_id,account_id,epoch,day,currency,cap_minor,budget_key FROM cap_pool WHERE pool_id=?',(id,)).fetchall()
    need(len(pool)==1,'unique_native_pool_required');p=dict(pool[0])
    need(p['currency']=='USD' and type(p['cap_minor']) is int and 0<p['cap_minor']<=2**53-1,'invalid_pool_denominator_or_currency')
    ms={r['mandate_id']:dict(r) for r in db.execute('SELECT mandate_id,caller_id,pool_id,child_cap_minor,order_cap_minor,public_key FROM cap_child WHERE pool_id=?',(id,))}
    need(ms and len(ms)==len({r['caller_id'] for r in ms.values()}),'ambiguous_scope_membership')
    sql="""SELECT r.* FROM cap_request r JOIN cap_child m ON m.mandate_id=r.mandate_id WHERE m.pool_id=?"""
    req={r['original_id']:dict(r) for r in db.execute(sql,(id,))}
    # No effect for our own registered originals may reside on a foreign budget or currency.
    wrong=db.execute("""SELECT 1 FROM paper_orders o JOIN cap_request r ON o.idempotency_key=r.original_id
        JOIN cap_child m ON m.mandate_id=r.mandate_id WHERE m.pool_id=? AND (o.budget_key IS NOT ? OR o.budget_currency IS NOT ?) LIMIT 1""",
        (id,p['budget_key'],p['currency'])).fetchone()
    need(not wrong,'misattributed_charge_for_enrolled_original')
    rows=rows_for_owner(db,p['budget_key'],p['currency'])
    charges={};used={m:0 for m in ms}
    for e in rows:
        k=e['idempotency_key'];need(k in req and k not in charges,'economic_row_without_unique_enrolled_original')
        r=req[k];m=ms[r['mandate_id']]
        need(all(type(v) is int and 0<v<=2**53-1 for v in (r['quantity'],r['price_minor'],r['quantity']*r['price_minor'])),'invalid_requested_integer_amount')
        need((e['intent_hash'],e['order_id'],e['order_hash'],e['order_json'])==(r['request_hash'],r['order_id'],r['order_hash'],r['order_json']),'native_charge_does_not_bind_original_terms')
        need(e['minor']==r['quantity']*r['price_minor'] and e['cancelled']==0,'charge_amount_or_lifecycle_outside_contract')
        need(type(e['created_at']) is int and datetime.fromtimestamp(e['created_at']/1000,tz=timezone.utc).date().isoformat()==p['day'],'native_charge_outside_enrolled_utc_day')
        need(e['minor']<=m['order_cap_minor'],'local_order_ceiling_exceeded')
        charges[k]={'mandate_id':r['mandate_id'],'caller_id':m['caller_id'],'native_order_id':e['order_id'],'amount_minor':e['minor'],'request_hash':r['request_hash'],'order_hash':e['order_hash']}
        used[r['mandate_id']]+=e['minor']
    need(all(n<=ms[m]['child_cap_minor'] for m,n in used.items()) and sum(used.values())<=p['cap_minor'],'observed_parent_or_child_ceiling_exceeded')
    return p,ms,req,charges
