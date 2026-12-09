// Author this isolated fixture only. Never run during review; refuses an existing destination.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {require:load}=require('tsx/cjs/api'); const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const p=path.resolve(process.argv[2]); if (fs.existsSync(p)) throw Error('new fixture destination required');
const mandate={symbols:['SYN'],sides:['buy'],referencePrices:{SYN:10},maxOrderNotionalUsd:1000,maxDailyNotionalUsd:2000,stepUpThresholdUsd:200,priceBandPct:1,expiresAt:'2026-03-03T00:00:00Z'};
(async()=>{const core=new ReceiverCore({mandateId:'demo-lifecycle-A',ledgerPath:p,mandate,now:()=>Date.parse('2026-03-02T12:00:00Z')});
try{const held=await core.propose({clientOrderId:'paper-40',symbol:'SYN',side:'buy',limitPrice:10,quantity:40});assert.equal(held.decision,'held');assert.equal(core.verifyLedger().ok,true);console.log(JSON.stringify(core.orders()));}finally{core.close()}})().catch(e=>{console.error(e);process.exitCode=1});
