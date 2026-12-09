"""Read only durable R5 economic rows; no admission, freshness, signed enrollment or denial inferred here."""
from pinned import need
def rows_for_owner(db,budget_key,currency):
    need(type(budget_key) is str and budget_key and currency=='USD','explicit_usd_r5_budget_key_required')
    need({r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name IN ('paper_orders','human_mandate_orders','human_mandates')")}=={'paper_orders','human_mandate_orders','human_mandates'},'not_r5_paper_owner')
    q="""SELECT o.order_id,o.idempotency_key,o.intent_hash,o.order_hash,o.order_json,o.cancelled,
        o.budget_notional_minor AS minor,o.budget_currency AS currency,o.created_at AS created_at,
        m.mandate_id,m.idempotency_key AS child_key,m.notional_usd_minor AS child_minor,
        h.mandate_hash AS child_mandate_hash
        FROM paper_orders o LEFT JOIN human_mandate_orders m ON m.order_id=o.order_id
        LEFT JOIN human_mandates h ON h.mandate_id=m.mandate_id
        WHERE o.budget_key=? ORDER BY o.created_at,o.idempotency_key"""
    rows=[dict(r) for r in db.execute(q,(budget_key,))]
    for r in rows:
        need(r['currency']==currency and type(r['minor']) is int and r['minor']>0 and type(r['cancelled']) is int and r['cancelled'] in (0,1),'unsupported_r5_currency_or_amount')
        if r['mandate_id'] is not None:
            need(type(r['child_mandate_hash']) is str and r['child_key']==r['idempotency_key'] and type(r['child_minor']) is int and r['minor']==r['child_minor'],'unbound_child_charge')
    need(len({r['idempotency_key'] for r in rows})==len(rows)==len({r['order_id'] for r in rows}),'ambiguous_r5_effect_identity')
    return rows
