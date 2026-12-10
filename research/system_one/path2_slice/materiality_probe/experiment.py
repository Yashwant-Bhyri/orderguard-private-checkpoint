"""Python 3.11+; local development diagnostic, no provider/model downloads."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, Request, HTTPRedirectHandler
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import correction_review_delta as delta
MODEL="qwen3:4b"
MODEL_PIN="359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7"
RULE="Compare two admitted versions of a fictional instruction for evaluating the completeness of a handoff. Does the substantive success criterion change, stay the same, or is the successor inconclusive about it? A source revision need not represent a change of criterion. Report only the displayed criterion, not what a person intended or did. Answer revised, same, or unclear."
VARIANTS={'N34':'Each unresolved item still needs a source link; display its URL or use a hyperlink label, whichever is easier to read.',
          'N53':'Could a warmer handoff help the next reviewer? The desk will discuss how to describe handoff completeness.'}
EXPECTED={'N18':'revised','N34':'same','N53':'unclear','N86':'unavailable'}
OPTIONS=['revised','same','unclear']
SETTINGS={'temperature':0,'seed':51,'num_predict':64,'num_ctx':2048,'num_thread':2}
SCHEMA={'type':'object','properties':{'meaning':{'type':'string','enum':OPTIONS}},'required':['meaning'],'additionalProperties':False}
def digest(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def input_view(case):
    if case in ('N18','N86'):
        result=subprocess.check_output([sys.executable,'-B',str(HERE.parent/'correction_review_delta.py'),'--view','delta','--candidate','correction' if case=='N18' else 'missing'])
        return 'stock_cli',json.loads(result)
    f=delta._load()
    row=f['candidates']['correction']; quote=VARIANTS[case]; prefix='Fictional alternative · '
    row['text']=prefix+quote; row['source_sha256']=hashlib.sha256(row['text'].encode()).hexdigest()
    row['literal_span']={'start_byte':len(prefix.encode()),'end_byte':len(row['text'].encode()),'quote':quote}
    f['reviews']['target']['expected_successor']['source_sha256']=row['source_sha256']
    return 'new_development_variant',delta.view(f,'target','delta','correction')
def presentation(case):
    src, v=input_view(case)
    if v['status']=='unavailable': return src,v,None
    if v['status']!='scoped_recheck_required' or v['grants_authority'] or v['new_effect']: raise ValueError('unexpected contract')
    dd=v['dependency_delta']
    packet={k:dd[k]['literal_span']['quote'] for k in ('previous','successor')}
    return src,v,[{'role':'system','content':RULE},{'role':'user','content':json.dumps(packet,ensure_ascii=False)}]
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
client=build_opener(ProxyHandler({}),NoRedirect())
def api(path,data=None):
    req=Request('http://127.0.0.1:11434'+path,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'})
    with client.open(req,timeout=120) as f: return json.load(f)
def run():
    if not any(x['name']==MODEL and x['digest']==MODEL_PIN for x in api('/api/tags')['models']): raise ValueError('pinned local model missing')
    result={'model':MODEL,'pin':MODEL_PIN,'settings':SETTINGS,'schema_sha256':digest(SCHEMA),'rows':[]}
    for case in EXPECTED:
        src,v,m=presentation(case)
        if m:
            r=api('/api/chat',{'model':MODEL,'stream':False,'think':False,'format':SCHEMA,'options':SETTINGS,'messages':m,'keep_alive':'1m'})
            if not r.get('done') or r.get('model')!=MODEL: raise ValueError('incomplete model response')
            try: value=json.loads(r['message']['content'])
            except ValueError: value=None
            answer=value['meaning'] if isinstance(value,dict) and set(value)=={'meaning'} and value['meaning'] in OPTIONS else 'invalid'
        else: answer='unavailable'
        result['rows'].append({'id':case,'source':src,'view_sha256':digest(v),'messages_sha256':digest(m) if m else None,'answer':answer})
    return result
def score(r):
    if (r['model'],r['pin'],r['settings'],r['schema_sha256'])!=(MODEL,MODEL_PIN,SETTINGS,digest(SCHEMA)): raise ValueError('settings mismatch')
    if len(r['rows'])!=len(EXPECTED) or {row['id'] for row in r['rows']}!=set(EXPECTED): raise ValueError('invalid cohort')
    out=[]
    for row in r['rows']:
        case=row['id'];src,v,m=presentation(case);a=row['answer']
        if src!=row['source'] or digest(v)!=row['view_sha256'] or row['messages_sha256']!=(digest(m) if m else None) or a not in (OPTIONS+['invalid'] if m else ['unavailable']):
            raise ValueError('observation mismatch')
        out.append({'id':case,'mechanical':v['status'],'naive':'revised' if m else 'unavailable','observed':a,'reference':EXPECTED[case],'model_called':m is not None})
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);sp=p.add_subparsers(dest='op',required=True)
    sp.add_parser('run-local');sp.add_parser('score').add_argument('record',type=Path);args=p.parse_args()
    print(json.dumps(run() if args.op=='run-local' else score(json.loads(args.record.read_text())),indent=2))
