// Independent consumer oracle for the *experimental* stopped-image classifier.
// No classifier helpers, author fixture, expected-output file, or live service.
// macOS: node independent_stock_oracle.mjs (from repo checkout with dependencies).
// Stock writer children are loopback-only; each classifier child is denied all networking.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { createHash, generateKeyPairSync, sign } from "node:crypto";
import { once } from "node:events";
import { copyFileSync, existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createInterface } from "node:readline";
import { DatabaseSync } from "node:sqlite";
import { fileURLToPath, pathToFileURL } from "node:url";
assert.equal(process.platform,"darwin","This proof requires macOS sandbox-exec.");
const sandbox="/usr/bin/sandbox-exec";
assert.ok(existsSync(sandbox),"This proof requires macOS sandbox-exec.");
const loopback='(version 1) (allow default) (deny network-outbound) (allow network-outbound (remote ip "localhost:*"))';
const offline='(version 1) (allow default) (deny network*)';
const root = fileURLToPath(new URL("../../", import.meta.url));
const dir = mkdtempSync(join(tmpdir(),"og-frontier-oracle-"));
const file = name => join(dir,name);
const own = (name,bytes) => writeFileSync(file(name),bytes,{flag:"wx",mode:0o600});
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const key = generateKeyPairSync("ed25519"), owner = generateKeyPairSync("ed25519");
const env = {HOME:dir,TMPDIR:dir,PATH:process.env.PATH,ORDERGUARD_DISABLE_LOCAL_ENV:"1"};
const seal = (seq,hash) => seq+":"+hash;
const closed = path => {
  for (const ext of [".lock","-shm","-wal","-journal"]) assert.equal(existsSync(path+ext),false);
};
function observe(name) {
  const path=file(name); closed(path);
  const url=pathToFileURL(path);url.search="mode=ro&immutable=1";
  const db=new DatabaseSync(url.href,{readOnly:true,allowExtension:false});
  try {
    db.exec("PRAGMA query_only=ON; PRAGMA trusted_schema=OFF");
    const rows=db.prepare("SELECT order_id,client_order_id,status,notional_cents FROM orders ORDER BY seq").all();
    const events=db.prepare("SELECT seq,hash,type,order_id,payload,prev_hash FROM events ORDER BY seq").all();
    let hash="0".repeat(64);
    for(const [i,e] of events.entries()){
      assert.equal(e.seq,i+1);assert.equal(e.prev_hash,hash);
      hash=sha([hash,e.seq,e.type,e.order_id??"",e.payload].join("|"));assert.equal(e.hash,hash);
    }
    const sum = status => rows.reduce((n,r)=>n+(r.status===status?r.notional_cents:0),0);
    return {sha:sha(readFileSync(path)),head:seal(events.length,hash),events,rows,held:sum("held"),filled:sum("filled")};
  } finally {db.close()}
}
async function writer(name,options,cb){
  const cfg=name+"-"+options.mode+".json";
  own(cfg,JSON.stringify({...options,tenantId:"frontier-oracle",bookId:"book",signingKeyFile:file("source.key")}));
  const proc=spawn(sandbox,["-p",loopback,process.execPath,join(root,"receiver/bridge/serve.mjs"),"--mandate",file("mandate.json"),"--pub",file("owner.pub"),
    "--ledger",file(name),"--paper-review-source",file(cfg)],{env,cwd:dir,stdio:["ignore","pipe","ignore"]});
  const done=once(proc,"exit"); const output=createInterface({input:proc.stdout});let timer;
  try{
    const port=await Promise.race([
      (async()=>{for await(const line of output){const m=/^READY (\d+)$/.exec(line);if(m)return Number(m[1])}throw Error("stock did not start")})(),
      new Promise((_,bad)=>{timer=setTimeout(()=>bad(Error("stock startup timed out")),20_000)})
    ]);clearTimeout(timer);
    const call=async(route,input)=>{
      const response=await fetch("http://127.0.0.1:"+port+route,{...(input?{method:"POST",body:JSON.stringify(input),headers:{"content-type":"application/json"}}:{}),
        signal:AbortSignal.timeout(5000)});assert.equal(response.ok,true);return response.json();
    };
    return await cb(call);
  }finally{clearTimeout(timer);output.close();if(proc.exitCode===null&&proc.signalCode===null)proc.kill("SIGTERM");assert.equal((await done)[0],0)}
}
const propose=(call,id,qty)=>call("/propose",{clientOrderId:id,symbol:"SYN",side:"buy",limitPrice:11,quantity:qty});
const seals={};const checkFlags={current_freshness:"not_established",original_outcomes:"not_assessed",authorizes_retry:false,authorizes_release:false,starts_writer:false};
const receipt={};
function check(label,subject,ref,id,expected,scope,keyPath=file("source.pub"),tweak={},observedRef=ref){
  const c=seals[subject], r=seals[ref];
  const data=Buffer.from(JSON.stringify({schema:"og.paper.restore-image-witness/v1",...scope,anchorReviewId:id,
    candidateImageSha256:c.sha,candidateHead:c.head,retainedImageSha256:r.sha,retainedHead:r.head,...tweak}));
  const m="witness-"+label+".json";own(m,data);
  const result=spawnSync(sandbox,["-p",offline,process.execPath,join(root,"research/paper_behind_status/check.mjs"),
    "--candidate",file(subject),"--retained",file(observedRef),"--manifest",file(m),"--manifest-sha256",sha(data),
    "--source-pub",keyPath],{cwd:dir,env,encoding:"utf8",timeout:15000});
  assert.ifError(result.error);
  assert.equal(result.status,expected==="unavailable"?3:0,label);
  const answer=JSON.parse(result.stdout);
  assert.deepEqual(answer,expected==="unavailable"?{status:expected,...checkFlags}:
    {status:expected,candidate_known_seq:c.events.length,independently_retained_seq:r.events.length,...checkFlags},label);
  receipt[label]=answer.status;
}
try{
  const bytes=Buffer.from(JSON.stringify({symbols:["SYN"],sides:["buy"],maxOrderNotionalUsd:600,maxDailyNotionalUsd:2500,
    referencePrices:{SYN:11},priceBandPct:3,stepUpAboveUsd:40,expiresAt:new Date(Date.now()+1_200_000).toISOString()}));
  own("mandate.json",JSON.stringify({payload:bytes.toString("base64"),signature:sign(null,bytes,owner.privateKey).toString("base64")}));
  own("owner.pub",Buffer.from(owner.publicKey.export({format:"jwk"}).x,"base64url").toString("base64"));
  own("source.pub",key.publicKey.export({format:"pem",type:"spki"}));own("source.key",key.privateKey.export({format:"pem",type:"pkcs8"}));
  const {policy,anchor}=await writer("working.sqlite",{mode:"create"},async call=>({policy:await call("/policy"),anchor:await propose(call,"existing-anchor",7)}));
  assert.equal(anchor.decision,"held");assert.ok(anchor.reviewId);
  // Preserve the first physical image *before* later work; never synthesize old state by deleting rows.
  closed(file("working.sqlite"));copyFileSync(file("working.sqlite"),file("first.sqlite"));seals["first.sqlite"]=observe("first.sqlite");
  copyFileSync(file("first.sqlite"),file("first-copy.sqlite"));seals["first-copy.sqlite"]=observe("first-copy.sqlite");
  copyFileSync(file("first.sqlite"),file("alternate.sqlite"));
  const scope={tenantId:"frontier-oracle",bookId:"book",ledgerId:policy.ledgerId,parentId:policy.parentId,
    mandateId:sha(bytes).slice(0,16),sourceKeySha256:sha(key.publicKey.export({format:"der",type:"spki"}))};
  assert.equal(scope.parentId,scope.mandateId);
  const resume={mode:"resume",ledgerId:policy.ledgerId,minimumHead:seals["first.sqlite"].head};
  // Two legitimate resumes from one historical cut. The divergent two-event image is older by ordinal
  // than the retained three-event image, but never occurred in that image's history.
  const fakeEarlier=await writer("alternate.sqlite",resume,call=>propose(call,"alternate-fill",1));
  assert.equal(fakeEarlier.decision,"filled");seals["alternate.sqlite"]=observe("alternate.sqlite");
  const [late,fill]=await writer("working.sqlite",resume,async call=>[await propose(call,"appears-later",8),await propose(call,"second-fill",2)]);
  assert.equal(late.decision,"held");assert.equal(fill.decision,"filled");seals["working.sqlite"]=observe("working.sqlite");
  assert.deepEqual(Object.values(seals).map(x=>[x.held,x.filled]),[[7700,0],[7700,0],[7700,1100],[16500,2200]]);
  const first=seals["first.sqlite"], alternate=seals["alternate.sqlite"],later=seals["working.sqlite"];
  assert.deepEqual(first.events,later.events.slice(0,1));assert.deepEqual(first.events,alternate.events.slice(0,1));
  assert.notEqual(alternate.events[1].hash,later.events[1].hash);
  assert.deepEqual(first.rows.map(o=>o.order_id),[anchor.orderId]);assert.deepEqual(later.rows.map(o=>o.order_id),[anchor.orderId,late.orderId,fill.orderId]);
  check("same_cut","first-copy.sqlite","first.sqlite",anchor.reviewId,"matches_witnessed_cut",scope);
  check("true_successor","first.sqlite","working.sqlite",anchor.reviewId,"behind",scope);
  check("reverse","working.sqlite","first.sqlite",anchor.reviewId,"unavailable",scope);
  check("not_ancestor","alternate.sqlite","working.sqlite",anchor.reviewId,"unavailable",scope);
  check("review_only_in_retained","first.sqlite","working.sqlite",late.reviewId,"unavailable",scope);
  check("unknown_review","first.sqlite","working.sqlite","0".repeat(32),"unavailable",scope);
  check("wrong_book","first.sqlite","working.sqlite",anchor.reviewId,"unavailable",{...scope,bookId:"another-book"});
  check("missing_observation","first.sqlite","working.sqlite",anchor.reviewId,"unavailable",scope,file("no-public-key.pem"));
  check("missing_retained_image","first.sqlite","working.sqlite",anchor.reviewId,"unavailable",scope,file("source.pub"),{},"absent.sqlite");
  assert.equal(existsSync(file("absent.sqlite")),false);
  check("unwitnessed_later_frontier","first.sqlite","working.sqlite",anchor.reviewId,"unavailable",scope,file("source.pub"),{retainedHead:alternate.head});
  for(const [name,pre] of Object.entries(seals))assert.deepEqual(observe(name),pre);
  console.log(JSON.stringify({schema:"og.independent-paper-frontier-oracle/v1",checks:receipt,
    physically_unchanged_images:4,native_raw_held_filled_cents:{first:[7700,0],alternative:[7700,1100],retained:[16500,2200]},
    paper_only:true,independent_custody_established:false,classifier_network_denied:true,receiver_sends_counted:false}));
}finally{rmSync(dir,{recursive:true,force:true})}
