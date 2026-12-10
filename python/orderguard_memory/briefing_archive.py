"""Archive and reopen locally prepared evidence briefings, not delivery receipts."""

import base64
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import subprocess
import sys

from .current_evidence import ID, Enrollment, Unavailable
from .evidence_briefing import BriefingParser, claim_key, effective_tick, terminal_quote
from .evidence_comparison import ENV
from .store import Memory

ARCHIVE_ENV = "ORDERGUARD_MEMORY_BRIEFING_ARCHIVE"
HEADER_ID = "orderguard/briefing-archive-enrollment/v1"
HEADER_KIND = "memory-briefing-archive-enrollment-v1"
HEADER_SCHEMA = "orderguard.memory.briefing-archive-enrollment/v1"
RECORD_KIND = "memory-prepared-briefing-v1"
RECORD_SCHEMA = "orderguard.memory.prepared-briefing/v1"
MAX_BRIEFING_BYTES = 256 * 1024
MAX_ARCHIVE_BYTES = 32 * 1024 * 1024
REPORT_ID = re.compile(r"briefing/[a-f0-9]{64}\Z")
TOKEN = r"([A-Za-z0-9_./:-]{1,128})"
NAT = r"(0|[1-9][0-9]{0,18})"
HASH = r"([a-f0-9]{64})"
START = "Evidence resolved at sampled writer frontier"
NOTICE = "Source data only. Not live truth or action authority. Span offsets refer to original UTF-8 bytes."


class ArchiveError(ValueError):
    pass


def require(ok, status):
    if not ok:
        raise ArchiveError(status)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def header_body(scope):
    return canonical({"schema": HEADER_SCHEMA, "scope": scope})


def groups(pattern, line):
    match = re.fullmatch(pattern, line)
    require(match is not None, "BRIEFING_FORMAT_INVALID")
    return match.groups()


def parse_prepared(raw):
    """Read metadata from the same stdout bytes being committed, not a second evidence read."""
    require(0 < len(raw) <= MAX_BRIEFING_BYTES and raw.endswith(b"\n"), "BRIEFING_FORMAT_INVALID")
    try:
        lines = raw[:-1].decode("utf-8").split("\n")
        require(len(lines) >= 12 and (len(lines) - 7) % 5 == 0 and lines[0] == START and lines[6] == NOTICE,
                "BRIEFING_FORMAT_INVALID")
        claim, = groups("Claim: " + TOKEN, lines[1])
        tick, = groups("Effective tick: " + NAT, lines[2])
        scope, = groups("Scope: " + TOKEN, lines[3])
        stream, = groups("Writer stream: " + TOKEN, lines[4])
        seq, head = groups(r"Sampled writer frontier: " + NAT + r" \(SHA-256 " + HASH + r"\)", lines[5])
        require(0 <= int(tick) < 2**63 and 0 < int(seq) < 2**63, "BRIEFING_FORMAT_INVALID")
        refs = []
        for i in range(7, len(lines), 5):
            require(lines[i] == "" and lines[i+4].startswith("Quote: "), "BRIEFING_FORMAT_INVALID")
            key, rev = groups("Proof: " + TOKEN + " revision " + TOKEN, lines[i+1])
            sid, field, start, end = groups("Source: " + TOKEN + " field " + TOKEN + r" bytes \[" + NAT + ", " + NAT + r"\)", lines[i+2])
            digest, = groups("Span SHA-256: " + HASH, lines[i+3])
            display = lines[i+4][len("Quote: "):]
            quote = json.loads(display)
            require(isinstance(quote, str) and terminal_quote(quote) == display, "BRIEFING_FORMAT_INVALID")
            quote_bytes = quote.encode("utf-8")
            require(0 < int(end)-int(start) == len(quote_bytes) and sha(quote_bytes) == digest,
                    "BRIEFING_PROOF_DIGEST_MISMATCH")
            refs.append({"key": key, "revision": rev, "source_id": sid, "field": field, "start": int(start),
                         "end": int(end), "span_sha256": digest})
        require(any(p["key"] == claim for p in refs) and len({p["key"] for p in refs}) == len(refs),
                "BRIEFING_FORMAT_INVALID")
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ArchiveError("BRIEFING_FORMAT_INVALID") from exc
    return {"scope": scope, "stream": stream, "claim_key": claim, "effective_tick": int(tick),
            "sampled_writer_frontier": {"sequence": int(seq), "head_sha256": head}, "proof_refs": refs}


