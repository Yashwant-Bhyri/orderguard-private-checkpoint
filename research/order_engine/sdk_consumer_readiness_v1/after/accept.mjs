import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
import {fileURLToPath} from "node:url";
import {spawnSync} from "node:child_process";
import {OrderGuardClient} from "../../../../packages/sdk/src/index.js";
import {ID,variants,transport} from "./fixtures.mjs";
const oldFile=new URL("../observed.json",import.meta.url);
const sha=b=>createHash("sha256").update(b).digest("hex");
assert.equal(sha(readFileSync(oldFile)),"2ffe35bddf688d159b435d734174ce6a3bf6e5a042551ceb3393262f531e5c74");
const cli=fileURLToPath(new URL("../../../../packages/mcp-server/bin/orderguard-mcp.js",import.meta.url));
const preload=fileURLToPath(new URL("./preload.mjs",import.meta.url));
const stats={};
for(const [name,v] of Object.entries(variants)){
 const args=v.args??{order_id:ID},calls=[];
 const sdk=new OrderGuardClient({baseUrl:"https://offline.invalid",token:"",fetchImpl:transport(v,calls)});
 const direct=JSON.parse(JSON.stringify(await sdk.orderStatus(args.order_id)));
 // A real binary with one JSON-RPC read request; stdin then closes. No listener, host, or server API.
 const m={jsonrpc:"2.0",id:17,method:"tools/call",params:{name:"order_status",arguments:args}};
 const p=spawnSync(process.execPath,["--import",preload,cli],{
   env:{ORDERGUARD_URL:"https://offline.invalid",ONLY_FIXTURE:name},input:JSON.stringify(m)+"\n",encoding:"utf8",timeout:4000});
 assert.equal(p.status,0,p.stderr);const frames=p.stdout.trim().split("\n");assert.equal(frames.length,1);
 const frame=JSON.parse(frames[0]);assert.equal(frame.id,17);assert.equal(frame.jsonrpc,"2.0");
 assert.equal(frame.result.isError,undefined);assert.equal(frame.result.content.length,1);
 const publicMcp=JSON.parse(frame.result.content[0].text);
 assert.deepEqual(publicMcp,direct);const n=v.calls??1;assert.equal(calls.length,n);assert.equal(JSON.parse(p.stderr).interceptedGets,n);
 assert.equal(direct.scopeCompleteness,"not_established");assert.equal(direct.mayResubmit,false);
 assert.equal(direct.orderId,n?ID:null);
 if(v.reason){assert.equal(direct.read,"unavailable");assert.equal(direct.status,"unavailable");
   assert.equal(direct.reason,v.reason);assert.equal(direct.filledQuantity,null);if(v.count!==undefined)assert.equal(direct.listedOrderCount,v.count);
 }else{assert.equal(direct.read,"reported_paper_state");assert.equal(direct.status,v.status);assert.equal(direct.filledQuantity,v.f);}
 stats[name]={per_path_intercepted_gets:n,result:publicMcp};
}
console.log(JSON.stringify({schema:"og.consumer-independent-after/1",historical_before_sha256:sha(readFileSync(oldFile)),
  actual_sdk_and_real_stdio_results_matched:true,cases:stats},null,2));
