"""Small offline SQLite retention comparison. Run directly with Python 3 and FTS5."""
import hashlib
import json
import platform
import shutil
import sqlite3
import statistics
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path

HERE = Path(__file__).resolve().parent
QUOTE = "réserve €17"
TRIALS = 5
CHAPTERS = 12
NOISE_PER_CHAPTER = 80


def wire(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def make_tape(path):
    rows = []
    cuts = {}

    def append(book, chapter, kind, key, body):
        seq = len(rows) + 1
        rows.append([seq, book, chapter, kind, key, body])
        return seq

    for chapter in range(1, CHAPTERS + 1):
        if chapter == 1:
            original = f"archiveprobe | cafe\u0301\r\n{QUOTE} (estimate); {QUOTE} (confirmed)  \r\n"
            source = append("A", chapter, "source", "reserve", original)
            append("B", chapter, "source", "reserve", original)
            start = original.encode().rindex(QUOTE.encode())
            link = {"book": "A", "source": source, "sha256": digest(original.encode()),
                    "span": [start, start + len(QUOTE.encode())]}
            append("A", chapter, "opened", "month-end", "Send the reconciliation.")
            append("B", chapter, "opened", "month-end", "Send the reconciliation for B.")
            append("A", chapter, "opened", "review", "Review last month.")
        if chapter == 2:
            append("B", chapter, "closed", "month-end", "Fixture delivery B.")
        if chapter == 8:
            append("A", chapter, "source", "reserve", "archiveprobe | corrected reserve €23")
        if chapter == 9:
            append("A", chapter, "closed", "review", "Fixture delivery A.")
        if chapter == 10:
            append("A", chapter, "chat", "month-end", "The reconciliation was sent.")
        if chapter in (6, 12):
            append("A", chapter, "report", "reserve-note", wire(link).decode())
        for item in range(NOISE_PER_CHAPTER):
            book = ("A", "B")[item % 2]
            words = " ".join("token" + hashlib.sha256(f"{chapter}/{item}/{i}".encode()).hexdigest()[:3]
                             for i in range(18))
            marker = "archiveprobe " if item == 0 else ""
            append(book, chapter, "note", f"memo-{item}", f"{marker}synthetic field note {chapter}/{item} {words}")
        cuts[chapter] = len(rows)
    path.write_bytes(b"".join(wire(row) + b"\n" for row in rows))
    return cuts


def prefix(path, cut):
    with path.open("rb") as stream:
        for i, line in enumerate(stream, 1):
            if i > cut:
                break
            yield json.loads(line)


def replay(path, cut):
    """Full chronological reducer over original tape. Independent of database queries."""
    duties, sources, hits = {}, {}, []
    report = latest = None
    for seq, book, _, kind, key, body in prefix(path, cut):
        if book != "A":
            continue
        if "archiveprobe" in body.split():
            hits.append(seq)
        if kind == "source":
            sources[seq] = body.encode()
            if key == "reserve":
                latest = seq
        elif kind == "opened":
            duties[key] = body
        elif kind == "closed":
            del duties[key]
        elif kind == "report":
            report = (seq, json.loads(body))
    seq, link = report
    raw = sources[link["source"]]
    start, end = link["span"]
    require(link["book"] == "A" and digest(raw) == link["sha256"], "oracle citation")
    return {"revision": latest, "open": sorted(duties.items()), "report": seq,
            "citation": [link["source"], start, end, raw[start:end].decode()],
            "hits": hits}


EXTERNAL_FTS = "CREATE VIRTUAL TABLE search USING fts5(body, content='events', content_rowid='seq')"


def connect(path):
    db = sqlite3.connect(path)
    db.execute("PRAGMA temp_store=MEMORY")
    return db


def create(db, layout):
    if layout == "split":
        db.execute("CREATE TABLE events(seq INTEGER PRIMARY KEY, book TEXT, chapter INTEGER, kind TEXT, subject TEXT, body TEXT)")
        db.execute(EXTERNAL_FTS)
        db.execute("CREATE VIEW tape AS SELECT * FROM events")
    else:
        db.execute("CREATE VIRTUAL TABLE search USING fts5(body, book UNINDEXED, chapter UNINDEXED, kind UNINDEXED, subject UNINDEXED)")
        db.execute("CREATE VIEW tape AS SELECT rowid AS seq, book, chapter, kind, subject, body FROM search")


def append(db, layout, rows):
    with db:
        if layout == "split":
            db.executemany("INSERT INTO events VALUES(?,?,?,?,?,?)", rows)
            db.executemany("INSERT INTO search(rowid,body) VALUES(?,?)", [(r[0], r[5]) for r in rows])
        else:
            db.executemany("INSERT INTO search(rowid,book,chapter,kind,subject,body) VALUES(?,?,?,?,?,?)", rows)


def read_state(db, cut):
    def latest(kind, key):
        return db.execute("SELECT seq,body FROM tape WHERE book='A' AND seq<=? AND kind=? AND subject=? ORDER BY seq DESC LIMIT 1",
                          (cut, kind, key)).fetchone()

    revision = latest("source", "reserve")
    report = latest("report", "reserve-note")
    citation = None
    if report:
        link = json.loads(report[1])
        source = db.execute("SELECT body FROM tape WHERE seq=? AND seq<=? AND book='A' AND kind='source'",
                            (link["source"], cut)).fetchone()
        if source and link["book"] == "A" and digest(source[0].encode()) == link["sha256"]:
            start, end = link["span"]
            raw = source[0].encode()
            if 0 <= start < end <= len(raw):
                citation = [link["source"], start, end, raw[start:end].decode()]
    duties = db.execute("""WITH transitions AS (
        SELECT subject,kind,body,ROW_NUMBER() OVER(PARTITION BY subject ORDER BY seq DESC) AS n
        FROM tape WHERE book='A' AND kind IN ('opened','closed') AND seq<=?
        ) SELECT subject,body FROM transitions WHERE n=1 AND kind='opened' ORDER BY subject""", (cut,)).fetchall()
    return {"revision": revision[0] if revision else None, "open": duties,
            "report": report[0] if report else None, "citation": citation}


def search(db, cut):
    return [r[0] for r in db.execute("""SELECT s.rowid FROM search AS s JOIN tape AS t ON t.seq=s.rowid
        WHERE search MATCH 'archiveprobe' AND t.book='A' AND s.rowid<=? ORDER BY s.rowid""", (cut,))]


def row_hash(db):
    h = hashlib.sha256()
    for row in db.execute("SELECT * FROM tape ORDER BY seq"):
        h.update(wire(row) + b"\n")
    return h.hexdigest()


def ms(start):
    return round((time.perf_counter_ns() - start) / 1e6, 3)


def check_reopened(path, expected, tape_sha, indexed):
    with closing(connect(path)) as db:
        require(row_hash(db) == tape_sha, "byte replay diverged")
        for cut, oracle in expected.items():
            require(read_state(db, cut) == {k: v for k, v in oracle.items() if k != "hits"},
                    f"duty or citation diverged at {cut}")
            if indexed:
                require(search(db, cut) == oracle["hits"], f"lookup diverged at {cut}")
            else:
                require(not db.execute("SELECT 1 FROM sqlite_master WHERE name='search'").fetchone(), "index still present")


def footprint(path):
    for suffix in ("-journal", "-wal", "-shm"):
        require(not Path(str(path) + suffix).exists(), "unaccounted live sidecar")
    return path.stat().st_size


def trial(path, layout, rows, cuts, expected, tape_sha):
    timings = {}
    sizes = {}
    old = cuts[6]
    with closing(connect(path)) as db:
        started = time.perf_counter_ns()
        create(db, layout)
        append(db, layout, rows[:old])
        timings["build_old_ms"] = ms(started)
        observed_old = read_state(db, old)
        require(observed_old == {k: v for k, v in expected[old].items() if k != "hits"}, "live prefix state")
        require(search(db, old) == expected[old]["hits"], "live prefix search")
        started = time.perf_counter_ns()
        append(db, layout, rows[old:])
        timings["append_ms"] = ms(started)
    sizes["loaded"] = footprint(path)
    check_reopened(path, expected, tape_sha, True)
    with closing(connect(path)) as db:
        started = time.perf_counter_ns()
        with db:
            db.execute("INSERT INTO search(search) VALUES('optimize')")
        db.execute("VACUUM")
        timings["pack_ms"] = ms(started)
    sizes["packed"] = footprint(path)
    check_reopened(path, expected, tape_sha, True)

    if layout == "split":
        with closing(connect(path)) as db:
            started = time.perf_counter_ns()
            db.execute("DROP TABLE search")
            db.execute("VACUUM")
            timings["drop_and_pack_ms"] = ms(started)
        sizes["source_only"] = footprint(path)
        check_reopened(path, expected, tape_sha, False)
        with closing(connect(path)) as db:
            started = time.perf_counter_ns()
            db.execute(EXTERNAL_FTS)
            with db:
                db.execute("INSERT INTO search(search) VALUES('rebuild')")
            db.execute("VACUUM")
            timings["rebuild_and_pack_ms"] = ms(started)
        sizes["rebuilt"] = footprint(path)
        check_reopened(path, expected, tape_sha, True)
    else:
        pruned = path.with_name("pruned.sqlite")
        shutil.copyfile(path, pruned)
        with closing(connect(pruned)) as db:
            with db:
                db.execute("DELETE FROM search WHERE chapter < 9")
                db.execute("INSERT INTO search(search) VALUES('optimize')")
            db.execute("VACUUM")
        sizes["lossy_control"] = footprint(pruned)
        with closing(connect(pruned)) as db:
            after = read_state(db, cuts[12])
            require(after["report"] == expected[cuts[12]]["report"] and after["citation"] is None, "pruning citation control")
            require("month-end" not in dict(after["open"]) and "month-end" in dict(expected[cuts[12]]["open"]),
                    "pruning duty control")
            require(row_hash(db) != tape_sha, "pruned copy still matches tape")
        pruned.unlink()
    return {"times_ms": timings, "bytes": sizes}


def main():
    with tempfile.TemporaryDirectory(dir=HERE, prefix=".trial-") as tmp:
        root = Path(tmp)
        tape = root / "tape.jsonl"
        cuts = make_tape(tape)
        rows = list(prefix(tape, cuts[12]))
        tape_sha = digest(tape.read_bytes())
        expected = {}
        replay_ms = []
        for cut in (cuts[6], cuts[12]):
            started = time.perf_counter_ns()
            expected[cut] = replay(tape, cut)
            replay_ms.append(ms(started))
        early, late = expected.values()
        require(early["revision"] != late["revision"] and early["citation"] == late["citation"], "revision control")
        require(early["citation"][-1] == QUOTE and early["citation"][1] == 50, "second occurrence")
        require(list(dict(early["open"])) == ["month-end", "review"] and list(dict(late["open"])) == ["month-end"], "open/closed controls")
        history = {"split": [], "all_fts": []}
        for n in range(TRIALS):
            for layout in (("split", "all_fts") if n % 2 == 0 else ("all_fts", "split")):
                path = root / (layout + ".sqlite")
                history[layout].append(trial(path, layout, rows, cuts, expected, tape_sha))
                path.unlink()
        median = {}
        for layout, samples in history.items():
            median[layout] = {m: statistics.median(s["times_ms"][m] for s in samples) for m in samples[0]["times_ms"]}
        print(json.dumps({"python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version,
                          "host": [platform.system(), platform.machine()], "chapter_count": CHAPTERS,
                          "tape_sha256": tape_sha, "tape_bytes": tape.stat().st_size,
                          "oracles_by_commit": expected, "oracle_replay_ms": replay_ms, "trials": history,
                          "median_ms": median}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
