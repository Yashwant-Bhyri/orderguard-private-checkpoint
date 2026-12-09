// Import only the offline verifier, not the receiver writer/router or any transport.
import {DatabaseSync} from 'node:sqlite';
import {lstatSync,readFileSync,existsSync,realpathSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {resolve} from 'node:path';
import {verifyLedgerDb,SCHEMA_VERSION} from '../../../receiver/core/ledger-verify.ts';

const need=(x,msg)=>{if(!x)throw new Error(msg)};
const sha=b=>createHash('sha256').update(b).digest('hex');
const hex=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const cents=x=>typeof x==='number'&&Number.isSafeInteger(x)&&x>0;
const safe=x=>{need(Number.isSafeInteger(x)&&x>=0,'aggregate_outside_safe_integer');return x};
const ymd=x=>typeof x==='string'&&/^\d{4}-\d\d-\d\d$/.test(x)&&Number.isFinite(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
const token=x=>typeof x==='string'&&/^[A-Za-z0-9_.:/-]{1,160}$/.test(x);
const sameHead=(a,b)=>a?.seq===b?.seq && a?.hash===b?.hash && Number.isSafeInteger(a?.seq)&&a.seq>=0&&hex(a.hash);
function cleanFile(p,pin){
 const s=lstatSync(p);
 need(s.isFile()&&!s.isSymbolicLink()&&s.size>0&&s.size<=32*1024*1024&&!['-wal','-shm','-journal'].some(s=>existsSync(p+s)),
      'not_a_closed_bounded_native_file');
 need(sha(readFileSync(p))===pin,'closed_source_digest_mismatch');
}
const unknown=reason=>({schema:'og.paper-local-capacity-at-cut/1',status:'unknown',reason,accounting:null,authorization_for_new_use:null,
  external_fill_or_release:null,externally_effective_authority:null});

// Independent narrow transition check over the immutable reader's output; this function grants nothing.
// Only a fixture day's placement is read from pinned materialized rows (creation payload omits day).
export function reconcile(events,rows,cutDay,revokedSeq,persistedParentCeiling,signedRevision=null){
 need(ymd(cutDay),'unsupported_day');need(cents(persistedParentCeiling),'no_positive_local_ceiling');
 const orders=new Map(),keys=new Set(),statuses=new Map();let rev=null,revision=0;const transitions=[];const charges=new Map();let peakDay=0;
 function charge(r,delta){const next=safe((charges.get(r.day)??0)+delta);need(next<=persistedParentCeiling,'observed_prefix_exceeds_pinned_parent_ceiling');charges.set(r.day,next);if(r.day===cutDay)peakDay=Math.max(next,peakDay)}
 for(const r of rows){
   need(token(r.order_id)&&token(r.client_order_id)&&!orders.has(r.order_id)&&!keys.has(r.client_order_id)&&cents(r.notional_cents)&&ymd(r.day),'ambiguous_key_amount_or_row_day');
   orders.set(r.order_id,r);keys.add(r.client_order_id);
 }
 for(let i=0;i<events.length;i++){
   const e=events[i];need(e.seq===i+1,'noncontiguous_local_events');
   if(e.type==='held'||e.type==='filled'){
      need(rev===null,'new_economic_creation_after_native_revocation');
      if(signedRevision!==null)need(e.revision===revision,'creation_on_stale_or_unknown_native_revision');
      const r=orders.get(e.order_id);need(r&&!statuses.has(e.order_id)&&r.seq===e.seq&&e.cents===r.notional_cents&&e.client===r.client_order_id,'creation_not_bound_to_same_row_amount');
      charge(r,r.notional_cents);statuses.set(e.order_id,e.type);
   }else if(e.type==='revoked'){
      need(rev===null&&!e.order_id,'ambiguous_revocation');rev=e.seq;
      let n=0,v=0;for(const [k,s] of statuses)if(s==='held'){statuses.set(k,'cancelled');const r=orders.get(k);charge(r,-r.notional_cents);n++;v=safe(v+r.notional_cents)}
      transitions.push({kind:'native_revocation',seq:e.seq,closed_held_orders:n,previous_held_cents_all_days:v});
   }else if(e.type==='approved'||e.type==='cancelled'){
      need(statuses.get(e.order_id)==='held'&&rev===null,'transition_not_from_locally_held');
      if(e.type==='cancelled')charge(orders.get(e.order_id),-orders.get(e.order_id).notional_cents);
      statuses.set(e.order_id,e.type==='approved'?'filled':'cancelled');
   }else if(e.type==='policy_activated'){
      // ReceiverCore.activatePolicy cancels existing holds in events preceding this activation.
      need(rev===null&&signedRevision!==null&&e.revision===revision+1&&![...statuses.values()].includes('held'),'unsupported_revision_transition');
      revision=e.revision;
      transitions.push({kind:'native_policy_revision',seq:e.seq});
   }else throw Error('unsupported_native_event_kind');
 }
 need(rev===revokedSeq,'revocation_frontier_mismatch');
 if(signedRevision!==null)need(revision===signedRevision,'materialized_policy_revision_disagrees');
 need(statuses.size===orders.size,'rows_without_creation_event');
 const sums={all_days_outstanding_held_cents:0,day_held_cents:0,day_native_simulated_filled_notional_cents:0,day_cancelled_original_notional_cents:0,
    day_charged_to_local_notional_cap_cents:0};
 let heldN=0;
 for(const [id,s] of statuses){
   const r=orders.get(id);need(r.status===s,'materialized_status_disagrees_with_replay');const a=r.notional_cents;
   if(s==='held'){heldN++;sums.all_days_outstanding_held_cents=safe(sums.all_days_outstanding_held_cents+a)}
   if(r.day!==cutDay)continue;
   const k=s==='held'?'day_held_cents':s==='filled'?'day_native_simulated_filled_notional_cents':'day_cancelled_original_notional_cents';
   sums[k]=safe(sums[k]+a);
 }
 sums.day_charged_to_local_notional_cap_cents=safe(sums.day_held_cents+sums.day_native_simulated_filled_notional_cents);
 need(sums.day_charged_to_local_notional_cap_cents<=persistedParentCeiling,'above_stored_parent_daily_ceiling');
 need(sums.day_charged_to_local_notional_cap_cents===(charges.get(cutDay)??0),'daily_projection_and_event_flow_disagree');
 return {...sums,peak_day_charged_notional_over_native_event_prefixes_cents:peakDay,all_days_outstanding_held_count:heldN,checked_day_utc:cutDay,persisted_parent_daily_ceiling_cents:persistedParentCeiling,
   native_revocation_seq:rev,native_policy_revision:signedRevision,creations_after_committed_revoke:rev===null?null:0,authority_transitions:transitions,unit:'USD_cents',order_rows:orders.size};
}

function readChecked(path,p,day,ancestor){
 need(p&&[p.tenant,p.book,p.mandate_id,p.receiver_epoch].every(token)&&hex(p.physical_sha256)&&p.reservation_unit==='USD_cents'&&sameHead(p.native_head,p.native_head),
     'independent_scoped_cut_and_unit_required');
 cleanFile(path,p.physical_sha256);
 const uri=pathToFileURL(realpathSync(path));uri.search='mode=ro&immutable=1';let db;
 try{
   db=new DatabaseSync(uri.href,{readOnly:true,allowExtension:false});db.exec('PRAGMA trusted_schema=OFF; PRAGMA query_only=ON;');
   const meta=k=>db.prepare('SELECT v FROM meta WHERE k=?').get(k)?.v;
   need(meta('schema')===String(SCHEMA_VERSION)&&meta('mandate_id')===p.mandate_id,'native_schema_or_mandate_mismatch');
   const stored=meta('paper_policy');let policy=null;
   if(stored!==undefined){
      policy=JSON.parse(stored);
      need(policy.parentId===p.mandate_id&&/^[0-9a-f]{32}$/.test(policy.ledgerId)&&p.receiver_epoch==='native-policy:'+policy.ledgerId&&Number.isSafeInteger(policy.revision)&&policy.revision>=0,'signed_native_incarnation_or_revision_not_bound');
   }else{
      need(p.receiver_epoch==='local:'+p.mandate_id && /^demo-same-[0-9a-f]{32}$/.test(p.mandate_id),'unsupported_unsigned_incarnation_binding');
   }
   const v=verifyLedgerDb(db,{mandateId:p.mandate_id,...(ancestor?{expectHead:ancestor}:{})});
   need(v.ok&&sameHead(v.head,p.native_head),'native_verification_or_exact_head_mismatch');
   const events=db.prepare('SELECT seq,type,order_id,payload FROM events ORDER BY seq').all().map(e=>{
       const b=JSON.parse(e.payload);return {seq:e.seq,type:e.type,order_id:e.order_id,client:b.clientOrderId,cents:b.notionalCents,revision:b.revision}});
   const rows=db.prepare('SELECT seq,order_id,client_order_id,status,day,notional_cents FROM orders ORDER BY seq').all();
   const rawRev=meta('revoked_seq'),ceilingRaw=meta('max_daily_cents');need(typeof ceilingRaw==='string'&&/^[1-9]\d*$/.test(ceilingRaw),'local_ceiling_unavailable');
   const a=reconcile(events,rows,day,rawRev===undefined?null:Number(rawRev),Number(ceilingRaw),policy?.revision??null);
   // Independent SQL formulation of the actual daily charging rule; no inference from amount divided by price.
   const q=db.prepare("SELECT coalesce(sum(CASE WHEN day=? AND status IN ('held','filled') THEN notional_cents ELSE 0 END),0) AS daily,coalesce(sum(CASE WHEN status='held' THEN notional_cents ELSE 0 END),0) AS holds FROM orders").get(day);
   need(q.daily===a.day_charged_to_local_notional_cap_cents&&q.holds===a.all_days_outstanding_held_cents,'sql_charge_and_replay_disagree');
   db.close();db=null;cleanFile(path,p.physical_sha256);
   return {schema:'og.paper-local-capacity-at-cut/1',status:'observed_local_ledger_only',reason:null,
       scope:{tenant:p.tenant,book:p.book,mandate_id:p.mandate_id,receiver_epoch:p.receiver_epoch},physical_sha256:p.physical_sha256,scope_binding:policy?'local_custodian_scope_and_native_policy_ledger_id':'local_custodian_only',
       native_head:v.head,accounting:a,authorization_for_new_use:null,external_fill_or_release:null,externally_effective_authority:null};
 }finally{db?.close()}
}
export function atCut(path,p,day){try{return readChecked(path,p,day,null)}catch(e){return unknown(e.message)}}
export function compare(before,after,day){
 try{
   const old=readChecked(before.path,before.pin,day,null);
   need(['tenant','book','mandate_id','receiver_epoch','reservation_unit'].every(k=>before.pin[k]===after.pin[k]),'incomparable_native_scope_or_epoch');
   need(before.pin.native_head.seq>0&&after.pin.native_head.seq>=before.pin.native_head.seq,'unsupported_head_order');
   const next=readChecked(after.path,after.pin,day,before.pin.native_head);
   return {status:'same_local_lineage_at_two_pinned_cuts',before:old,after:next,difference_in_local_held_cents:
      next.accounting.all_days_outstanding_held_cents-old.accounting.all_days_outstanding_held_cents,
      external_or_reusable_capacity:null};
 }catch(e){return unknown(e.message)}
}
