"""An information-loss proof, NOT a v1 harness or signature test. No receiver calls."""
import hashlib,json
from verify import F,rows
from receipt_control import encode

def witness():
    tape=rows(F/'regranted.tape.jsonl')
    projection=lambda rich:[{k:v for k,v in e.items() if k!='_verified_receiver_sequence'} for e in rich]
    worlds={}
    for label,late_seq in [('old_delivery',41),('post_terminal_contradiction',43)]:
        rich=[e.copy() for e in tape]
        # Model an already authenticated receiver sequence for the thought experiment; signatures
        # are neither generated nor verified here. Original fill summary is 40; canceled is 42.
        for i,num in [(9,40),(11,40),(19,42),(20,42),(21,late_seq)]:
            rich[i-1]['_verified_receiver_sequence']=num
        byte_stream=encode(projection(rich))
        assert byte_stream==encode(tape)
        worlds[label]=dict(late_report_receiver_seq=late_seq,terminal_receiver_seq=42,
                          v0_sha256=hashlib.sha256(byte_stream).hexdigest(),
                          proposed_v1_disposition='ignore older transport observation; do not mutate ledger'
                            if late_seq<42 else 'hold for reconciliation; do not mutate ledger')
    assert worlds['old_delivery']['v0_sha256']==worlds['post_terminal_contradiction']['v0_sha256']
    return dict(status='demonstrated_v0_input_collision_not_a_v1_implementation',worlds=worlds)
if __name__=='__main__':print(json.dumps(witness(),indent=2,sort_keys=True))
