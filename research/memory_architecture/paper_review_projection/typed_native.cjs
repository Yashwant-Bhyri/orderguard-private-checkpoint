// Read-only adapter. Only a local native reader, never a client-supplied status message.
const {require: load} = require('tsx/cjs/api');
const {orderIdOf} = load('../../../receiver/core/ledger-verify.ts', __filename);
const NONE = reason => ({kind:'unavailable',reason,reservedCents:null,grantsAuthority:false});
const same = (a,b) => a && b && Number.isSafeInteger(a.seq) && a.seq===b.seq && a.hash===b.hash;
function nativeProjection(core, {mandateId, clientOrderId, orderId, expectedHead}) {
  if (!mandateId || !clientOrderId || !orderId || orderIdOf(mandateId,clientOrderId)!==orderId)
    return NONE('identity_not_bound');
  if (!expectedHead || typeof expectedHead.hash!=='string' || !/^[a-f0-9]{64}$/.test(expectedHead.hash))
    return NONE('missing_head');
  try {
    const before=core.verifyLedger();
    // The native verifier permits prefix membership; this answer concerns exact-cut freshness.
    if (!before.ok || !same(before.head,expectedHead)) return NONE('unverified_or_different_cut');
    const row=core.orders().find(o=>o.orderId===orderId && o.clientOrderId===clientOrderId);
    if (!row) return NONE('order_not_observed');
    const events=core.events();
    const origin=events.find(e=>e.type==='held' && e.orderId===orderId && e.seq===row.seq);
    if (!origin) return NONE('not_a_step_up_hold');
    const cents=JSON.parse(origin.payload).notionalCents;
    if (!Number.isSafeInteger(cents) || cents<=0 || Math.round(row.notionalUsd*100)!==cents)
      return NONE('inconsistent_amount');
    const subsequent=events.filter(e=>e.seq>origin.seq);
    const revoke=subsequent.find(e=>e.type==='revoked' && e.orderId===null && JSON.parse(e.payload).mandateId===mandateId);
    const priorDisposition=subsequent.some(e=>e.orderId===orderId && (e.type==='cancelled' || e.type==='approved'));
    const after=core.verifyLedger();
    if (!after.ok || !same(after.head,before.head)) return NONE('cut_changed_during_read');
    const base={source:'paper_receiver',originalCents:cents,grantsAuthority:false,asOf:before.head};
    if (row.status==='held' && !after.revoked && !revoke && !priorDisposition)
      return {...base,kind:'reserved_step_up',reservedCents:cents,releaseReason:null};
    if (row.status==='cancelled' && after.revoked && revoke && !priorDisposition)
      return {...base,kind:'local_reservation_released',reservedCents:0,releaseReason:'mandate_revoked'};
    // A later revocation is NOT necessarily the reason an already-cancelled order was released.
    return NONE('other_disposition_or_unsupported_evidence');
  } catch {return NONE('reader_unavailable');}
}
module.exports={nativeProjection};
