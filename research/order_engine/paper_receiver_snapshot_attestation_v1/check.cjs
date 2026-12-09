'use strict';
// Offline source/representation equivalence only, no signing or HTTP. Source pins are local operator enrollment.
const fs=require('node:fs'),p=require('node:path'),assert=require('node:assert/strict'),c=require('node:crypto');
const {openNative,canonical}=require('../paper_correction_shadow_v1/verify.cjs');
const {ReceiverCore}=require('tsx/cjs/api').require('../../../receiver/core/receiver-core.ts',__filename);
const strHash=b=>c.createHash('sha256').update(b).digest('hex'), hash=x=>strHash(canonical(x));
const a={tenant:'isolated-tenant',book:'paper-book',ledgerId:'1df121f076fc362f144dfdad2500e1d2',parentId:'849c53d10430723a',mandateId:'849c53d10430723a'};
const b={tenant:'DEMO',book:'B',ledgerId:'cfaf7fc865a848d13db0b1344f676bcb',parentId:'5a4ff7ac13be986d',mandateId:'5a4ff7ac13be986d'};
const dir='../paper_corrective_lifecycle_v1/original-v1/';
const mounts={
  older:{scope:a,path:dir+'held-cut.sqlite',physical:'dfdbf53c9f1de70ca5c1fe4b79e3e61796902d8ea3e8573f1c89317c387cb0e5',
    seq:2,head:'9e99563454ba3b6b1a8f96f57580241f2445df48bba5a547e0301d384eb8d500',policyRevision:0},
  later:{scope:a,path:dir+'paper.sqlite',physical:'01dc9ce87c7c992adb3d2a293dc81348177ff210450f5bd334fabc45f7607a0a',
    seq:3,head:'fd194eb76abf443ce154879cdc5f0e2d8c20df1cfb32f54431005187e33a7256',policyRevision:0},
  other:{scope:b,path:'../paper_revocation_race_v1/cases/other/receiver.sqlite',physical:'858b007a8a9eb49b7156fba4f4a6391f8019865a78906277206a6c10b789934d',
    seq:1,head:'8e1b45a0ee0652dd7b4aecc9b00ddc669b2e7cc6c4a8c87d70345f97a0d3db76',policyRevision:0}}
function load(name){
  const m=mounts[name], file=p.resolve(__dirname,m.path);
  assert.equal(strHash(fs.readFileSync(file)),m.physical);
  const db=openNative(file);
  try{
    db.exec('PRAGMA query_only=ON; BEGIN');
    const meta=k=>db.prepare('SELECT v FROM meta WHERE k=?').get(k)?.v;
    const policy=JSON.parse(meta('paper_policy'));
    assert.equal(policy.ledgerId,m.scope.ledgerId);assert.equal(policy.parentId,m.scope.parentId);
    assert.equal(meta('mandate_id'),m.scope.mandateId);assert.equal(policy.revision,m.policyRevision);
    const nativeEnrollment=meta('paper_execution_source_v1');
    if(nativeEnrollment){let v=JSON.parse(nativeEnrollment);assert.equal(v.tenantId,m.scope.tenant);assert.equal(v.bookId,m.scope.book);}
    const core=Object.create(ReceiverCore.prototype);
    Object.assign(core,{db,stmts:new Map(),opts:{mandateId:m.scope.mandateId,mandate:policy.scope},totalsCache:null});
    const check=core.verifyLedger();assert.ok(check.ok);assert.deepEqual(check.head,{seq:m.seq,hash:m.head});
    const response=core.snapshot();assert.ok(response.ledgerIntegrity);
    assert.deepEqual(Object.keys(response).sort(),['ledgerIntegrity','orders','revoked','usedNotionalUsd']);
    // For the actual "later" image, does the previous legitimate head still pass the native inclusion check?
    const previousHeadIncluded=name==='later'?core.verifyLedger({seq:mounts.older.seq,hash:mounts.older.head}).ok:null;
    return {scope:m.scope,head:check.head,revision:policy.revision,response,physical:m.physical,
      scopeSource:nativeEnrollment?'local_fixture_pin_and_native_source_metadata':'operator_fixture_pin_only_for_tenant_book',
      previousHeadIncluded};
  }finally{db.close()}
}
const unavailable=reason=>({status:'unavailable',reason,rows:null,venueOrActionAuthority:false});
function admit(expected,reference,wire){
  if(!expected||!reference)return unavailable('no_independently_pinned_reference');
  if(canonical(expected.scope)!==canonical(reference.scope))return unavailable('different_enrolled_receiver');
  if(reference.head.seq!==expected.seq||reference.head.hash!==expected.head)return unavailable('not_exact_requested_cut');
  if(reference.physical!==expected.physical||reference.revision!==expected.policyRevision)return unavailable('reference_changed');
  if(hash(wire)!==hash(reference.response))return unavailable('response_not_the_enrolled_representation');
  return {status:'matches_closed_local_snapshot',scope:reference.scope,scopeSource:reference.scopeSource,
    cut:reference.head,policyRevision:reference.revision,bodySha256:hash(wire),orderCount:wire.orders.length,
    rows:wire.orders.map(o=>({symbol:o.symbol,localStatus:o.status,units:o.quantity})),
    locallyCapturedOnly:true,liveFreshness:'not_established',transportIdentity:'not_established',venueOrActionAuthority:false};
}
function run(){
  const prev=load('older'),now=load('later'),other=load('other');
  const cases={
    earlier_as_requested:admit(mounts.older,prev,prev.response),
    later_as_requested:admit(mounts.later,now,now.response),
    old_response_and_valid_old_source_for_later:admit(mounts.later,prev,prev.response),
    newer_source_for_requested_historical_cut:admit(mounts.older,now,now.response),
    valid_foreign_store_and_its_self_consistent_rows:admit(mounts.later,other,other.response),
    later_reference_but_substituted_legitimate_earlier_response:admit(mounts.later,now,prev.response),
    foreign_control_under_own_enrollment:admit(mounts.other,other,other.response),
    stock_body_with_no_trusted_reference:admit(null,null,now.response)};
  assert.equal(now.previousHeadIncluded,true);
  assert.deepEqual(cases.earlier_as_requested.rows.map(x=>[x.localStatus,x.units]),[['filled',40],['held',60]]);
  assert.deepEqual(cases.later_as_requested.rows.map(x=>[x.localStatus,x.units]),[['filled',40],['filled',60]]);
  assert.deepEqual(cases.foreign_control_under_own_enrollment.rows.map(x=>[x.localStatus,x.units]),[['filled',40]]);
  for(const k of ['old_response_and_valid_old_source_for_later','newer_source_for_requested_historical_cut','valid_foreign_store_and_its_self_consistent_rows','later_reference_but_substituted_legitimate_earlier_response','stock_body_with_no_trusted_reference'])assert.equal(cases[k].rows,null);
  return {claim:'existing native immutable cut and representation equivalence under operator fixture pins; no network sender authentication or live-current attestation',
    publicSnapshotKeys:Object.keys(now.response).sort(),nativeLatestStillContainsOlderHead:now.previousHeadIncluded,cases};
}
if(require.main===module){const r=run();if(process.argv.includes('--json'))console.log(JSON.stringify(r,null,2));
  else console.log('One receiver, two intact cuts: 40 filled + 60 held at sequence 2; 40 + 60 filled at sequence 3.\nAn earlier response, a later response for the old cut, and a different healthy receiver were each withheld for the wrong request.\nThe separate receiver remained readable under its own enrollment (40 local filled).\nOnly the selected closed cut is proved. The stock HTTP response cannot establish who served it or whether it is current now.');}
module.exports={run};
