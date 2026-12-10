"""Bound one complete research consumer message, not just its embedded evidence."""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

PRODUCER = Path(__file__).resolve().parents[1] / 'long_coverage' / 'compile_review.py'
# Reference packets for this particular three-case experiment, not an enrollment service.
PINS = {
    'case-014':'e1d80ccbbdb9023368b74588fd1f9c8c411ae9489332fbf68251d13671343c11',
    'case-027':'162d76e5270883f3d96def6e0143188b8c71c0e7058b6d406a53e444595a35be',
    'case-051':'090f68ef41d213124e76df7c9b637d9dd44627b65d850fc1535b75b000c5103b',
}
OPTIONAL_LATE_PIN='63360f607f681630510ea989a7d38e1a825c8ac9d3b6cfb8bcedc40b946425f3'
# Synthetic host metadata: exercise translation, escaping, and a multi-component envelope.
HEADER = 'Revue «pièces» · 資料\nEvidence only; preserve "unknown".'
def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',',':'), allow_nan=False).encode('utf-8')

def strict_pairs(pairs):
    obj=dict(pairs)
    if len(obj)!=len(pairs): raise ValueError('duplicate key')
    return obj

def request(case, producer_stdout):
    parsed=json.loads(producer_stdout,object_pairs_hook=strict_pairs)
    if not (isinstance(parsed,dict) and parsed.get('status')=='complete_for_declared_sources'
            and parsed.get('grants_authority') is False and parsed.get('new_effect') is False):
        raise ValueError('no complete reference')
    packet=parsed.get('packet')
    if not isinstance(packet,dict) or packet.get('case_id')!=case: raise ValueError('wrong case')
    inner=canonical(packet)
    pin=hashlib.sha256(inner).hexdigest()
    allowed={PINS[case]} | ({OPTIONAL_LATE_PIN} if case=='case-027' else set())
    if pin not in allowed or parsed.get('packet_sha256')!=pin:
        raise ValueError('unverified reference packet')
    outer={'format':'fictional-local-review-v1','parts':[
        {'type':'host_note','text':HEADER},
        {'type':'read_only_evidence','media_type':'application/json','text':inner.decode('utf-8')}]}
    return inner,canonical(outer)

def read(case, packet_budget=None):
    cmd=[sys.executable,'-B',str(PRODUCER),'--case',case]
    if packet_budget is not None: cmd.extend(['--budget-bytes',str(packet_budget)])
    p=subprocess.run(cmd,stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE,check=False,timeout=10)
    if p.returncode or p.stderr: raise ValueError('producer unavailable')
    return p.stdout

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--case',required=True,choices=PINS)
    a.add_argument('--max-declared-wire-bytes',type=int,required=True)
    a.add_argument('--max-packet-bytes',type=int)
    args=a.parse_args()
    if args.max_declared_wire_bytes < 0: return 2
    try: _,wire=request(args.case, read(args.case,args.max_packet_bytes))
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError):
        print('reference unavailable',file=sys.stderr);return 3
    if len(wire)>args.max_declared_wire_bytes:
        print('consumer wire capacity exceeded',file=sys.stderr);return 4
    # Build & check before the first output byte. OS transport interruption is a separate problem.
    sys.stdout.buffer.write(wire)
    return 0
if __name__=='__main__': raise SystemExit(main())
