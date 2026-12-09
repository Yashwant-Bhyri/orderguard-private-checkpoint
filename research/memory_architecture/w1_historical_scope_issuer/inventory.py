"""Read only checked-in project source and a named, fictional, closed native export.
Inventory only. Does not enroll anything or call setup, sign, trade, Look, model, or user config."""
from pathlib import Path
import ast,hashlib,json,sqlite3
from contextlib import closing
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
FIX=HERE.parent/"w1_historical_evidence_read"/"fixture"
def payload_keys():
    mod=ast.parse((ROOT/"python/orderguard_autonomy/contract.py").read_text())
    klass=next(n for n in mod.body if isinstance(n,ast.ClassDef) and n.name=="AutonomyContract")
    fn=next(n for n in klass.body if isinstance(n,ast.FunctionDef) and n.name=="payload")
    ret=next(n for n in fn.body if isinstance(n,ast.Return))
    assert isinstance(ret.value,ast.Dict)
    return [ast.literal_eval(k) for k in ret.value.keys]

def main():
    dbfile=FIX/"before.sqlite"; policyfile=FIX/"caller-pin.json"
    dbbytes=dbfile.read_bytes();rawpin=policyfile.read_bytes();pin=json.loads(rawpin)
    assert set(pin)=={"scope","membership","through_n","through_hash","as_of"}
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(dbbytes);db.execute("PRAGMA query_only=ON")
        cols=[r[1] for r in db.execute("PRAGMA table_info(log)")]
        assert cols==["id","n","seen_at","kind","origin","title","body","hash"]
        head=db.execute("SELECT hash FROM log WHERE n=?",(pin["through_n"],)).fetchone()[0]
        keys=[x[0] for x in db.execute("SELECT id FROM log WHERE n<=?",(pin["through_n"],))]
        assert head==pin["through_hash"] and set(keys)==set(pin["membership"])
        matches=db.execute("SELECT id,n,seen_at,kind,origin,title FROM log WHERE id IN ('owner-A','owner-B') ORDER BY n").fetchall()
        assert len(matches)==2 and matches[0][2:]==matches[1][2:]
        projected=[{"id":i,"native_n":n,"external_fixture_scope":pin["membership"][i]} for i,n,*_ in matches]
        assert projected[0]["external_fixture_scope"]!=projected[1]["external_fixture_scope"]
    return dict(disposition="HOME_ONLY_SCOPE_ISSUANCE_UNSUPPORTED",native_log_columns=cols,
                actual_contract_signed_payload_keys=payload_keys(),
                base_export_sha256=hashlib.sha256(dbbytes).hexdigest(),fixture_policy_sha256=hashlib.sha256(rawpin).hexdigest(),
                illustration={"fixture":"w1_historical_evidence_read/fixture/before.sqlite and separately authored caller-pin.json",
                    "native_prefix_n":pin["through_n"],"head_matches_supplied_pin":True,
                    "scope_keys_cover_entire_supplied_prefix":True,
                    "shared_native_fields":dict(zip(("seen_at","kind","origin","title"),matches[0][2:])),
                    "occurrences":projected,
                    "generation_fields_in_fixture_policy":[],
                    "caution":"Two native rows and differently assigned fixture labels; equality of role/origin does not determine a book. The pin carries no mandate generation, signer or current access claim."})
if __name__=="__main__":print(json.dumps(main(),indent=2))
