"""Extract only bounded observations from *existing* pinned core outputs. Never start a rehearsal."""
from pathlib import Path
import json
from receipt import sha, no_repeat

BASE=Path(__file__).resolve().parent.parent/'paper_same_receiver_v1/readbacks'
PINS={"send.json":"301a89e8246c39746ef1393f12dbbb27af2c661ac48036e43589a56e9d49ea9e",
      "unknown.json":"79a2287530b442a24001ec8dbaeb365bb30f5b7106cd121a265038a1625312d3",
      "held.json":"a462da54341672f11533d47673a872376a82f2de20bf18ea6d4c10d2de8ee19a"}

def load_core():
    docs={}
    for name,pin in PINS.items():
        raw=(BASE/name).read_bytes()
        if sha(raw)!=pin:raise ValueError("core capture changed: "+name)
        docs[name]=json.loads(raw,object_pairs_hook=no_repeat)
    send,early,late = [docs[n] for n in ('send.json','unknown.json','held.json')]
    e=late['caller']['anchor']['enrollment']
    # These exact opaque values are compared in memory but not propagated in the receipt.
    keys=(('client_order_id','original_client_order_id'), ('intent_instance','intent_instance'),
          ('store_incarnation','caller_store_incarnation'), ('receiver_epoch','receiver_epoch'),
          ('sdk_material_sha256','sdk_request_fingerprint'))
    same=early['caller']['anchor_sha256']==late['caller']['anchor_sha256'] and all(e[k]==send[q] for k,q in keys)
    same=bool(same and e['receiver_epoch']==late['closure']['receiver_epoch'] and
              late['closure']['physical_sha256']==late['receiver']['provenance']['physical_sha256'])
    if not same:raise ValueError("snapshots do not share the same original / receiver association")
    run_bind=sha(json.dumps(PINS,sort_keys=True,separators=(',',':')).encode())
    # The captured counter describes the send call; do NOT recast it as a universal transport count.
    facts={"source_pins":PINS,"run_binding_sha256":run_bind,"common_original_and_closed_receiver":same,
           "send_reported_caller_capture":send["caller_capture"],"actual_send_method_window_attempts":send["mock_transport_handoffs"],
           "injected_fault":send["native_fault_observed"],"sdk_outcome":send["sdk_outcome_type"],
           "sdk_send_returned_a_typed_result":send["sdk_outcome_type"]=="OutcomeUnconfirmed",
           "normal_ack_observed":send["returned_order_receipt"] is not None,
           "early_selected_record_available":early["material_observation"] is not None,
           "later_selected_paper_state":late["material_observation"]["status"],
           "later_reconciliation_new_effect":late["receiver"]["new_effect"],
           "recovered_original_ack":late["original_ack"] is not None,
           "owner_delivery_fact_known":late["owner_delivery"] is not None}
    return facts

if __name__=='__main__':print(json.dumps(load_core(),sort_keys=True,indent=2))
