"""Verify our oracle on the enrolled, immutable PUBLIC dev/operator captures, separately from the CLI under test."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
D=Path(__file__).resolve().parents[2]/'lead'
def get(rel,pin):
    raw=(D/rel).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('source changed')
    return json.loads(raw)
def timeval(value):return datetime.fromtimestamp(value/1000,timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def check():
    a=get('paper_correction_shadow_handback_v1/shadow-before.json','e9b9095f17f839c8cc3ad869c9787bb2825296eb5490f4b94177c0b4b68fc57a')
    b=get('paper_correction_shadow_handback_v1/shadow-later.json','53fdf190a0dac30e6f58d64e258d7a47dc2095012d908d209c13b3b6be305a93')
    m=get('stitched_order_handback_v1/unknown_view.json','f3d5514adfafd7b253e935ec87a320f3d324486268d24794f46baae0416a3b1a')
    n=get('stitched_order_handback_v1/held_view.json','5ea54b1380cb9cf1dacaa1d2ebf40ecb0339ca502aec5e50b579401da18ad6ae')
    assert a['original_at_cut']==b['original_at_cut'] and a['original_at_cut']['original_units']==16
    assert timeval(a['review_cut']['asKnownAtMs'])=='2031-03-04T12:00:02Z' and a['replacement_at_cut'] is None and a['status']=='no_proposal_in_selected_shadow_cut'
    assert timeval(b['review_cut']['asKnownAtMs'])=='2031-03-04T12:00:04Z' and b['replacement_at_cut']['proposed_units']==15 and b['replacement_at_cut']['kind']=='proposed_absolute_replacement_not_booked'
    assert m['caller_intent']==n['caller_intent'] and m['local_receiver'] is None and n['local_receiver']['status_at_cut']=='held'
    assert m['venue_outcome'] is n['venue_outcome'] is None
    return {'ash':{'earlier':{'utc':timeval(a['review_cut']['asKnownAtMs']),'proposal':None,'selected_inbox_empty':True},'later':{'utc':timeval(b['review_cut']['asKnownAtMs']),'absolute_proposed_units':15,'unchanged_native_units':16}},'maple':{'earlier_local':None,'later_local':'held','venue':None},'scope':'two distinct synthetic public development campaigns; facts from pinned handback shape'}
if __name__=='__main__':print(json.dumps(check(),indent=2,sort_keys=True))
