"""Offline synthetic proof-receipt experiment; see README.md. Python 3 stdlib."""
import argparse
import base64
import hashlib
import hmac
import json
import io
import sqlite3
import sys


class Reject(ValueError):
    """Expected validation or unavailable-evidence outcome."""


def need(x, msg):
    if not x:
        raise Reject(msg)


def token(s):
    need(isinstance(s, str) and bool(s.strip()), "invalid identifier")
    return s


def integer(n):
    need(type(n) is int and -(1 << 63) <= n < (1 << 63), "invalid integer")
    return n


def enc(b):
    return base64.b64encode(b).decode("ascii")


def dec(s):
    need(isinstance(s, str), "invalid bytes")
    try:
        b = base64.b64decode(s, validate=True)
    except (ValueError, UnicodeError):
        raise Reject("invalid bytes")
    need(enc(b) == s, "noncanonical base64")
    return b


def sha(b):
    return hashlib.sha256(b).hexdigest()


def wire(v):
    return json.dumps(v, separators=(",", ":"), ensure_ascii=True)


def unsc(v):
    need(isinstance(v, dict) and set(v) == {"tenant", "book", "role"}, "invalid scope")
    return tuple(token(v[k]) for k in ("tenant", "book", "role"))


def ack_bytes(scope, packet, attempt, recipient, digest):
    return wire(["og-ack-v1", *unsc(scope), packet, attempt, recipient, digest]).encode()


SCHEMA = """
CREATE TABLE IF NOT EXISTS clock(seq INTEGER PRIMARY KEY, kind TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS src(
 s TEXT NOT NULL, occ TEXT NOT NULL, rev TEXT NOT NULL, pub INTEGER NOT NULL,
 obs INTEGER NOT NULL, b BLOB NOT NULL, digest TEXT NOT NULL, c INTEGER NOT NULL UNIQUE,
 PRIMARY KEY(s,occ,rev));
CREATE TABLE IF NOT EXISTS cell(
 c INTEGER PRIMARY KEY, s TEXT NOT NULL, entity TEXT NOT NULL, field TEXT NOT NULL,
 occ TEXT NOT NULL, rev TEXT NOT NULL, lo INTEGER NOT NULL, hi INTEGER NOT NULL, eff INTEGER NOT NULL,
 FOREIGN KEY(s,occ,rev) REFERENCES src(s,occ,rev));
CREATE INDEX IF NOT EXISTS lookup ON cell(s,entity,field,eff,c);
CREATE TABLE IF NOT EXISTS pkt(
 s TEXT NOT NULL, p TEXT NOT NULL, boundary TEXT NOT NULL, recipient TEXT NOT NULL,
 snap INTEGER NOT NULL, b BLOB NOT NULL, digest TEXT NOT NULL, c INTEGER NOT NULL UNIQUE,
 PRIMARY KEY(s,p));
CREATE TABLE IF NOT EXISTS attempt(
 s TEXT NOT NULL, a TEXT NOT NULL, p TEXT NOT NULL, c INTEGER NOT NULL UNIQUE,
 PRIMARY KEY(s,a), FOREIGN KEY(s,p) REFERENCES pkt(s,p));
CREATE TABLE IF NOT EXISTS ack(
 s TEXT NOT NULL, a TEXT NOT NULL, c INTEGER NOT NULL UNIQUE, mac TEXT NOT NULL,
 PRIMARY KEY(s,a), FOREIGN KEY(s,a) REFERENCES attempt(s,a));
"""
LEAF = """SELECT f.c AS 'commit',f.entity,f.field,f.occ,f.rev AS revision,
 f.lo AS start,f.hi AS end,f.eff AS effective,r.digest AS source_digest,
 r.c AS source_commit,r.pub AS published,r.obs AS observed,r.b AS raw
 FROM cell f JOIN src r ON (r.s,r.occ,r.rev)=(f.s,f.occ,f.rev) """


# Receiver of the experiment's simulated presentation call. Archive the accepted
# buffer, not a formatter's input, a list of references, or regenerated text.
def local_presentation_bytes(buffer):
    boundary = io.BytesIO()
    need(boundary.write(buffer) == len(buffer), "partial local boundary transfer")
    return boundary.getvalue()


