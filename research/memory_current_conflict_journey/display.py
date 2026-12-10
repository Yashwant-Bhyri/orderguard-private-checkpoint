"""Offline, host-side research display. Quote data is never a winner or permission."""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
import sys

from orderguard_memory import current_evidence as current
from orderguard_memory.evidence_comparison import EnrolledExport, read_closed_export, read_host_file
from orderguard_memory.evidence_bundle import ClaimRequest, read_evidence_bundle
from orderguard_memory.historical_conflict import inspect_historical_conflict

def canonical(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()

def h(b):
    return hashlib.sha256(b).hexdigest()

def view(status, **fields):
    return dict(status=status, candidate_spans=fields.pop("candidate_spans", []),
                winner=None,authorizes_action=False,operative_evidence=False,
                answer_current_at_display_time=False, **fields)

class Incomplete(Exception): pass

def check(ok):
    if not ok: raise Incomplete()

def sample(en, static):
    # Typed host publication is not echoed by the stock current failure. Acquire
    # its independent pin from stock's enrolled host path and compare it to the
    # separately enrolled immutable export. Do not trust fields from quotations.
    front=en.sample_writer()
    raw=read_host_file(en.manifest,current.MAX_METADATA)
    pub=en.read_publication()
    check(read_host_file(en.manifest,current.MAX_METADATA)==raw)
    check(pub.frontier==front and pub.export==static.path and pub.pin==static.pin and pub.pin.scope==en.scope)
    return front,pub,h(raw)

def prepare(env,key,t):
    en=current.Enrollment.from_environment(env)
    static=EnrolledExport.from_environment(env)
    check(en is not None and static is not None)
    front,pub,pub_hash=sample(en,static)
    operative=en.read(key,t)
    check(operative["status"]=="AMBIGUOUS_EVIDENCE" and operative["evidence"] is None and not operative["authorizes_action"])
    check((operative["scope"],operative["stream"])==(en.scope,en.stream))
    check(operative["sampled_writer_frontier"]=={"sequence":front.seq,"head_sha256":front.head})
    raw=read_closed_export(static.path)
    # Bind ambiguity AND the two candidate spans to the same immutable bytes.
    # This is extra, deliberately bounded research verification, not something
    # callers can infer from two MCP envelopes.
    bundle=read_evidence_bundle(raw,pub.pin,(ClaimRequest(key),),valid_at=t,known_cut=front.seq,required_catalog_through=front.seq)
    check(bundle["status"]=="AMBIGUOUS_EVIDENCE" and bundle["proofs"]==[] and not bundle["preview_evidence_ready"])
    historical=inspect_historical_conflict(raw,pub.pin,claim_key=key,valid_at=t,known_cut=front.seq)
    check(historical["status"]=="HISTORICAL_CONFLICT_INSPECTED" and len(historical["candidate_spans"])==2)
    check(historical["winner"] is None and not historical["currentness_established"] and not historical["operative_evidence"]
          and not historical["authorizes_action"])
    check((historical["claim_key"],historical["scope"],historical["valid_at"],historical["known_cut"],
           historical["catalog_sha256"],historical["snapshot_sha256"])==
          (key,en.scope,t,front.seq,pub.pin.catalog_sha256,pub.pin.snapshot_sha256))
    check(sample(en,static)==(front,pub,pub_hash))
    witness=dict(scope=en.scope,stream=en.stream,claim_key=key,effective_tick=t,known_sequence=front.seq,
                 writer_head_sha256=front.head,publication_sha256=pub_hash,**{"catalog_id":pub.pin.catalog_id,
                 "catalog_sha256":pub.pin.catalog_sha256,"snapshot_sha256":pub.pin.snapshot_sha256})
    return witness, historical["candidate_spans"]

def run(env,key,t,barrier=None):
    try:
        staged=prepare(env,key,t)
    except (Incomplete,OSError,TypeError,ValueError,KeyError):
        return view("INCOMPLETE")
    if barrier is not None:
        barrier(h(canonical(staged)))
    try:
        # Re-check the stock current reader AND independently pinned closed bytes
        # without falling forward to another pair if anything has changed.
        final=prepare(env,key,t)
    except (Incomplete,OSError,TypeError,ValueError,KeyError):
        return view("FINAL_BINDING_UNAVAILABLE")
    if staged!=final:
        return view("FINAL_BINDING_UNAVAILABLE")
    return view("PAIRED_DIAGNOSTIC_AT_SAMPLED_FRONTIER",basis=final[0],candidate_spans=final[1])

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--claim-key",required=True);p.add_argument("--valid-at",required=True,type=int)
    p.add_argument("--ready-fd",type=int)
    a=p.parse_args()
    def barrier(token):
        os.write(a.ready_fd,canonical({"ready_sha256":token})+b"\n")
        if sys.stdin.buffer.readline()!=b"DISPLAY\n": raise RuntimeError("presentation barrier not released")
    print(canonical(run(os.environ,a.claim_key,a.valid_at,barrier if a.ready_fd is not None else None)).decode())
if __name__=="__main__": main()
