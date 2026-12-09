"""Strict finite-source progress receipts for a pinned, fictional, paper-only catalog."""
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent / "fixture"
# Trust input for this experiment: this separate pin, not a digest supplied by the tape.
PIN = "3fc904900fd508547801d8ca42ae732da9119f643f932fbe99ebe53fdcf9ab30"
SOURCE, SCOPE = "paper-operations-export", "book-blue"
CASES = ("full", "short", "hole")
KINDS = {"opened", "requested", "status_note", "confirmed"}
EVENT_KEYS = {"source", "scope", "seq", "source_observed_at", "ticket", "kind", "previous_sha256"}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def parse(raw):
    # The exact newline terminator is part of the commitment. Canonical roundtrip
    # rejects extra keys-by-duplication, ambiguous spelling and partial lines.
    obj = json.loads(raw)
    if json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                  allow_nan=False).encode() + b"\n" != raw:
        raise ValueError("not a canonical complete fixture record")
    return obj

def utc(s):
    d = datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")
    if d.strftime("%Y-%m-%dT%H:%M:%SZ") != s:
        raise ValueError("noncanonical fixture time")
    return d

def check_coverage(manifest_bytes, expected_pin, *, source, clock_id, envelope_scope,
                   cutoff_seq, cutoff_label, observed):
    """Verify an independently enrolled finite envelope stream; no semantic predicate.

    observed yields (sequence_number, exact_envelope_bytes) in physical append order.
    The supplied pin must come from a separately frozen enrollment, never the capture.
    A logical cutoff is not a wall clock. Unrelated envelope bytes can be opaque.
    """
    if type(manifest_bytes) is not bytes or len(manifest_bytes) > 512000:
        raise ValueError("frontier outside fixture bound")
    if type(expected_pin) is not str or sha(manifest_bytes) != expected_pin:
        raise ValueError("wrong frontier pin")
    m = parse(manifest_bytes)
    expected = {"format":"og.source-frontier.envelopes.v1", "source":source,
                "clock_id":clock_id, "envelope_scope":envelope_scope,
                "first_seq":1, "through_seq":cutoff_seq, "cutoff_label":cutoff_label}
    if (type(cutoff_seq) is not int or not 1 <= cutoff_seq <= 4096
            or any(type(s) is not str or not s for s in (source,clock_id,envelope_scope,cutoff_label))
            or type(m) is not dict or set(m) != set(expected)|{"rows"}
            or type(m["first_seq"]) is not int or type(m["through_seq"]) is not int
            or any(m[k]!=v for k,v in expected.items())):
        raise ValueError("wrong frontier schema, enrollment, clock, or cutoff")
    if type(m["rows"]) is not list or len(m["rows"]) != cutoff_seq:
        raise ValueError("frontier omits a commitment")
    commits = {}
    for i, row in enumerate(m["rows"],1):
        if (type(row) is not dict or set(row)!={"seq","sha256"}
                or type(row["seq"]) is not int or row["seq"]!=i
                or type(row["sha256"]) is not str
                or re.fullmatch(r"[a-f0-9]{64}",row["sha256"]) is None):
            raise ValueError("invalid or noncontiguous frontier commitments")
        commits[i]=row["sha256"]
    evidence, seen, last = [], set(), 0
    for n, raw in observed:
        if type(n) is not int or n <= last or n not in commits:
            raise ValueError("duplicate, rewind, or beyond declared frontier")
        if type(raw) is not bytes or len(raw)>65536 or sha(raw)!=commits[n]:
            raise ValueError("observed envelope disagrees with enrolled commitment")
        evidence.append({"seq":n,"sha256":commits[n],"byte_count":len(raw)})
        seen.add(n)
        last=n
    missing = [n for n in commits if n not in seen]
    return {"source":source, "clock_id":clock_id,"envelope_scope":envelope_scope,
            "cutoff_seq":cutoff_seq,"cutoff_label":cutoff_label,"frontier_manifest_sha256":expected_pin,
            "coverage":"UNKNOWN_MISSING_SEQUENCE" if missing else "COMPLETE_FOR_PINNED_CUT",
            "missing_sequences":missing,"highest_contiguous_seq":missing[0]-1 if missing else cutoff_seq,
            "highest_present_seq":last or None, "observed_evidence":evidence}

