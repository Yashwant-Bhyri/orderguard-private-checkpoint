"""Create only a bounded fictional revision, copy-on-write from the actual safe native Memory fixture."""
import json,hashlib,pathlib,sys,shutil,tempfile
P=pathlib.Path
HERE=P(__file__).resolve().parent; ROOT=HERE.parents[2]; FIX=HERE.parent/'w1_historical_evidence_read'/'fixture'
sys.path.insert(0,str(ROOT/'python'))
from orderguard_memory.store import Memory
sha=lambda b:hashlib.sha256(b).hexdigest()
NEW_ID='covenant-confirmed-notice'; NEW_TIME='2026-03-02T00:01:00Z'; LATER='2026-03-02T00:02:00Z'
def build(out):
    out.mkdir()
    prior=json.loads((FIX/'caller-pin.json').read_bytes())
    assert sha((FIX/'before.sqlite').read_bytes())=='3d287b797985190bb4fea82d6bbf8aa72d606c24b98ea80f928a2345665459df' and sha((FIX/'caller-pin.json').read_bytes())=='82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30'
    db=out/'v2.sqlite';shutil.copyfile(FIX/'before.sqlite',db)
    m=Memory(db)
    try:
        assert m.verify() and m.db.execute('select n,hash from log order by n desc limit 1').fetchone()==(prior['through_n'],prior['through_hash'])
        assert m.get('covenant-notice')['body']=='Covenant confirmation pending.'
        m.add(NEW_ID,NEW_TIME,'notice','Shared paper desk','Revision of covenant-notice','Covenant confirmation received.')
        n,h=m.db.execute('select n,hash from log order by n desc limit 1').fetchone()
        assert n==26 and m.verify() and m.get('covenant-notice')['body']=='Covenant confirmation pending.'
    finally:m.db.close()
    current={'scope':'A','through_n':n,'through_hash':h,'as_of':LATER,'membership':dict(prior['membership'],**{NEW_ID:'A'})}
    (out/'v2-policy.json').write_text(json.dumps(current,indent=2)+'\n')
    return {'policy_sha':sha((out/'v2-policy.json').read_bytes()),'db_sha':sha(db.read_bytes()),'head':h}
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('new_output_directory');args=a.parse_args();print(json.dumps(build(P(args.new_output_directory))))
