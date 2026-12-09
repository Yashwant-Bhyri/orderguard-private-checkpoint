from dataclasses import replace
import json
from replay import HERE,run
from historical import load_closed_fixture,open_view,PrefixPin,Unsupported,sqlite3

def main():
    current={s:run(s,True) for s in ("before","after","backfill")}
    adapted={s:run(s,False) for s in ("before","after","backfill")}
    early=["covenant-notice",*(f"reserve-{i}" for i in range(7))]
    assert current["before"]["visible_top8"]==early
    assert current["after"]["visible_top8"]==[f"reserve-{i}" for i in range(8)]
    assert current["backfill"]["owner_context"]==["PERMITTED_OWNER_A_NOTE","FOREIGN_OWNER_NOTE","FUTURE_SEEN_OWNER_NOTE","OLD_DATELINE_NEW_COMMIT"]
    assert adapted["before"]==adapted["after"]==adapted["backfill"]
    assert adapted["before"]["visible_top8"]==early and adapted["before"]["owner_context"]==["PERMITTED_OWNER_A_NOTE"]
    p=PrefixPin(**json.loads((HERE/"fixture/caller-pin.json").read_text()));im=load_closed_fixture(HERE/"fixture/backfill.sqlite")
    checks={}
    for label,pin,s,cut,reason in [
        ("missing scope map",replace(p,membership={}),"A",p.as_of,"INCOMPLETE_SCOPE_MEMBERSHIP"),
        ("wrong scope",p,"B",p.as_of,"SCOPE_PIN_REQUIRED"),
        ("unacknowledged cutoff",p,"A","2026-03-10T00:00:00Z","CUTOFF_PIN_MISMATCH"),
        ("pin belongs to another history",replace(p,through_hash="0"*64),"A",p.as_of,"ACKNOWLEDGED_PREFIX_MISMATCH")]:
        try:
            with open_view(im,pin,scope=s,as_of=cut):pass
        except Unsupported as e: assert str(e)==reason;checks[label]=str(e)
        else: raise AssertionError(label)
    with open_view(im,p,scope="A",as_of=p.as_of) as v:
        for item in ("owner-B","sealed-later-date","late-backfill","bulletin-0"):
            assert v.get(item) is None
        assert v.get("owner-A")["body"]=="PERMITTED_OWNER_A_NOTE"
        try: v.search("ignored",8,"2026-03-10T00:00:00Z")
        except Unsupported as e: assert str(e)=="VIEW_CUTOFF_MISMATCH"
        else:raise AssertionError("query cutoff changed")
        try:v.db.execute("DELETE FROM log")
        except sqlite3.OperationalError as e: assert "readonly" in str(e)
        else:raise AssertionError("view should be query only")
    return {"fixture":"fictional single native log; externally supplied scoped pin",
        "query":"covenant reserve","known_n":p.through_n,"seen_at_lte":p.as_of,
        "current_look":current,"adapted_look":adapted,"refusals":checks,
        "direct_open":"foreign, future-dated, post-frontier and backdated-late documents unavailable",
        "scope_of_result":"rendered prompt replay only; original decision, origin and complete decision evidence not attested"}
if __name__=="__main__":print(json.dumps(main(),indent=2))
