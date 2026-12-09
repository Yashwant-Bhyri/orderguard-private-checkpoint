"""Dated table prompts must not teach a past reviewer labels learned in later rows."""
import json
import pytest
from orderguard_memory import Memory
from orderguard_memory.librarian import answer, tables

EARLY="2027-02-05"; LATE="2027-03-01"
def table(name,cols):
    return {"op":"add_table","table":name,"key":["ticket"],"about":"SCHEMA_DESCRIPTION_CURRENT_ONLY",
            "columns":[{"name":"ticket","type":"text"},*cols]}
def apply_case(m,sid,date,label,extra=None):
    m.add(sid,date,"paper","fixture","status",f"Case-18 {label} "+(extra or ""))
    vals={"ticket":{"value":"Case-18","quote":"Case-18"},"state":{"value":label,"quote":label}}
    if extra:vals["next_phase"]={"value":extra,"quote":extra}
    m.file(sid,"cases",vals)

def first_prompt(m,when):
    prompts=[];answer(lambda p:prompts.append(p) or json.dumps({"answer":None}), m, "Status?",when,turns=1)
    return prompts[0]
def base():
    m=Memory()
    m.apply([table("cases",[{"name":"state","type":"label","about":"COLUMN_DESCRIPTION_CURRENT_ONLY"}])])
    apply_case(m,"old","2027-02-01","pending")
    return m

def test_entire_first_prompt_unchanged_after_future_version_and_schema_metadata():
    m=base();before=first_prompt(m,EARLY)
    assert "In use: pending" in before and "not a historical schema snapshot" in before
    # Both current descriptions and enum definitions could contain facts added after the cut.
    m.apply([{"op":"add_column","table":"cases","column":{"name":"next_phase","type":"label",
             "about":"COLUMN_ONLY_AFTER_EARLY_CUT","choices":["defined_but_never_seen","approved_for_print"]}},
             table("future_only_table",[{"name":"outcome","type":"label"}])])
    apply_case(m,"later",LATE,"future_resolution_marker",extra="approved_for_print")
    assert first_prompt(m,EARLY)==before
    assert [r[0] for r in m.query("SELECT state FROM cases",EARLY)["rows"]]==["pending"]
    assert not any(x in before for x in ("future_resolution_marker","approved_for_print","next_phase","future_only_table",
        "defined_but_never_seen","SCHEMA_DESCRIPTION_CURRENT_ONLY","COLUMN_DESCRIPTION_CURRENT_ONLY"))
    late=first_prompt(m,LATE)
    assert "In use: future_resolution_marker" in late and "In use: approved_for_print" in late
    assert "In use: pending" not in late and "defined_but_never_seen" not in late
    # Ingestion/design still use current descriptions, examples and explicit choice vocab.
    now=tables(m)
    for present in ("SCHEMA_DESCRIPTION_CURRENT_ONLY","COLUMN_ONLY_AFTER_EARLY_CUT","defined_but_never_seen","future_resolution_marker"):
        assert present in now

def test_no_visible_table_and_no_accidental_read_transaction_commit():
    m=base();r=first_prompt(m,"2026-01-01")
    assert "no populated tables at this cutoff" in r and "In use: pending" not in r
    assert not m.db.in_transaction
    m.db.execute("BEGIN")
    assert "In use: pending" in first_prompt(m,EARLY) and m.db.in_transaction
    m.db.rollback()
    with pytest.raises(ValueError,match="cutoff"):
        first_prompt(m,"")
    # Search-only interface has no table/label header and continues to avoid metadata enumeration.
    q=[];answer(lambda p:q.append(p) or '{"answer":null}',m,"Status?",EARLY,use_tables=False)
    assert "## Tables" not in q[0] and "pending" not in q[0]
