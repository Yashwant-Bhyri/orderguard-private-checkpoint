"""Use the real Look.check + real librarian display; no order, gateway, network, or model."""
from historical import Path,PrefixPin,open_view,load_closed_fixture,Memory,closing,sqlite3,Unsupported
from orderguard_trade.look import Look
from datetime import datetime
import json,re,argparse,hashlib
HERE=Path(__file__).resolve().parent
QUERY="covenant reserve"
def transcript(mem, cutoff):
    calls=[]
    def scripted_ask(prompt):
        calls.append(prompt)
        return json.dumps({"search":QUERY} if len(calls)==1 else {"answer":"stop: transcript capture only","sources":[]})
    assert Look(mem,scripted_ask,news=None).check("Inspect archive only",datetime.fromisoformat(cutoff).timestamp())=="transcript capture only"
    assert len(calls)==2
    last=calls[-1]
    return {"visible_top8":re.findall(r"^\[([^ \]]+) \|",last,re.M),
            "owner_context": [v for v in ("PERMITTED_OWNER_A_NOTE","FOREIGN_OWNER_NOTE","FUTURE_SEEN_OWNER_NOTE","OLD_DATELINE_NEW_COMMIT") if v in last],
            "transcript_sha256":hashlib.sha256(last.encode()).hexdigest()}

def run(stage, legacy=False):
    p=PrefixPin(**json.loads((HERE/"fixture/caller-pin.json").read_text())); image=load_closed_fixture(HERE/f"fixture/{stage}.sqlite")
    if legacy:
        with closing(sqlite3.connect(":memory:")) as db:
            db.deserialize(image);db.execute("PRAGMA query_only=ON")
            return transcript(Memory(db=db),p.as_of)
    with open_view(image,p,scope="A",as_of=p.as_of) as view:
        result=transcript(view,p.as_of)
        assert list(view.shortlists[0])==result["visible_top8"]
        return result

if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("stage",choices=("before","after","backfill"))
    parser.add_argument("--legacy",action="store_true");a=parser.parse_args()
    print(json.dumps(run(a.stage,a.legacy),indent=2))
