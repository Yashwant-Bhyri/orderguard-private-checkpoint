"""Research CLI: display only canonical, scope-enrolled, host-pinned v1 evidence."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys

SCHEMA = "orderguard.joined-evidence/v1"
MAX_WIRE = 1024 * 1024
MAX_ENROLLMENT = 4 * MAX_WIRE
TOKEN = re.compile(r"[A-Za-z0-9_./:-]{1,128}", re.ASCII)
HEX = re.compile(r"[0-9a-f]{64}", re.ASCII)
SPAN_KEYS = {"key","revision","source_id","source_sha256","start","end","quote","span_sha256"}
REQUEST_KEYS = {"scope","claim_key","valid_at","known_cut","required_keys"}

class Withheld(ValueError):
    """An independently enrolled evidence display cannot be established."""

def need(condition):
    if not condition:
        raise Withheld("evidence not verified")

def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",",":"), ensure_ascii=False, allow_nan=False).encode("utf-8")

def sha(b):
    return hashlib.sha256(b).hexdigest()

def token(v):
    return isinstance(v,str) and TOKEN.fullmatch(v) is not None

def is_digest(v):
    return isinstance(v,str) and HEX.fullmatch(v) is not None

def number(v):
    return type(v) is int and 0 <= v < 2**63

def exact_fields(o, fields):
    return isinstance(o,dict) and set(o)==fields

def pairs(items):
    out=dict(items)
    need(len(items)==len(out))
    return out

def bad_constant(_):
    raise Withheld("non-finite JSON")

def parse(b):
    return json.loads(b.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad_constant)

def request(o):
    need(exact_fields(o,REQUEST_KEYS))
    need(token(o["scope"]) and token(o["claim_key"]) and number(o["known_cut"]) and number(o["valid_at"]))
    keys=o["required_keys"]
    need(isinstance(keys,list) and all(map(token,keys)) and keys==sorted(set(keys)) and o["claim_key"] in keys)
    return keys

def consume(raw, expected_request, expected_sha256, *, source_bytes=None):
    """source_bytes are optional trusted complete originals, keyed by opaque source_id; no file reads."""
    need(isinstance(raw,bytes) and 0<len(raw)<=MAX_WIRE and is_digest(expected_sha256))
    need(hmac.compare_digest(sha(raw), expected_sha256))
    keys=request(expected_request)
    p=parse(raw)
    need(exact_fields(p,{"schema","status","request","spans","authorizes_action"}) and p["schema"]==SCHEMA)
    need(raw==canon(p) and p["authorizes_action"] is False)
    request(p["request"])
    need(canon(p["request"])==canon(expected_request))
    status=p["status"]; spans=p["spans"]
    need(status in ("RESOLVED","UNAVAILABLE","CONTRADICTED") and isinstance(spans,list))
    view = {"schema":"orderguard.system-one-evidence-view/v1","status":status,
            "request":expected_request,"evidence_only":True,"authorizes_action":False}
    if status!="RESOLVED":
        need(not spans)
        return view  # Explicit missing vs conflict; neither exposes proof or advice.
    need(len(keys)==len(spans))
    for k,s in zip(keys,spans):
        need(exact_fields(s,SPAN_KEYS) and s["key"]==k)
        need(token(s["revision"]) and token(s["source_id"]) and is_digest(s["source_sha256"]) and is_digest(s["span_sha256"]))
        lo,hi=s["start"],s["end"]
        need(number(lo) and number(hi) and 0<hi-lo<=4096 and isinstance(s["quote"],str))
        quote=s["quote"].encode("utf-8")
        need(len(quote)==hi-lo and hmac.compare_digest(sha(quote),s["span_sha256"]))
        if source_bytes is not None:
            need(isinstance(source_bytes,dict))
            original=source_bytes.get(s["source_id"])
            need(isinstance(original,bytes) and hmac.compare_digest(sha(original),s["source_sha256"]))
            need(original[lo:hi]==quote and hi<=len(original))
    return {**view,"spans":spans,"packet_sha256":expected_sha256,
            "source_byte_ranges_independently_checked":source_bytes is not None}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enrollment",required=True,type=Path,
                        help="host-controlled local request and pre-established packet SHA-256")
    args=parser.parse_args(argv)
    try:
        # Path supplied by the local operator, never by the producer.
        with args.enrollment.open("rb") as f: enrollment=f.read(MAX_ENROLLMENT+1)
        need(len(enrollment)<=MAX_ENROLLMENT)
        e=parse(enrollment)
        need(isinstance(e,dict) and set(e) in ({"request","packet_sha256"},{"request","packet_sha256","source_text"}))
        sources=None
        if "source_text" in e:
            need(isinstance(e["source_text"],dict) and all(token(k) and isinstance(v,str) for k,v in e["source_text"].items()))
            sources={k:v.encode("utf-8") for k,v in e["source_text"].items()}
        # Do not emit a display on a prefix that only looks like a complete JSON object.
        out=consume(sys.stdin.buffer.read(MAX_WIRE+1),e["request"],e["packet_sha256"],source_bytes=sources)
        result=canon(out)
    except (ValueError,TypeError,KeyError,OSError,RecursionError,OverflowError,AttributeError):
        print("system-one-read: evidence withheld; check host enrollment and complete canonical input", file=sys.stderr)
        return 2
    sys.stdout.buffer.write(result)
    return 0
if __name__=="__main__":
    raise SystemExit(main())
