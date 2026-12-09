'use strict';
const fs=require('node:fs'),path=require('node:path'),c=require('node:crypto'),a=require('node:assert/strict');
const {require:load}=require('tsx/cjs/api'),{ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename),
 {SignedPaperPolicy}=load('../../../receiver/core/paper-policy.ts',__filename),{actionHashOf}=load('../../../receiver/core/ledger-verify.ts',__filename),
 {readPaperExecutionOriginal}=load('../../../receiver/core/paper-execution-original.ts',__filename),V=require('./verify.cjs');
const put=(p,v)=>fs.writeFileSync(p,typeof v==='string'?v:JSON.stringify(v,null,2)+'\n',{flag:'wx'});
const sha=b=>c.createHash('sha256').update(b).digest('hex'),publicPem=k=>k.export({format:'pem',type:'spki'}),key=()=>c.generateKeyPairSync('ed25519');
(async()=>{
 const dir=path.resolve(process.argv[2]), file=n=>path.join(dir,n);fs.mkdirSync(dir,{mode:0o700});fs.mkdirSync(file('cases'));fs.mkdirSync(file('views'));
 const owner=key(),source=key(),custodian=key(),stranger=key(),t=Date.parse('2031-03-04T12:00:00Z');
 const parent={symbols:['SYN'],sides:['buy'],maxOrderNotionalUsd:1000,maxDailyNotionalUsd:2000,priceBandPct:1,referencePrices:{SYN:10},expiresAt:'2031-03-05T00:00:00Z'};
 const body=Buffer.from(JSON.stringify(parent)),proof={payload:body.toString('base64'),signature:c.sign(null,body,owner.privateKey).toString('base64')};
 const signedPolicy=new SignedPaperPolicy(proof,Buffer.from(owner.publicKey.export({format:'jwk'}).x,'base64url').toString('base64'));
 const boot={tenantId:'shadow-lab-tenant',bookId:'one-paper-book',mode:'create',signingKey:source.privateKey};
 const dbPath=file('paper.sqlite'),core=new ReceiverCore({ledgerPath:dbPath,mandateId:signedPolicy.parentId,mandate:signedPolicy.parent,signedPolicy,authority:{isActive:async()=>true},now:()=>t,paperExecutionSourceV1:boot});
 let query,sibling;
 try{
   const policy=core.policy(),scope={tenantId:boot.tenantId,bookId:boot.bookId,ledgerId:policy.ledgerId,parentId:policy.parentId,mandateId:policy.parentId,sourceKeySha256:V.fingerprint(source.publicKey)};
   const propose=async (clientOrderId,quantity)=>{const req={symbol:'SYN',side:'buy',quantity,limitPrice:10,clientOrderId},res=await core.propose(req);a.equal(res.decision,'filled');return {scope,orderId:res.orderId,clientOrderId,actionHash:actionHashOf(policy.parentId,req)}};
   query=await propose('isolated-original',16);sibling=await propose('isolated-unrelated',3);
   const head=core.verifyLedger().head;a.equal(head.seq,2);query.exactHead=head;sibling.exactHead=head;
 }finally{core.close()} // The only native writer has exited before any shadow successor is authored.
 const dbBefore=sha(fs.readFileSync(dbPath));
 const native=V.openNative(dbPath);const read=q=>readPaperExecutionOriginal(native,{...q,trustedPublicKey:source.publicKey});
 try{
   const original=read(query),other=read(sibling);a.equal(original.status,'verified_local_original');a.equal(other.status,'verified_local_original');
   const o=original.receipt.body;const grant={operation:'local_source_shadow_units_replacement_only',scope:query.scope,epoch:'shadow-epoch-1',sourceSpki:V.fingerprint(source.publicKey),nativeHead:query.exactHead,
     orderId:query.orderId,clientOrderId:query.clientOrderId,actionHash:query.actionHash,occurrenceId:o.executionOccurrenceId,predecessorDigest:V.digest(original.receipt),predecessorRevision:1,unit:'instrument_units',nativeReportedAtMs:t};
   const role=V.sign(custodian.privateKey,V.domains.role,grant),roleDigest=V.digest(role),custodianSpki=V.fingerprint(custodian.publicKey);
   const b={commandId:'source-review-1',roleDigest,scope:query.scope,epoch:grant.epoch,nativeHead:query.exactHead,orderId:query.orderId,clientOrderId:query.clientOrderId,actionHash:query.actionHash,
    occurrenceId:o.executionOccurrenceId,previousDigest:grant.predecessorDigest,previousRevision:1,revision:2,replacementUnits:15,unit:'instrument_units',
    effectiveAtMs:t,reportedAtMs:t+3000,reason:'Scripted paper-source discrepancy for non-economic shadow review; not a venue observation.'};
   const envelope=(mods={},k=source.privateKey)=>V.sign(k,V.domains.proposal,{...b,...mods});const good=envelope();
   const cuts={},views={};function capture(name,deliveries,known,expect){
     const entries=deliveries.map((w,i)=>({seq:i+1,observedAtMs:t+4000+i*1000,envelopeSha256:V.digest(w)}));
     const cut=V.sign(custodian.privateKey,V.domains.cut,{roleDigest,nativeHead:query.exactHead,stream:'single-occurrence-shadow-inbox/1',epoch:grant.epoch,throughSeq:entries.length,asKnownAtMs:t+known,entries});
     const trust={custodianSpki,expectedRoleDigest:roleDigest,exactCutHead:V.digest(cut)};
     const input={db:native,custodianKey:custodian.publicKey,sourceKey:source.publicKey,role,cut,deliveries,query};
     const r=V.check(input,trust);a.equal(r.status,expect,JSON.stringify(r));a.equal(r.nativeBookedCorrection,null);
     put(file('cases/'+name+'.json'),{cut,deliveries});put(file('views/'+name+'.json'),r);cuts[name]=trust.exactCutHead;views[name]={input,trust,status:r.status};
   }
   capture('before',[],2000,'no_report_in_enrolled_cut');
   capture('later',[good],4000,'verified_shadow_report_only');
   capture('repeat',[good,good],5000,'verified_shadow_report_only');
   capture('fork',[good,envelope({commandId:'source-review-2',replacementUnits:14})],5000,'disputed');
   capture('same-id-conflict',[good,envelope({replacementUnits:14})],5000,'disputed');
   capture('bad-predecessor',[envelope({previousDigest:'0'.repeat(64)})],4000,'unavailable');
   capture('wrong-scope',[envelope({scope:{...b.scope,bookId:'different'}})],4000,'unavailable');
   capture('wrong-key',[envelope({},stranger.privateKey)],4000,'unavailable');
   capture('stale-epoch',[envelope({epoch:'shadow-epoch-0'})],4000,'unavailable');
   capture('wrong-native-head',[envelope({nativeHead:{seq:1,hash:original.receipt.eventHash}})],4000,'unavailable');
   a.equal(V.check(views.before.input,views.later.trust).reason,'not_the_enrolled_review_head');
   a.equal(V.check({...views.later.input,deliveries:[]},views.later.trust).status,'unavailable');
   a.equal(V.check({...views.later.input,query:{...query,exactHead:{seq:1,hash:original.receipt.eventHash}}},views.later.trust).status,'unavailable');
   a.deepEqual(read(query),original);a.deepEqual(read(sibling),other);a.equal(sha(fs.readFileSync(dbPath)),dbBefore);
   put(file('query.json'),query);put(file('sibling-query.json'),sibling);put(file('role.json'),role);put(file('native-original.json'),original);put(file('native-unrelated.json'),other);put(file('custodian.pub'),publicPem(custodian.publicKey));put(file('source.pub'),publicPem(source.publicKey));
   put(file('review-custody.json'),{custodianSpki,roleDigest,heads:cuts,dbShaBefore:dbBefore,dbShaAfter:sha(fs.readFileSync(dbPath)),unrelatedOriginalDigest:V.digest(other),claim:'fixture-custodian selected finite, separate observed stream; alternative forks are counterfactual branches, not events of the clean family'});
   console.log('Native recorded 16; the separately enrolled source later proposed 15 for this occurrence. No native row, budget or position changed. Conflict stays disputed; separate 3-unit original unchanged.');
 }finally{native.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
