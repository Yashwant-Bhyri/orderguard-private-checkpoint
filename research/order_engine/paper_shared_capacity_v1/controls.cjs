'use strict';
// Non-economic authorization controls against the actual disposable application's write boundary.
// Run on an explicitly created fixture BEFORE closing it for export, never on a real file.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),A=require('./adapter.cjs');
const {PaperLedgerStore}=require('tsx/cjs/api').require('../../../receiver/r5/paper-ledger-store.ts',__filename);
const [d,original]=process.argv.slice(2);
const e=A.read(d,'enrollment.json'),pub=fs.readFileSync(path.join(d,'issuer.pem'),'utf8');
A.verify(pub,'pool-enrollment/1',e); // enroll physical source checked below
const db=A.open(d,true);let r;
try{assert.equal(db.prepare('SELECT enrollment_hash FROM cap_identity').get().enrollment_hash,A.digest(A.canon(e)));
  r=db.prepare('SELECT * FROM cap_enrolled WHERE original_id=?').get(original);assert(r);assert(!db.prepare('SELECT * FROM paper_orders WHERE idempotency_key=?').get(original));}
finally{db.close()}
const material={orderId:r.order_id,intentHash:r.request_hash,orderHash:r.order_hash,order:JSON.parse(r.order_json),marketQuote:{currency:'USD'},marketQuoteResult:{},marketQuoteReceipt:{},execution:{kind:'non_admitted_control'},cancelled:false,createdAt:Date.parse(r.day+'T12:00:00Z')};
const controls={capabilityJti:'no-new-authority',budgetKey:r.budget_key,maxNotionalUsd:r.cap_minor/100,nowMs:material.createdAt};
const results=[];
const ledger=new PaperLedgerStore(path.join(d,'paper.sqlite'));
try{for(const [label,proposed,why] of [
  ['not_enrolled_key',{...controls,budgetKey:'paper-unenrolled',maxNotionalUsd:999},'cap:enrollment'],
  ['not_enrolled_higher_parent_limit',{...controls,maxNotionalUsd:999},'cap:parent']
]){
    let outcome;
    try{outcome=ledger.commit(original,material,proposed).kind}
    catch(err){if(!err.message.includes(why)) throw err;outcome=why}
    assert.equal(outcome,why);assert.equal(ledger.getByIdempotencyKey(original),null);
    results.push({control:label,native_guard_refusal:outcome,original,found_native_order:false});
}}finally{ledger.close()}
console.log(JSON.stringify(results))
