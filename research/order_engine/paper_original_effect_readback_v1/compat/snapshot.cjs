// Closed read-only façade for calling the actual ReceiverCore.orders/verifyLedger/snapshot methods.
// Never run ReceiverCore constructor: its normal database boot path is a writer.
'use strict';
const fs=require('node:fs'),{DatabaseSync}=require('node:sqlite'),{pathToFileURL}=require('node:url'),p=require('node:path'),c=require('node:crypto'),assert=require('node:assert/strict');
const load=require('tsx/cjs/api').require;
const {ReceiverCore}=load('../../../../receiver/core/receiver-core.ts',__filename),{SignedPaperPolicy}=load('../../../../receiver/core/paper-policy.ts',__filename);
const D=p.resolve(__dirname,'../../paper_corrective_lifecycle_v1/original-v1'),sha=b=>c.createHash('sha256').update(b).digest('hex');
const pm=fs.readFileSync(p.join(D,'pins.json'));assert.equal(sha(pm),'e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96');const pins=JSON.parse(pm);
const read=n=>{const b=fs.readFileSync(p.join(D,n));assert.equal(sha(b),pins[n]);return b};
const name=process.argv[2];assert(['paper.sqlite','held-cut.sqlite'].includes(name));const f=p.join(D,name);read(name);assert(!['-wal','-shm','-journal'].some(s=>fs.existsSync(f+s)));
const policy=new SignedPaperPolicy(JSON.parse(read('parent.json')),Buffer.from(c.createPublicKey(read('mandate-signer.pem')).export({format:'jwk'}).x,'base64url').toString('base64'));
const u=pathToFileURL(f);u.search='mode=ro&immutable=1';const db=new DatabaseSync(u.href,{readOnly:true,allowExtension:false});
try{
 db.exec('PRAGMA trusted_schema=OFF; PRAGMA query_only=ON; BEGIN;');
 const native=Object.create(ReceiverCore.prototype);native.db=db;native.stmts=new Map();native.opts={mandateId:policy.parentId,signedPolicy:policy};
 const query=JSON.parse(read(name==='paper.sqlite'?'read-original.json':'read-held.json'));
 assert.deepEqual(native.verifyLedger(query.exactHead).head,query.exactHead);
 const s=native.snapshot();assert(s.ledgerIntegrity);
 // Existing GET /snapshot sends exactly these four keys in receiver/bridge/serve.mjs.
 const wire={orders:s.orders,ledgerIntegrity:s.ledgerIntegrity,revoked:s.revoked,usedNotionalUsd:s.usedNotionalUsd};
 console.log(JSON.stringify(wire));db.exec('ROLLBACK');read(name);
}finally{db.close()}