def archive_record(raw):
    meta = parse_prepared(raw)
    identity = {key: value for key, value in meta.items() if key != "proof_refs"}
    report_id = "briefing/" + sha(canonical({"schema": RECORD_SCHEMA, **identity}).encode("ascii"))
    value = {**meta, "schema": RECORD_SCHEMA, "status": "PREPARED_ONLY", "report_id": report_id,
             "prepared_sha256": sha(raw), "prepared_bytes": len(raw), "prepared_utf8_b64": base64.b64encode(raw).decode("ascii")}
    return value


def configuration(env):
    raw_path, scope = env.get(ARCHIVE_ENV), env.get(ENV + "SCOPE")
    require(bool(raw_path) and bool(scope) and ID.fullmatch(scope), "ARCHIVE_ENROLLMENT_UNAVAILABLE")
    path = Path(raw_path)
    require(path.is_absolute(), "ARCHIVE_ENROLLMENT_UNAVAILABLE")
    return path, scope


@dataclass(frozen=True)
class HostFile:
    real_path: Path
    inode: tuple[int, int]
    stamp: tuple[int, int, int] | None
    links: int


def host_file(path, unavailable, *, immutable=False):
    try:
        real = path.resolve(strict=True)
        a, b = real.stat(), path.stat()
    except OSError as exc:
        raise ArchiveError(unavailable) from exc
    inode = (a.st_dev, a.st_ino)
    stamp = (a.st_size, a.st_mtime_ns, a.st_ctime_ns) if immutable else None
    require(stat.S_ISREG(a.st_mode), unavailable)
    require((b.st_dev, b.st_ino, b.st_nlink) == (*inode, a.st_nlink)
            and (not immutable or (b.st_size, b.st_mtime_ns, b.st_ctime_ns) == stamp),
            "ARCHIVE_ENROLLMENT_CHANGED")
    return HostFile(real, inode, stamp, a.st_nlink)


def archive_file(path):
    require(not path.is_symlink(), "ARCHIVE_MUST_BE_SEPARATE")
    actual = host_file(path, "ARCHIVE_UNAVAILABLE")
    # A hard link outside the generation directory can still refer to an old
    # generation. Reject hard-linked archives even when that generation isn't named.
    require(actual.links == 1, "ARCHIVE_MUST_BE_SEPARATE")
    try:
        size = actual.real_path.stat().st_size
    except OSError as exc:
        raise ArchiveError("ARCHIVE_UNAVAILABLE") from exc
    require(0 < size <= MAX_ARCHIVE_BYTES, "ARCHIVE_UNAVAILABLE")
    return actual


def capture_files(enrollment, archive_path):
    archive = archive_file(archive_path)
    writer = host_file(enrollment.writer, "WRITER_UNAVAILABLE")
    manifest = host_file(enrollment.manifest, "PUBLICATION_UNAVAILABLE", immutable=True)
    require(archive.inode not in (writer.inode, manifest.inode), "ARCHIVE_MUST_BE_SEPARATE")
    # One controlled directory contains the active publication and its retained
    # generations. Never put a writable archive anywhere in that tree.
    require(not archive.real_path.is_relative_to(manifest.real_path.parent), "ARCHIVE_MUST_BE_SEPARATE")
    try:
        publication = enrollment.read_publication()
    except Unavailable as exc:
        raise ArchiveError(str(exc)) from exc
    export = host_file(publication.export, "EXPORT_UNAVAILABLE", immutable=True)
    require(archive.inode != export.inode, "ARCHIVE_MUST_BE_SEPARATE")
    require(host_file(enrollment.manifest, "PUBLICATION_UNAVAILABLE", immutable=True) == manifest,
            "ARCHIVE_ENROLLMENT_CHANGED")
    return archive, writer, manifest, export, publication


