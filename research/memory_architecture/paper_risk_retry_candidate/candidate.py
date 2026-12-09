"""Paper reference only. Fixed-price, long-only, single-instrument books; no I/O except SQLite."""
import json
import sqlite3
from contextlib import contextmanager

class Paper:
    def __init__(self, path):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=5)
        self.db.executescript("""
          CREATE TABLE IF NOT EXISTS books(book TEXT PRIMARY KEY, opening INTEGER NOT NULL,
            cap INTEGER NOT NULL, frozen INTEGER NOT NULL DEFAULT 0);
          CREATE TABLE IF NOT EXISTS decisions(book TEXT, id TEXT, qty INTEGER, mode TEXT,
            parent TEXT, result TEXT, PRIMARY KEY(book,id));
          CREATE TABLE IF NOT EXISTS reservations(book TEXT, id TEXT, qty INTEGER NOT NULL,
            cumulative INTEGER NOT NULL DEFAULT 0, terminal INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(book,id));
          CREATE TABLE IF NOT EXISTS receipts(book TEXT, id TEXT, payload TEXT NOT NULL,PRIMARY KEY(book,id));
        """)

    @contextmanager
    def txn(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def book(self, name, opening=700, cap=1000):
        if type(opening) is not int or type(cap) is not int or not 0 <= opening <= cap:
            raise ValueError("invalid paper limits")
        self.db.execute("INSERT INTO books(book,opening,cap) VALUES(?,?,?)",(name,opening,cap))

    def snapshot(self,b):
        # Single SQLite read snapshot includes all active and terminal reservations.
        row=self.db.execute("""SELECT opening+coalesce(sum(cumulative),0),
            coalesce(sum(CASE WHEN terminal=0 THEN qty-cumulative ELSE 0 END),0)
            FROM books LEFT JOIN reservations USING(book) WHERE book=? GROUP BY book""",(b,)).fetchone()
        if row is None:
            raise KeyError(b)
        return (*row,sum(row)*10_000)

    def freeze(self,b):
        self.db.execute("UPDATE books SET frozen=1 WHERE book=?",(b,))

    def attempt(self,b,i,q,mode='ordinary',parent=None):
        if type(q) is not int or q<=0 or mode not in {'ordinary','review_wait','reserve_wait'}:
            raise ValueError("bad request")
        with self.txn():
            row=self.db.execute("SELECT qty, mode, parent, result FROM decisions WHERE book=? AND id=?",(b,i)).fetchone()
            if row:
                if (q,mode,parent) != row[:3]:
                    self.freeze(b)
                    return "CONFLICT"
                return "REPLAY_"+row[3]   # historical label only; no new reservation or dispatch
            pos,res,_=self.snapshot(b)
            cap,frozen=self.db.execute("SELECT cap,frozen FROM books WHERE book=?",(b,)).fetchone()
            if parent is not None and self.db.execute("SELECT 1 FROM decisions WHERE book=? AND id=?",(b,parent)).fetchone() is None:
                raise ValueError("no such linked request in this book")
            result=('HOLD' if frozen else 'AWAITING_REVIEW_UNRESERVED' if mode=='review_wait' else
                    'DENY' if pos+res+q>cap else 'RESERVED_AWAITING_RELEASE' if mode=='reserve_wait' else 'ALLOW')
            self.db.execute("INSERT INTO decisions VALUES(?,?,?,?,?,?)",(b,i,q,mode,parent,result))
            if result in {'ALLOW','RESERVED_AWAITING_RELEASE'}:
                self.db.execute("INSERT INTO reservations(book,id,qty) VALUES(?,?,?)",(b,i,q))
            return result

    def observe(self,b,i,receipt,kind,cumulative=None,*,fixture_authority=False):
        """Authority here is a synthetic fact supplied by fixture, never a real proof."""
        with self.txn():
            self.snapshot(b)
            if kind in {'CANCEL_REQUEST','DELIVERY_UNKNOWN','INCOMPLETE_SNAPSHOT'}:
                return 'NO_RELEASE'
            if fixture_authority is not True:
                return 'UNVERIFIED'
            payload=json.dumps([i,kind,cumulative],separators=(',',':'))
            old=self.db.execute("SELECT payload FROM receipts WHERE book=? AND id=?",(b,receipt)).fetchone()
            if old:
                if payload==old[0]:
                    return 'DUPLICATE'
                self.freeze(b)
                return 'CONFLICT'
            self.db.execute("INSERT INTO receipts VALUES(?,?,?)",(b,receipt,payload))
            row=self.db.execute("SELECT qty,cumulative,terminal FROM reservations WHERE book=? AND id=?",(b,i)).fetchone()
            if not row:
                self.freeze(b)
                return 'UNKNOWN_ORDER'
            q,f,t=row
            if (t or type(cumulative) is not int or not f<=cumulative<=q or
                kind not in {'PARTIAL','FILLED','CANCELED'} or
                (kind=='FILLED' and cumulative!=q) or (kind=='PARTIAL' and not 0<cumulative<q)):
                self.freeze(b)
                return 'RECONCILE'
            self.db.execute("UPDATE reservations SET cumulative=?,terminal=? WHERE book=? AND id=?",
                            (cumulative,kind!='PARTIAL',b,i))
            return kind
