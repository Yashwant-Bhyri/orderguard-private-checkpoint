"""An independent two-party precommit rendezvous for a disposable paper fixture. No economic logic."""
from __future__ import annotations
import json,os,secrets,time
from pathlib import Path

def put(p:Path,obj):
    # A completed filename is published atomically; partial writes never count as readiness.
    t=p.parent/("."+secrets.token_hex(8))
    try:
        with t.open("x") as f: json.dump(obj,f,separators=(",",":"));f.flush()
        os.link(t,p)
    finally:t.unlink(missing_ok=True)
def get(p):return json.loads(p.read_bytes())
def await_(fn,deadline,why):
    while time.monotonic()<deadline:
        out=fn()
        if out:return out
        time.sleep(.008)
    raise TimeoutError(why)
def setup(root:Path,parties=('red','blue')):
    if len(set(parties))!=2 or any(not p.isalpha() for p in parties):raise ValueError("exactly two named parties")
    root.mkdir(mode=0o700)
    token=secrets.token_hex(16)
    put(root/'enrollment.json',{'parties':list(parties),'epoch':token})
    return token
def arrive_and_wait(root:Path,party,fields,timeout=12):
    """Fixture adapter calls this *after* eligibility but *before* its shared reservation.
    No claim about the economic placement is made solely by an arrival marker.
    """
    e=get(root/'enrollment.json');assert party in e['parties']
    marker={'epoch':e['epoch'],'party':party,'pid':os.getpid(),'fields':fields}
    put(root/('ready-'+party+'.json'),marker)
    stop=time.monotonic()+timeout
    chall=await_(lambda: get(root/'challenge.json') if (root/'challenge.json').is_file() else None,stop,"no paired challenge")
    if chall['epoch']!=e['epoch']:raise ValueError("wrong challenge epoch")
    put(root/('ack-'+party+'.json'),{'party':party,'pid':os.getpid(),'epoch':e['epoch'],'nonce':chall['nonce']})
    release=await_(lambda: get(root/'release.json') if (root/'release.json').is_file() else None,stop,"no paired release")
    if release!=chall:raise ValueError("wrong paired release")
def observe_and_release(root:Path,processes,snapshot,validate_inputs,timeout=8):
    """Processes is party→Popen. Snapshot is a read-only inspector of the actual group's authority.
    Only fresh, independently responsive processes can be released. Accepted results must inspect outcomes separately.
    """
    e=get(root/'enrollment.json');parties=e['parties'];epoch=e['epoch'];stop=time.monotonic()+timeout
    if set(parties)!=set(processes) or len({c.pid for c in processes.values()})!=2:raise ValueError("need distinct OS children")
    def both(stage):
        if any(proc.poll() is not None for proc in processes.values()):raise RuntimeError("process ended before both were released")
        files={p:root/(stage+'-'+p+'.json') for p in parties}
        if not all(f.is_file() for f in files.values()):return None
        rows={p:get(f) for p,f in files.items()}
        for p,r in rows.items():
            if (r.get('pid'),r.get('party'),r.get('epoch'))!=(processes[p].pid,p,epoch):raise ValueError("false source/party/epoch")
        return rows
    ready=await_(lambda:both("ready"),stop,"two independent ready parties did not meet")
    validate_inputs({p:r['fields'] for p,r in ready.items()})
    challenge={'epoch':epoch,'nonce':secrets.token_hex(16)}
    put(root/'challenge.json',challenge)
    ack=await_(lambda:both("ack"),stop,"two independent challenge acknowledgments did not meet")
    if any(a['nonce']!=challenge['nonce'] for a in ack.values()):raise ValueError("stale acknowledgment")
    pre=snapshot();assert all(proc.poll() is None for proc in processes.values())
    put(root/'release.json',challenge)
    return {'parties':list(parties),'distinct_pids':[p.pid for p in processes.values()],
            'both_ready_and_alive_before_release':True,'both_replied_to_post_arrival_challenge':True,
            'observed_while_both_blocked':pre,'protocol_scope':'test-only pre-transaction rendezvous, not transaction overlap or a performance metric'}
