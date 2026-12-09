// Prospective opt-in LOCAL paper-source receipts. No foreign reports, corrective operations or economics here.
import { createHash, createPublicKey, randomBytes, sign, verify, type KeyObject } from 'node:crypto';
import type { DatabaseSync } from 'node:sqlite';
import { verifyLedgerDb, type LedgerHead } from './ledger-verify.js';

export type SourceOptions = { tenantId: string; bookId: string; signingKey: KeyObject } &
  ({ mode: 'create' } | { mode: 'resume'; ledgerId: string });
export type OriginalScope = { tenantId: string; bookId: string; ledgerId: string; parentId: string; mandateId: string; sourceKeySha256: string };
export type NativeMaterial = { orderId: string; clientOrderId: string; actionHash: string; symbol: string; side: string; quantity: number; price: number; notionalCents: number };
type EventBinding = { type: 'filled'|'approved'; seq: number; prevHash: string; reportedAtMs: number };
const TAG = 'orderguard.local-paper.original-execution.v1';
const hash = (b: Buffer) => createHash('sha256').update(b).digest('hex');
const fp = (pub: KeyObject) => hash(pub.export({type:'spki',format:'der'}));
const validId = (s: string) => typeof s==='string' && /^[a-zA-Z0-9._:-]{1,128}$/.test(s);
function ck(ok: unknown): asserts ok { if(!ok) throw Error('Local paper execution source or receipt does not match its enrollment.'); }
const canonical = (v: unknown): string => v!==null && typeof v==='object'
  ? Array.isArray(v) ? '['+v.map(canonical).join(',')+']' : '{'+Object.entries(v).sort(([a],[b])=>a<b?-1:a>b?1:0).map(([k,x])=>JSON.stringify(k)+':'+canonical(x)).join(',')+'}'
  : JSON.stringify(v);
const eq = (a:unknown,b:unknown)=>canonical(a)===canonical(b);
export function originScope(opt: SourceOptions, ledgerId: string, parentId: string, mandateId: string): OriginalScope {
  ck(opt && (opt.mode==='create'||opt.mode==='resume') && (opt.mode!=='resume'||opt.ledgerId===ledgerId) && validId(opt.tenantId)&&validId(opt.bookId)
      && /^[0-9a-f]{32}$/.test(ledgerId) && validId(parentId)&&validId(mandateId) && opt.signingKey?.type==='private' && opt.signingKey.asymmetricKeyType==='ed25519');
  return {tenantId:opt.tenantId,bookId:opt.bookId,ledgerId,parentId,mandateId,sourceKeySha256:fp(createPublicKey(opt.signingKey))};
}
function claims(scope:OriginalScope,m:NativeMaterial,e:EventBinding,effectId:string) {
  ck(/^[0-9a-f]{32}$/.test(effectId) && Number.isSafeInteger(e.reportedAtMs) && e.reportedAtMs>=0
    && Number.isSafeInteger(e.seq)&&e.seq>0&&/^[0-9a-f]{64}$/.test(e.prevHash)
    && Number.isSafeInteger(m.quantity)&&m.quantity>0 && Number.isFinite(m.price)&&m.price>0
    && Number.isSafeInteger(m.notionalCents)&&m.notionalCents===Math.round(m.quantity*m.price*100));
  return {type:TAG,source:'L8_local_full_at_trusted_price',scope,executionOccurrenceId:effectId,revision:1,
    order:{id:m.orderId,clientId:m.clientOrderId,actionHash:m.actionHash,symbol:m.symbol,side:m.side},
    executed:{units:m.quantity,unit:'instrument_units',priceUsdPerUnit:String(m.price),notionalUsdCents:m.notionalCents},
    sourceReportedAtMs:e.reportedAtMs,knownBy:{eventType:e.type,seq:e.seq,previousHash:e.prevHash}};
}
export function issueOriginal(key:KeyObject,scope:OriginalScope,m:NativeMaterial,e:EventBinding){
  const body=claims(scope,m,e,randomBytes(16).toString('hex'));
  return {body,signature:sign(null,Buffer.from(canonical(body)),key).toString('base64url')};
}
export type OriginalRead = { scope: OriginalScope; trustedPublicKey: KeyObject; exactHead:LedgerHead; orderId:string; clientOrderId:string; actionHash:string };
/** Independent source read. Caller supplies trusted scope, public key and exact pinned head, not discovered from the DB. */
export function readPaperExecutionOriginal(db:DatabaseSync,q:OriginalRead) {
  let begun=false;
  try {
    // One read transaction for the native verification and exact row lookup; this function performs no writes.
    db.exec('BEGIN');begun=true;
    const meta=(k:string)=>db.prepare('SELECT v FROM meta WHERE k=?').get(k)?.v;
    ck(q.trustedPublicKey.type==='public' && q.trustedPublicKey.asymmetricKeyType==='ed25519' && fp(q.trustedPublicKey)===q.scope.sourceKeySha256);
    ck(meta('schema')==='2' && eq(JSON.parse(String(meta('paper_execution_source_v1'))),q.scope) && meta('mandate_id')===q.scope.mandateId);
    const pol=JSON.parse(String(meta('paper_policy')));ck(pol.ledgerId===q.scope.ledgerId&&pol.parentId===q.scope.parentId);
    const check=verifyLedgerDb(db,{mandateId:q.scope.mandateId,expectHead:q.exactHead});
    ck(check.ok && eq(check.head,q.exactHead));
    const row=db.prepare('SELECT * FROM orders WHERE order_id=? AND client_order_id=? AND action_hash=?').get(q.orderId,q.clientOrderId,q.actionHash);
    if(!row || row.status!=='filled')return {status:'no_original_observed' as const, receipt:null};
    const es=db.prepare("SELECT type,seq,hash,prev_hash,payload FROM events WHERE order_id=? AND type IN ('approved','filled')").all(q.orderId);
    ck(es.length===1);const e=es[0]!,raw=JSON.parse(String(e.payload)).paperExecutionOriginalV1;
    ck(raw && typeof raw.signature==='string' && /^[a-zA-Z0-9_-]{86}$/.test(raw.signature) && typeof raw.body?.executionOccurrenceId==='string');
    const body=claims(q.scope,{orderId:q.orderId,clientOrderId:q.clientOrderId,actionHash:q.actionHash,symbol:String(row.symbol),side:String(row.side),quantity:Number(row.quantity),price:Number(row.fill_price),notionalCents:Number(row.notional_cents)},
      {type:e.type as 'approved'|'filled',seq:Number(e.seq),prevHash:String(e.prev_hash),reportedAtMs:raw.body.sourceReportedAtMs},raw.body.executionOccurrenceId);
    ck(eq(body,raw.body) && verify(null,Buffer.from(canonical(body)),q.trustedPublicKey,Buffer.from(raw.signature,'base64url')));
    return {status:'verified_local_original' as const,receipt:{body,signature:raw.signature as string,eventHash:String(e.hash)},venueAck:null,correction:null,actionAuthority:false};
  }catch{return {status:'unavailable' as const,receipt:null}}
  finally{if(begun)db.exec('ROLLBACK')}
}
