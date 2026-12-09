// Keyless, no WebAuthn ceremony or networking. All receiver state is local SQLite memory.
const assert = require('node:assert/strict');
const { require: tsRequire } = require('tsx/cjs/api');
const { ReceiverCore } = tsRequire('../../../receiver/core/receiver-core.ts', __filename);

(async () => {
  const core = new ReceiverCore({ledgerPath: ':memory:', mandateId: 'projection-only',
    fast: true, now: () => Date.parse('2026-03-02T12:00:00Z'),
    mandate: {symbols: ['SYN'], sides: ['buy'], referencePrices: {SYN: 100}, stepUpThresholdUsd: 500,
      maxOrderNotionalUsd: 1000, maxDailyNotionalUsd: 1000, priceBandPct: 1, expiresAt: '2026-03-03T00:00:00Z'}});
  const order = (clientOrderId, quantity) => core.propose({clientOrderId, quantity, symbol: 'SYN', side: 'buy', limitPrice: 100});
  const rows = [];
  // Independent ledger read; compare both held and spent, not only their sum.
  function cut(label, actual, expected) {
    const all = core.orders();
    const cents = status => all.filter(o => o.status === status).reduce((s,o) => s + Math.round(o.notionalUsd*100),0);
    const fill = cents('filled'), held = cents('held');
    const row = [actual, fill, held, 100000 - fill - held, core.revoked];
    assert.deepEqual(row, expected, label);
    assert.equal(core.verifyLedger().ok, true, label);
    rows.push([label, ...row]);
  }
  try {
    const h = await order('step_up_600', 6);
    cut('native_step_up_held', h.decision, ['held',0,60000,40000,false]);
    cut('native_competing_500', (await order('compete_500',5)).reason, ['daily_cap',0,60000,40000,false]);
    cut('native_invalid_approval', (await core.approve(h.orderId, {})).reason, ['approval_invalid',0,60000,40000,false]);
    cut('native_clean_400', (await order('clean_400',4)).decision, ['filled',40000,60000,0,false]);
    core.revoke();
    assert.equal(core.events().filter(e=>e.type==='revoked').length,1);
    assert.equal(core.orders().find(o=>o.orderId === h.orderId).status,'cancelled');
    cut('native_local_revocation', 'revoked', ['revoked',40000,0,60000,true]);
    cut('native_revocation_not_authority', (await order('post_revoke',1)).reason, ['mandate_revoked',40000,0,60000,true]);
    console.log(JSON.stringify(rows,null,2));
  } finally { core.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
