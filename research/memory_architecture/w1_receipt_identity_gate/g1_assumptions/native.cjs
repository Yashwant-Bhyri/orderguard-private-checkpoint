'use strict';
const path=require('node:path'), assert=require('node:assert/strict');
const {require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../../receiver/core/receiver-core.ts', __filename);
const scope={symbols:['SYN'],sides:['buy'],referencePrices:{SYN:100},maxOrderNotionalUsd:5000,
  maxDailyNotionalUsd:5000,priceBandPct:1,expiresAt:'2026-03-03T00:00:00Z'};
(async()=>{
 const core=new ReceiverCore({mandateId:'receipt-audit-local',ledgerPath:':memory:',mandate:scope,now:()=>Date.parse('2026-03-02T12:00:00Z')});
 try {
   const acts=[['transport-A','client-A',1],['transport-B','client-A',1],
               ['transport-C','client-A',2],['transport-D','client-B',1]];
   const obs=[];
   for(const [externalDelivery,clientOrderId,quantity] of acts){
     const d=await core.propose({clientOrderId,symbol:'SYN',side:'buy',limitPrice:100,quantity});
     obs.push({externalDelivery,clientOrderId,quantity,result:d.decision,reason:d.reason||null,
       orderId:d.orderId||null,replay:d.replay||false,ledgerEffect:d.ledgerEffect,rows:core.orders().length});
   }
   assert.deepEqual(obs.map(o=>[o.result,o.replay,o.ledgerEffect,o.rows]),
      [['filled',false,true,1],['filled',true,false,1],['denied',false,false,1],['filled',false,true,2]]);
   assert.equal(obs[0].orderId,obs[1].orderId); assert.notEqual(obs[0].orderId,obs[3].orderId);
   assert.equal(obs[2].reason,'idempotency_conflict'); assert.equal(core.snapshot().usedNotionalUsd,200);
   assert.equal(core.verifyLedger().ok,true);
   console.log(JSON.stringify({scope:'native unsigned synthetic ReceiverCore.propose, in-memory SQLite; externalDelivery only a harness label',observations:obs,usedNotionalUsd:200},null,2));
 } finally {core.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
