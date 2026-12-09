"""Public compiler-only paired baseline. Never open scores or the source index here."""
import argparse, hashlib, json, pathlib, subprocess, sys, tempfile

def h(b): return hashlib.sha256(b).hexdigest()
def canon(p): return json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--world',type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[2]/'long_world_dev')
    ap.add_argument('--cases',nargs=2,default=['c259c72e1e6c01','96d9a16a997400'])
    a=ap.parse_args(); rows=[]; tiers={}; src=a.world/'compile.py'
    with tempfile.TemporaryDirectory() as tmp:
        for tier in ('full','lexical'):
            cores=[]; arms=[]
            for case in a.cases:
                dest=pathlib.Path(tmp)/case/tier
                p=subprocess.run([sys.executable,'-B',str(src),str(a.world/'frozen_r2'),case,'--tier',tier,'--k','12','--export-dir',str(dest)],capture_output=True,check=True)
                b=(dest/'packet.json').read_bytes()
                if p.stdout!=b: raise ValueError('stdout vs export')
                d=json.loads(b);stats=json.loads(p.stderr)
                if h(b)!=stats['packet_sha256'] or d.pop('case_id')!=case:raise ValueError('bad packet identity')
                docs=d['records']; ids=[]
                for doc in docs:
                    f=(dest/doc['relative_path']).resolve()
                    if dest.resolve() not in f.parents:raise ValueError('out of bounds source path')
                    source=f.read_bytes()
                    if (source!=doc['text'].encode() or h(source)!=doc['sha256'] or doc['byte_span']!=[0,len(source)]
                        or doc['recorded_at']>d['known_by'] or doc['book']!=d['book']):raise ValueError('source integrity/time/scope')
                    ids.append(doc['id'])
                if len(set(ids))!=len(ids):raise ValueError('nonunique id')
                # Model comparisons must not use the opaque test identifier to synthesize a label.
                stats['keyless_payload_sha256']=h(canon(d));rows.append(stats);cores.append(d);arms.append({v['id']:v for v in docs})
            x,y=arms; common=set(x)&set(y)
            if any(cores[0][k]!=cores[1][k] for k in ('book','question','known_by','decision_at')):raise ValueError('unmatched request')
            tiers[tier]={'byte_identical_after_case_key_removed':canon(cores[0])==canon(cores[1]),
                'relative_id_order_same':list(x)==list(y),'common_ids':len(common),'ids_only_in_one_arm':len(set(x)^set(y)),
                'changed_source_digests':sum(x[k]['sha256']!=y[k]['sha256'] for k in common)}
    print(json.dumps({'r2_compiler_sha256':h(src.read_bytes()),'request_controls_match':True,'outputs':rows,'comparison':tiers,'model_calls':0},indent=2,sort_keys=True))
if __name__=='__main__':main()
