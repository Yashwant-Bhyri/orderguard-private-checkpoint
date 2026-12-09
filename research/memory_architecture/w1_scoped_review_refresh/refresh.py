"""One real, read-only local refresh of a two-ticket fixture inbox. No service, trading or persistent queue."""
import argparse,copy,hashlib,importlib.util,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
# Import the actual Desk.event reducer from the simulator. Its demonstration is protected by a main guard.
SIM=HERE.parent/"w1_review_lifecycle_sim/run.py";TICKETS=HERE.parent/"w1_scoped_paper_ticket_review/ticket.py"
spec=importlib.util.spec_from_file_location("og_fixture_lifecycle",SIM)
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
PINS={"notice":"5f2a47e54a32276b29ec44dd5e58d9b1c8e471da529a1ed44d51ab3cabd73e0a",
      "complete-inbox":"dfa139fe30d9a4e4445f07fea887e81bad06b20fc88d389438807553baf85eaa",
      "missing-inbox":"8931e4237ae16f34f9e54f7530161dca1fd5078108d16a78477f7e80e45be915"}
def need(c,msg):
    if not c:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(name):
    p=HERE/"inputs"/(name+".json");raw=p.read_bytes();need(sha(raw)==PINS[name],"unverified fixture notice/inbox");return json.loads(raw)
def check(row,scope,cut):
    return row["status"]=="OBSERVED" and row["scope"]==scope and row["finding"]["known_cut"]==cut and row["finding"]["effective_tick"]==50 and not (row["economic_permission"] or row["ticket_mutated"] or row["new_order"])
class Queue(mod.Desk):
    """Keep the real Desk citation-intersection scheduler; replace its toy inspect with the real executable."""
    def __init__(self,notice,inbox):
        self.notice,self.inbox=notice,inbox
        self.questions={};self.history=[];self.work=[];self.reads=[];self.phase="baseline"
        for ticket,scope in [("OGT-01","T/A"),("OGT-02","T/B")]:
            self.questions[ticket]={"scope":scope,"state":"unreviewed","last_review_cut":None,"active":None,"last_supported":None,
                                    "watch":{scope+"|ops-finding"}}
    def inspect(self,ticket,cut):
        q=self.questions[ticket];sc=q["scope"];prior=q["active"];q["active"]=None
        if self.phase=="refresh":
            n=self.notice
            need(ticket==n["ticket"] and sc==n["scope"] and n["known_cut"]==cut and n["valid_at"]==50,"wrong-scoped correction")
            need(prior and prior["source_sha256"]==n["previous_source_sha256"] and prior["as_known"]==n["previous_known_cut"],"unlinked change notice")
            matches=[item for item in self.inbox["delivered"] if item["scope"]==sc and item["source_id"]==n["new_source_id"]
                     and item["source_sha256"]==n["new_source_sha256"] and sha(item["body"].encode())==n["new_source_sha256"]]
            if len(matches)!=1:
                q["state"]="open_awaiting_evidence";q["last_review_cut"]=cut
                self.history.append({"ticket":ticket,"cut":cut,"event":"old_recommendation_invalidated","status":"source_attachment_unavailable","operative":False})
                return
        e={k:v for k,v in os.environ.items() if k in ("PATH","TMPDIR","LANG")};e["PYTHONDONTWRITEBYTECODE"]="1"
        res=subprocess.run([sys.executable,"-B",str(TICKETS),sc,ticket,"--as-known","earlier" if cut==10 else "latest","--json"],
                           cwd=ROOT,text=True,capture_output=True,env=e,timeout=12)
        self.reads.append({"phase":self.phase,"ticket":ticket,"cut":cut})
        need(res.returncode==0,"ticket reader could not verify fixture")
        row=json.loads(res.stdout);need(check(row,sc,cut) and row["ticket"]==ticket,"ticket result mismatched")
        f=row["finding"]
        if self.phase=="refresh":
            n=self.notice
            need(f["source"]==n["new_source_id"] and f["source_sha256"]==n["new_source_sha256"],"reader does not substantiate delivered change")
        active={"recommendation":row["recommendation"],"scope":sc,"as_known":cut,"finding":f["value"],"desk_reference":f["desk_reference"],
                "source_id":f["source"],"source_sha256":f["source_sha256"],"span_sha256":f["span_sha256"],
                "native_order_id":row["native_order_id"],"native_observation":row["native_observation"]}
        q.update(state="supported_at_last_review_cut",active=active,last_supported=active,last_review_cut=cut)
        self.history.append({"ticket":ticket,"cut":cut,"event":"real_scoped_read","recommendation":row["recommendation"],"source":f["source"]})
