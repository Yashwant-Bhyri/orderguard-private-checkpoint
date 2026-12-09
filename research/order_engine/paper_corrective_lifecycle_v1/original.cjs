'use strict';
const fs=require('node:fs'),path=require('node:path'),c=require('node:crypto'),a=require('node:assert/strict');
const {DatabaseSync,backup}=require('node:sqlite'),{require:load}=require('tsx/cjs/api');
const {ReceiverCore}=load('../../../receiver/core/receiver-core.ts',__filename),{SignedPaperPolicy}=load('../../../receiver/core/paper-policy.ts',__filename),{actionHashOf}=load('../../../receiver/core/ledger-verify.ts',__filename),{readPaperExecutionOriginal}=load('../../../receiver/core/paper-execution-original.ts',__filename);
const sha=b=>c.createHash('sha256').update(b).digest('hex');const put=(p,o)=>fs.writeFileSync(p,typeof o==='string'?o:JSON.stringify(o,null,2)+'\n',{flag:'wx'});
(async()=>{
 const d=path.resolve(process.argv[2]);fs.mkdirSync(d,{mode:0o700});const f=n=>path.join(d,n),dbPath=f('paper.sqlite');
 const auth=c.generateKeyPairSync('ed25519'),src=c.generateKeyPairSync('ed25519'),proof=o=>{const bytes=Buffer.from(JSON.stringify(o));return {payload:bytes.toString('base64'),signature:c.sign(null,bytes,auth.privateKey).toString('base64')}};
 const parent=proof({symbols:['SYN'],sides:['buy'],maxOrderNotionalUsd:1000,maxDailyNotionalUsd:2000,priceBandPct:1,stepUpAboveUsd:500,referencePrices:{SYN:10},expiresAt:'2030-02-03T00:00:00Z'});
 const policy=new SignedPaperPolicy(parent,Buffer.from(auth.publicKey.export({format:'jwk'}).x,'base64url').toString('base64'));
 const source={mode:'create',tenantId:'isolated-tenant',bookId:'paper-book',signingKey:src.privateKey};
 const origin='https://paper.localhost',now=Date.parse('2030-02-02T12:00:00Z'),opts={ledgerPath:dbPath,mandateId:policy.parentId,signedPolicy:policy,mandate:policy.parent,authority:{isActive:async()=>true},webauthn:{origin,rpId:'paper.localhost'},now:()=>now};
 let core=new ReceiverCore({...opts,paperExecutionSourceV1:source});const policyState=core.policy();
 const scope={tenantId:source.tenantId,bookId:source.bookId,ledgerId:policyState.ledgerId,parentId:policy.parentId,mandateId:policy.parentId,sourceKeySha256:sha(src.publicKey.export({format:'der',type:'spki'}))};
 const resume={...source,mode:'resume',ledgerId:scope.ledgerId};source.signingKey=auth.privateKey; // a mutated caller option cannot switch the source after enrollment
 const req={symbol:'SYN',side:'buy',quantity:40,limitPrice:10,clientOrderId:'paper-sim-original'};
 const query=(r,id,head)=>({scope,exactHead:head,orderId:id,clientOrderId:r.clientOrderId,actionHash:actionHashOf(policy.parentId,r)});
 function lookup(q,file=dbPath,pub=src.publicKey){const db=new DatabaseSync(file,{readOnly:true});try{return readPaperExecutionOriginal(db,{...q,trustedPublicKey:pub})}finally{db.close()}}
 const evidence={};
 // The SQL abort only fires if the newly signed source event was already inserted in this same transaction.
 const hook=new DatabaseSync(dbPath);hook.exec(`CREATE TRIGGER fixture_fault BEFORE INSERT ON orders WHEN EXISTS(SELECT 1 FROM events WHERE order_id=NEW.order_id AND json_extract(payload,'$.paperExecutionOriginalV1.signature') IS NOT NULL) BEGIN SELECT RAISE(ABORT,'observed_sourced_event_before_order_write'); END`);hook.close();
 try{await core.propose(req);throw Error('no injected fault')}catch(err){a.match(err.message,/observed_sourced_event_before_order_write/);evidence.rollback_error=err.message}
 const ro=new DatabaseSync(dbPath,{readOnly:true});evidence.rollback_seen_from_new_connection={events:ro.prepare('SELECT COUNT(*) n FROM events').get().n,orders:ro.prepare('SELECT COUNT(*) n FROM orders').get().n};await backup(ro,f('after-fault.sqlite'));ro.close();a.deepEqual(evidence.rollback_seen_from_new_connection,{events:0,orders:0});a.equal(core.verifyLedger().events,0);
 const drop=new DatabaseSync(dbPath);drop.exec('DROP TRIGGER fixture_fault');drop.close();
 const good=await core.propose(req);a.equal(good.decision,'filled');const head1=core.verifyLedger().head;a.equal(head1.seq,1);
 const q1=query(req,good.orderId,head1),first=lookup(q1);a.equal(first.status,'verified_local_original');a.equal(first.receipt.body.executed.units,40);
 const replay=await core.propose(req);a.equal(replay.replay,true);a.deepEqual(core.verifyLedger().head,head1);a.deepEqual(lookup(q1),first);
 const heldReq={...req,quantity:60,clientOrderId:'paper-sim-approval'},hold=await core.propose(heldReq);a.equal(hold.decision,'held');
 const qHeld=query(heldReq,hold.orderId,core.verifyLedger().head);const held=lookup(qHeld);a.equal(held.status,'no_original_observed');const hdb=new DatabaseSync(dbPath,{readOnly:true});try{await backup(hdb,f('held-cut.sqlite'))}finally{hdb.close()}put(f('read-held.json'),qHeld);
 const {virtualPasskey,registrationResponse,authenticationResponse}=await import('../../../receiver/bridge/synthetic-passkey.mjs');
 const passkey=virtualPasskey();await core.registerOwnerPasskey(registrationResponse(passkey,core.passkeyRegistrationChallenge(),origin));
 const ownerProof=proof({purpose:'orderguard.paper-order-approval.v1',parentId:scope.parentId,ledgerId:scope.ledgerId,revision:policyState.revision,orderId:hold.orderId});
 const challenge=core.beginApproval(hold.orderId,ownerProof),accepted=await core.approve(hold.orderId,authenticationResponse(passkey,challenge.challenge,origin),ownerProof);a.equal(accepted.decision,'filled');const head=core.verifyLedger().head;
 const approvedQ=query(heldReq,hold.orderId,head),approved=lookup(approvedQ);a.equal(approved.status,'verified_local_original');a.equal(approved.receipt.body.executed.units,60);a.equal(approved.receipt.body.knownBy.eventType,'approved');a.notEqual(approved.receipt.body.executionOccurrenceId,first.receipt.body.executionOccurrenceId);
 const duplicate=await core.approve(hold.orderId,authenticationResponse(passkey,challenge.challenge,origin),ownerProof);a.equal(duplicate.replay,true);a.deepEqual(core.verifyLedger().head,head);core.close();
 a.throws(()=>new ReceiverCore(opts));a.throws(()=>new ReceiverCore({...opts,paperExecutionSourceV1:{...resume,ledgerId:'a'.repeat(32)}}));a.throws(()=>new ReceiverCore({...opts,paperExecutionSourceV1:{...resume,signingKey:auth.privateKey}}));a.throws(()=>new ReceiverCore({...opts,paperExecutionSourceV1:{...resume,bookId:'wrong'}}));
 core=new ReceiverCore({...opts,paperExecutionSourceV1:resume});a.deepEqual(core.verifyLedger().head,head);const finalQ=query(req,good.orderId,head);a.deepEqual(lookup(finalQ),first);
 a.equal(lookup(q1).status,'unavailable');a.equal(lookup({...finalQ,scope:{...scope,bookId:'not-this-book'}}).status,'unavailable');a.equal(lookup(finalQ,dbPath,auth.publicKey).status,'unavailable');core.close();
 const legacyPath=f('legacy.sqlite');const legacy=new ReceiverCore({...opts,ledgerPath:legacyPath});const legacyFill=await legacy.propose(req);a.equal(legacyFill.decision,'filled');const oldHead=legacy.verifyLedger().head;const qLegacy=query(req,legacyFill.orderId,oldHead);legacy.close();a.equal(lookup(qLegacy,legacyPath).status,'unavailable');a.throws(()=>new ReceiverCore({...opts,ledgerPath:legacyPath,paperExecutionSourceV1:resume}));
 Object.assign(evidence,{case:'disposable native L8; two separate fixture credentials; no venue or external authority',source_scope:scope,rollback_followed_by_same_process_original_retry:{result:good,head:head1,original_receipt:first},replay_same_event:true,held_before_owner_approval:{lookup:qHeld,read:held},approved:{result:accepted,read:approved},approved_replay_same_event:true,negative:{old_head_on_newer_file:'unavailable',legacy_filled_without_enrollment:'unavailable',wrong_public_key_or_scope:'unavailable',nonopted_or_wrong_source_reopen:'refused'},legacy_cut:oldHead,final_head:head});
 put(f('source-public.pem'),src.publicKey.export({format:'pem',type:'spki'}));put(f('mandate-signer.pem'),auth.publicKey.export({format:'pem',type:'spki'}));put(f('parent.json'),parent);put(f('scope.json'),scope);put(f('read-original.json'),finalQ);put(f('read-approved.json'),approvedQ);put(f('observed.json'),evidence);
 // Emit new exact read from fresh process using only durable public artifacts; all keys above are ephemeral.
 console.log(JSON.stringify({source:'native L8 original-only',original_units:first.receipt.body.executed.units,approved_units:approved.receipt.body.executed.units,final_head:head,corrected_units:null}));
})().catch(e=>{console.error(e);process.exitCode=1});
