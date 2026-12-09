"""Only constructs authored, fictional native fixtures. This is not called by the reader."""
from historical import Memory,Path
import json, tempfile
from shutil import copyfile
HERE=Path(__file__).resolve().parent
CUT="2026-03-02T00:00:00Z"; EARLY="2026-03-01T00:00:00Z"; LATE="2026-03-03T00:00:00Z"
def main():
    output=HERE/"fixture";output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        path=Path(t)/"native.sqlite"; m=Memory(path); ownership={}
        def add(i,body,*,s="A",at=EARLY,kind="notice"):
            # Origin is deliberately identical across books; it is not tenancy.
            m.add(i,at,kind,"Shared paper desk","Archive",body);ownership[i]=s
        add("covenant-notice","Covenant confirmation pending.")
        for i in range(8):add(f"reserve-{i}","Reserve detail notice.")
        for i in range(13):add(f"calendar-{i}","Calendar filing notice.")
        add("owner-A","PERMITTED_OWNER_A_NOTE",kind="owner")
        add("owner-B","FOREIGN_OWNER_NOTE",kind="owner",s="B")
        add("sealed-later-date","FUTURE_SEEN_OWNER_NOTE",kind="owner",at=LATE)
        n, h=m.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
        pin=dict(scope="A",through_n=n,through_hash=h,as_of=CUT,membership=ownership.copy())
        (output/"caller-pin.json").write_text(json.dumps(pin,indent=2)+"\n")
        m.db.close(); copyfile(path,output/"before.sqlite")
        m=Memory(path)
        for i in range(65):add(f"bulletin-{i}","Covenant bulletin notice.",at=LATE)
        m.db.close();copyfile(path,output/"after.sqlite")
        m=Memory(path);add("late-backfill","OLD_DATELINE_NEW_COMMIT",kind="owner");m.db.close()
        copyfile(path, output/"backfill.sqlite")
if __name__=="__main__":main()
