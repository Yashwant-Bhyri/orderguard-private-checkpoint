"""Independent same-receiver proof. Fixture only; no sockets or live financial endpoint. macOS."""
import hashlib,json,os,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];PACK=ROOT/"research/order_engine/paper_same_receiver_v1";DRIVER=PACK/"journey.py"
H=lambda v:hashlib.sha256(v).hexdigest()
CODE={k:H((PACK/k).read_bytes()) for k in ["journey.py","one_local_delivery.cjs"]}
assert list(CODE.values())==["c98f2d0639673a6b4d6a7d510decf162d8b28c36db2428a2d59238a632547c67","aaddbce884f90516e5f2457b6b0f477ef888209f5dcc40b789ddd6d055aed0bb"]
def ro(p):
    return sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)
def run():
    native=shutil.which("node");assert native and sys.platform=="darwin"
    with tempfile.TemporaryDirectory(prefix="og-accept-") as tmp:
        d=Path(tmp).resolve(); hooks=d/"hooks";hooks.mkdir()
        # Only in send's PATH. Observe committed caller bytes *at the receiving process entrance*
        # before its receiver store exists, then forward the identical bytes to the actual pinned node program.
        sampler=hooks/"node"
        sampler.write_text("#!"+sys.executable+"\n"+'''
import os,sys,hashlib,json,sqlite3,subprocess
from pathlib import Path
w=Path(sys.argv[2]); assert Path(sys.argv[1]).resolve()==Path(PINNED)
raw=sys.stdin.buffer.read();req=json.loads(raw);en=json.loads((w/"caller-enrollment.json").read_bytes())
with sqlite3.connect((w/"caller.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    saved,digest=db.execute("SELECT anchor,digest FROM attempt WHERE slot=1").fetchone()
assert hashlib.sha256(saved.encode() if isinstance(saved,str) else saved).hexdigest()==digest
a=json.loads(saved)
assert a["enrollment"]==en and req=={"clientOrderId":en["client_order_id"],"symbol":a["action"]["symbol"],"side":a["action"]["side"],"quantity":a["action"]["quantity"],"limitPrice":a["action"]["limit_price"]}
assert not (w/"receiver.sqlite").exists()
with (w/"independent-handoff.json").open("x") as stream:
    json.dump({"preexisting_committed_caller":True,"receiver_file_already_existed":False,"anchor_sha256":digest,"action":req,"scope_book":en["book"],"epoch":en["receiver_epoch"],"physical_mandate":en["mandate_id"]},stream)
child=subprocess.run([NATIVE]+sys.argv[1:],input=raw)
sys.exit(child.returncode)
'''.replace("Path(PINNED)",repr((PACK/"one_local_delivery.cjs").as_posix())).replace("=="+repr((PACK/"one_local_delivery.cjs").as_posix()),"==Path("+repr((PACK/"one_local_delivery.cjs").as_posix())+")").replace("[NATIVE]",repr([native])))
        sampler.chmod(0o700)
        pids=[]
        def cli(op,w=None,deny_source=False):
            policy='(version 1)(allow default)(deny network*)(deny file-write*)'+('' if op=='recover' else f'(allow file-write* (subpath "{d}"))')
            if deny_source:policy+=f'(deny file-read-data (literal "{w}/receiver.sqlite"))'
            env={"TMPDIR":str(d),"PATH":(str(hooks)+":" if op=='send' else "")+str(Path(native).parent)+":/usr/bin:/bin","HOME":str(d),"LANG":"en_US.UTF-8","PYTHONDONTWRITEBYTECODE":"1"}
            proc=subprocess.Popen(["/usr/bin/sandbox-exec","-p",policy,sys.executable,"-B",str(DRIVER),op]+([str(w)] if w else []),stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
            pids.append(proc.pid);out,err=proc.communicate(timeout=25)
            if proc.returncode!=0:raise RuntimeError(f"{op} failed {proc.returncode}: "+err.decode(errors="replace")[-800:])
            return Path(out.decode().strip()) if op=="new" else json.loads(out)
        w=cli("new"); assert w.parent==d and not (w/"receiver.sqlite").exists()
        s=cli("send",w)
        assert s["mock_transport_handoffs"]==1 and s["native_fault_observed"]==["native_after_commit_before_reply"] and s["sdk_outcome_type"]=="OutcomeUnconfirmed"
        pre=json.loads((w/"independent-handoff.json").read_bytes())
        p=w/"receiver.sqlite";hash0=H(p.read_bytes());caller0=H((w/"caller.sqlite").read_bytes())
        def physical():
            with ro(p) as db:
                return list(db.execute("SELECT client_order_id,order_id,symbol,side,quantity,limit_price,status,fill_price,notional_cents FROM orders")),list(db.execute("SELECT seq,hash FROM events")),db.execute("SELECT v FROM meta WHERE k='mandate_id'").fetchone()[0]
        physical0=physical();orders,events,mid=physical0
        assert len(orders)==len(events)==1 and mid==pre["physical_mandate"]
        c=cli("seal",w);assert c["physical_sha256"]==hash0 and c["mandate_id"]==mid and c["receiver_epoch"]==pre["epoch"] and c["book"]==pre["scope_book"]
        # Identical closure and same physical database; only OS read entitlement changes.
        u=cli("recover",w,True);h=cli("recover",w)
        assert len(set(pids))==5
        assert u["caller"]==h["caller"] and h["caller"]["anchor_sha256"]==pre["anchor_sha256"]
        assert u["receiver"] is u["material_observation"] is None and u["report_check"]["evidence"]["coverage"]=="none_decided"
        o=orders[0];m=h["material_observation"]; expected=(pre["action"]["clientOrderId"],m["orderId"],"SYN","buy",40,10.0,"held",None,40000)
        assert o==expected and h["receiver"]["current_disposition"]["order_id"]==o[1] and h["receiver"]["current_disposition"]["order_residual_reserved_cents"]==o[-1]
        assert h["report_check"]["evidence"]["sentence_counts"]["supported"]==1 and h["report_check"]["order_state_checks"][0]["order_ids"]==[o[1]]
        for x in (u,h):
            assert x["original_ack"] is x["venue_outcome"] is x["owner_delivery"] is x["remaining_working_units"] is None and x["may_resend"] is False and not x["report_check"]["promises_recorded"]
        assert physical()==physical0 and H(p.read_bytes())==hash0 and H((w/"caller.sqlite").read_bytes())==caller0
        def view(x):
            row=x["material_observation"];e=x["report_check"]["evidence"]
            return {"caller_status":x["caller"]["status"],"anchor_sha256":x["caller"]["anchor_sha256"],"local_paper_status":row["status"] if row else None,"local_order_id":row["orderId"] if row else None,"paper_reserved_cents":x["receiver"]["current_disposition"]["order_residual_reserved_cents"] if row else None,
                "report_verdict":x["report_check"]["verdict"],"report_evidence":e,"original_ack":x["original_ack"],"remaining_working_units":x["remaining_working_units"],"venue_outcome":x["venue_outcome"],"owner_delivery":x["owner_delivery"],"may_resend":x["may_resend"]}
        return {"schema":"og.paper-same-receiver-independent/1","scope":"one disposable native paper receiver and caller, no real venue or release authority","driver_sha256":CODE,"processes":{"new":pids[0],"send":pids[1],"seal":pids[2],"recover_without_source":pids[3],"recover_with_source":pids[4]},
          "pre_handoff":{"caller_committed_before_receiver_existed":pre["preexisting_committed_caller"] and not pre["receiver_file_already_existed"],"request_equal_to_committed_action":True,"physical_mandate_and_custodian_scope_match":True,"book":pre["scope_book"],"client_order_id":o[0],"quantity_requested":o[4],"limit_price":o[5],"observed_native_proposal_entries":1},
          "send":{"sdk_outcome_type":s["sdk_outcome_type"],"injected_native_fault":s["native_fault_observed"],"transport_handoffs":s["mock_transport_handoffs"],"original_receipt":s["returned_order_receipt"]},
          "closed_physical":{"receiver_sha256":hash0,"caller_sha256":caller0,"orders_at_close":len(orders),"native_event_count":len(events),"event_head_sha256":events[0][1],"caller_and_receiver_bytes_unchanged_across_both_reads":True},
          "unknown":view(u),"held":view(h),"observed_second_handoffs":0,"real_network":"denied by operating system","limits":"Sequential fresh processes, controlled missing reply; intact closure, same receiver physically unreadable/readable. No actual caller process kill, cross-host restore, received acknowledgment, venue or owner delivery. HELD/reserved locally is not fill or remaining working quantity."}
if __name__=="__main__":print(json.dumps(run(),indent=2))
