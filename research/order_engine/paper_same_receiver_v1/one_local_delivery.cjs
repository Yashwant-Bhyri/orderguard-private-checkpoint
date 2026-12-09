// Test-only stdin transport. No HTTP listener, URL, venue, auth, or default SDK binding.
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const assert=require('node:assert/strict');
const { DatabaseSync }=require('node:sqlite');
const { pathToFileURL }=require('node:url');
const {require:load}=require('tsx/cjs/api');
const { ReceiverCore,FaultCrash }=load('../../../receiver/core/receiver-core.ts',__filename);
const { B4FaultScheduler }=load('../../../receiver/r5/fault-scheduler.ts',__filename);
(async()=>{
 const w=fs.realpathSync(process.argv[2]),root=fs.realpathSync(os.tmpdir());
 assert.equal(path.dirname(w),root); assert.match(path.basename(w),/^og-same-paper-[A-Za-z0-9_-]+$/);
 const cfg=JSON.parse(fs.readFileSync(path.join(w,'caller-enrollment.json'),'utf8'));
 assert.match(cfg.mandate_id,/^demo-same-[0-9a-f]{32}$/); assert.equal(cfg.receiver_epoch,'local:'+cfg.mandate_id);
 assert.equal(cfg.caller_id,'paper-sdk-same-actor');assert.equal(cfg.tenant,'DEMO');assert.equal(cfg.book,'LAB-A');
 const request=JSON.parse(fs.readFileSync(0,'utf8'));
 assert.deepEqual(request,{clientOrderId:'paper-original',symbol:'SYN',side:'buy',quantity:40,limitPrice:10});
 const uri=pathToFileURL(path.join(w,'caller.sqlite'));uri.search='mode=ro';
 const caller=new DatabaseSync(uri.href,{readOnly:true,allowExtension:false});
 let anchor;
 try{
   caller.exec('PRAGMA query_only=ON;PRAGMA trusted_schema=OFF');
   const row=caller.prepare('SELECT anchor,digest FROM attempt WHERE slot=1').get();
   assert.ok(row);assert.equal(crypto.createHash('sha256').update(row.anchor).digest('hex'),row.digest);
   anchor=JSON.parse(row.anchor); assert.deepEqual(anchor.enrollment,cfg);
   assert.equal(anchor.phase,'original_outcome_unconfirmed');assert.equal(cfg.client_order_id,request.clientOrderId);
   assert.deepEqual(anchor.action,{symbol:request.symbol,side:request.side,quantity:request.quantity,limit_price:request.limitPrice});
 }finally{caller.close()}
 // Fresh disposable actor, permitted to receive exactly one local fixture handoff.
 // Never opens an existing ledger in a mutating mode (even for 'replay').
 const dest=path.join(w,'receiver.sqlite');
 fs.closeSync(fs.openSync(dest,'wx',0o600));
 const faults=new B4FaultScheduler({schemaVersion:1,seed:3,events:[{id:'fault-after',site:'ledger.after_commit_before_reply',occurrence:1,action:'crash'}]});
 const core=new ReceiverCore({ledgerPath:dest,mandateId:cfg.mandate_id,
     mandate:{symbols:['SYN'],sides:['buy'],referencePrices:{SYN:10},maxOrderNotionalUsd:1000,maxDailyNotionalUsd:2000,stepUpThresholdUsd:200,priceBandPct:1,expiresAt:'2030-02-03T00:00:00Z'},
     now:()=>Date.parse('2030-02-02T12:00:00Z'),faults});
 try{
   await core.propose(request);
   throw Error('Expected the native commit/reply fault');
 }catch(e){
   if(!(e instanceof FaultCrash))throw e;
   process.exitCode=75; // no normal reply, no returned order ID, no ACK
 }finally{core.close()}
})().catch(e=>{console.error(String(e.message));process.exitCode=2});
