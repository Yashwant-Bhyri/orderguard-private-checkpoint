'use strict';
const assert=require('node:assert/strict'), fs=require('node:fs'), path=require('node:path');
const {require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const {backupLedger}=load('../../../receiver/core/ledger-files.ts',__filename);
const [mode,work,binding]=process.argv.slice(2), source=path.join(work,'source.sqlite');
assert.match(binding,/^restore-test\/single-paper-book\/[a-f0-9-]{36}$/);
let core;
(async()=>{
  if(mode==='backup-old'||mode==='backup-new'){
    const dest=path.join(work,mode==='backup-old'?'before.sqlite':'after.sqlite');
    assert(!fs.existsSync(dest));
    const backup=backupLedger(source,dest);
    assert(backup.ok);
    console.log(JSON.stringify({mode,pid:process.pid,head:backup.head}));return;
  }
  assert(['seed','advance'].includes(mode));
  assert.equal(fs.existsSync(source),mode==='advance');
  const fixture={symbols:['SYN'],sides:['buy'],referencePrices:{SYN:1},maxOrderNotionalUsd:100,maxDailyNotionalUsd:100,stepUpThresholdUsd:5,priceBandPct:0,expiresAt:'2030-01-02T00:00:00Z'};
  core=new ReceiverCore({mandateId:binding,ledgerPath:source,mandate:fixture,now:()=>Date.parse('2030-01-01T12:00:00Z')});
  let reply;
  if(mode==='seed'){
    reply=await core.propose({clientOrderId:'disposable-paper-only-1',symbol:'SYN',side:'buy',quantity:6,limitPrice:1});
    assert.equal(reply.decision,'held');
  } else {
    assert.equal(core.verifyLedger().head.seq,1);
    reply=core.revoke();
    assert.equal(reply.revoked,true);
  }
  const v=core.verifyLedger();
  assert(v.ok);
  console.log(JSON.stringify({mode,pid:process.pid,binding,reply,head:v.head,revoked:v.revoked}));
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(()=>core?.close());
