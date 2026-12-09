'use strict';
// Read-only candidate interpreter. No writer, simulated or real; no HTTP. Original read uses the actual L8 package.
const f=require('node:fs'),p=require('node:path'),c=require('node:crypto'),{DatabaseSync}=require('node:sqlite'),{pathToFileURL}=require('node:url');
const {readPaperExecutionOriginal}=require('tsx/cjs/api').require('../../../receiver/core/paper-execution-original.ts',__filename);
const domains={role:'og.paper-shadow.role/1',proposal:'og.paper-shadow.replacement/1',cut:'og.paper-shadow.review-frontier/1'};
const canonical=v=>v && typeof v==='object'?Array.isArray(v)?'['+v.map(canonical).join(',')+']':'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canonical(v[k])).join(',')+'}':JSON.stringify(v);
const sha=b=>c.createHash('sha256').update(b).digest('hex'), digest=v=>sha(canonical(v));
const fingerprint=k=>sha(k.export({type:'spki',format:'der'}));
const sign=(key,domain,b)=>({b,s:c.sign(null,Buffer.from(domain+'\0'+canonical(b)),key).toString('base64url')});
function ck(ok,why){if(!ok)throw Error(why)}
const eq=(x,y)=>canonical(x)===canonical(y);
const set=(x,s)=>ck(x&&typeof x==='object'&&!Array.isArray(x)&&eq(Object.keys(x).sort(),s.split(' ').sort()),'unsupported_shape');
const id=s=>typeof s==='string'&&/^[A-Za-z0-9_.:-]{1,128}$/.test(s);
function decode(k,domain,x){set(x,'b s');ck(typeof x.s==='string' && /^[A-Za-z0-9_-]{86}$/.test(x.s) && k.asymmetricKeyType==='ed25519' && c.verify(null,Buffer.from(domain+'\0'+canonical(x.b)),k,Buffer.from(x.s,'base64url')),'signature_not_verified');return x.b}
function openNative(file){const uri=pathToFileURL(file);uri.search='mode=ro&immutable=1';return new DatabaseSync(uri.href,{readOnly:true,allowExtension:false})}
function check(input,trust){
  const out={status:'unavailable',scope:null,original:null,sourceReportedReplacement:null,nativeBookedCorrection:null,actionAuthority:false};
  try{
    const {custodianKey,sourceKey,role,cut,deliveries,db,query}=input;
    set(trust,'custodianSpki expectedRoleDigest exactCutHead');
    ck(fingerprint(custodianKey)===trust.custodianSpki && trust.custodianSpki!==fingerprint(sourceKey),'untrusted_custodian');
    ck(digest(role)===trust.expectedRoleDigest,'not_enrolled_role');const g=decode(custodianKey,domains.role,role);
    set(g,'operation scope epoch sourceSpki nativeHead orderId clientOrderId actionHash occurrenceId predecessorDigest predecessorRevision unit nativeReportedAtMs');
    ck(g.operation==='local_source_shadow_units_replacement_only' && id(g.epoch) && eq(query.scope,g.scope)&&eq(query.exactHead,g.nativeHead)
      && query.orderId===g.orderId&&query.clientOrderId===g.clientOrderId&&query.actionHash===g.actionHash&&g.predecessorRevision===1
      && g.unit==='instrument_units' && g.sourceSpki===fingerprint(sourceKey)&&g.sourceSpki===g.scope.sourceKeySha256,'role_scope_mismatch');
    const r=readPaperExecutionOriginal(db,{...query,trustedPublicKey:sourceKey});ck(r.status==='verified_local_original','native_original_not_verified');
    const o=r.receipt.body;ck(digest(r.receipt)===g.predecessorDigest && o.executionOccurrenceId===g.occurrenceId && o.revision===1
      && o.executed.unit===g.unit&&o.sourceReportedAtMs===g.nativeReportedAtMs,'predecessor_mismatch');
    out.scope=g.scope;out.original={occurrenceId:g.occurrenceId,orderId:g.orderId,units:o.executed.units,unit:g.unit,receiptSha256:g.predecessorDigest,sourceReportedAtMs:g.nativeReportedAtMs};
    // A cut signer alone is not freshness authority: require the exact caller/custodian-trusted frontier for THIS question.
    ck(digest(cut)===trust.exactCutHead,'not_the_enrolled_review_head');const h=decode(custodianKey,domains.cut,cut);
    set(h,'roleDigest nativeHead stream epoch throughSeq asKnownAtMs entries');
    ck(h.roleDigest===trust.expectedRoleDigest&&h.epoch===g.epoch&&h.stream==='single-occurrence-shadow-inbox/1'&&eq(h.nativeHead,g.nativeHead)
      && Number.isSafeInteger(h.asKnownAtMs)&&h.asKnownAtMs>=g.nativeReportedAtMs && Number.isSafeInteger(h.throughSeq)
      && Array.isArray(h.entries)&&Array.isArray(deliveries)&&h.throughSeq===h.entries.length&&h.entries.length===deliveries.length&&h.throughSeq<=128,'incomplete_or_misbound_review');
    let lastTime=g.nativeReportedAtMs;const unique=new Map;
    for(let i=0;i<h.throughSeq;i++){
      const ref=h.entries[i],w=deliveries[i];set(ref,'seq observedAtMs envelopeSha256');
      ck(ref.seq===i+1&&Number.isSafeInteger(ref.observedAtMs)&&ref.observedAtMs>=lastTime&&ref.observedAtMs<=h.asKnownAtMs&&ref.envelopeSha256===digest(w),'source_prefix_not_verified');
      lastTime=ref.observedAtMs;const v=decode(sourceKey,domains.proposal,w);
      set(v,'commandId roleDigest scope epoch nativeHead orderId clientOrderId actionHash occurrenceId previousDigest previousRevision revision replacementUnits unit effectiveAtMs reportedAtMs reason');
      ck(id(v.commandId)&&v.roleDigest===trust.expectedRoleDigest&&eq(v.scope,g.scope)&&v.epoch===g.epoch&&eq(v.nativeHead,g.nativeHead)
        && v.orderId===g.orderId&&v.clientOrderId===g.clientOrderId&&v.actionHash===g.actionHash&&v.occurrenceId===g.occurrenceId
        &&v.previousDigest===g.predecessorDigest&&v.previousRevision===1&&v.revision===2&&v.unit===g.unit
        &&Number.isSafeInteger(v.replacementUnits)&&v.replacementUnits>=0&&v.replacementUnits<=o.executed.units
        &&v.effectiveAtMs===g.nativeReportedAtMs&&Number.isSafeInteger(v.reportedAtMs)&&v.reportedAtMs>=v.effectiveAtMs&&v.reportedAtMs<=ref.observedAtMs
        &&typeof v.reason==='string'&&v.reason.length>0&&v.reason.length<=300,'proposal_outside_enrolled_contract');
      const prior=unique.get(v.commandId);if(prior&&prior.digest!==ref.envelopeSha256)return {...out,status:'disputed',reason:'different_material_same_command'};
      if(!prior)unique.set(v.commandId,{digest:ref.envelopeSha256,body:v,firstObservedAtMs:ref.observedAtMs,seq:ref.seq});
    }
    const at={asKnownAtMs:h.asKnownAtMs,throughSeq:h.throughSeq,head:trust.exactCutHead};
    if(!unique.size)return {...out,status:'no_report_in_enrolled_cut',reviewCut:at};
    if(unique.size!==1)return {...out,status:'disputed',reason:'competing_successors_to_one_predecessor',reviewCut:at};
    const {digest:d,body:v,firstObservedAtMs,seq}=unique.values().next().value;
    return {...out,status:'verified_shadow_report_only',reviewCut:at,envelopesSeen:h.throughSeq,duplicatesIgnored:h.throughSeq-1,
      sourceReportedReplacement:{commandId:v.commandId,units:v.replacementUnits,unit:v.unit,meaning:'proposed_absolute_replacement_not_booked',digest:d,
        precedingOriginal:g.predecessorDigest,revision:2,effectiveAtMs:v.effectiveAtMs,sourceReportedAtMs:v.reportedAtMs,firstObservedAtMs,firstObservedSeq:seq}};
  }catch(e){const known=new Set(['unsupported_shape','signature_not_verified','untrusted_custodian','not_enrolled_role','role_scope_mismatch','native_original_not_verified','predecessor_mismatch','not_the_enrolled_review_head','incomplete_or_misbound_review','source_prefix_not_verified','proposal_outside_enrolled_contract']);return {...out,status:'unavailable',reason:known.has(e.message)?e.message:'invalid_input'};}
}
const parse=(dir,n)=>JSON.parse(f.readFileSync(p.join(dir,n)));
if(require.main===module){
  const [dir,caseName,root,rolePin,cutPin]=process.argv.slice(2);
  if(!dir||!id(caseName)||![root,rolePin,cutPin].every(x=>typeof x==='string'&&/^[0-9a-f]{64}$/.test(x)))throw Error('verify.cjs DIR CASE TRUSTED_CUSTODIAN_SPKI_SHA256 TRUSTED_ROLE_SHA256 EXACT_REVIEW_HEAD_SHA256');
  const db=openNative(p.resolve(dir,'paper.sqlite'));try{
    const group=parse(dir,'cases/'+caseName+'.json'),r=check({db,custodianKey:c.createPublicKey(f.readFileSync(p.join(dir,'custodian.pub'))),sourceKey:c.createPublicKey(f.readFileSync(p.join(dir,'source.pub'))),query:parse(dir,'query.json'),role:parse(dir,'role.json'),cut:group.cut,deliveries:group.deliveries},{custodianSpki:root,expectedRoleDigest:rolePin,exactCutHead:cutPin});
    console.log(JSON.stringify(r,null,2));if(r.status==='unavailable'||r.status==='disputed')process.exitCode=2;
  }finally{db.close()}
}
module.exports={sign,domains,canonical,digest,fingerprint,openNative,check};
