import assert from "node:assert/strict";
export const ID="paper-read-only-c7";
const good={id:ID,status:"filled",filledQuantity:2,updatedAt:"2040-01-01T09:00:00Z",executionOrder:{symbol:"SYN",side:"buy",quantity:2}};
const integrity={verified:true};
export const variants={
  observed:{body:{orders:[good],paperAuditIntegrity:integrity},status:"filled",f:2},
  omitted_list:{body:{paperAuditIntegrity:integrity},reason:"orders_list_unavailable"},
  empty_list:{body:{orders:[],paperAuditIntegrity:integrity},reason:"no_match_in_returned_orders",count:0},
  another_order:{body:{orders:[{...good,id:"paper-different"}]},reason:"no_match_in_returned_orders",count:1},
  omitted_row_status:{body:{orders:[{id:ID,executionOrder:good.executionOrder}]},reason:"order_status_unrepresented"},
  missing_fill_amount:{body:{orders:[{id:ID,status:"accepted",executionOrder:good.executionOrder}]},status:"accepted",f:null},
  partial:{body:{orders:[good],hasMore:true},reason:"partial_snapshot"},
  duplicate_id:{body:{orders:[good,good]},reason:"invalid_or_duplicate_order_identity"},
  integrity_error:{body:{orders:[good],paperAuditIntegrity:{verified:false}},reason:"snapshot_reports_error"},
  read_unavailable:{body:null,reason:"snapshot_read_failed"},
  missing_id:{args:{},body:{orders:[]},reason:"original_order_id_required",calls:0},
  padded_id:{args:{order_id:"  "},body:{orders:[]},reason:"original_order_id_required",calls:0},
  nonstring_id:{args:{order_id:987},body:{orders:[]},reason:"original_order_id_required",calls:0},
};
export function transport(v,calls){return async(u,init)=>{
 const url=new URL(u);assert.equal(url.origin,"https://offline.invalid");assert.equal(url.pathname,"/api/snapshot");
 assert.equal(init.method,"GET");assert.equal(init.body,undefined);calls.push("GET snapshot via fixture");
 if(v.body===null)throw Error("synthetic read unavailable");return new Response(JSON.stringify(v.body),{status:200});
};}
