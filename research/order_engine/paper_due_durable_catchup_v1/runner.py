"""Optional LOCAL paper review timer, one scoped one-shot occurrence. No receiver/delivery/writer client."""
import argparse, datetime as dt, hashlib, json, os, sqlite3, sys, uuid
from pathlib import Path
from unittest.mock import patch

D=Path(__file__).resolve().parent;ROOT=D.parents[2];sys.path.insert(0,str(ROOT/"python"))
from orderguard_mcp import core
SCOPE="fictional-attention-owner:paper-book:2030-v1"; RULE="check-open-B1-on-due-day-at-09UTC/v1"
BEFORE="47cdad01ba39127aa5dd5dcd2202f558dcb4645185a16a1a26ef95172bb00812"
TEXT="Check whether the paper receiver recorded an original execution for the held 60-unit request."
def digest(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":")).encode()
def instant(s):
    if not isinstance(s,str):raise ValueError("invalid_utc_fixture_clock")
    try:t=dt.datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
    except ValueError:raise ValueError("invalid_utc_fixture_clock") from None
    if t.strftime("%Y-%m-%dT%H:%M:%SZ")!=s:raise ValueError("invalid_utc_fixture_clock")
    return s
def current(home):return instant((home/"fixture-clock-utc").read_text().strip())
def source(home):
    p=home/"accountability.json"
    # Fixed and bounded source image. No database restore/new enrollment/empty state on changed input.
    if p.is_symlink() or not p.is_file() or p.stat().st_size>4096 or digest(p.read_bytes())!=BEFORE:raise ValueError("duty_source_not_enrolled")
    with patch.dict(os.environ,{"ORDERGUARD_HOME":str(home),"ORDERGUARD_OFFLINE":"1"},clear=True):
        r=core.ledger_view("B1") # actual first-party lookup, no receiver I/O
    i=r.get("item") or {}
    if (not r.get("ok") or i.get("kind")!="obligation" or i.get("id")!="B1" or i.get("due_status")!="recorded_date"
        or i.get("due")!="2030-02-03" or i.get("untrusted",{}).get("recorded_item_text")!=TEXT or i.get("bookkeeping_status")!="open"):
        raise ValueError("enrolled_open_duty_not_established")
    return i
