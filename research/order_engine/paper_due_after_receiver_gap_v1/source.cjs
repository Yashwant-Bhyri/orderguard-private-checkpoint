'use strict';
// Only previously archived, pinned, fictional L8 physical images. No constructor, writes, real approvals or route.
const f=require('node:fs'),p=require('node:path'),c=require('node:crypto'),a=require('node:assert/strict'),load=require('tsx/cjs/api').require;
const {openNative}=require('../paper_correction_shadow_v1/verify.cjs');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const {readPaperExecutionOriginal}=load('../../../receiver/core/paper-execution-original.ts',__filename);
const dir=p.join(__dirname,'../paper_corrective_lifecycle_v1/original-v1');
const digest=x=>c.createHash('sha256').update(x).digest('hex');
function pinned(name,sha){const bytes=f.readFileSync(p.join(dir,name));a.equal(digest(bytes),sha);return bytes;}
const k=process.argv[2];a.ok(['held','wrong','approved'].includes(k));
const name={held:'held',wrong:'original',approved:'approved'}[k];
const q=JSON.parse(pinned('read-'+name+'.json',{held:'dae772322ee64fd151850942c7861238d65a9e6abf8efb935c2e63b850e4f081',original:'7ed6f81ff3ba7493d1311a9cd464e933552d8dfde6181d2dc80f508dde7103b2',approved:'baa12037dfec820cd63db947884b980a355726f67004b885894658c73403326e'}[name]));
const image=k==='held'?'held-cut.sqlite':'paper.sqlite';
pinned(image,k==='held'?'dfdbf53c9f1de70ca5c1fe4b79e3e61796902d8ea3e8573f1c89317c387cb0e5':'01dc9ce87c7c992adb3d2a293dc81348177ff210450f5bd334fabc45f7607a0a');
const pub=c.createPublicKey(pinned('source-public.pem','718070ead83c0f01caf8ec9e40643b0be859dba98ccb802c6ae25634873f8757'));
const db=openNative(p.join(dir,image));try{
  db.exec('PRAGMA query_only=ON');
  const result=readPaperExecutionOriginal(db,{...q,trustedPublicKey:pub});
  a.ok(['verified_local_original','no_original_observed'].includes(result.status));
  db.exec('BEGIN');const policy=JSON.parse(db.prepare("SELECT v FROM meta WHERE k='paper_policy'").get().v);
  a.equal(policy.ledgerId,q.scope.ledgerId);a.equal(policy.parentId,q.scope.parentId);
  const core=Object.create(ReceiverCore.prototype);Object.assign(core,{db,opts:{mandateId:q.scope.mandateId,mandate:policy.scope},stmts:new Map(),totalsCache:null});
  const native=core.verifyLedger();a.equal(native.ok,true);a.deepEqual(native.head,q.exactHead);const snapshot=core.snapshot();a.equal(snapshot.ledgerIntegrity,true);
  console.log(JSON.stringify({snapshot,original:result,head:native.head}));
}finally{db.close()}
