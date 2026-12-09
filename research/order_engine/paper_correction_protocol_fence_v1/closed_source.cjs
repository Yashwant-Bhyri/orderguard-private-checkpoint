'use strict';
// Operator-provisioned offline inputs; a request can select neither a DB, tenant nor review frontier.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto'), assert=require('node:assert/strict');
const {openNative,check}=require('../paper_correction_shadow_v1/verify.cjs');
const {ReceiverCore}=require('tsx/cjs/api').require('../../../receiver/core/receiver-core.ts',__filename);
const read=(dir,name)=>JSON.parse(fs.readFileSync(path.join(dir,name)));
const key=(dir,name)=>crypto.createPublicKey(fs.readFileSync(path.join(dir,name)));
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const ALPHA={dir:path.join(__dirname,'../paper_correction_shadow_v1/observed'),file:'paper.sqlite',
  physical:'553844085c63b50d7ade8c6a57c9b0a8b871694fac4ee618c021bb2c26cbb5f5',
  tenant:'shadow-lab-tenant', book:'one-paper-book', ledger:'50c5567f1fd6f15d0827a10c1347cde8',mandate:'b41a910bc65f2f93',
  seq:2,head:'250a2ad3e0e988961610e5f074f9eed8dbb3c473d024f7d708b9d2452f5251c6',
  root:'97d43d73aa1078e8c8dfd65b2581833bfcca17ae481c2fa5c582fc0cc380091d',
  role:'b44c75b149615f668f9c42802f30feb61fc0f2dd49677d7f1ca59f550b17aa6a',
  later:'2520e87c6bc97d968e442e5f984498a1aed303dcb6dedbed8c5dcb1b9836a6bb'};
const BETA={dir:path.join(__dirname,'../paper_revocation_race_v1/cases/other'),file:'receiver.sqlite',
  physical:'858b007a8a9eb49b7156fba4f4a6391f8019865a78906277206a6c10b789934d',
  tenant:'DEMO',book:'B',ledger:'cfaf7fc865a848d13db0b1344f676bcb',mandate:'5a4ff7ac13be986d',
  seq:1,head:'8e1b45a0ee0652dd7b4aecc9b00ddc669b2e7cc6c4a8c87d70345f97a0d3db76'};
// 'stale' deliberately substitutes an authentic older message for the expected head, never for the expected pin.
function collect(which){
  assert.ok(['review','clean','stale'].includes(which));
  const m=which==='clean'?BETA:ALPHA,dbFile=path.join(m.dir,m.file);
  assert.equal(hash(fs.readFileSync(dbFile)),m.physical);
  const db=openNative(dbFile);try{
    db.exec('PRAGMA query_only=ON');
    const policy=JSON.parse(db.prepare("SELECT v FROM meta WHERE k='paper_policy'").get().v);
    assert.equal(policy.ledgerId,m.ledger);assert.equal(policy.parentId,m.mandate);
    const core=Object.create(ReceiverCore.prototype);
    Object.assign(core,{db,stmts:new Map(),opts:{mandateId:m.mandate,mandate:policy.scope},totalsCache:null});
    const integrity=core.verifyLedger();assert.equal(integrity.ok,true);assert.deepEqual(integrity.head,{seq:m.seq,hash:m.head});
    if(which==='clean'){
      // Pre-correction-protocol, pinned control ledger. This is not a negative lookup across arbitrary sources.
      const w=core.snapshot();assert.equal(w.ledgerIntegrity,true);
      return {mode:'legacy_only',wire:w,generation:m.ledger,nativeHead:integrity.head};
    }
    const query=read(m.dir,'query.json'), c=read(m.dir,which==='stale'?'cases/before.json':'cases/later.json');
    assert.equal(query.scope.tenantId,m.tenant);assert.equal(query.scope.bookId,m.book);
    assert.equal(query.scope.ledgerId,m.ledger);assert.equal(query.scope.mandateId,m.mandate);
    const review=check({db,custodianKey:key(m.dir,'custodian.pub'),sourceKey:key(m.dir,'source.pub'),query,
      role:read(m.dir,'role.json'),cut:c.cut,deliveries:c.deliveries},{custodianSpki:m.root,expectedRoleDigest:m.role,exactCutHead:m.later});
    if(review.status!=='verified_shadow_report_only')return {mode:'unavailable'};
    const row=core.snapshot().orders.find(x=>x.orderId===review.original.orderId);
    assert.ok(row && row.status==='filled' && row.quantity===review.original.units);
    return {mode:'review_only',review:{nativeOriginal:{orderId:row.orderId,units:row.quantity,unit:review.original.unit,
        receiptSha256:review.original.receiptSha256},sourceProposal:{units:review.sourceReportedReplacement.units,
        meaning:'absolute_replacement_proposed_not_booked',digest:review.sourceReportedReplacement.digest},
        exactNativeHead:integrity.head,exactShadowHead:review.reviewCut.head}};
  }finally{db.close()}
}
try{console.log(JSON.stringify(collect(process.argv[2])));}catch{console.log('{"mode":"unavailable"}');}