def occurrence(scope,inc,when):return digest(canonical(["attention-occurrence/v1",scope,inc,BEFORE,"B1",RULE,when]))
def transaction(home,mode,scope,inc,which=None):
    # Authorizes no multi-tenant service. Invocation is private to an externally provisioned scratch directory.
    if scope!=SCOPE:raise ValueError("scope_or_incarnation_mismatch")
    if str(uuid.UUID(inc))!=inc:raise ValueError("scope_or_incarnation_mismatch")
    if home.is_symlink() or not home.is_dir() or home.stat().st_mode & 0o077:raise ValueError("private_fixture_directory_required")
    if not (home/"installation.json").is_file() or json.loads((home/"installation.json").read_text())!={"scope":scope,"incarnation":inc}:
        raise ValueError("scope_or_incarnation_mismatch")
    now=current(home);image=home/"attention.sqlite"
    if image.is_symlink():raise ValueError("not_an_enrolled_store")
    if mode=="init":
        # Exclusive POSIX creation; a failed/missing/damaged state is never initialized by startup/ack.
        if image.exists():raise ValueError("already_provisioned")
        i=source(home);due=i["due"];eligible=due+"T09:00:00Z"
        if now>=eligible:raise ValueError("provision_before_due_in_this_fixture")
        fd=os.open(image,os.O_WRONLY|os.O_EXCL|os.O_CREAT,0o600);os.close(fd)
    elif not image.is_file():raise ValueError("enrolled_store_missing")
    db=sqlite3.connect(image.resolve().as_uri()+"?mode=rw",uri=True,isolation_level=None)
    try:
        db.execute("PRAGMA synchronous=FULL"); db.execute("PRAGMA foreign_keys=ON");db.execute("BEGIN IMMEDIATE")
        if mode=="init":
            db.execute("CREATE TABLE enrollment(pk INTEGER PRIMARY KEY CHECK(pk=1),scope TEXT NOT NULL,incarnation TEXT NOT NULL,item_id TEXT NOT NULL,source_sha TEXT NOT NULL,rule TEXT NOT NULL,effective_due_day TEXT NOT NULL,occurs_utc TEXT NOT NULL,last_seen_utc TEXT NOT NULL)")
            db.execute("CREATE TABLE history(seq INTEGER PRIMARY KEY,kind TEXT NOT NULL CHECK(kind IN ('enrolled','identified','acknowledged')),occurrence_id TEXT,observed_at_utc TEXT NOT NULL, recorded_at_utc TEXT NOT NULL,UNIQUE(kind,occurrence_id))")
            db.execute("CREATE TABLE attention(occurrence_id TEXT PRIMARY KEY NOT NULL,scope TEXT NOT NULL,incarnation TEXT NOT NULL,item_id TEXT NOT NULL,effective_due_day TEXT NOT NULL,occurs_utc TEXT NOT NULL,identified_seq INTEGER NOT NULL REFERENCES history(seq),ack_seq INTEGER REFERENCES history(seq))")
            db.execute("INSERT INTO enrollment VALUES (1,?,?,?,?,?,?,?,?)",(scope,inc,"B1",BEFORE,RULE,due,eligible,now))
            db.execute("INSERT INTO history(kind,observed_at_utc,recorded_at_utc) VALUES ('enrolled',?,?)",(now,now))
            result={"state":"enrolled","item":"B1","eligible_at":eligible}
        else:
            row=db.execute("SELECT scope,incarnation,item_id,source_sha,rule,effective_due_day,occurs_utc,last_seen_utc FROM enrollment WHERE pk=1").fetchone()
            if not row or row[:5]!=(scope,inc,"B1",BEFORE,RULE):raise ValueError("scope_or_incarnation_mismatch")
            due,eligible,last=row[5:]; instant(eligible);instant(last)
            if now<last:raise ValueError("clock_rewind")
            oid=occurrence(scope,inc,eligible)
            stored=db.execute("SELECT identified_seq,ack_seq FROM attention WHERE occurrence_id=?",(oid,)).fetchone()
            if mode=="startup":
                i=source(home) # permission to inspect local attention only; does not close B1
                if (i["due"],i["due"]+"T09:00:00Z")!=(due,eligible):raise ValueError("due_rule_not_bound")
                created=False
                if now>=eligible and stored is None:
                    seq=db.execute("INSERT INTO history(kind,occurrence_id,observed_at_utc,recorded_at_utc) VALUES ('identified',?,?,?)",(oid,now,now)).lastrowid
                    db.execute("INSERT INTO attention VALUES(?,?,?,?,?,?,?,NULL)",(oid,scope,inc,"B1",due,eligible,seq))
                    stored=(seq,None);created=True
                pending=bool(stored and stored[1] is None)
                result={"state":"attention_pending" if pending else "already_acknowledged" if stored else "not_due",
                    "new_occurrences":int(created),"pending_ids":[oid] if pending else [],"effective_due_day":due,
                    "eligible_at":eligible,"observed_at":now,"identified_seq":stored[0] if stored else None,
                    "ack_seq":stored[1] if stored else None}
            elif mode=="ack":
                if which!=oid or not stored:raise ValueError("no_matching_pending_occurrence")
                ack=stored[1]
                if ack is None:
                    ack=db.execute("INSERT INTO history(kind,occurrence_id,observed_at_utc,recorded_at_utc) VALUES ('acknowledged',?,?,?)",(oid,now,now)).lastrowid
                    db.execute("UPDATE attention SET ack_seq=? WHERE occurrence_id=? AND ack_seq IS NULL",(ack,oid))
                result={"state":"local_attention_acknowledged","occurrence_id":oid,"ack_seq":ack,"new_ack":stored[1] is None}
            else:raise ValueError("unknown_operation")
            if now!=last:db.execute("UPDATE enrollment SET last_seen_utc=? WHERE pk=1",(now,))
        db.execute("COMMIT")
        return result
    finally:db.close()

def main():
    ps=argparse.ArgumentParser();ps.add_argument("op",choices=["init","watch","startup","ack"]);ps.add_argument("directory",type=Path)
    ps.add_argument("scope");ps.add_argument("incarnation");ps.add_argument("occurrence",nargs="?");v=ps.parse_args()
    try:
        def report(op):
            x=transaction(v.directory,op,v.scope,v.incarnation,v.occurrence);print(json.dumps({"ok":True,"pid":os.getpid(),**x}),flush=True)
        report("startup" if v.op=="watch" else v.op)
        if v.op=="watch":
            # A supervised worker with an externally supplied fixture clock. It catches up BEFORE waiting for ticks.
            for tick in sys.stdin:
                if tick.strip()=="tick":report("startup")
                elif tick.strip()=="stop":break
                else:raise ValueError("unsupported_tick")
    except (ValueError,sqlite3.Error,OSError) as exc:
        allowed={"scope_or_incarnation_mismatch","clock_rewind","enrolled_store_missing","duty_source_not_enrolled","no_matching_pending_occurrence","already_provisioned"}
        print(json.dumps({"ok":False,"reason":str(exc) if str(exc) in allowed else "attention_source_or_store_unavailable"}),flush=True);sys.exit(2)
if __name__=="__main__":main()