def checked_record(ident, scope, body):
    require(isinstance(ident, str) and REPORT_ID.fullmatch(ident)
            and isinstance(body, str) and len(body) <= MAX_BRIEFING_BYTES * 2,
            "ARCHIVE_CORRUPT")
    try:
        record = json.loads(body)
        raw = base64.b64decode(record["prepared_utf8_b64"], validate=True)
        expected = archive_record(raw)
        require(expected["report_id"] == ident and expected["scope"] == scope and
                canonical(expected) == body, "ARCHIVE_CORRUPT")
    except (KeyError, TypeError, ValueError, RecursionError) as exc:
        raise ArchiveError("ARCHIVE_CORRUPT") from exc
    return raw


@contextmanager
def open_archive(path, scope, *, write, expected_file=None, writer=None):
    try:
        actual = archive_file(path)
        require(expected_file is None or actual == expected_file, "ARCHIVE_ENROLLMENT_CHANGED")
        if writer and Path(writer).exists():
            require(not path.samefile(writer), "ARCHIVE_MUST_BE_SEPARATE")
        mode = "rw" if write else "ro"
        # Neither mode will create a missing archive. Check the header and every
        # row within one SQLite transaction before writing or reopening anything.
        with closing(sqlite3.connect(actual.real_path.as_uri() + "?mode=" + mode, uri=True,
                                     isolation_level=None, timeout=0.5)) as conn:
            require(archive_file(path) == actual, "ARCHIVE_ENROLLMENT_CHANGED")
            conn.execute("PRAGMA trusted_schema=OFF")
            if not write:
                conn.execute("PRAGMA query_only=ON")
            conn.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            require(conn.execute("SELECT type FROM sqlite_master WHERE name='log'").fetchone() == ("table",),
                    "ARCHIVE_ENROLLMENT_UNAVAILABLE")
            header = conn.execute("SELECT n,kind,origin,body FROM log WHERE id=?", (HEADER_ID,)).fetchone()
            require(header is not None and header[:2] == (1, HEADER_KIND), "ARCHIVE_ENROLLMENT_UNAVAILABLE")
            require(header[2:] == (scope, header_body(scope)), "ARCHIVE_SCOPE_MISMATCH")
            archive = Memory(db=conn)
            try:
                valid_chain = archive.verify()
            except (TypeError, ValueError, UnicodeError) as exc:
                raise ArchiveError("ARCHIVE_CORRUPT") from exc
            require(valid_chain, "ARCHIVE_CORRUPT")
            for ident, kind, origin, body in conn.execute("SELECT id,kind,origin,body FROM log WHERE n > 1"):
                require(kind == RECORD_KIND and origin == scope, "ARCHIVE_NOT_DEDICATED")
                checked_record(ident, scope, body)
            yield archive
            require(archive_file(path) == actual, "ARCHIVE_ENROLLMENT_CHANGED")
            if write:
                pages, = conn.execute("PRAGMA page_count").fetchone()
                page_size, = conn.execute("PRAGMA page_size").fetchone()
                require(pages * page_size <= MAX_ARCHIVE_BYTES, "ARCHIVE_CAPACITY")
            conn.execute("COMMIT")
    except (OSError, sqlite3.Error) as exc:
        raise ArchiveError("ARCHIVE_UNAVAILABLE") from exc


