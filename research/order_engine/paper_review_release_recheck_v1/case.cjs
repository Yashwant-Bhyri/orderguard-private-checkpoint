'use strict';
// Disposable real native L8 simulator only. Synthetic signing material travels through anonymous pipes, never files.
const f=require('node:fs'),p=require('node:path'),c=require('node:crypto'),assert=require('node:assert/strict'),sp=require('node:child_process');
const {DatabaseSync,backup}=require('node:sqlite'),load=require('tsx/cjs/api').require;
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename);
const {SignedPaperPolicy}=load('../../../receiver/core/paper-policy.ts',__filename);
const {actionHashOf}=load('../../../receiver/core/ledger-verify.ts',__filename);
const {readPaperExecutionOriginal}=load('../../../receiver/core/paper-execution-original.ts',__filename);
const {openNative}=require('../paper_correction_shadow_v1/verify.cjs');
const {canonical,digest}=require('../paper_correction_shadow_v1/verify.cjs');
const origin='https://paper.localhost', rpId='paper.localhost',clock=Date.parse('2031-06-02T12:00:00Z');
const parentTerms={symbols:['SYN'],sides:['buy'],maxOrderNotionalUsd:1000,maxDailyNotionalUsd:3000,priceBandPct:1,
  stepUpAboveUsd:500,referencePrices:{SYN:10},expiresAt:'2031-06-03T00:00:00Z'};
