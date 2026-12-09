"""Offline native schema-history boundary. No model, live file, inferred dates, or runtime changes."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))
from orderguard_memory import Memory

CUT = "2030-04-11T12:00:00Z"
BASE = [{"op":"add_table","table":"readings","about":"Recorded instrument readings","key":["unit"],
         "columns":[{"name":"unit","type":"text","about":"Instrument code"},
                    {"name":"temperature","type":"number","about":"Degrees Celsius"}]}]
ADDED = [{"op":"add_column","table":"readings",
          "column":{"name":"inspection_band","type":"label","about":"Fictional brass-valve inspection category",
                    "choices":["blue lantern","violet bell"]}},
         {"op":"add_table","table":"followups","about":"Fictional valve inspection queue","key":["ticket"],
          "columns":[{"name":"ticket","type":"text","about":"Inspection ticket code"}]}]


def digest(b): return hashlib.sha256(b).hexdigest()


def inspect_image(image):
    db = sqlite3.connect(":memory:",isolation_level=None)
    db.deserialize(image)
    db.execute("PRAGMA query_only=ON")
    m = Memory(db=db)
    try:
        s = m.schema()
        q = m.query("SELECT * FROM readings",as_of=CUT)
        return {"physical_image_sha256":digest(image),
                "old_source":m.query("SELECT unit,temperature FROM readings",as_of=CUT)["rows"],
                "column_names_from_select_star":q["columns"],
                "inspection_band_descriptor":s["readings"]["columns"].get("inspection_band"),
                "followups_description":s.get("followups",{}).get("about"),
                "can_query_followups": "rows" in m.query("SELECT ticket FROM followups",as_of=CUT),
                "document_head":list(db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()),
                "schema_trial_decisions":db.execute("SELECT count(*) FROM changes").fetchone()[0]}
    finally:
        db.close()


def history(applied_before_cut):
    # The fixture driver knows this ordering. Neither the test date nor an apply
    # timestamp is inserted into the database; the question is whether the
    # *database alone* differentiates the two histories afterward.
    m = Memory(); m.apply(BASE)
    m.add("sample-1","2030-04-10T08:00:00Z","reading","fixture","Daily sample","Unit K7: 6 degrees.")
    m.file("sample-1","readings",{"unit":{"value":"K7","quote":"Unit K7"},
                                  "temperature":{"value":6,"quote":"6 degrees"}})
    if applied_before_cut: m.apply(ADDED)
    at_cut = m.db.serialize()
    if not applied_before_cut: m.apply(ADDED)
    final = m.db.serialize(); m.db.close()
    return at_cut, final


def run():
    early, end_a = history(True)
    late, end_b = history(False)
    a, b, f = map(inspect_image,(early,late,end_a))
    assert end_a == end_b and early != late
    assert a["document_head"] == b["document_head"] == f["document_head"]
    assert all(x["old_source"]==[["K7",6.0]] and not x["schema_trial_decisions"] for x in (a,b,f))
    assert a["inspection_band_descriptor"] == f["inspection_band_descriptor"] == {
        "type":"label","about":"Fictional brass-valve inspection category","choices":["blue lantern","violet bell"]}
    assert a["can_query_followups"] and f["can_query_followups"] and not b["can_query_followups"]
    assert b["inspection_band_descriptor"] is None and b["followups_description"] is None
    assert "inspection_band" not in b["column_names_from_select_star"] and "inspection_band" in f["column_names_from_select_star"]
    return {"fixture_cut": CUT,"same_final_database_bytes":True,
            "schema_at_cut_from_final_database":"not_reconstructible_for_these_histories",
            "at_cut_if_applied_before":a,"at_cut_if_applied_after":b,"final_native_read_for_either_history":f,
            "trust_boundary":"Driver-observed fixture captures, not a deployed checkpoint or clock authority."}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--json",action="store_true")
    o=run()
    if p.parse_args().json:
        print(json.dumps(o,indent=2))
    else:
        print("Both April 11 views report K7 at 6 °C. Only one had an inspection category on that day.")
        print("Today's databases are byte-identical; querying either for April 11 exposes the later column.")
        print("Without a catalog captured for that cut, the historical category choices are unknown.")
