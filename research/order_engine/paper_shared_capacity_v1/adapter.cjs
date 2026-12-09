'use strict';
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto'), assert=require('node:assert/strict');
const {DatabaseSync}=require('node:sqlite');
const {PaperLedgerStore}=require('tsx/cjs/api').require('../../../receiver/r5/paper-ledger-store.ts',__filename);
const canon=v=>v&&typeof v==='object'?Array.isArray(v)?'['+v.map(canon).join(',')+']':'{'+Object.keys(v).sort().map(k=>JSON.stringify(k)+':'+canon(v[k])).join(',')+'}':JSON.stringify(v);
const digest=v=>crypto.createHash('sha256').update(v).digest('hex');
const id=s=>{assert.equal(typeof s,'string');assert.match(s,/^[a-zA-Z0-9][a-zA-Z0-9._-]{0,79}$/);return s};
const keys=(o,names)=>assert.deepEqual(Object.keys(o).sort(),names.split(' ').sort());
const nat=n=>{assert(Number.isSafeInteger(n)&&n>0&&n<=1_000_000_000);return n};
const read=(d,name)=>JSON.parse(fs.readFileSync(path.join(d,name),'utf8'));
const sign=(key,domain,body)=>({body,sig:crypto.sign(null,Buffer.from(domain+'\0'+canon(body)),key).toString('base64')});
const verify=(key,domain,env)=>{keys(env,'body sig');assert(crypto.verify(null,Buffer.from(domain+'\0'+canon(env.body)),key,Buffer.from(env.sig,'base64')),domain+':invalid signature');return env.body};
const commonKey=p=>'opt-in-paper-v1:'+digest(canon([p.owner_id,p.account_id,p.pool_id,p.epoch,p.day,p.currency]));
const open=(d,ro=false)=>{assert(fs.statSync(path.join(d,'paper.sqlite')).isFile(),'existing fixture required');const db=new DatabaseSync(path.join(d,'paper.sqlite'),{readOnly:ro});db.exec('PRAGMA busy_timeout=5000; PRAGMA foreign_keys=ON;');return db};
function policy(bundle,trusted){
  const b=verify(trusted,'pool-enrollment/1',bundle);keys(b,'issuer pools children');
  assert.equal(b.issuer,'isolated-paper-v1');assert(Array.isArray(b.pools)&&b.pools.length&&Array.isArray(b.children)&&b.children.length);
  const pools=new Map,children=new Map,callers=new Set;
  for(const p of b.pools){keys(p,'owner_id account_id pool_id epoch day currency cap_minor symbol');[p.owner_id,p.account_id,p.pool_id,p.epoch,p.symbol].map(id);nat(p.cap_minor);assert.equal(p.currency,'USD');assert.match(p.day,/^\d{4}-\d\d-\d\d$/);assert(!pools.has(p.pool_id));pools.set(p.pool_id,p);}
  for(const grant of b.children){const c=verify(trusted,'child-delegation/1',grant);keys(c,'mandate_id caller_id pool_id owner_id account_id epoch day currency child_cap_minor order_cap_minor public_key');
    [c.mandate_id,c.caller_id,c.pool_id].map(id);nat(c.child_cap_minor);nat(c.order_cap_minor);assert(c.order_cap_minor<=c.child_cap_minor);
    const p=pools.get(c.pool_id);assert(p);for(const k of ['owner_id','account_id','epoch','day','currency'])assert.equal(c[k],p[k]);assert.equal(crypto.createPublicKey(c.public_key).asymmetricKeyType,'ed25519');
    assert(!children.has(c.mandate_id)&&!callers.has(c.caller_id));children.set(c.mandate_id,c);callers.add(c.caller_id)}
  return {pools,children,enrollment_hash:digest(canon(bundle)),signer_hash:digest(trusted)};
}
function install(d,b,pem){
  // Directory must not exist; never attach this candidate to an existing account or service.
  const e=policy(b,pem);fs.mkdirSync(d,{mode:0o700});const s=new PaperLedgerStore(path.join(d,'paper.sqlite'));s.close();
  const db=open(d);try{db.exec('BEGIN IMMEDIATE');assert.equal(db.prepare('SELECT count(*) n FROM paper_orders').get().n,0);
    db.exec(fs.readFileSync(path.join(__dirname,'install.sql'),'utf8'));
    db.prepare('INSERT INTO cap_identity VALUES(?,?)').run(e.enrollment_hash,e.signer_hash);
    for(const p of e.pools.values()) db.prepare('INSERT INTO cap_pool VALUES (?,?,?,?,?,?,?,?)').run(p.pool_id,p.owner_id,p.account_id,p.epoch,p.day,p.currency,p.cap_minor,commonKey(p));
    for(const c of e.children.values()) db.prepare('INSERT INTO cap_child VALUES (?,?,?,?,?,?)').run(c.mandate_id,c.caller_id,c.pool_id,c.child_cap_minor,c.order_cap_minor,c.public_key);
    for(const t of ['cap_identity','cap_pool','cap_child','cap_request'])for(const op of (t==='cap_request'?['update','delete']:['insert','update','delete'])) db.exec('CREATE TRIGGER lock_'+t+'_'+op+' BEFORE '+op+' ON '+t+" BEGIN SELECT RAISE(ABORT,'cap:immutable'); END;");
    db.exec('COMMIT');
  }finally{db.close()}
}
function prepare(d,bundle,pem,signed,clock){
  const e=policy(bundle,pem);const db=open(d);
  try{
    const identity=db.prepare('SELECT * FROM cap_identity').get();assert.equal(identity.enrollment_hash,e.enrollment_hash);assert.equal(identity.signer_hash,e.signer_hash);
    const c=e.children.get(signed.body.mandate_id);assert(c,'unknown child'); const p=e.pools.get(c.pool_id);
    const a=verify(c.public_key,'paper-request/1',signed);
    keys(a,'original_id mandate_id caller_id owner_id account_id epoch day currency symbol side order_type quantity price_minor');
    id(a.original_id);for(const k of ['caller_id','owner_id','account_id','epoch','day','currency'])assert.equal(a[k],c[k],'scope:'+k);
    assert.equal(new Date(clock).toISOString().slice(0,10),p.day,'not active at operator clock');assert.equal(a.symbol,p.symbol);assert.equal(a.side,'buy');assert.equal(a.order_type,'limit');
    const charge=nat(a.quantity)*nat(a.price_minor);nat(charge);
    const intentHash=digest(canon(a)),orderId='paper:'+a.original_id;
    const order={market:'US',session:'regular',currency:'USD',symbol:a.symbol,side:a.side,orderType:'limit',quantity:a.quantity,limitPrice:a.price_minor/100,limitPriceMinor:a.price_minor};
    const orderHash=digest(canon({order,intentHash})),candidate={orderHash,intentHash,orderId,order,marketQuote:{currency:'USD',source:'closed synthetic limit fixture'},marketQuoteResult:{kind:'not_fetched'},marketQuoteReceipt:{kind:'not_venue_attested'},execution:{kind:'paper_order_accounting_only'},cancelled:false,createdAt:clock};
    // An intake receipt is not a reservation or decision. An ID may never change material.
    db.exec('BEGIN IMMEDIATE');try{const prior=db.prepare('SELECT request_hash, signed_request FROM cap_request WHERE original_id=?').get(a.original_id);
      if(prior)assert.equal(prior.request_hash,intentHash,'original conflict');
      else db.prepare('INSERT INTO cap_request VALUES (?,?,?,?,?,?,?,?,?)').run(a.original_id,c.mandate_id,intentHash,orderHash,orderId,a.quantity,a.price_minor,JSON.stringify(order),canon(signed));db.exec('COMMIT')
    }catch(err){db.exec('ROLLBACK');throw err}
    const childUsed=db.prepare('SELECT COALESCE(SUM(budget_notional_minor),0) n FROM paper_orders o JOIN cap_request r ON r.original_id=o.idempotency_key WHERE r.mandate_id=?').get(c.mandate_id).n;
    const parentUsed=db.prepare('SELECT COALESCE(SUM(budget_notional_minor),0) n FROM paper_orders WHERE budget_key=? AND budget_currency=? AND cancelled=0').get(commonKey(p),p.currency).n;
    return {enrollment_hash:e.enrollment_hash,scope:{owner:p.owner_id,account:p.account_id,pool:p.pool_id,epoch:p.epoch,day:p.day,currency:p.currency},caller:c.caller_id,mandate:c.mandate_id,original:a.original_id,charge,preview:{individually_eligible:charge<=c.order_cap_minor&&childUsed+charge<=c.child_cap_minor&&parentUsed+charge<=p.cap_minor,child_used_minor:childUsed,parent_used_minor:parentUsed},candidate,controls:{capabilityJti:'fixture-'+intentHash,budgetKey:commonKey(p),maxNotionalUsd:p.cap_minor/100,nowMs:clock}};
  }finally{db.close()}
}
function attempt(d,b,pem,signed,clock,{beforeCommit=()=>{},faultAfterInsert=false}={}){
  const x=prepare(d,b,pem,signed,clock);
  const s=new PaperLedgerStore(path.join(d,'paper.sqlite'));
  const facts={enrollment_hash:x.enrollment_hash,original:x.original,caller:x.caller,mandate:x.mandate,scope:x.scope,charge_minor:x.charge,preview:x.preview,intent_hash:x.candidate.intentHash};
  try{
    beforeCommit(structuredClone(facts)); // observer gets facts only, never mutable authority.
    const res=s.commit(x.original,x.candidate,x.controls,faultAfterInsert?()=>{throw Error('TEST-ONLY AFTER INSERT ROLLBACK')}:undefined);
    return {...facts,source:'local PaperLedgerStore.commit return',native_kind:res.kind,
      reason:res.kind==='budget-exceeded'?'shared_ceiling':null,
      native_limit_minor:res.maxNotionalMinor??null,
      charged_by_this_call_minor:res.kind==='inserted'?x.charge:0,venue_ack:null};
  }catch(err){
    if(faultAfterInsert && err.message==='TEST-ONLY AFTER INSERT ROLLBACK')return {...facts,source:'fault at native after-insert callback',native_kind:'rolled_back_on_fault',charged_by_this_call_minor:null};
    if(typeof err.message==='string' && /cap:child/.test(err.message))return {...facts,source:'native rollback of persistent membership guard',native_kind:'child_ceiling_denied',reason:'child_or_order_ceiling',charged_by_this_call_minor:0};
    throw err;
  }finally{s.close()}
}
module.exports={canon,digest,sign,verify,install,attempt,commonKey,open,read};
