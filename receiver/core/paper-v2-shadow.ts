// Read-only observational module. It never imports ReceiverCore, a writer or a provider.
import { createHash } from 'node:crypto';
import type { DatabaseSync } from 'node:sqlite';
import { actionHashOf, SCHEMA_VERSION, verifyLedgerDb } from './ledger-verify.ts';
import { normaliseSymbol } from './valuation.ts';

type Obj=Record<string,unknown>;
type Row=Record<string,any>;
const need=(ok:unknown,why:string):void=>{if(!ok)throw Error(why)};
const id=(s:unknown):s is string=>typeof s==='string' && /^[A-Za-z0-9._:-]{1,96}$/.test(s);
const hex=(s:unknown):s is string=>typeof s==='string' && /^[a-f0-9]{64}$/.test(s);
const keys=(o:unknown,fields:string[]):o is Obj=>!!o&&typeof o==='object'&&!Array.isArray(o)&&Object.keys(o).length===fields.length&&fields.every(f=>Object.hasOwn(o,f));
export interface ShadowAction {symbol:string;side:'buy'|'sell';quantity:number;limitPrice:number}
export interface ShadowEnvelope {tenant:string;book:string;mandate_id:string;client_order_id:string;action:ShadowAction}
export interface ReadScope {tenant:string;book:string;mandate_id:string;snapshot_sha256:string}

export function parseEnvelope(value:unknown):ShadowEnvelope {
 if(!keys(value,['v','tenant','book','mandate_id','client_order_id','action'])||value.v!=='og-paper-shadow/1')throw Error('invalid_envelope');
 for(const k of ['tenant','book','mandate_id','client_order_id'])need(id(value[k]),'invalid_identifier');
 if(!keys(value.action,['symbol','side','quantity','limit_price']))throw Error('invalid_action');
 const a=value.action,sym=normaliseSymbol(a.symbol);
 if(!sym.ok)throw Error('invalid_symbol');
 if(a.side!=='buy'&&a.side!=='sell')throw Error('invalid_side');
 if(typeof a.quantity!=='number'||!Number.isSafeInteger(a.quantity)||a.quantity<=0)throw Error('invalid_quantity');
 if(typeof a.limit_price!=='number'||!Number.isFinite(a.limit_price)||a.limit_price<=0||a.limit_price>1e12)throw Error('invalid_limit_price');
 return {tenant:String(value.tenant),book:String(value.book),mandate_id:String(value.mandate_id),client_order_id:String(value.client_order_id),
   action:{symbol:sym.symbol,side:a.side,quantity:a.quantity,limitPrice:a.limit_price}};
}
export function parseScope(o:unknown):ReadScope{
 if(!keys(o,['v','tenant','book','mandate_id','snapshot_sha256'])||o.v!=='og-shadow-read-scope/1'||
    !id(o.tenant)||!id(o.book)||!id(o.mandate_id)||!hex(o.snapshot_sha256))throw Error('invalid_read_scope');
 return {tenant:o.tenant,book:o.book,mandate_id:o.mandate_id,snapshot_sha256:o.snapshot_sha256};
}
function get(db:DatabaseSync,sql:string,...args:string[]):Row|undefined {return db.prepare(sql).get(...args) as Row|undefined}
function meta(db:DatabaseSync,key:string):unknown{return get(db,'SELECT v FROM meta WHERE k=?',key)?.v}
const sha=(x:string)=>createHash('sha256').update(x).digest('hex');
// Read only documented columns. Do not emit raw meta, raw evidence bodies or keys.
export function verifiedCut(db:DatabaseSync){
 need(meta(db,'schema')===String(SCHEMA_VERSION),'unsupported_native_schema');
 const mandate=meta(db,'mandate_id');need(id(mandate),'invalid_native_mandate');
 const native=verifyLedgerDb(db,{mandateId:String(mandate)}); need(native.ok,'native_ledger_integrity_failed');
 return {mandate,head:native.head,events:native.events,orders:native.orders,revoked:native.revoked,
         footprint:sha(JSON.stringify({head:native.head,events:native.events,orders:native.orders,revoked:native.revoked,
           rows:db.prepare('SELECT seq,order_id,action_hash,notional_cents,status,fill_price,day FROM orders ORDER BY seq').all()}))};
}
const empty={
 mode:'shadow_read_only',admission:'HOLD',grants_authority:false,new_effect:false,
 original_economic_event:null,current_disposition:null,original_decision_response:null,original_delivery:null,
 delivered_to_owner:null,acknowledged_frontier:null,original_response_evidence:'unavailable',
 historical_memory:{effective_time_asof:'unavailable',commit_cut:'unavailable',scope_completeness:'unproved',read_bundle:null},
 admission_dependencies:{economic_scope_membership:'unproved',issuer_currentness:'unproved',commit_clock:'unavailable',
   dynamic_quote_freshness:'unsupported_numeric_mark',shared_cap_closure:'unproved',acknowledged_frontier_completeness:'unproved'},
};
export function preview(db:DatabaseSync,cut:ReturnType<typeof verifiedCut>,scope:ReadScope|null,physicalSha:string,e:ShadowEnvelope){
 const common={...empty,request_id:e.client_order_id};
 if(!scope||scope.tenant!==e.tenant||scope.book!==e.book||scope.mandate_id!==e.mandate_id||scope.snapshot_sha256!==physicalSha)
   return {...common,status:'withheld',reason:'fixture_read_scope_unproved'};
 if(cut.mandate!==scope.mandate_id)return {...common,status:'withheld',reason:'native_mandate_mismatch'};
 const provenance={physical_sha256:physicalSha,head:cut.head,logical_sha256:cut.footprint,read_association:'operator_pinned_fixture_only'};
 const row=get(db,'SELECT order_id,action_hash,status,notional_cents,day FROM orders WHERE client_order_id=?',e.client_order_id);
 if(!row)return {...common,provenance,status:'unavailable',reason:'no_attributable_order_evidence'};
 if(row.action_hash!==actionHashOf(e.mandate_id,e.action))return {...common,status:'withheld',reason:'action_binding_mismatch'};
 const ev=get(db,"SELECT seq,type,order_id,payload,hash FROM events WHERE order_id=? AND type IN ('held','filled')",row.order_id);
 need(!!ev,'missing_native_creation_event');
 const event=ev!,body=JSON.parse(event.payload);
 return {...common,provenance,status:'observed',reason:'local_paper_evidence_only',
   original_economic_event:{type:event.type,seq:event.seq,order_id:event.order_id,event_sha256:event.hash,
     notional_cents:body.notionalCents,originally_reserved_cents:event.type==='held'?body.notionalCents:0},
   current_disposition:{native_status:row.status,order_id:row.order_id,day:row.day,
     order_residual_reserved_cents:row.status==='held'?row.notional_cents:0,current_native_head:cut.head}};
}
