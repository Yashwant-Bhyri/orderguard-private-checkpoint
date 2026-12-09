import assert from "node:assert/strict";
import {OrderGuardClient as Sdk} from "../../../packages/sdk/src/index.js";
import {OrderGuardClient as McpClient} from "../../../packages/mcp-server/src/client.js";
import {readForOperator} from "./migration.mjs";
const id="paper-read-only-c7";
const sample={id,status:"filled",filledQuantity:2,updatedAt:"2040-01-01T09:00:00Z",
  executionOrder:{symbol:"SYN",side:"buy",quantity:2}};
const fixtures={
  observed:{orders:[sample],paperAuditIntegrity:{verified:true}},
  omitted_list:{paperAuditIntegrity:{verified:true}},
 empty_list:{orders:[],paperAuditIntegrity:{verified:true}},
  omitted_row_status:{orders:[{id,executionOrder:sample.executionOrder}]},
  missing_fill_amount:{orders:[{id,status:"accepted",executionOrder:sample.executionOrder}]},
  read_unavailable:null,
};
async function inspect(Client){
  const out={};
  for(const [name,body] of Object.entries(fixtures)){
    const operations=[];
    const reader=new Client({baseUrl:"https://offline.invalid",token:"",fetchImpl:async (url,init)=>{
      assert.equal(url.origin,"https://offline.invalid");assert.equal(url.pathname,"/api/snapshot");assert.equal(init.method,"GET");
      assert.equal(init.body,undefined);operations.push("GET /api/snapshot (injected transport only)");
      if(body===null)throw Error("closed synthetic read failure");
      return new Response(JSON.stringify(body),{status:200,headers:{"content-type":"application/json"}});
    }});
    let published=null,failure=null;
    const migrated=await readForOperator(async k=>{
      try{const x=await reader.orderStatus(k);published=JSON.parse(JSON.stringify(x));return x}
      catch(e){failure={type:e.name,outcomeUnknown:e.outcomeUnknown??null};throw e}
    },id);
    assert.equal(operations.length,1);
    out[name]={published,failure,migrated};
  }
  assert.deepEqual(out.omitted_list.published,out.empty_list.published);
  assert.equal(out.omitted_list.published.status,"not_found");
  for(const k of ["omitted_list","empty_list","omitted_row_status","read_unavailable"]){
    assert.equal(out[k].migrated.read,"unverified");assert.equal(out[k].migrated.observedFilledQuantity,null);
  }
  assert.equal(out.read_unavailable.failure.type,"OrderGuardUnavailable");
  assert.equal(out.observed.migrated.observedStatus,"filled");assert.equal(out.observed.migrated.observedFilledQuantity,2);
  assert.equal(out.missing_fill_amount.migrated.observedFilledQuantity,null);
  assert.equal(out.missing_fill_amount.migrated.observedStatus,"accepted");
  return out;
}
const sdk=await inspect(Sdk), mcp=await inspect(McpClient);
assert.deepEqual(sdk,mcp);
const unknownWithoutId=await readForOperator(()=>{throw Error("reader must not be called without an original ID")},null);
assert.equal(unknownWithoutId.reason,"original_order_id_unavailable");
console.log(JSON.stringify({schema:"og.sdk-consumer-readiness/1",scope:"fictional injected R5 snapshot read; no live endpoint",
  actual_shipped_sdk_and_mcp_client_copy_agree:true,reads_per_client:6,unknownWithoutId,cases:sdk},null,2));
