// Presentation boundary for the *R5* JS SDK orderStatus result (and the JS MCP equivalent).
// No receiver methods other than the read capability supplied by the caller are available here.
const represented = new Set(["accepted","partially_filled","filled","cancelled"]);
const unresolved=(orderId,reason)=>({orderId,read:"unverified",reason,observedStatus:null,
  observedFilledQuantity:null,verifiedVenueOutcome:false,mayResubmit:false});

export async function readForOperator(readOnlyStatus, originalOrderId) {
  if(typeof originalOrderId!=="string" || !originalOrderId.trim())
    return unresolved(null,"original_order_id_unavailable");
  let x;
  try { x=await readOnlyStatus(originalOrderId); }
  catch { return unresolved(originalOrderId,"status_read_unavailable"); }
  if(!x || x.orderId!==originalOrderId) return unresolved(originalOrderId,"missing_or_mismatched_identity");
  if(x.status==="not_found") return unresolved(originalOrderId,"no_match_in_returned_view_or_orders_list_unrepresented");
  if(!represented.has(x.status)) return unresolved(originalOrderId,"order_status_not_represented");
  const f=x.filledQuantity, q=x.quantity;
  if((f!==null && f!==undefined && (!Number.isSafeInteger(f)||f<0)) ||
     (q!==null && q!==undefined && (!Number.isSafeInteger(q)||q<1)) ||
     (Number.isSafeInteger(q)&&Number.isSafeInteger(f)&&f>q))
    return unresolved(originalOrderId,"inconsistent_or_unsupported_quantities");
  return {orderId:originalOrderId,read:"reported_paper_state",observedStatus:x.status,
    observedFilledQuantity:f??null,verifiedVenueOutcome:false,mayResubmit:false};
}