def report(missing):
    n=read("notice");inbox=read("missing-inbox" if missing else "complete-inbox")
    q=Queue(n,inbox)
    # Per-scope baseline: B is ALREADY known through 20. We are not silently skipping B's own BK-10→BK-19 correction.
    q.event(10,["T/A|ops-finding"],"restore A last observation");q.event(20,["T/B|ops-finding"],"restore B last observation")
    before={t:copy.deepcopy(v["active"]) for t,v in q.questions.items()}
    q.phase="refresh";q.event(n["known_cut"],[n["scope"]+"|"+n["key"]],"scoped incoming correction")
    after={t:{"state":v["state"],"operative":v["active"],"last_supported_as_known":v["last_supported"]["as_known"]} for t,v in q.questions.items()}
    return {"schema":"og.readonly-scoped-refresh/1","notice":{"scope":n["scope"],"key":n["key"],"known_cut":n["known_cut"],"valid_at":n["valid_at"]},
            "notice_attachment":"missing" if missing else "verified_literal","before":before,"after":after,"selected_for_refresh":q.work[-1]["reviewed"],
            "external_reads":q.reads,"history":q.history,"input_model":"sealed synthetic inbox; complete list of changes for these fixture dependencies only",
            "ticket_mutated":False,"new_order":False,"notified_owner":None,"shared_authority":False}
def story(d):
    a="OGT-01";b="OGT-02";old=d["before"][a];new=d["after"][a]["operative"];quiet=d["after"][b]["operative"]
    newreads=[x for x in d["external_reads"] if x["phase"]=="refresh"]
    summarize=lambda receipt:{"ASK_OPERATIONS":"ask operations","READY_TO_CLOSE_INTERNAL_TICKET":"ready to close the internal ticket"}[receipt["recommendation"]]
    body=(f"OGT-01 · T/A · ${old['native_observation']['amount_cents']/100:,.0f} local paper order ({old['native_observation']['current']})\nBefore: {summarize(old)} ({old['desk_reference']}, known cut {old['as_known']}).\n")
    if new:body+=f"After: {summarize(new)}. The corrected source records {new['finding']} at {new['desk_reference']} (cut {new['as_known']}; {new['source_id']})."
    else:body+="After: keep the ticket open; request the missing corrected source. The change notice invalidated the old recommendation but supplied no literal evidence to replace it."
    return (f"Review queue: one scoped correction, one affected ticket.\n\n{body}\n\n"
            f"OGT-02 · T/B · ${quiet['native_observation']['amount_cents']/100:,.0f} local paper order ({quiet['native_observation']['current']})\nUnchanged: {summarize(quiet)} ({quiet['desk_reference']}, last checked at B’s cut {quiet['as_known']}). This correction targeted T/A, so B was not re-reviewed.\n\n"
            f"Ticket-reader calls for this refresh: {len(newreads)} (two prior reads establish the starting view). No ticket, order or funds were changed.")
if __name__=="__main__":
    app=argparse.ArgumentParser(description=__doc__);app.add_argument("--missing-source",action="store_true");app.add_argument("--json",action="store_true");a=app.parse_args()
    try:d=report(a.missing_source)
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"refresh_unavailable","operative_recommendation":None,"ticket_mutated":False,"new_order":False,"reason":str(e)}),file=sys.stderr);raise SystemExit(2)
    print(json.dumps(d,sort_keys=True,indent=2) if a.json else story(d))
