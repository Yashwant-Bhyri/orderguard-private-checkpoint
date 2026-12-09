// Project only the existing first-party GET /snapshot wire, never construct a writer.
'use strict';
const f=require('node:fs'),c=require('node:crypto'),p=require('node:path'),assert=require('node:assert/strict');
const {DatabaseSync}=require('node:sqlite'),{pathToFileURL}=require('node:url');
const {ReceiverCore}=require('tsx/cjs/api').require('../../../receiver/core/receiver-core.ts',__filename);
const base=p.resolve(__dirname,'../paper_correction_shadow_v1/observed'),file=p.join(base,'paper.sqlite'),q=p.join(base,'query.json');
const hash=b=>c.createHash('sha256').update(b).digest('hex');
const physical='553844085c63b50d7ade8c6a57c9b0a8b871694fac4ee618c021bb2c26cbb5f5';
assert.equal(hash(f.readFileSync(file)),physical);assert.equal(hash(f.readFileSync(q)),'521d3892f41cc7ad700219669312950c425ef65f007f16167918d78ff7dcea55');
const query=JSON.parse(f.readFileSync(q));assert(!['-wal','-shm','-journal'].some(s=>f.existsSync(file+s)));
const u=pathToFileURL(file);u.search='mode=ro&immutable=1';const db=new DatabaseSync(u.href,{readOnly:true,allowExtension:false});
try{
 db.exec('PRAGMA trusted_schema=OFF; PRAGMA query_only=ON; BEGIN;');
 const policy=JSON.parse(db.prepare("SELECT v FROM meta WHERE k='paper_policy'").get().v);
 assert.equal(policy.ledgerId,query.scope.ledgerId);assert.equal(policy.parentId,query.scope.parentId);
 const native=Object.create(ReceiverCore.prototype);
 native.db=db;native.stmts=new Map();native.opts={mandateId:query.scope.mandateId,mandate:policy.scope};
 const verify=native.verifyLedger(query.exactHead);assert.equal(verify.ok,true);assert.deepEqual(verify.head,query.exactHead);
 const s=native.snapshot();assert.equal(s.ledgerIntegrity,true);
 const wire={orders:s.orders,ledgerIntegrity:s.ledgerIntegrity,revoked:s.revoked,usedNotionalUsd:s.usedNotionalUsd};
 console.log(JSON.stringify(wire));db.exec('ROLLBACK');assert.equal(hash(f.readFileSync(file)),physical);
}finally{db.close()}