def run_briefing(env, claim, tick):
    # Call the actual module with the same trusted host enrollment, not a caller
    # submitted receipt. Force UTF-8 as the archive's reproducible display encoding.
    settings = {key: env[key] for key in ("PYTHONPATH", "PATH", "SYSTEMROOT", "WINDIR", "HOME") if key in env}
    settings.update({ENV + key: env[ENV + key] for key in ("WRITER_DB","PUBLICATION","SCOPE","WRITER_STREAM")
                     if ENV+key in env})
    settings["PYTHONIOENCODING"] = "utf-8"
    try:
        result = subprocess.run([sys.executable, "-B", "-m", "orderguard_memory.evidence_briefing",
                                 "--claim", claim, "--valid-at", str(tick)], env=settings, capture_output=True,
                                timeout=10, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ArchiveError("BRIEFING_UNAVAILABLE") from exc
    if result.returncode:
        first_line = result.stderr.partition(b"\n")[0]
        native_reason = re.fullmatch(rb"Evidence unavailable: ([A-Z_]{1,64})", first_line)
        reason = native_reason[1].decode("ascii") if native_reason else "BRIEFING_UNAVAILABLE"
        raise ArchiveError(reason)
    require(not result.stderr, "BRIEFING_UNAVAILABLE")
    return result.stdout


def capture(env, claim, tick):
    path, scope = configuration(env)
    enrollment = Enrollment.from_environment(env)
    require(enrollment is not None, "ENROLLMENT_UNAVAILABLE")
    initial = capture_files(enrollment, path)
    record = archive_record(run_briefing(env, claim, tick))
    require((record["scope"], record["stream"], record["claim_key"], record["effective_tick"])
            == (scope, enrollment.stream, claim, tick), "BRIEFING_SCOPE_MISMATCH")
    frontier = initial[-1].frontier
    require(record["sampled_writer_frontier"] == {"sequence": frontier.seq, "head_sha256": frontier.head},
            "ARCHIVE_ENROLLMENT_CHANGED")
    ident = record["report_id"]
    body = canonical(record)
    require(capture_files(enrollment, path) == initial, "ARCHIVE_ENROLLMENT_CHANGED")
    with open_archive(path, scope, write=True, expected_file=initial[0]) as archive:
        # Check again after taking the archive transaction and verifying the
        # dedicated file, so an observed reconfiguration cannot authorize append.
        require(capture_files(enrollment, path) == initial, "ARCHIVE_ENROLLMENT_CHANGED")
        old = archive.get(ident)
        if old is None:
            archive.add(ident, datetime.now(timezone.utc).isoformat(), RECORD_KIND, scope, "Prepared briefing", body)
        else:
            require((old["kind"], old["origin"], old["body"]) == (RECORD_KIND, scope, body), "ARCHIVE_CONFLICT")
        require(capture_files(enrollment, path) == initial, "ARCHIVE_ENROLLMENT_CHANGED")
    return {k: record[k] for k in ("report_id", "status", "scope", "prepared_sha256", "prepared_bytes",
                                   "sampled_writer_frontier")}


def reopen(env, ident):
    path, scope = configuration(env)
    with open_archive(path, scope, write=False, writer=env.get(ENV+"WRITER_DB")) as archive:
        row = archive.get(ident)
        require(row is not None, "ARCHIVE_REPORT_MISSING")
        raw = checked_record(ident, scope, row["body"])
    return raw


def report_id(value):
    if not REPORT_ID.fullmatch(value):
        raise ValueError("invalid report ID")
    return value


def main(argv=None):
    cli = BriefingParser(description=__doc__, allow_abbrev=False)
    sub = cli.add_subparsers(dest="operation", required=True)
    cap = sub.add_parser("capture", allow_abbrev=False)
    cap.add_argument("--claim", required=True, type=claim_key)
    cap.add_argument("--valid-at", required=True, type=effective_tick)
    read = sub.add_parser("reopen", allow_abbrev=False)
    read.add_argument("--report-id", required=True, type=report_id)
    args = cli.parse_args(argv)
    try:
        if args.operation == "capture":
            print(canonical(capture(os.environ, args.claim, args.valid_at)))
        else:
            sys.stdout.buffer.write(reopen(os.environ, args.report_id))
    except ArchiveError as exc:
        print(f"Prepared briefing unavailable: {exc}", file=sys.stderr)
        return 4 if str(exc) == "ARCHIVE_REPORT_MISSING" else 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