def receipt(manifest_bytes, tape, ticket="A", kind="confirmed", *, source=SOURCE, scope=SCOPE):
    if (source, scope) != (SOURCE,SCOPE):
        raise ValueError("not the requested source and scope")
    if ticket not in ("A", "B") or kind not in KINDS:
        raise ValueError("unsupported typed fixture predicate")
    if len(tape) > 32768:
        raise ValueError("not a bounded fixture export")
    raw_rows = [(parse(raw),raw) for raw in tape.splitlines(keepends=True)]
    end, cutoff = 7, "2040-01-02T09:07:00Z"
    base = check_coverage(manifest_bytes,PIN,source=source,clock_id="per_book_source_seq",
                          envelope_scope=scope,cutoff_seq=end,cutoff_label=cutoff,
                          observed=((row["seq"],raw) for row,raw in raw_rows))
    hashes = {x["seq"]:x["sha256"] for x in parse(manifest_bytes)["rows"]}
    evidence, matches, seen = [], [], {}
    offset, last_time = 0, None
    for row,raw in raw_rows:
        n = row["seq"]
        if (set(row) != EVENT_KEYS or row["source"] != source or row["scope"] != scope
                or row["previous_sha256"] != hashes.get(n-1)):
            raise ValueError("broken source/scope/lineage")
        t = utc(row["source_observed_at"])
        if t > utc(cutoff) or last_time is not None and t < last_time:
            raise ValueError("observation outside source-cut chronology")
        byte_end = offset + len(raw)
        proof = {"seq": n, "sha256": hashes[n], "byte_range": [offset, byte_end],
                 "source_observed_at": row["source_observed_at"]}
        evidence.append(proof)
        if row["ticket"] == ticket and row["kind"] == kind:
            matches.append(n)
        seen[n], last_time, offset = row, t, byte_end
    missing, contiguous = base["missing_sequences"], base["highest_contiguous_seq"]
    return {
        "format":"og.closed-source.progress-receipt.v1",
        "source":source, "scope":scope,
        "query":{"ticket":ticket,"exact_update_kind":kind},
        "closed_source_cut":{"clock_id":base["clock_id"],"from_seq_inclusive":1,"through_seq_inclusive":end,
                             "source_cutoff_utc":cutoff,"frontier_manifest_sha256":PIN},
        "local_capture":{"sha256":sha(tape),"byte_count":len(tape),"rows_observed":len(seen),
                         "highest_contiguous_seq":contiguous,"highest_present_seq":base["highest_present_seq"],
                         "contiguous_through_source_time":seen[contiguous]["source_observed_at"]
                                  if contiguous else None,
                         "ingestion_wall_time":None},
        "coverage":base["coverage"],
        "missing_sequences":missing, "observed_matching_sequences":matches,
        "finding":"MATCH_OBSERVED" if matches else
                  "UNKNOWN" if missing else "NO_MATCH_IN_THIS_SOURCE_THROUGH_CUT",
        "observed_evidence":evidence,
        "boundary":"Fictional closed export only; no authentication, authority, venue, economic effect, or global completeness."
    }

def advance(manifest_bytes, existing, appended, **query):
    """Return new bytes and receipt; never alter/repair an earlier snapshot."""
    receipt(manifest_bytes, existing, **query)
    new = existing + appended
    return new, receipt(manifest_bytes, new, **query)

def load(case):
    return (BASE/"frontier.json").read_bytes(), (BASE/(case+".jsonl")).read_bytes()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--case", choices=CASES+("all",), default="all")
    p.add_argument("--ticket", choices=("A","B"), default="A")
    p.add_argument("--kind", choices=sorted(KINDS), default="confirmed")
    a = p.parse_args()
    if a.case == "all":
        for name in CASES:
            r = receipt(*load(name), ticket=a.ticket, kind=a.kind)
            s = r["local_capture"]
            print("%s: %s, prefix=%s, highest=%s, missing=%s" % (
                name, r["finding"],s["highest_contiguous_seq"],s["highest_present_seq"],r["missing_sequences"]))
    else:
        print(json.dumps(receipt(*load(a.case),ticket=a.ticket,kind=a.kind),indent=2))

if __name__ == "__main__":
    main()
