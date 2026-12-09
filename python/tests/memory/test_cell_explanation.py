"""Operator-facing provenance; tests exercise the returned card and the real librarian tool loop."""
import hashlib
import json
import sqlite3
from orderguard_memory import Memory,explain_cell
from orderguard_memory.librarian import answer

A="2027-02-01T00:00:00Z"; B="2027-02-02T00:00:00Z"
def story(*,explicit=False,repeat=False,normalized=False,legacy=False):
    m=Memory();m.apply([{"op":"add_table","table":"bills","key":["vendor"],"columns":[
        {"name":"vendor","type":"text"},{"name":"amount","type":"number"},{"name":"due","type":"text"}]}])
    if legacy:m.db.execute("DROP TABLE cell_sources_v1")  # disposable fixture; exact earlier schema
    q="USD 680";source_text="USD   680" if normalized else q
    m.add("invoice",A,"doc","fixture","Original",f"Écart: café {source_text}. Due May."+(f" Old: {q}." if repeat else ""))
    m.add("notice",B,"doc","fixture","Changed due date","Écart now due June. Audit copy: USD 680.")
    wrap=lambda x,q:{"value":x,"quote":q}
    v={"vendor":wrap("Écart","Écart"),"amount":wrap(680,q),"due":wrap("May","May")}
    a=m.file("invoice","bills",v)
    v={"vendor":wrap("Écart","Écart"),"due":wrap("June","June")}
    if explicit:v["amount"]=wrap(680,q)
    b=m.file("notice","bills",v)
    return m,a,b

def test_human_and_machine_card_do_not_substitute_row_source():
    m,a,b=story();before=m.db.serialize()
    r=explain_cell(m,b,"amount",as_of=B)
    assert r["explanation"]=="notice carried this value forward from invoice."
    assert r["row_version_source"]=="notice" and r["supplier"]["attesting_row_id"]==a and r["status"]=="exact_source"
    p=r["span"];raw=m.get("invoice")["body"].encode()
    assert raw[p["start_byte"]:p["end_byte"]]==b"USD 680" and hashlib.sha256(raw).hexdigest()==p["field_sha256"]
    assert explain_cell(m,b,"amount",as_of=A)["status"]=="unavailable"
    assert explain_cell(m,a,"amount",as_of=B)["status"]=="unavailable"
    assert explain_cell(m,a,"amount")["mode"]=="supplied" and explain_cell(m,b,"due")["mode"]=="changed"
    assert m.db.serialize()==before and not m.db.in_transaction
    n,_,r2=story(explicit=True);r=explain_cell(n,r2,"amount",as_of=B)
    assert r["supplier"]["source_id"]=="notice" and r["mode"]=="reattested" and r["filed_value"]==680

def test_librarian_provides_checked_supplier_from_real_tool_result():
    m,_,b=story();calls=[]
    def ask(prompt):
        calls.append(prompt)
        if len(calls)==1:return json.dumps({"sql":"SELECT row_id,source,amount FROM bills"})
        if len(calls)==2:
            assert '[2, "notice", 680.0]' in prompt
            return json.dumps({"explain_cell":{"row_id":b,"column":"amount"}})
        assert "notice carried this value forward from invoice." in prompt
        assert '"source_id": "invoice"' in prompt and '"quote": "USD 680"' in prompt
        return json.dumps({"answer":680,"sources":["invoice"]})
    r=answer(ask,m,"Which document supports the current bill amount?",B,turns=3)
    assert r["sources"]==["invoice"] and len(calls)==3
    prompts=[];replies=iter([json.dumps({"explain_cell":{"row_id":b,"column":"amount"}}),json.dumps({"answer":None})])
    answer(lambda p:prompts.append(p) or next(replies),m,"test",B,turns=2,use_tables=False)
    assert "carried this value forward" not in prompts[-1] and "one of the forms above" in prompts[-1]

def test_read_refuses_legacy_including_later_enrollment_and_missing_provenance():
    m,_,b=story(legacy=True)
    for _ in range(2):
        r=explain_cell(m,b,"amount")
        assert r["status"]=="legacy_origin_unknown" and r["supplier"] is r["span"] is None
        assert r["row_version_source"]=="notice" and "no original supplier" in r["explanation"]
        m.enable_cell_sources()  # explicit fixture migration; reader never does this
    for kw,status in [(dict(repeat=True),"ambiguous"),(dict(normalized=True),"normalized_only")]:
        m,_,b=story(**kw);r=explain_cell(m,b,"amount")
        assert r["supplier"]["source_id"]=="invoice" and r["span"] is None and r["span_status"]==status
        assert r["status"]=="source_known_no_exact_span"

def test_bad_binding_and_read_only_transaction_do_not_create_citations():
    m,_,b=story()
    m.db.execute("BEGIN")
    m.db.execute("UPDATE cell_sources_v1 SET span_sha256=? WHERE col='amount'",("0"*64,))
    r=explain_cell(m,b,"amount");assert r["status"]=="unverifiable_binding" and r["supplier"] is r["span"] is None
    assert m.db.in_transaction
    m.db.rollback()
    m.db.execute("PRAGMA query_only=ON")
    assert explain_cell(m,b,"amount")["status"]=="exact_source"
    assert explain_cell(m,b,"not_here")["status"]=="unavailable"
    assert explain_cell(m,True,"amount")["status"]=="invalid_request"
