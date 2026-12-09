// Read-only source audit: no ReceiverCore writer or server import.
import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';import {pathToFileURL} from 'node:url';
import { DatabaseSync } from 'node:sqlite';import { verifiedCut } from '../../../receiver/core/paper-v2-shadow.ts';
const [dir]=process.argv.slice(2),p=path.join(dir,'receiver.sqlite'),hash=()=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const c=JSON.parse(fs.readFileSync(path.join(dir,'custody.json'))),e=JSON.parse(fs.readFileSync(path.join(dir,'caller-enrollment.json')));
const need=(b)=>{if(!b)throw Error('closed receiver scope/cut mismatch')};
need(!['-wal','-shm','-journal'].some(x=>fs.existsSync(p+x))&&hash()===c.physical_sha256);
const u=pathToFileURL(fs.realpathSync(p));u.search='mode=ro&immutable=1';
const db=new DatabaseSync(u.href,{readOnly:true,allowExtension:false});
try {
 db.exec('PRAGMA query_only=ON; PRAGMA trusted_schema=OFF');const h=verifiedCut(db);
 const policy=JSON.parse(db.prepare("SELECT v FROM meta WHERE k='paper_policy'").get().v);
 need(c.mandate_id===e.mandate_id&&e.mandate_id===h.mandate&&e.mandate_id===policy.parentId);
 need(c.receiver_epoch===e.receiver_epoch&&e.receiver_epoch==='native-policy:'+policy.ledgerId);
 need(c.tenant===e.tenant&&c.book===e.book&&c.head.seq===h.head.seq&&c.head.hash===h.head.hash);
 const rows=db.prepare('SELECT order_id,client_order_id,symbol,side,quantity,limit_price,fill_price,notional_cents,status,day FROM orders ORDER BY seq').all();
 const matching=rows.filter(r=>r.client_order_id===e.client_order_id);
 const events=db.prepare('SELECT seq,type,order_id,hash FROM events ORDER BY seq').all();
 const v={mandate_id:h.mandate,receiver_epoch:e.receiver_epoch,physical_sha256:c.physical_sha256,cut:h.head,chain_verified:true,
   revoked:h.revoked,events,orders_total:rows.length,orders_for_original:matching,held_reserved_cents_for_original:matching.filter(x=>x.status==='held').reduce((s,x)=>s+x.notional_cents,0),
   held_reserved_cents_for_book:rows.filter(x=>x.status==='held').reduce((s,x)=>s+x.notional_cents,0),price_unit:'USD_per_SYN_unit',quantity_unit:'SYN_units',
   reservation_unit:'USD_cents',closed_source_only:true}; need(hash()===c.physical_sha256);console.log(JSON.stringify(v));
}finally{db.close()}
