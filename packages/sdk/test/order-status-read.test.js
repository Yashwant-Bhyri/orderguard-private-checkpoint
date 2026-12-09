import test from "node:test";
import assert from "node:assert/strict";
import { OrderGuardClient } from "../src/index.js";

const id = "paper:fictional";
const order = {id, status:"filled", executionOrder:{orderId:id,symbol:"SYN",side:"buy",quantity:2}, filledQuantity:2};
async function read(body, original = id, code = 200) {
  const calls = [];
  const client = new OrderGuardClient({baseUrl:"https://invalid.test",token:"",fetchImpl: async (url, init) => {
    calls.push([init.method,url.pathname,init.body]);
    if (body instanceof Error) throw body;
    return Response.json(body,{status:code});
  }});
  const result = await client.orderStatus(original);
  assert.deepEqual(calls, original === id ? [["GET","/api/snapshot",undefined]] : []);
  assert.equal(result.mayResubmit,false); assert.equal(result.scopeCompleteness,"not_established");
  return result;
}

test("explicit receiver state is observable; unknown fill units are not reported as zero", async () => {
  const result = await read({orders:[order]});
  assert.equal(result.read,"reported_paper_state"); assert.equal(result.status,"filled"); assert.equal(result.filledQuantity,2);
  for (const [status,f] of [["accepted",undefined],["accepted",0],["partially_filled",1],["cancelled",1]]) {
    const result = await read({orders:[{...order,status,filledQuantity:f}]});
    assert.equal(result.status,status); assert.equal(result.filledQuantity,f ?? null);
  }
});

test("incomplete views never become absence; represented no-match counts only the returned list", async () => {
  for (const [body,reason] of [
    [{paperAuditIntegrity:{verified:true}},"orders_list_unavailable"], [{orders:{}}, "orders_list_unavailable"],
    [{orders:[{...order,status:null}]}, "order_status_unrepresented"],
    [{orders:[{...order,status:"future_state"}]},"order_status_unrepresented"],
    [{orders:[order,order]}, "invalid_or_duplicate_order_identity"],
    [{orders:[order,null]}, "invalid_or_duplicate_order_identity"],
    [{orders:[order],hasMore:true}, "partial_snapshot"],
    [{orders:[order],paperAuditIntegrity:{verified:false}},"snapshot_reports_error"],
    [{orders:[{...order,filledQuantity:1}]}, "inconsistent_order_quantities"],
    [{orders:[{...order,executionOrder:{...order.executionOrder,orderId:"other"}}]},"invalid_order_details"],
    [new TypeError("injected lost read"),"snapshot_read_failed"]
  ]) {
    const r = await read(body); assert.equal(r.read,"unavailable"); assert.equal(r.status,"unavailable");
    assert.equal(r.reason,reason); assert.equal(r.filledQuantity,null); assert.ok(!("quantity" in r));
  }
  const http = await read({error:"injected"},id,403); assert.equal(http.reason,"snapshot_read_failed");
  const other = {...order,id:"other",executionOrder:{...order.executionOrder,orderId:"other"}};
  for (const orders of [[],[other]]) {
    const r = await read({orders}); assert.equal(r.read,"unavailable"); assert.equal(r.reason,"no_match_in_returned_orders");
    assert.equal(r.listedOrderCount,orders.length); assert.equal(r.filledQuantity,null);
  }
  for (const missing of ["",null,123]) {
    const r = await read({},missing); assert.equal(r.orderId,null); assert.equal(r.reason,"original_order_id_required");
  }
});
