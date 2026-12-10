// Independent paper-only CLI witness. Uses disposable credentials and loopback stock Bridge;
// imports neither the candidate's reader nor its verifier/fixture helpers.
// node receiver/test/independent-held-review-witness.mjs [--baseline] [--root CHECKOUT]
import assert from 'node:assert/strict';
import {spawn, spawnSync} from 'node:child_process';
import {createHash, generateKeyPairSync, sign, verify} from 'node:crypto';
import {mkdtempSync, writeFileSync, readFileSync, existsSync, rmSync} from 'node:fs';
import {once} from 'node:events';
import {tmpdir} from 'node:os';
import {resolve,join} from 'node:path';
import {DatabaseSync} from 'node:sqlite';
import {pathToFileURL} from 'node:url';
const root = resolve(process.argv.includes('--root') ? process.argv[process.argv.indexOf('--root')+1] : '.');
const baseline = process.argv.includes('--baseline');
const dir = mkdtempSync(join(tmpdir(),'og-review-witness-'));
const digestHead = e=>({seq:e.seq,hash:e.hash});
const sha = x=>createHash('sha256').update(x).digest('hex');
const put=(f,v)=>writeFileSync(join(dir,f),v,{mode:0o600});
const putJson=(f,v)=>put(f,JSON.stringify(v));
const env={PATH:process.env.PATH,TMPDIR:tmpdir(),HOME:dir,ORDERGUARD_DISABLE_LOCAL_ENV:'1'};
const h = row => row.seq+':'+row.hash;
const privateSource=generateKeyPairSync('ed25519'), owner=generateKeyPairSync('ed25519');
const pub=file=>file.export({format:'der',type:'spki'});
const mandate={symbols:['SYN'],sides:['buy'],maxOrderNotionalUsd:900,maxDailyNotionalUsd:1500,priceBandPct:3,expiresAt:'2099-01-01T00:00:00Z',referencePrices:{SYN:13},stepUpAboveUsd:20};
const payload=Buffer.from(JSON.stringify(mandate));
putJson('parent.json',{payload:payload.toString('base64'),signature:sign(null,payload,owner.privateKey).toString('base64')});
put('owner.pub',Buffer.from(owner.publicKey.export({format:'jwk'}).x,'base64url').toString('base64'));
put('src.pub',privateSource.publicKey.export({format:'pem',type:'spki'}));
put('src.key',privateSource.privateKey.export({format:'pem',type:'pkcs8'}));
const book=(name)=>({tenantId:'fixture-tenant',bookId:name,signingKeyFile:join(dir,'src.key')});
const ledger=name=>join(dir,name+'.sqlite');
const fileDigest=name=>sha(readFileSync(ledger(name)));
function raw(name){
  for(const suffix of ['-wal','-shm','-journal']) assert.equal(existsSync(ledger(name)+suffix),false,'requires closed image');
  const u=pathToFileURL(ledger(name));u.search='mode=ro&immutable=1';
  const db=new DatabaseSync(u.href,{readOnly:true,allowExtension:false});
  try {return {rows:db.prepare('SELECT order_id,client_order_id,action_hash,status,notional_cents FROM orders ORDER BY seq').all(),
      events:db.prepare('SELECT seq,hash,type,payload,prev_hash,order_id FROM events ORDER BY seq').all()};}
  finally{db.close()}
}
async function withBridge(name,enroll,body) {
  putJson(name+'.json',enroll);
  const args=[join(root,'receiver/bridge/serve.mjs'),'--mandate',join(dir,'parent.json'),'--pub',join(dir,'owner.pub'),'--ledger',ledger(name)];
  if(!baseline) args.push('--paper-review-source',join(dir,name+'.json'));
  const child=spawn(process.execPath,args,{env,cwd:dir,stdio:['ignore','pipe','pipe']});
  const done=once(child,'exit'); let out='',err=''; child.stderr.on('data',b=>err=(err+b).slice(-900));
  let timer;
  try {
    const port=await new Promise((res,rej)=>{
      timer=setTimeout(()=>rej(Error('Bridge did not become ready')),20000);
      child.stdout.on('data',b=>{out+=b;const m=/READY (\d+)/.exec(out);if(m)res(+m[1]);});
      done.then(()=>rej(Error('Bridge ended before ready: '+err)),rej);
    });
    clearTimeout(timer);
    const req=async(path,data)=>{const r=await fetch('http://127.0.0.1:'+port+path,{method:data?'POST':'GET',headers:{'Content-Type':'application/json'},body:data?JSON.stringify(data):undefined,signal:AbortSignal.timeout(5000)});assert.equal(r.status,200);return r.json();};
    return await body(req);
  }finally{clearTimeout(timer);if(child.exitCode===null&&child.signalCode===null)child.kill('SIGTERM');await done;}
}
async function seed(n){
  return withBridge(n,{mode:'create',...book(n)},async req=>{
    const p=await req('/policy');
    const common={symbol:'SYN',side:'buy',limitPrice:13};
    const a=await req('/propose',{...common,quantity:3,clientOrderId:'same-held'});
    const b=await req('/propose',{...common,quantity:1,clientOrderId:'next-fill'});
    assert.equal(a.decision,'held'); assert.equal(b.decision,'filled');
    return {a,p};
  });
}
function read(n,scopePath,id,head){
  const args=[join(root,'receiver/bridge/ledger-tool.mjs'),'read-held-review','--ledger',ledger(n),'--review-id',id,'--scope',join(dir,scopePath),'--source-pub',join(dir,'src.pub')];
  if(head) args.push('--expect-head',head);
  const r=spawnSync(process.execPath,args,{cwd:dir,env,encoding:'utf8',timeout:15000});assert.notEqual(r.status,null);
  return {code:r.status,body:r.stdout.trim()?JSON.parse(r.stdout):null};
}
try {
  const A=await seed('A'),B=await seed('B');const aa=raw('A'),bb=raw('B');
  for(const {rows,events} of [aa,bb]){
    assert.deepEqual(rows.map(x=>[x.status,x.notional_cents]),[['held',3900],['filled',1300]]);
    assert.deepEqual(events.map(e=>e.type),['held','filled']);
  }
  assert.equal(A.a.orderId,B.a.orderId);assert.equal(aa.rows[0].action_hash,bb.rows[0].action_hash);assert.notEqual(A.p.ledgerId,B.p.ledgerId);
  if(baseline){
    assert.equal(A.a.reviewId,undefined);assert.equal(B.a.reviewId,undefined);
    assert.equal(aa.events[0].hash,bb.events[0].hash);
    console.log(JSON.stringify({mode:'baseline',books:2,shared_order_action_and_held_hash:true,distinct_ledger_generation:true,proposed_review_id:false}));
  }else{
    assert.ok(A.a.reviewId&&B.a.reviewId);assert.notEqual(A.a.reviewId,B.a.reviewId);
    const exact=h(aa.events.at(-1)),older=h(aa.events[0]);
    for(const [n,p] of [['A',A.p],['B',B.p]]) putJson(n+'scope.json',{tenantId:'fixture-tenant',bookId:n,ledgerId:p.ledgerId,parentId:p.parentId,mandateId:p.parentId,sourceKeySha256:sha(pub(privateSource.publicKey))});
    const afterRestart=await withBridge('A',{mode:'resume',...book('A'),ledgerId:A.p.ledgerId,minimumHead:exact},req=>req('/snapshot'));
    assert.deepEqual(afterRestart.orders.map(o=>[o.status,o.notionalUsd]),[['held',39],['filled',13]]);
    const digests=['A','B'].map(fileDigest);const positive=read('A','Ascope.json',A.a.reviewId,exact);
    assert.equal(positive.code,0,JSON.stringify(positive));assert.ok(JSON.stringify(positive.body).includes(A.a.reviewId));
    const positiveB=read('B','Bscope.json',B.a.reviewId,h(bb.events.at(-1)));
    assert.equal(positiveB.code,0);
    for(const [res,scopeName,decision,observed] of [[positive,'A',A.a,aa],[positiveB,'B',B.a,bb]]){
      const scope=JSON.parse(readFileSync(join(dir,scopeName+'scope.json'),'utf8'));
      const [held]=observed.events, [order]=observed.rows;
      assert.equal(res.body.status,'verified_historical_hold');assert.equal(res.body.actionAuthority,false);
      assert.equal(order.order_id,decision.orderId);
      assert.equal(sha([held.prev_hash,held.seq,held.type,held.order_id,held.payload].join('|')),held.hash);
      assert.deepEqual(res.body.identity,{scope,reviewId:decision.reviewId,orderId:decision.orderId,
        clientOrderId:'same-held',actionHash:order.action_hash,heldEvent:digestHead(held),
        exactNativeHead:digestHead(observed.events.at(-1))});
      // Cross-check the externally pinned verification key and signed bytes from independently known
      // fixture input and native rows, not a boolean supplied by the feature.
      const signed=Buffer.from(JSON.stringify(['orderguard.local-paper.held-review.v1',scope.tenantId,scope.bookId,
        scope.ledgerId,scope.parentId,scope.mandateId,scope.sourceKeySha256,decision.reviewId,
        decision.orderId,'same-held',order.action_hash,held.seq,held.prev_hash]));
      assert.ok(verify(null,signed,privateSource.publicKey,Buffer.from(res.body.signature,'base64url')));
      assert.equal(res.body.signature,JSON.parse(held.payload).paperHeldReviewV1.signature);
    }
    for(const [n,sc,id,head] of [
      ['A','Ascope.json',A.a.reviewId,older],['A','Ascope.json',A.a.reviewId,null],
      ['A','Bscope.json',A.a.reviewId,exact],['B','Bscope.json',A.a.reviewId,h(bb.events.at(-1))],
      ['A','Ascope.json',B.a.reviewId,exact]
    ]){
      const neg=read(n,sc,id,head);
      assert.equal(neg.code,head?1:2);assert.deepEqual(neg.body,{status:'unavailable',identity:null,actionAuthority:false});
      assert.ok(!JSON.stringify(neg.body).includes(A.a.reviewId)&&!JSON.stringify(neg.body).includes(B.a.reviewId),'withheld evidence leaked an exact review');
    }
    assert.deepEqual([raw('A'),raw('B')],[aa,bb]);
    assert.deepEqual(['A','B'].map(fileDigest),digests);
    console.log(JSON.stringify({mode:'candidate',books:2,stock_writer_resumed:true,positive_reads:2,negative_reads:5,unchanged_databases:true}));
  }
}finally{rmSync(dir,{recursive:true,force:true});}
