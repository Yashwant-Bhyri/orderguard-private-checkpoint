import test from "node:test";
import assert from "node:assert/strict";
import {spawnSync} from "node:child_process";
import {fileURLToPath} from "node:url";

test("stdio order_status returns typed observations and read gaps without coercing an unavailable ID", () => {
  const fixture = `
    let reads = 0;
    globalThis.fetch = async (url,init) => {
      if(init.method !== 'GET' || url.pathname !== '/api/snapshot' || init.body !== undefined) process.exit(71);
      const bodies = [{orders:[{id:'o',status:'filled',filledQuantity:2,executionOrder:{symbol:'SYN',side:'buy',quantity:2}}]}, {}, {orders:[]}];
      if (reads >= bodies.length) process.exit(72);
      return Response.json(bodies[reads++]);
    };
    process.on('beforeExit', () => { if (reads !== 3) process.exitCode = 73; });
  `;
  const messages = ["o","o","o",42].map((order_id,i) => JSON.stringify({jsonrpc:"2.0",id:i+1,
    method:"tools/call", params:{name:"order_status",arguments:{order_id}}}));
  const run = spawnSync(process.execPath, ["--import","data:text/javascript," + encodeURIComponent(fixture),
    fileURLToPath(new URL("../bin/orderguard-mcp.js",import.meta.url))], {env:{ORDERGUARD_URL:"https://offline.invalid"},
    encoding:"utf8", input:messages.join("\n")+"\n", timeout:5000});
  assert.equal(run.status,0,run.stderr);
  const responses = run.stdout.trim().split("\n").map(s=>JSON.parse(s));
  assert.equal(responses.length,4);
  const views = responses.map((x,i) => {
    assert.equal(x.id,i+1); assert.ok(!x.result.isError); const v=JSON.parse(x.result.content[0].text);
    assert.equal(v.mayResubmit,false); return v;
  });
  assert.equal(views[0].read,"reported_paper_state"); assert.equal(views[0].filledQuantity,2);
  assert.deepEqual(views.slice(1).map(x=>[x.read,x.reason,x.filledQuantity]), [
    ["unavailable","orders_list_unavailable",null], ["unavailable","no_match_in_returned_orders",null],
    ["unavailable","original_order_id_required",null]
  ]);
  assert.equal(views[2].listedOrderCount,0); assert.equal(views[3].orderId,null);
});
