"""One read-only operation on a retained recovery wire, never make or submit an order."""
import argparse,json,sys
from pathlib import Path
from binding import HERE,Pins,checked_file,decode,unknown,verify
PRODUCER=HERE.parent/'paper_same_receiver_v1'
def check(wire,pins,inputs):
    return verify(wire,caller_db=inputs/'caller.sqlite',enrollment_file=inputs/'caller-enrollment.json',
        native_db=inputs/'receiver.sqlite',scope_file=inputs/'read-scope.json',pins=pins)
def read(wire_path,inputs,pins_path):
    try:
        raw=sys.stdin.buffer.read(65537) if str(wire_path)=="-" else checked_file(wire_path,65536)
        if not 0<len(raw)<=65536:return unknown("invalid_input_size")
        wire=decode(raw);pin=Pins(**decode(checked_file(pins_path,16384)))
        return check(wire,pin,inputs)
    except (ValueError,KeyError,TypeError,OSError):return unknown('requested_read_or_enrollment_unavailable')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('wire',nargs='?',type=Path,default=PRODUCER/'readbacks/held.json')
    p.add_argument('--inputs',type=Path,default=PRODUCER/'inputs',help='trusted closed offline paper evidence, not supplied by the narrative')
    p.add_argument('--pins',type=Path,default=HERE/'reference-pins.json',help='operator-held expected case and closed cut; not from the candidate wire')
    a=p.parse_args()
    print(json.dumps(read(a.wire,a.inputs,a.pins),indent=2))
