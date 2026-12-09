"""Pure assertions over actual native returns + independently reopened read-only cuts; none make a transaction."""
from ledger_cut import need
def terms(r):return {k:v for k,v in r.items() if k not in ('status','fill_price','approved_events')}
def window(pre,post,oid):
    need(pre['ledger']==post['ledger'] and pre['parent']==post['parent'],'mixed receiver incarnation/parent')
    need(pre['events']==post['events'][:len(pre['events'])],'changed prefix')
    a=pre['orders'][oid];b=post['orders'][oid];need(terms(a)==terms(b),'original material changed')
    return a,b,post['events'][len(pre['events']):]
def positive(pre,post,oid,reply):
    a,b,extra=window(pre,post,oid)
    need(a['status']=='held' and a['approved_events']==0 and a['fill_price'] is None,'before was not a hold')
    need(b['status']=='filled' and b['fill_price']==b['trusted_price'] and b['approved_events']==1,'not a single paper fill')
    need([(e['type'],e['order_id']) for e in extra]==[('approved',oid)] and set(pre['orders'])==set(post['orders']),'not sole scoped effect')
    need(reply['decision']=='filled' and reply['orderId']==oid and reply['reason']=='owner_passkey_approved' and reply['ledgerEffect'] is True,'no original approving return')
    return {'from':'held','to':'filled','approved_delta':1,'new_orders':0,'quantity':b['quantity'],'notional_cents':b['notional_cents'],'fill_price':b['fill_price']}
def binding(proof,ledger,oid):
    body=proof['body']
    return {'domain':body.get('purpose')=='orderguard.paper-order-approval.v1','parent':body.get('parentId')==ledger['parent'],'incarnation':body.get('ledgerId')==ledger['ledger'],'revision':body.get('revision')==ledger['policy_revision'],'order':body.get('orderId')==oid}
