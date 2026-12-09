"""Instrument one real CLI invocation. Only emit allowlisted synthetic source IDs, not path logs."""
import json,os,runpy,sys
from pathlib import Path
p=Path(sys.argv[1]).resolve()
base=p.parent.parent
wires={'paper_original_effect_handback_v1/direct-original.json':'quill/latest',
 'stitched_order_handback_v1/unknown_view.json':'maple/earlier',
 'stitched_order_handback_v1/held_view.json':'maple/latest',
 'paper_capacity_handback_v1/red.json':'birch/latest',
 'paper_correction_shadow_handback_v1/shadow-before.json':'ash/earlier',
 'paper_correction_shadow_handback_v1/shadow-later.json':'ash/latest'}
paths={os.fspath(base/k):v for k,v in wires.items()}
opened=[];read=[]
def hook(event,args):
    if event=='open' and isinstance(args[0],str) and (v:=paths.get(os.path.abspath(args[0]))):
        opened.append(v)
sys.addaudithook(hook)
orig=Path.read_bytes
def tracked(self):
    b=orig(self)
    if v:=paths.get(os.path.abspath(self)):read.append(v)
    return b
Path.read_bytes=tracked
sys.argv=sys.argv[1:]
try:runpy.run_path(str(p),run_name='__main__')
finally:print('SCOPE_COUNTS '+json.dumps({'open_attempts':opened,'successful_path_reads':read}),file=sys.stderr)
