"""Build a fresh two-arm paper-packing fixture; run only the new four-endpoint composition."""
import argparse
import asyncio
import json
from pathlib import Path
import secrets
import tempfile
from unittest.mock import patch
from ..p3_pickup_receiver_handoff_journey import fixture as f
from .run import run,wire,SHA,need

def source_rows(book,phase):
    return [(ident+str(phase),key,kind,prefix+quote+"; "+book+" edition "+str(phase),
             len(prefix.encode()),len((prefix+quote).encode()),quote)
            for ident,key,kind,prefix,quote in (
            ("shim",f.LEAF,"source" if not phase else "revision","Mesure é: ",["40 sheets","34 sheets","28 sheets","26 sheets"][phase]),
            ("root",f.ROOT,"decision","Note §: ",["sample packs","retain older packs","label trial packs","recheck trial packs"][phase]))]

async def freeze(work):
    for n in ("home","producer-state","host-inbox","terminal"):
        (work/n).mkdir(mode=0o700)
    predecessor=f.append
    old_pointer={}
    def append(path,scope,phase,**kwargs):
        # Freeze the published C3 bytes before the actual writer advances. Ignore the independent forecast writer.
        ptr=path.parent/f.registry.PUBLICATION
        if phase==3 and ptr.is_file():old_pointer[scope.book]=ptr.read_bytes()
        return predecessor(path,scope,phase,**kwargs)
    arms=[]
    def sealed(path,b):
        path.write_bytes(b)
        return [str(path.relative_to(work)),SHA(b)]
    with patch.multiple(f,OWNER="stationery-observer",ROOT="pack-review",LEAF="sheet-count",TICK=113,
                        seed_rows=source_rows,append=append):
        for case in ("complete","lag"):
            scope=f.routes.Scope("fictional-packing",case+"-station","g9")
            fix=await f.prepare(work,case,scope,None if case=="complete" else "unpublished")
            flag=dict(zip(fix["produce"][::2],fix["produce"][1::2])); pick=Path(flag["--enrollment"])
            pub=(fix["base"]/"sources/cabinet"/f.registry.PUBLICATION).read_bytes()
            if case=="lag":need(pub==old_pointer[scope.book],"unpublished writer changed earlier pointer")
            rid=secrets.token_hex(16)
            frame=fix["expected_frame"];view=fix["expected_receiver"];v=json.loads(view)
            base={k:v[k] for k in ("status","scope","review","job_id","notice_id","job_status","evidence_only","authorizes_action")}
            e={"schema":"og.system-one-recipient.enrollment/v1","run_id":rid,"wire_sha256":SHA(view),
               **{k:base[k] for k in ("scope","review","job_id","notice_id","status")},"current_cut":v.get("current_cut"),
               "required":v.get("current_proof",{}).get("required",[]),"source_text":{}}
            if case=="complete":
                e["source_text"]={r["arrival_id"]:fix["receiver_pin_record"]["source_text"][r["arrival_id"]] for r in e["required"]}
            display=wire({**base,"schema":"og.system-one-recipient.display/v1",
                **({"current_cut":e["current_cut"],"required":e["required"]} if case=="complete" else {"message":f.MESSAGE})})
            folder=work/"terminal"/case;folder.mkdir()
            arms.append({"case":case,"run_id":rid,"pickup":[str(pick.relative_to(work)),flag["--enrollment-sha256"]],
               "frontier_sha256":flag["--frontier-sha256"],"system_one":[str(fix["receive"][0].relative_to(work)),fix["receive"][1]],
               "recipient":sealed(folder/"recipient.json",wire(e)),"frame":sealed(folder/"expected-pickup.frame",frame),
               "view":sealed(folder/"expected-receiver.view",view),"display":sealed(folder/"expected-terminal.display",display),
               "pointer_sha256":SHA(pub)})
    plan={"schema":"og.whole-handoff.plan/v1","root":str(work),"arms":arms};p=work/"plan.json";b=wire(plan);p.write_bytes(b)
    return p,SHA(b)

def main():
    with tempfile.TemporaryDirectory(prefix="og-four-stage-") as t:
        p,h=asyncio.run(freeze(Path(t).resolve()))
        result=run(p,h)
        summary={}
        for case,a in result["arms"].items():
            n=a["native"];d=n["display"];o=a["source_witness"]
            summary[case]={"stock_status":o["status"],"writer_seq":o["writer_seq"],"published_seq":o["published_seq"],
                "pickup_frame_bytes":a["pickup"]["stdout_bytes"],"system_one_consumed_bytes":a["system_one"]["stdin_offset_after_read"],
                "system_one_view_bytes":a["system_one"]["stdout_bytes"],"native_callback_bytes":n["callback_body_bytes"],
                "recipient_ingress_bytes":n["recipient"]["ingress"]["bytes_read"],"job_status":d["job_status"],"visible_status":d["status"],
                "current_quotes":[r["quote"] for r in d.get("required",[])],"displayed_current_cut":d.get("current_cut",{}).get("committed_seq"),
                "stage_counts":[a[k] for k in ("measured_pickups","measured_system_one_receivers","measured_opencode_processes",
                    "measured_portable_recipients")],"native_calls":n["new_native_calls"],"native_callbacks":n["callbacks"],
                "inventory_unchanged":a["protected_inventory_unchanged"],"fixture_entries":a["protected_inventory_entries"],
                "fallback_counter":None,"denied_operation_attempt_counts":None}
        return {"schema":"og.whole-handoff.author-receipt/v1","arms":summary,"real_model":False,"authorizes_action":False}

if __name__=="__main__":print(json.dumps(main(),sort_keys=True,indent=2))
