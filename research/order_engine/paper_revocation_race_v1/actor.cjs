// No socket/HTTP server. This executable only admits the fresh private paper rehearsal.
'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os'),crypto=require('node:crypto');
const assert=require('node:assert/strict'),{DatabaseSync}=require('node:sqlite'),{pathToFileURL}=require('node:url');
const {require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const {SignedPaperPolicy}=load('../../../receiver/core/paper-policy.ts',__filename);
const {parentProofFromSignedMandate}=load('../../../receiver/core/signed-mandate.ts',__filename);
const {B4FaultScheduler}=load('../../../receiver/r5/fault-scheduler.ts',__filename);
const H=b=>crypto.createHash('sha256').update(b).digest('hex');
(async()=>{
 const [op,dir]=process.argv.slice(2);assert.ok(['init','deliver'].includes(op));
 const w=fs.realpathSync(dir),kind=path.basename(w),parent=path.dirname(w);assert.ok(['race','clean','other'].includes(kind));
 assert.equal(path.dirname(parent),fs.realpathSync(os.tmpdir()));assert.match(path.basename(parent),/^og-paper-revoke-[\w-]+$/);
 const raw=fs.readFileSync(path.join(w,'mandate.json'),'utf8'),pub=fs.readFileSync(path.join(w,'fixture-signing.pub'),'utf8').trim();
 const policy=new SignedPaperPolicy(parentProofFromSignedMandate(raw),pub),ledgerPath=path.join(w,'receiver.sqlite');
 const faults=new B4FaultScheduler({schemaVersion:1,seed:3,events:kind==='race'?[{id:'r1',site:'mandate.approval.before_commit',occurrence:1,action:'revoke'}]:[]});
 const issuerReads=[];let core;
 if(op==='init')fs.closeSync(fs.openSync(ledgerPath,'wx',0o600));
 else{assert.ok(fs.statSync(ledgerPath).isFile());}
 const args={mandateId:policy.parentId,mandate:policy.parent,signedPolicy:policy,ledgerPath,
   now:()=>Date.parse('2030-02-02T12:00:00Z'),faults,authority:{isActive:async()=>{issuerReads.push({returned:true,revoked_at_read:core.revoked});return true}}};
 core=new ReceiverCore(args);
 try{
  const state=core.policy();assert.equal(state.parentId,policy.parentId);
  if(op==='init'){assert.equal(core.orders().length,0);console.log(JSON.stringify({ledger_id:state.ledgerId,parent_id:state.parentId}));return;}
  const cfg=JSON.parse(fs.readFileSync(path.join(w,'caller-enrollment.json'),'utf8'));
  assert.equal(cfg.receiver_epoch,'native-policy:'+state.ledgerId);assert.equal(cfg.mandate_id,state.parentId);
  const req=JSON.parse(fs.readFileSync(0,'utf8'));
  assert.deepEqual(req,{clientOrderId:'paper-original',symbol:'SYN',side:'buy',quantity:40,limitPrice:10});
  const uri=pathToFileURL(path.join(w,'caller.sqlite'));uri.search='mode=ro&immutable=1';
  const c=new DatabaseSync(uri.href,{readOnly:true,allowExtension:false});
  let anchor;
  try{c.exec('PRAGMA query_only=ON');const r=c.prepare('SELECT anchor,digest FROM attempt WHERE slot=1').get();assert.ok(r);assert.equal(H(r.anchor),r.digest);
   anchor=JSON.parse(r.anchor);assert.deepEqual(anchor.enrollment,cfg);assert.equal(cfg.client_order_id,req.clientOrderId);
   assert.deepEqual(anchor.action,{symbol:req.symbol,side:req.side,quantity:req.quantity,limit_price:req.limitPrice});
  }finally{c.close();}
  // Native denial has no per-request ledger row. Never evaluate a second proposal
  // in a used fixture or use absence of that denial row as authorization.
  assert.equal(core.verifyLedger().events,0);assert.equal(core.orders().length,0);assert.equal(core.revoked,false);
  const result=await core.propose(req);
  const rep=faults.report();assert.equal(rep.unappliedEventIds.length,0);assert.equal(issuerReads.length,1);
  console.log(JSON.stringify({input:req,ledger_id:state.ledgerId,parent_id:policy.parentId,issuer_reads:issuerReads,
    observations:rep.observations,call_return:result,revoked_at_return:core.revoked,observed_local_clock:'2030-02-02T12:00:00Z'}));
 }finally{core.close();}
})().catch(e=>{console.error(String(e.message));process.exitCode=2});
