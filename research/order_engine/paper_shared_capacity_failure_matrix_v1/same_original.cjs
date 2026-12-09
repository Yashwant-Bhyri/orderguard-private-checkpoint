// Test-only rendezvous around the genuine enrolled adapter, NEVER a ledger implementation.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const A=require('../paper_shared_capacity_v1/adapter.cjs');
const [d,nonce]=process.argv.slice(2);
assert.match(nonce,/^[a-f0-9]{32}$/);
const b=A.read(d,'enrollment.json'),pub=fs.readFileSync(path.join(d,'issuer.pem'),'utf8'),a=A.read(d,'requests/p-red.json');
const result=A.attempt(d,b,pub,a,Date.parse(a.body.day+'T12:00:00Z'),{beforeCommit:f=>{
  if(!f.preview.individually_eligible)throw Error('not eligible at real precommit');
  fs.writeSync(1,JSON.stringify({state:'at_precommit',nonce,pid:process.pid,intent:f.intent_hash})+'\n');
  let v=Buffer.alloc(33);let i=0;while(i<v.length){const n=fs.readSync(0,v,i,v.length-i);if(n===0)throw Error('lost release');i+=n}
  assert.equal(v.toString(),nonce+'\n');
}});
fs.writeSync(1,JSON.stringify({state:'returned',native_kind:result.native_kind,intent:result.intent_hash,charge_minor:result.charged_by_this_call_minor})+'\n');
