"""Evidence actually rendered, not post-hoc lookup, name recognition or entailment."""
import json
from orderguard_memory import Memory
from orderguard_memory.librarian import answer

T="2026-06-01";F="2026-07-01"
def fixture():
    m=Memory();m.apply([{"op":"add_table","table":"notes","key":["key"],"columns":[{"name":"key","type":"text"},{"name":"amount","type":"number"},{"name":"due","type":"text"}]}])
    m.add("doc-quote",T,"notice","paper","报价","Machining: USD 20; due May.")
    m.file("doc-quote","notes",{"key":{"value":"Machining","quote":"Machining"},"amount":{"value":20,"quote":"USD 20"}})
    m.add("doc-change",T,"notice","paper","Update","Machining due June.")
    row=m.file("doc-change","notes",{"key":{"value":"Machining","quote":"Machining"},"due":{"value":"June","quote":"June"}})
    m.add("doc-search",T,"notice","paper","Fiction","Zebralite "+("q"*950))
    m.add("not-yet",F,"notice","paper","Future","Zebralite afterwards")
    m.add("not-selected",T,"notice","paper","Other","Different content")
    return m,row

def test_real_loop_distinguishes_quote_excerpt_open_and_sql_names_without_final_lookups():
    m,rid=fixture()
    claims=["doc-quote","doc-search","doc-change","not-yet","not-selected","nonexistent","only-in-request",rid,str(rid),"guessed-alias",{"not":"id"}]
    ops=[{"sql":"SELECT row_id,source FROM notes"},{"search":"Zebralite"},{"open":"doc-search"},{"explain_cell":{"row_id":rid,"column":"amount"}},
         {"sql":"SELECT 'guessed-alias' AS source"},{"answer":999,"sources":claims}]
    calls=[]; orig=m.get
    def observe(sid):calls.append(sid);return orig(sid)
    m.get=observe
    def ask(p):
        if len(ops)==1:
            # Any post-hoc attempt to inspect existence (including future/fabricated IDs) would fail.
            m.get=lambda _: (_ for _ in ()).throw(AssertionError("no post-hoc lookup"))
        return json.dumps(ops.pop(0))
    out=answer(ask,m,"only-in-request; deliberately false answer",T,turns=6)
    assert out["answer"]==999 and out["sources"]==claims
    a=out["citation_exposure"];assert a["semantic_support"]=="not_assessed"
    cs=a["claims"]
    assert [c["exposure"] for c in cs]==["source_content_shown","source_content_shown","identifier_only",
         "not_observed_in_tracked_tool_evidence","not_observed_in_tracked_tool_evidence","not_observed_in_tracked_tool_evidence","not_observed_in_tracked_tool_evidence",
         "identifier_only","not_observed_in_tracked_tool_evidence","identifier_only","unsupported_citation_shape"]
    assert cs[0]["observations"]==[{"kind":"verified_cell_quote_shown","turn":4}]
    assert [x["kind"] for x in cs[1]["observations"]]==["search_excerpt_shown","document_opened"]
    assert cs[1]["observations"][0]["shown_body_characters"]==900 and cs[1]["observations"][0]["body_was_clipped"]
    assert "not-yet" not in calls and "nonexistent" not in calls
    assert cs[9]["observations"][0]["kind"]=="sql_source_label_shown"  # alias is not authenticated

def test_clipped_sql_column_is_not_reported_as_seen_when_id_also_in_prompt():
    m,_=fixture();steps=iter([{"sql":"SELECT 'doc-quote' AS source,printf('%07000d',0) AS padding,'doc-change' AS source"},
        {"answer":"a","sources":["doc-quote","doc-change"]}])
    r=answer(lambda p:json.dumps(next(steps)),m,"doc-change doc-quote",T,turns=2)
    assert [i["exposure"] for i in r["citation_exposure"]["claims"]]==["identifier_only","not_observed_in_tracked_tool_evidence"]

def test_open_failure_missing_unknown_and_malformed_citations_are_not_wrong_facts():
    m,_=fixture();steps=iter([{"open":"not-yet"},{"answer":"not known","sources":["not-yet"]}])
    r=answer(lambda p:json.dumps(next(steps)),m,"when?",T,turns=2,use_tables=False)
    assert r["citation_exposure"]["claims"][0]["observations"]==[]
    for f,expected in [({"answer":None},"not_supplied"),({"answer":None,"sources":[]},"empty"),({"answer":"x","sources":"doc-quote"},"malformed_non_list")]:
        a=answer(lambda p:json.dumps(f),m,"test",T,turns=1,use_tables=False)
        assert a["citation_exposure"]["source_list"]==expected and a["sources"]==f.get("sources",[])
    a=answer(lambda p:"{}",m,"test",T,turns=1,use_tables=False)
    assert a["citation_exposure"]["source_list"]=="no_final_answer"
