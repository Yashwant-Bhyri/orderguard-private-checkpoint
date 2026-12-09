'use strict';
const {require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const assert=require('node:assert/strict');
const [db,mode]=process.argv.slice(2);
const scope={symbols:['SYN'],sides:['buy'],referencePrices:{SYN:100},maxOrderNotionalUsd:1000,maxDailyNotionalUsd:1000,
 stepUpThresholdUsd:500,priceBandPct:1,expiresAt:'2026-03-03T00:00:00Z'};
const id=mode==='wrong'||mode==='disjoint'?'g1a-synthetic-B':'g1a-synthetic-A';
let core;
(async()=>{
 try {core=new ReceiverCore({mandateId:id,ledgerPath:db,mandate:scope,now:()=>Date.parse('2026-03-02T12:00:00Z')});}
 catch(e){if(mode!=='wrong') throw e;assert.equal(e.code,'bound_elsewhere');console.log(JSON.stringify({mode,pid:process.pid,error:e.code}));return;}
 assert.notEqual(mode,'wrong');
 const propose=(i,q)=>core.propose({clientOrderId:i,symbol:'SYN',side:'buy',limitPrice:100,quantity:q});
 const decisions={};
 if(mode==='seed'){
  decisions.held=await propose('O1',6); decisions.too_much=await propose('O2',5);
  assert.equal(decisions.held.decision,'held');assert.equal(decisions.too_much.decision,'denied');
  assert.equal(core.orders().length,1);
 }else if(mode==='observe'){
  assert.equal(core.orders().length,1);assert.equal(core.orders()[0].status,'held');
 }else if(mode==='revoke'){
  decisions.replay=await propose('O1',6);assert.equal(decisions.replay.ledgerEffect,false);
  assert.equal(decisions.replay.replay,true); assert.equal(core.orders().length,1);
  core.revoke(); decisions.new_after_revocation=await propose('O3',1);
  assert.equal(decisions.new_after_revocation.decision,'denied');
  assert.equal(core.orders()[0].status,'cancelled');
 }else if(mode==='reopen'){
  assert.equal(core.orders()[0].status,'cancelled');assert.ok(core.revokedSeq());
 }else if(mode==='disjoint'){
  decisions.clean=await propose('O1',4);assert.equal(decisions.clean.decision,'filled');
 }else throw Error('bad mode');
 const verify=core.verifyLedger(); assert.equal(verify.ok,true);
 console.log(JSON.stringify({mode,pid:process.pid,mandate:id,decisions,orders:core.orders(),events:core.events(),verify,usedUsd:core.snapshot().usedNotionalUsd}));
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>core?.close());
