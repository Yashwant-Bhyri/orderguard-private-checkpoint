// Fixed historical native paper lineage. Read and verify only; never construct ReceiverCore.
import {readFileSync,existsSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {DatabaseSync} from 'node:sqlite';
import {verifyLedgerDb} from '../../../receiver/core/ledger-verify.ts';
const dir=new URL('../w1_native_restore_pair/observed/native/',import.meta.url);
const binding='restore-test/single-paper-book/595c5a7d-c363-484c-ba52-31015828359d';
const request='disposable-paper-only-1', order='og_f8c52ecfcde68c23';
const pins={
  1:{file:'before.sqlite',bytes:'0d350595597bafaa93209eb992ca5f9d1d1912c83c05006edfbb31b0400e30a9',head:'d8802836ba3c10f41a9c11ca7b2bd0128d4c1208a3e96c5a3de61fcb6fb078ba',status:'held'},
  2:{file:'after.sqlite',bytes:'0f2bf747f6b21a237b9b0ce0d509e5f0f4fa5c64f1c4eef93774ea58fe1b4d3f',head:'d7796aa47dc5f00664c5e7fa7ff7c76c9e3b3893e9a30e0fede2fad72b74b689',status:'cancelled'}
};
const digest=p=>createHash('sha256').update(readFileSync(p)).digest('hex');
const req=(b,msg)=>{if(!b)throw Error(msg)};
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
export function history(cut) {
  const x=pins[cut];req(x&&Number.isSafeInteger(cut),'UNENROLLED_NATIVE_CUT');
  const url=new URL(x.file,dir),p=fileURLToPath(url);
  req(!['-wal','-shm','-journal','.lock'].some(s=>existsSync(p+s))&&digest(p)===x.bytes,'REQUIRES_PINNED_CLOSED_NATIVE_SNAPSHOT');
  url.search='?mode=ro&immutable=1';
  const db=new DatabaseSync(url.href,{readOnly:true});
  try {
    const verify=verifyLedgerDb(db,{mandateId:binding,expectHead:{seq:cut,hash:x.head}});
    req(verify.ok&&verify.head.seq===cut&&verify.head.hash===x.head&&verify.revoked===(cut===2),'NATIVE_REPLAY_OR_FRONTIER_MISMATCH');
    const meta=db.prepare('SELECT k FROM meta ORDER BY k').all().map(r=>r.k);
    const storedIdentity=db.prepare("SELECT v FROM meta WHERE k='mandate_id'").get()?.v;
    const tables=db.prepare("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name").all().map(r=>r.name);
    const events=db.prepare('SELECT seq,type,order_id,payload,prev_hash,hash FROM events ORDER BY seq').all();
    const row=db.prepare('SELECT seq,order_id,client_order_id,action_hash,status,fill_price FROM orders WHERE client_order_id=?').get(request);
    req(eq(tables,['events','meta','orders'])&&eq(meta,cut===1?['mandate_id','max_daily_cents','schema']:['mandate_id','max_daily_cents','revoked_seq','schema'])
        &&storedIdentity===binding&&row?.seq===1&&row.order_id===order&&row.status===x.status&&row.fill_price===null,'UNSUPPORTED_FIXTURE_INVENTORY');
    const evidence=events.map(e=>{
      const payload=JSON.parse(e.payload), keys=Object.keys(payload).sort();
      if(e.seq===1)req(e.type==='held'&&e.order_id===order&&payload.clientOrderId===request&&
        eq(keys,['clientOrderId','limitPrice','notionalCents','quantity','side','symbol','trustedPrice']),'ORIGINAL_RECORD_CHANGED');
      else req(e.seq===2&&e.type==='revoked'&&e.order_id===null&&eq(keys,['mandateId'])&&payload.mandateId===binding,'REVOCATION_RECORD_CHANGED');
      return {seq:e.seq,kind:e.type,order_id:e.order_id,enrolled_mandate_id:e.type==='revoked'?payload.mandateId:null,retained_evidence_field_names:keys,
        previous_event_sha256:e.prev_hash,event_sha256:e.hash};
    });
    return {schema:'og.native-authority-history/1',operator_question:'Can this historical paper order be cited as an approval for a new request today?',
      answer:'NO',known_cut:{domain:'single enrolled receiver event sequence, not wall time',seq:cut,hash:x.head,physical_sha256:x.bytes},
      historical_facts:{mandate_id:storedIdentity,client_order_id:row.client_order_id,native_order_id:row.order_id,original_action_sha256:row.action_hash,
        original_local_disposition:'HELD_NOT_APPROVED',local_disposition_at_cut:row.status,locally_revoked_at_cut:verify.revoked,approval_events_observed:events.filter(e=>e.type==='approved').length,
        revocation_actor:null,gate_state_at_cut:cut===1?'HELD_NO_RECORDED_LOCAL_REVOCATION_AT_THIS_CUT':'MANDATE_REVOKED_HELD_ORDER_CANCELLED'},
      evidence,retained_schema:{tables,metadata_keys:meta},
      proof_boundaries:{native_log_and_projection:'VERIFIED_TO_PINNED_PAPER_HEAD',claim_of_original_signed_grant:'UNPROVEN_NO_SIGNED_MANDATE_BYTES_OR_PROOF_REFERENCE_IN_THIS_FIXTURE',
          historical_signer_identity:null,authenticated_owner_actor:null,original_actor_grant_or_chain:null,
          retained_order_approval_assertion:null,retained_revocation_signature:null,off_host_origin_attestation:null,
          meaning_of_action_hash:'identifies canonical request terms with mandate ID; not a signature or proof of a grant',
          proof_of_all_external_actions_or_issuers:'NOT_ESTABLISHED'},
      new_request:{permission_from_this_history:false,live_authority_not_queried:true,
        reason:cut===1?'Being held and not yet locally revoked is not approval or present authority.':'The scoped native record is revoked. The prior hold never became an approved order. No approval can be carried forward.',
        next_read_if_needed:'An independent current-issuer authority record for this actor, action, exact mandate generation and scope. Do not re-submit from this historical view.'},
      side_effects:[]};
  } finally {db.close();req(digest(p)===x.bytes,'SOURCE_CHANGED')}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href) {
  try {const a=process.argv.slice(2);req(a.length===0||(a.length===2&&a[0]==='--known-cut'&&/^[0-9]+$/.test(a[1])),'usage: node history.mjs [--known-cut 1|2]');
       console.log(JSON.stringify(history(a.length?Number(a[1]):2),null,2));}
  catch(e){console.log(JSON.stringify({state:'UNAVAILABLE',reason:e.message,permission_from_history:false}));process.exitCode=2}
}
