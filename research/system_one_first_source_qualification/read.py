"""Offline research only: select from metadata, then read at most one source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat

METADATA_LIMIT = 16_384
BODY_LIMIT = 8_192
FORMATS = {"ink", "projection"}


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def load(path):
    with path.open("rb") as handle:
        raw = handle.read(METADATA_LIMIT + 1)
    if len(raw) > METADATA_LIMIT:
        raise ValueError("oversize metadata")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,48}", value) is not None


def revision(value):
    return type(value) is int and 1 <= value <= 1_000_000


def valid_row(row):
    return (isinstance(row, dict)
            and row.keys() == {"scene", "revision", "format", "source", "file", "sha256"}
            and token(row["scene"]) and revision(row["revision"])
            and token(row["format"]) and row["format"] in FORMATS
            and token(row["source"]) and isinstance(row["file"], str)
            and re.fullmatch(r"[A-Za-z0-9_-]{1,48}\.txt", row["file"]) is not None
            and isinstance(row["sha256"], str)
            and re.fullmatch("[0-9a-f]{64}", row["sha256"]) is not None)


def withheld(reason):
    return {"status": "withheld", "reason": reason}


def read_body(source_dir, filename):
    # The caller owns the disposable fixture root; catalog rows specify only a basename.
    # No existence precheck: the one selected opener is reached even if the body is missing.
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(source_dir / filename, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("not a regular body")
        with os.fdopen(fd, "rb", closefd=False) as handle:
            return handle.read(BODY_LIMIT + 1)
    finally:
        os.close(fd)


def review(request, catalog, source_dir):
    if not (isinstance(request, dict)
            and request.keys() in ({"scene", "revision", "format", "field"},
                                   {"scene", "revision", "field"})
            and token(request["scene"]) and revision(request["revision"])
            and token(request["field"])):
        return withheld("invalid_input")
    fmt = request.get("format")
    if not token(fmt) or fmt not in FORMATS:
        return withheld("scope_unbound")
    if not (isinstance(catalog, list) and len(catalog) <= 32 and all(map(valid_row, catalog))):
        return withheld("invalid_input")

    targets = [row for row in catalog if (row["scene"], row["revision"], row["format"])
               == (request["scene"], request["revision"], fmt)]
    if len(targets) != 1:
        return withheld("scope_unbound")
    row, = targets
    try:
        body = read_body(source_dir, row["file"])
    except OSError:
        return {"status": "unavailable", "reason": "selected_source_unavailable"}
    if len(body) > BODY_LIMIT or hashlib.sha256(body).hexdigest() != row["sha256"]:
        return withheld("source_integrity_unverified")
    try:
        body.decode("utf-8")
    except UnicodeDecodeError:
        return withheld("source_integrity_unverified")
    if b"\r" in body or b"\x00" in body:
        return withheld("source_integrity_unverified")

    prefix = request["field"].encode("ascii") + b": "
    matches, start = [], 0
    for line in body.split(b"\n"):
        if line.startswith(prefix) and line[len(prefix):].strip():
            matches.append((start, line))
        start += len(line) + 1
    if len(matches) != 1:
        return withheld("required_evidence_missing")
    start, line = matches[0]
    return {"status": "verified", "source": row["source"], "revision": row["revision"],
            "range": [start, start + len(line)], "excerpt": line.decode("utf-8")}


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = review(load(args.request), load(args.catalog), args.sources)
    except (OSError, ValueError, RecursionError):
        result = withheld("invalid_input")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    cli()
