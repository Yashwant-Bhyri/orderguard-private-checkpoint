const assert=require('node:assert/strict');
const {require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const {nativeProjection:project}=require('./typed_native.cjs');
(async()=>{
 const core=new ReceiverCore({mandateId:'typed-paper-A',ledgerPath:':memory:',fast:true,
   now:()=>Date.parse('2026-03-02T12:00:00Z'),mandate:{symbols:['SYN'],sides:['buy'],referencePrices:{SYN:100},
   maxOrderNotionalUsd:1000,maxDailyNotionalUsd:1000,stepUpThresholdUsd:500,priceBandPct:1,expiresAt:'2026-03-03T00:00:00Z'}});
 const log=[];
 function expect(label,report,expected){assert.deepEqual([report.kind,report.reservedCents,report.releaseReason??null,report.grantsAuthority],expected,label);log.push(label);}
 const unavailable=['unavailable',null,null,false];
 try{
   const params={symbol:'SYN',side:'buy',quantity:6,limitPrice:100,clientOrderId:'held'};
   const held=await core.propose(params);
   const before=core.verifyLedger().head;
   const q={mandateId:'typed-paper-A',clientOrderId:'held',orderId:held.orderId,expectedHead:before};
   expect('typed native HELD is a real $600 reservation',project(core,q),['reserved_step_up',60000,null,false]);
   expect('no pin means unknown, not zero',project(core,{...q,expectedHead:null}),unavailable);
   expect('same sequence wrong hash is not a matching cut',project(core,{...q,expectedHead:{seq:before.seq,hash:'0'.repeat(64)}}),unavailable);
   expect('same ID different mandate is unavailable',project(core,{...q,mandateId:'typed-paper-B'}),unavailable);
   assert.equal((await core.approve(held.orderId,{})).reason,'approval_invalid');
   expect('failed approval not a release',project(core,q),['reserved_step_up',60000,null,false]);
   const clean=await core.propose({...params,clientOrderId:'clean',quantity:4});
   const newer=core.verifyLedger().head;
   expect('older verified prefix is not current even before cancellation',project(core,q),unavailable);
   expect('clean fill is not misreported as hold',project(core,{...q,clientOrderId:'clean',orderId:clean.orderId,expectedHead:newer}),unavailable);
   expect('new pin sees holding unchanged',project(core,{...q,expectedHead:newer}),['reserved_step_up',60000,null,false]);
   core.revoke();
   const last=core.verifyLedger().head;
   expect('old pin cannot report pre-cancel balance as current',project(core,{...q,expectedHead:newer}),unavailable);
   expect('current cancelled local row + verified revoke produces release basis',project(core,{...q,expectedHead:last}),
     ['local_reservation_released',0,'mandate_revoked',false]);
   // Different heads across reads: controlled source seam, NOT a concurrency test.
   let n=0;
   const changed={orders:()=>core.orders(),events:()=>core.events(),verifyLedger:()=>{
     n++;return {...core.verifyLedger(),head:n===1?last:newer};}};
   expect('changed cut during read cannot produce a report',project(changed,{...q,expectedHead:last}),unavailable);
   console.log(JSON.stringify({gates:log.length,passed:log},null,2));
 }finally{core.close();}
})().catch(err=>{console.error(err);process.exitCode=1});