EXTRA = {
    "source": "occ revision published observed body_b64",
    "raw": "occ revision cut",
    "put": "entity field occ revision start end value_b64 effective",
    "read": "entity fields valid_at cut",
    "origin": "entity field commit occ revision start end source_digest value_b64",
    "capture": "packet boundary recipient cut body_b64",
    "packet": "packet boundary recipient digest",
    "send": "packet attempt", "ack": "packet attempt recipient digest mac",
    "status": "packet attempt",
}


def check_claims(request, result, names):
    for k in names.split():
        if k in request:
            need(type(request[k]) == type(result[k]) and request[k] == result[k], "evidence qualifier mismatch")


class Store:
    def __init__(self, path, trust=()):
        self.keys = {}
        for spec in trust:
            key = (unsc(spec["scope"]), token(spec["recipient"]))
            val = bytes.fromhex(spec["key_hex"])
            need(key not in self.keys and len(val) >= 16, "invalid receiver trust fixture")
            self.keys[key] = val
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.executescript(SCHEMA)

    def head(self):
        return self.db.execute("SELECT COALESCE(MAX(seq),0) FROM clock").fetchone()[0]

    def seq(self, kind):
        return self.db.execute("INSERT INTO clock(kind) VALUES (?)", (kind,)).lastrowid

    def lookup(self, sql, args, msg):
        row = self.db.execute(sql, args).fetchone()
        need(row is not None, msg)
        return row

    def cut(self, c):
        need(0 <= integer(c) <= self.head(), "unknown commit cut")
        return c

    @staticmethod
    def leaf(row):
        d = dict(row)
        body = d.pop("raw")
        need(sha(body) == d["source_digest"], "source digest mismatch")
        d["value_b64"] = enc(body[d["start"]:d["end"]])
        return d

    def apply(self, q):
        need(isinstance(q, dict), "invalid request")
        self.db.execute("BEGIN")  # one snapshot for validated reads and all proof rows
        try:
            out = self.operation(q)
            self.db.execute("COMMIT")
            return out
        except BaseException:
            self.db.execute("ROLLBACK")
            raise

    def operation(self, q):
        op = token(q["op"])
        need(op in EXTRA, "unknown operation")
        need(not set(q).difference({"op", "scope"}, EXTRA[op].split()), "unsupported request argument")
        st = unsc(q["scope"])
        s = wire(st)
        t = lambda k: token(q[k])
        if op == "source":
            b = dec(q["body_b64"])
            b.decode("utf-8", "strict")
            c = self.seq(op)
            self.db.execute("INSERT INTO src VALUES (?,?,?,?,?,?,?,?)",
                (s,t("occ"),t("revision"),integer(q["published"]),integer(q["observed"]),b,sha(b),c))
            return {"commit":c, "source_digest":sha(b)}
        if op == "raw":
            row = self.lookup("SELECT * FROM src WHERE s=? AND occ=? AND rev=? AND c<=?",
                (s,t("occ"),t("revision"),self.cut(q["cut"])), "source unavailable at scoped cut")
            need(sha(row["b"]) == row["digest"], "source digest mismatch")
            return {"scope":q["scope"],"occ":row["occ"],"revision":row["rev"],"published":row["pub"],
                    "observed":row["obs"],"commit":row["c"],"source_digest":row["digest"],"body_b64":enc(row["b"])}
        if op == "put":
            ent, f, o, v = map(t, ("entity","field","occ","revision"))
            lo, hi, eff = map(integer, (q["start"],q["end"],q["effective"]))
            row = self.lookup("SELECT b,digest FROM src WHERE s=? AND occ=? AND rev=?",
                              (s,o,v), "unknown scoped occurrence or revision")
            raw = row["b"]
            need(sha(raw) == row["digest"], "source digest mismatch")
            need(0 <= lo < hi <= len(raw) and raw[lo:hi] == dec(q["value_b64"]), "field span mismatch")
            raw[lo:hi].decode("utf-8", "strict")
            c = self.seq(op)
            self.db.execute("INSERT INTO cell VALUES (?,?,?,?,?,?,?,?,?)",(c,s,ent,f,o,v,lo,hi,eff))
            return {"commit":c}
        if op == "read":
            ent, valid, cut = t("entity"), integer(q["valid_at"]), self.cut(q["cut"])
            fs = q["fields"]
            need(isinstance(fs,list) and fs and all(token(f) for f in fs) and len(fs)==len(set(fs)), "invalid fields")
            cells = {}
            for f in fs:
                row = self.lookup(LEAF+"WHERE f.s=? AND f.entity=? AND f.field=? AND f.eff<=? AND f.c<=? ORDER BY f.eff DESC,f.c DESC LIMIT 1",
                                  (s,ent,f,valid,cut),"requested field evidence unavailable")
                cells[f] = self.leaf(row)
            return {"cells":cells,"cut":cut,"valid_at":valid,"scope":q["scope"],"reducer":"leaf-step/v1"}
        if op == "origin":
            row = self.lookup(LEAF+"WHERE f.s=? AND f.entity=? AND f.field=? AND f.c=?",
                     (s,t("entity"),t("field"),integer(q["commit"])), "field evidence mismatch or unavailable")
            leaf = self.leaf(row)
            check_claims(q, leaf, "occ revision start end source_digest value_b64")
            return leaf
        if op == "capture":
            p, bound, r, cut, b = t("packet"),t("boundary"),t("recipient"),self.cut(q["cut"]),dec(q["body_b64"])
            need(bound in ("model_request","owner_output"), "unknown capture boundary")
            b = local_presentation_bytes(b)
            c = self.seq(op)
            self.db.execute("INSERT INTO pkt VALUES (?,?,?,?,?,?,?,?)",(s,p,bound,r,cut,b,sha(b),c))
            return {"commit":c,"digest":sha(b)}
        if op in ("packet","send","ack","status"):
            p = t("packet")
            row = self.lookup("SELECT * FROM pkt WHERE s=? AND p=?",(s,p),"unknown scoped packet")
            r, dg = row["recipient"], row["digest"]
            need(sha(row["b"]) == dg, "packet digest mismatch")
            if op == "packet":
                check_claims(q, {"boundary":row["boundary"],"recipient":r,"digest":dg}, "boundary recipient digest")
                return {"packet":p,"scope":q["scope"],"body_b64":enc(row["b"]),"digest":dg,
                        "cut":row["snap"],"commit":row["c"],"boundary":row["boundary"],
                        "recipient":r,"codec":"opaque-bytes/v1"}
            if op == "status" and "attempt" not in q:
                exists = self.db.execute("SELECT 1 FROM attempt WHERE s=? AND p=? LIMIT 1",(s,p)).fetchone()
                need(not exists, "name an attempt: capture alone does not describe its delivery")
                return {"status":"captured_only","human_read":None,"basis":"capture_only"}
            a = t("attempt")
            if op == "send":
                c = self.seq(op)
                self.db.execute("INSERT INTO attempt VALUES (?,?,?,?)",(s,a,p,c))
                return {"commit":c, "status":"sent_unconfirmed","human_read":None}
            attempt = self.lookup("SELECT c FROM attempt WHERE s=? AND a=? AND p=?",(s,a,p),"unknown correlated attempt")
            if op == "ack":
                need(t("recipient") == r and t("digest") == dg, "ack correlation mismatch")
                key = self.keys.get((st,r))
                need(key is not None, "untrusted receiver")
                expected = hmac.new(key,ack_bytes(q["scope"],p,a,r,dg),"sha256").hexdigest()
                mac = t("mac")
                need(len(mac)==64 and mac.isascii() and hmac.compare_digest(mac,expected), "invalid receiver mac")
                c = self.seq(op)
                self.db.execute("INSERT INTO ack VALUES (?,?,?,?)",(s,a,c,mac))
                return {"commit":c,"status":"delivery_confirmed","human_read":None}
            ack = self.db.execute("SELECT c FROM ack WHERE s=? AND a=?",(s,a)).fetchone()
            return {"status":"delivery_confirmed" if ack else "sent_unconfirmed","human_read":None,
                    "sent_commit":attempt["c"],"ack_commit":ack[0] if ack else None,
                    "recipient":r,"digest":dg}
        raise Reject("unknown operation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db")
    parser.add_argument("--trust-json",metavar="FILE")
    args=parser.parse_args()
    trust=[]
    if args.trust_json:
        with open(args.trust_json,encoding="utf-8") as src:
            trust=json.load(src)
    store=Store(args.db,trust)
    try:
        for line in sys.stdin:
            try:
                result = store.apply(json.loads(line))
                reply = {"ok":True,"result":result}
            except (ValueError,TypeError,KeyError,sqlite3.Error) as ex:
                reply = {"ok":False,"error":str(ex)}
            print(wire(reply),flush=True)
    finally:
        store.db.close()


if __name__ == "__main__":
    main()
