"""The filed row owns its version; the cell's attester may be someone entirely different."""
import hashlib
import sqlite3

import pytest
from orderguard_memory import Memory, Rejected

SCHEMA = {"op":"add_table","table":"notes","key":["vendor"],"columns":[
    {"name":"vendor","type":"text"},{"name":"amount","type":"number"},{"name":"due","type":"text"}]}
def store():
    m=Memory(); m.apply([SCHEMA]); return m


def add(m, source, day, text, title="memo"):
    m.add(source,f"2030-01-{day:02d}T00:00:00Z","paper","fixture",title,text)


def write(m, source, amount=None, due=None, quote=None, span=None):
    vals={"vendor":{"value":"Estuary","quote":"Estuary"}}
    if amount is not None:
        vals["amount"]={"value":amount,"quote":quote or f"USD {amount}"}
        if span is not None:
            vals["amount"]["span"]=span
    if due:
        vals["due"]={"value":due,"quote":due}
    return m.file(source,"notes",vals)


def data(m,rid,col="amount"):
    c=m.db.execute("SELECT * FROM cell_sources_v1 WHERE row_id=? AND col=?",(rid,col))
    return dict(zip([v[0] for v in c.description],c.fetchone()))


def test_omission_vs_reattestation_same_bytes_and_changed_value_are_distinct():
    m=store()
    add(m,"a",1,"Estuary: café USD 680 due May.")
    add(m,"b",2,"Estuary now due June. Old amount in margin: USD 680.")
    add(m,"c",3,"Estuary reaffirms USD 680.")
    add(m,"d",4,"Estuary: corrected USD 690.")
    a=write(m,"a",680,"May"); b=write(m,"b",due="June"); c=write(m,"c",680); d=write(m,"d",690)
    for rid,mode,src,original in [(a,"supplied","a",a),(b,"inherited","a",a),(c,"reattested","c",c),(d,"changed","d",d)]:
        rec=data(m,rid)
        assert (rec["mode"],rec["source_id"],rec["attesting_row_id"])==(mode,src,original)
        n,h,body=m.db.execute("SELECT n,hash,body FROM log WHERE id=?",(src,)).fetchone()
        assert (rec["source_n"],rec["source_log_hash"],rec["source_field"],rec["span_status"])==(n,h,"body","exact")
        literal=body.encode("utf8")[rec["start_byte"]:rec["end_byte"]]
        assert literal == f"USD {690 if rid==d else 680}".encode() and hashlib.sha256(literal).hexdigest()==rec["span_sha256"]
    assert m.why(b)["row"]["source"]=="b" and data(m,b)["source_id"]=="a"
    assert write(m,"c",680)==c and m.db.execute("SELECT count(*) FROM notes").fetchone()==(4,)


def test_source_known_without_span_and_exact_duplicate_selector():
    m=store()
    add(m,"a",1,"Estuary says USD   680."); a=write(m,"a",680)
    add(m,"b",2,"Estuary: café USD 680. Again USD 680.","USD 680")
    b=write(m,"b",680)
    for rid,src,why in [(a,"a","normalized_only"),(b,"b","ambiguous")]:
        rec=data(m,rid)
        assert rec["source_id"]==src and rec["span_status"]==why
        assert all(rec[k] is None for k in ("source_field","start_byte","end_byte","span_sha256"))
    raw=m.get("b")["body"].encode()
    lo=raw.rindex(b"USD 680")
    loc={"field":"body","start_byte":lo,"end_byte":lo+7}
    c=write(m,"b",680,span=loc)
    assert c!=b and data(m,c)["start_byte"]==lo and data(m,c)["span_status"]=="exact"
    assert write(m,"b",680,span=loc)==c
    with pytest.raises(Rejected):
        write(m,"b",680,span={**loc,"end_byte":lo+6})
    assert m.db.execute("SELECT count(*) FROM notes").fetchone()==(3,)


def test_legacy_never_backfilled_and_unmodified_until_explicit_enrollment():
    m=store()
    m.db.execute("DROP TABLE cell_sources_v1")     # simulate a previously shipped schema, fixture only
    add(m,"a",1,"Estuary USD 680 due May.")
    add(m,"b",2,"Estuary now due June. USD 680 is also printed.")
    a=write(m,"a",680,"May")
    old=m.db.serialize()
    db=sqlite3.connect(":memory:",isolation_level=None)
    db.deserialize(old)
    reopened=Memory(db=db)
    assert reopened.db.serialize()==old
    reopened.enable_cell_sources()
    assert reopened.db.execute("SELECT count(*) FROM cell_sources_v1").fetchone()==(0,)
    b=write(reopened,"b",due="June")
    unknown=data(reopened,b)
    assert unknown["mode"]=="inherited" and unknown["span_status"]=="legacy_unknown"
    assert all(unknown[k] is None for k in ("source_id","source_n","source_log_hash","attesting_row_id","start_byte","span_sha256"))
    assert reopened.db.execute("SELECT count(*) FROM cell_sources_v1 WHERE row_id=?",(a,)).fetchone()==(0,)
    assert data(reopened,b,"due")["source_id"]=="b"


def test_late_change_updates_only_downstream_omissions_and_stops_at_next_explicit_supplier():
    m=store()
    for src,day,body in [("one",1,"USD 680"),("two",2,"USD 690"),("three",3,"June"),
                         ("four",4,"USD 680"),("five",5,"July")]:
        add(m,src,day,"Estuary: "+body)
    a=write(m,"one",680); c=write(m,"three",due="June"); d=write(m,"four",680); e=write(m,"five",due="July")
    assert data(m,c)["source_id"]=="one" and data(m,e)["source_id"]=="four"
    b=write(m,"two",690)
    assert [m.why(r)["row"]["amount"] for r in [a,b,c,d,e]]==[680,690,690,680,680]
    assert (data(m,c)["source_id"],data(m,c)["attesting_row_id"],data(m,c)["mode"])==("two",b,"inherited")
    assert (data(m,d)["source_id"],data(m,e)["source_id"])==("four","four")
    assert m.why(c)["quotes"]["amount"]=="USD 690"


@pytest.mark.parametrize("nested",[False,True])
def test_failure_in_late_provenance_write_rolls_back_projected_values_and_quotes_even_inside_caller_tx(nested):
    m=store()
    add(m,"a",1,"Estuary USD 680."); add(m,"b",2,"Estuary USD 690."); add(m,"c",3,"Estuary June.")
    a=write(m,"a",680); c=write(m,"c",due="June")
    m.db.execute(f"""CREATE TRIGGER fixture_fail BEFORE INSERT ON cell_sources_v1
       WHEN NEW.row_id={c} AND NEW.col='amount' BEGIN SELECT RAISE(ABORT,'synthetic proof failure'); END;""")
    def projection():
        return [m.db.execute(f"SELECT * FROM {t} ORDER BY 1,2").fetchall() for t in
                ("rows","notes","quotes","cell_sources_v1","links")]
    before=projection()
    if nested:
        m.db.execute("BEGIN")
    with pytest.raises(sqlite3.IntegrityError,match="synthetic proof failure"):
        write(m,"b",690)
    if nested:
        m.db.commit()
    assert projection()==before and data(m,c)["attesting_row_id"]==a
