// Read-only native methods on the already closed schema-2 DB. No receiver constructor/transport or proposal.
'use strict';const fs=require('node:fs'),p=require('node:path'),h=require('node:crypto'),a=require('node:assert/strict');
const {DatabaseSync}=require('node:sqlite'),{pathToFileURL}=require('node:url'),{require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const d=p.join(__dirname,'../paper_correction_shadow_v1/observed'),file=p.join(d,'paper.sqlite');
const sha=b=>h.createHash('sha256').update(b).digest('hex');
a.equal(sha(fs.readFileSync(file)),'553844085c63b50d7ade8c6a57c9b0a8b871694fac4ee618c021bb2c26cbb5f5');
const u=pathToFileURL(file);u.search='mode=ro&immutable=1';
const db=new DatabaseSync(u.href,{readOnly:true,allowExtension:false});
try{
 db.exec('PRAGMA query_only=ON; BEGIN;');
 const pol=JSON.parse(db.prepare("SELECT v FROM meta WHERE k='paper_policy'").get().v),q=JSON.parse(fs.readFileSync(p.join(d,'query.json')));
 const core=Object.create(ReceiverCore.prototype);Object.assign(core,{db,stmts:new Map(),opts:{mandateId:q.scope.mandateId,mandate:pol.scope},totalsCache:null});
 a.deepEqual(core.verifyLedger().head,q.exactHead);
 const wire=core.snapshot(),f=wire.orders.find(o=>o.clientOrderId===q.clientOrderId),bookDay=db.prepare('SELECT day FROM orders WHERE order_id=?').get(f.orderId).day;
 const summary=core.totals(bookDay); // pure read-side implementation; this maps are ephemeral cache on façade only.
 console.log(JSON.stringify({wire,scope:{mandateId:q.scope.mandateId,ledgerId:q.scope.ledgerId},head:q.exactHead,day:bookDay,
   targetId:f.orderId,usedDailyCents:summary.used,dayOrderCount:summary.count,symbolGrossCents:Object.fromEntries(summary.sym),positionComponents:Object.fromEntries(summary.pos)}));
}finally{db.close()}
