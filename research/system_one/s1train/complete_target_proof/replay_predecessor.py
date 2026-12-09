"""Explicit historical replay, not an assertion that previous SHA pins describe today's trainer checkout."""
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];LAB=ROOT/"research/system_one_lab"
OLD="01a4aa413d1d8d5f68f90b3a2b2ee536b4331806"
TRAIN_SHA="29f49bc013dd1da33bde28e4d8a31b56f6fe88c38b332b2e43ea328f963443bc"
def run():
    raw=subprocess.check_output(["git","-C",str(ROOT),"cat-file","blob",OLD])
    if hashlib.sha256(raw).hexdigest()!=TRAIN_SHA:raise ValueError("predecessor SHA mismatch")
    sys.path[:0]=[str(LAB/"c15_training_packet_preflight"),str(LAB/"c15_complete_targets")]
    import packet,preflight,admit
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)/"train_lora.py"; tmp.write_bytes(raw)
        # Explicitly select the archived input path in these unmodified historical verifier modules.
        # Do not bypass the historical pin or change a generation file.
        if packet.PINS[packet.TRAIN]!=TRAIN_SHA:raise ValueError("historical pin no longer recorded")
        packet.TRAIN=tmp;packet.PINS[tmp]=TRAIN_SHA
        base=admit.DEFAULT_DIR
        reads={"c15_training_packet_preflight/observed.json":preflight.inspect(base)}
        for n,budget in (("partial",525),("boundary",533),("complete",665)):
            reads["c15_complete_targets/"+n+".json"]=admit.read(admit.PRIOR/packet.FILE,budget,base)
        for rel,out in reads.items():
            if (json.dumps(out,sort_keys=True,indent=2)+"\n").encode()!=(LAB/rel).read_bytes():raise ValueError("historical observation differs: "+rel)
        return {"snapshot_sha256":TRAIN_SHA,"git_blob":OLD,"captures_reproduced_byte_for_byte":list(reads)}
if __name__=="__main__":print(json.dumps(run(),sort_keys=True,indent=2))