const target={symbol:'SYN',side:'buy',quantity:60,limitPrice:10,clientOrderId:'review-60'}, sibling={...target,quantity:61,clientOrderId:'review-61'};
const fp=pub=>c.createHash('sha256').update(pub.export({format:'der',type:'spki'})).digest('hex');
const sign=(secret,x)=>{const b=Buffer.from(canonical(x));return {payload:b.toString('base64'),signature:c.sign(null,b,secret).toString('base64')}};
const unpack=x=>JSON.parse(Buffer.from(x.payload,'base64'));
const put=(dir,name,value)=>f.writeFileSync(p.join(dir,name),JSON.stringify(value,null,2)+'\n',{flag:'wx'});
function mat(core,req){
 const s=core.policy(),r=core.orders().find(x=>x.clientOrderId===req.clientOrderId);
 assert.ok(r);const h=actionHashOf(s.parentId,req), ev=core.events().find(e=>e.type==='held'&&e.orderId===r.orderId);
 assert.ok(ev);const payload=JSON.parse(ev.payload);
 assert.deepEqual([r.symbol,r.side,r.quantity,r.limitPrice],[req.symbol,req.side,req.quantity,req.limitPrice]);assert.equal(payload.revision,0);
 return {issue:'inspect_exact_native_stepup_terms/1',ledgerId:s.ledgerId,parentId:s.parentId,reviewRevision:s.revision,
   orderId:r.orderId,clientOrderId:r.clientOrderId,actionHash:h,heldEvent:{seq:ev.seq,hash:ev.hash},status:r.status,
   symbol:r.symbol,side:r.side,quantity:r.quantity,limitPrice:r.limitPrice,heldPriceUsd:r.trustedPrice,notionalUsd:r.notionalUsd,
   reviewAboveUsd:s.scope.stepUpThresholdUsd};
}
function reviewAckFits(ack,key,m){
 const body=Buffer.from(ack.payload,'base64');
 return c.verify(null,body,key,Buffer.from(ack.signature,'base64')) && canonical(JSON.parse(body))===canonical(m) && m.status==='held';
}
async function child(x){
 const {registrationResponse,authenticationResponse}=await import('../../../receiver/bridge/synthetic-passkey.mjs');
 const seed=c.createPrivateKey(x.owner),pub=c.createPublicKey(seed),reviewKey=c.createPrivateKey(x.review),reviewPub=c.createPublicKey(reviewKey);
 const parentProof=sign(seed,parentTerms),policy=new SignedPaperPolicy(parentProof,Buffer.from(pub.export({format:'jwk'}).x,'base64url').toString('base64'));
 const out={},caps={},issuerInputs=[],ledger={};let stage='',avail={A:true,B:true};
 const dir=x.dir;const dbPath=n=>p.join(dir,n+'-live.sqlite');
 for(const n of ['A','B']){
   const sk=c.createPrivateKey(x[n].source),passSk=c.createPrivateKey(x[n].passkey);
   const pass={credentialId:x[n].credentialId,publicKey:c.createPublicKey(passSk),signingHandle:passSk,counter:x.prepared?.counters[n]||0};
   const source={mode:x.phase==='prepare'?'create':'resume',tenantId:'C13-fiction',bookId:'book-'+n,signingKey:sk,...(x.prepared?{ledgerId:x.prepared.scopes[n].ledgerId}:{})};
   const core=new ReceiverCore({ledgerPath:dbPath(n),signedPolicy:policy,mandate:policy.parent,mandateId:policy.parentId,
    authority:{isActive:async()=>{issuerInputs.push({stage,book:n,observedActive:avail[n]});return avail[n]}},
    now:()=>clock,webauthn:{origin,rpId},paperExecutionSourceV1:source});
   const st=core.policy(),scope={tenantId:source.tenantId,bookId:source.bookId,ledgerId:st.ledgerId,parentId:policy.parentId,mandateId:policy.parentId,sourceKeySha256:fp(c.createPublicKey(sk))};
   ledger[n]={core,pass,scope};
 }
 const state=n=>{const o=ledger[n].core,q=o.verifyLedger();assert.ok(q.ok);return {head:q.head,policyRevision:o.policy().revision,
    ledgerId:o.policy().ledgerId,orders:o.orders().map(r=>({id:r.orderId,key:r.clientOrderId,quantity:r.quantity,status:r.status,notionalUsd:r.notionalUsd})),
    events:o.events().map(e=>({seq:e.seq,type:e.type,orderId:e.orderId,hash:e.hash})),localHeldUsd:o.orders().filter(v=>v.status==='held').reduce((a,r)=>a+r.notionalUsd,0)}};
 const save=async(n,tag)=>{const db=new DatabaseSync(dbPath(n),{readOnly:true});try{await backup(db,p.join(dir,n+'-'+tag+'.sqlite'))}finally{db.close()}};
 const owner=(n,id)=>{const s=ledger[n].core.policy();return sign(seed,{purpose:'orderguard.paper-order-approval.v1',parentId:s.parentId,ledgerId:s.ledgerId,revision:s.revision,orderId:id})};
 const challenge=(n,id,proof)=>ledger[n].core.beginApproval(id,proof);
 const assertion=(n,ch)=>authenticationResponse(ledger[n].pass,ch.challenge,origin);
 const finish=(n,id,as,proof)=>ledger[n].core.approve(id,as,proof);
 try{
  if(x.phase==='prepare'){
    stage='initial_admission';for(const n of ['A','B']){
      const {core,pass}=ledger[n];await core.registerOwnerPasskey(registrationResponse(pass,core.passkeyRegistrationChallenge(),origin));
      assert.equal((await core.propose(target)).decision,'held');if(n==='A')assert.equal((await core.propose(sibling)).decision,'held');
    }
    const packet=mat(ledger.A.core,target),ack=sign(reviewKey,packet),own=owner('A',packet.orderId),old=assertion('A',challenge('A',packet.orderId,own));
    for(const n of ['A','B']){await save(n,'before');caps[n]=state(n)}
    const b=mat(ledger.B.core,target);assert.equal(b.orderId,packet.orderId);assert.equal(b.actionHash,packet.actionHash);assert.notEqual(b.ledgerId,packet.ledgerId);
    return {public:{pid:process.pid,scopes:Object.fromEntries(Object.entries(ledger).map(([k,v])=>[k,v.scope])),
      initial:caps,reviewPacket:packet,reviewAck:ack,ownerProof:own,ownerPublic:pub.export({format:'pem',type:'spki'}),reviewPublic:reviewPub.export({format:'pem',type:'spki'}),
      sourcePublic:Object.fromEntries(['A','B'].map(n=>[n,c.createPublicKey(c.createPrivateKey(x[n].source)).export({format:'pem',type:'spki'})])),
      parentProof,issuerInputs},volatile:{old,counters:{A:ledger.A.pass.counter,B:ledger.B.pass.counter}}};
  }
  const prep=x.prepared,q=prep.reviewPacket,oldProof=prep.ownerProof,A=ledger.A.core,B=ledger.B.core;
  const event=(key,n,reply,prev)=>{const now=state(n);out[key]={book:n,ledgerId:now.ledgerId,decisionOrError:reply,beforeHead:prev.head,afterHead:now.head,nativeOrderStates:now.orders};return now};
  const failBegin=(n,id,proof)=>{try{challenge(n,id,proof);throw Error('unexpected challenge');}catch(e){assert.equal(e.code,'approval_invalid');return {stage:'beginApproval',error:e.code,noNewChallenge:true}}};
  // A review acknowledgment is a newly authored, non-economic fixture receipt: an optional gate consumed
  // after restart. Native owner authorization and the WebAuthn challenge below are independently required.
  assert.ok(reviewAckFits(prep.reviewAck,reviewPub,mat(A,target)));
  assert.ok(!reviewAckFits(prep.reviewAck,reviewPub,mat(A,sibling)));assert.ok(!reviewAckFits(prep.reviewAck,reviewPub,mat(B,target)));
  const sid=mat(A,sibling).orderId;
  stage='old_challenge_after_restart';let prev=state('A');const oldRes=await finish('A',q.orderId,x.old,oldProof);assert.equal(oldRes.reason,'approval_invalid');event(stage,'A',oldRes,prev);
  stage='wrong_same_book_order';prev=state('A');event(stage,'A',failBegin('A',sid,oldProof),prev);
  stage='wrong_physical_scope_same_order_id';prev=state('B');event(stage,'B',failBegin('B',q.orderId,oldProof),prev);
  stage='owner_released_exact';prev=state('A');const clean=await finish('A',q.orderId,assertion('A',challenge('A',q.orderId,oldProof)),oldProof);assert.equal(clean.decision,'filled');event(stage,'A',clean,prev);
  stage='repeat_original';prev=state('A');const replay=A.priorApproval(q.orderId,oldProof);assert.equal(replay.replay,true);event(stage,'A',replay,prev);
  const stale=owner('A',sid);
  stage='issuer_inactive_at_release';prev=state('A');const first=challenge('A',sid,stale);avail.A=false;
  const no=await finish('A',sid,assertion('A',first),stale);assert.equal(no.reason,'mandate_revoked');event(stage,'A',no,prev);
  // Registered test issuer now available again so a real signed policy change can be processed. No local revoke event was issued.
  avail.A=true;stage='synthetic_owner_restates_policy';const ch=challenge('A',sid,stale),st=A.policy(),rev=sign(seed,
     {purpose:'orderguard.paper-draft-activation.v1',parentId:st.parentId,ledgerId:st.ledgerId,revision:st.revision,draft:{...parentTerms,maxOrderNotionalUsd:600}});
  prev=state('A');const changed=await A.activatePolicy(rev);assert.equal(changed.cancelled,1);event(stage,'A',{policyRevision:changed.policy.revision,cancelled:changed.cancelled},prev);
  stage='prior_revision_approval';prev=state('A');const old=await finish('A',sid,assertion('A',ch),stale);assert.equal(old.reason,'approval_invalid');event(stage,'A',old,prev);
  stage='new_revision_cannot_revive_cancelled';prev=state('A');const fresh=owner('A',sid);const no2=await finish('A',sid,assertion('A',ch),fresh);assert.equal(no2.reason,'mandate_changed');event(stage,'A',no2,prev);
  stage='independent_B_exact_owner';prev=state('B');const bowner=owner('B',q.orderId);const bclean=await finish('B',q.orderId,assertion('B',challenge('B',q.orderId,bowner)),bowner);assert.equal(bclean.decision,'filled');event(stage,'B',bclean,prev);
  for(const n of ['A','B']){
   await save(n,'after');const {core,scope}=ledger[n];const query={scope,exactHead:state(n).head,orderId:q.orderId,clientOrderId:target.clientOrderId,actionHash:actionHashOf(policy.parentId,target)};
   const db=openNative(p.join(dir,n+'-after.sqlite'));const read=readPaperExecutionOriginal(db,{...query,trustedPublicKey:c.createPublicKey(prep.sourcePublic[n])});db.close();
   assert.equal(read.status,'verified_local_original');assert.equal(read.receipt.body.executed.units,60);assert.equal(read.receipt.body.knownBy.eventType,'approved');
   caps[n]={state:state(n),original:read,query};
  }
  assert.equal(out.owner_released_exact.afterHead.seq,out.owner_released_exact.beforeHead.seq+1);
  for(const k of ['repeat_original','wrong_same_book_order','wrong_physical_scope_same_order_id','old_challenge_after_restart','issuer_inactive_at_release','prior_revision_approval','new_revision_cannot_revive_cancelled'])assert.deepEqual(out[k].beforeHead,out[k].afterHead);
  return {pid:process.pid,steps:out,issuerInputs,final:caps,proofs:{oldSiblingApproval:stale,signedPolicyChange:rev,newRevisionApproval:fresh,otherBookApproval:bowner},
    fixtureReviewAck:{matchesExactAfterRestart:true,transfersToSibling:false,transfersToOtherLedger:false,
      nativeSupervisoryEvidenceClosure:null,authorityToAct:false}};
 }finally{for(const n of ['A','B'])ledger[n].core.close()}
}
async function main(){
 if(process.argv[2]==='child')return console.log(JSON.stringify(await child(JSON.parse(f.readFileSync(0,'utf8')))));
 const dir=p.resolve(process.argv[2]);f.mkdirSync(dir,{mode:0o700});
 const gen=a=>c.generateKeyPairSync(a,...(a==='ec'?[{namedCurve:'prime256v1'}]:[])).privateKey.export({format:'pem',type:'pkcs8'});
 const cfg={dir,owner:gen('ed25519'),review:gen('ed25519')};
 for(const n of ['A','B'])cfg[n]={source:gen('ed25519'),passkey:gen('ec'),credentialId:c.randomBytes(32).toString('base64url')};
 function run(input){return JSON.parse(sp.execFileSync(process.execPath,[__filename,'child'],{input:JSON.stringify(input),encoding:'utf8',maxBuffer:1<<20}));}
 const pre=run({...cfg,phase:'prepare'}),post=run({...cfg,phase:'release',prepared:{...pre.public,counters:pre.volatile.counters},old:pre.volatile.old});
 assert.notEqual(pre.public.pid,post.pid);const physical={};for(const n of ['A','B'])for(const cut of ['before','after']){
   const k=n+'-'+cut+'.sqlite';physical[k]=c.createHash('sha256').update(f.readFileSync(p.join(dir,k))).digest('hex');}
 put(dir,'capture.json',{schema:'og.paper-review-release-recheck/1',nativeLayer:'L8 fixed already-held local paper obligation',phase1:pre.public,phase2:post,physical,
   note:'Reported issuer source is a fixture liveness function, not a real authority service. Review ack is separately authored fixture input, not evidence of a human reading. No venue, owner delivery or externally scoped supervisory case closure.'});
 console.log('Archived consent to inspect the terms did not move either paper order. Fresh approval filled only its exact local hold. A signed policy change cancelled the sibling; its old approval did nothing. The separate ledger still needed, and accepted, its own owner proof.');
}
main().catch(e=>{console.error(e.message);process.exitCode=1});
