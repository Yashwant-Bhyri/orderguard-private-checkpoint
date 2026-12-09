"""Independent generated-fixture probe. Uses only the published candidate JSONL API."""
import argparse, base64, hashlib, hmac, json, os, platform, sqlite3, subprocess, sys, tempfile
from pathlib import Path

HOME = Path(__file__).resolve().parent
FIX = HOME / 'FROZEN_CASES.r1.json'
FROZEN = 'dd457930be8c530115a342b56c4407277504c8f18a50d66297abdcb9258fe4f9'
DIGEST = lambda b: hashlib.sha256(b).hexdigest()
def enc(s): return base64.b64encode(s.encode()).decode()
def body(s): return base64.b64decode(s,validate=True)
def canonical(parts): return json.dumps(parts,ensure_ascii=True,separators=(',',':')).encode('ascii')

class Wire:
    def __init__(self, cmd, trace): self.cmd, self.trace = cmd, trace; self.proc = None; self.starts=0
    def start(self):
        if self.proc is not None:
            self.proc.stdin.close(); code=self.proc.wait(timeout=5)
            if code: raise RuntimeError('candidate exit: %d' % code)
        self.proc=subprocess.Popen(self.cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=sys.stderr,text=True,bufsize=1)
        self.starts+=1
    def call(self,op,scope,**kw):
        q={'op':op,'scope':scope,**kw}
        self.proc.stdin.write(json.dumps(q)+'\n');self.proc.stdin.flush()
        line=self.proc.stdout.readline()
        if not line: raise RuntimeError('CLI exited early')
        out=json.loads(line)
        self.trace.append({'session':self.starts,'request':q,'response':out})
        return out
    def close(self):
        if self.proc and self.proc.poll() is None:
            self.proc.stdin.close();self.proc.wait(timeout=5)

def audit(candidate,mutant=False):
    assert DIGEST(FIX.read_bytes())==FROZEN, 'fixture hash changed; stop'
    addendum=HOME/'FROZEN_ADDENDUM.r2.json'
    assert DIGEST(addendum.read_bytes())== (HOME/'PRECOMMIT.r2.sha256').read_text().split()[0]
    source_commits={}
    d=json.loads(FIX.read_text());s=d['scope'];c=d['control_scope'];a=d['original'];b=d['correction'];z=d['duplicate'];p=d['packet'];x=d['entity']
    results=[];trace=[]
    def check(name,test,detail=None):
        results.append({'name':name,'pass':bool(test),**({'detail':detail} if not test else {})})
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'scratch.sqlite'; trust=Path(tmp)/'trust.json'
        trust.write_text(json.dumps([{'scope':t,'recipient':p['recipient'],'key_hex':p['synthetic_shared_key_hex']} for t in [s,c]]))
        cmd=[sys.executable,'-B',str(candidate),str(db),'--trust-json',str(trust)]
        if mutant: cmd=[sys.executable,'-B',str(HOME/'mutant_wire.py'),*cmd]
        w=Wire(cmd,trace)
        try:
            w.start()
            def call(op,sc=s,**kw):
                r=w.call(op,sc,**kw)
                if r.get('ok') is not True:raise RuntimeError(f'{op}: {r}')
                return r['result']
            def src(sc,occ,rev,text):
                event=call('source',sc,occ=occ,revision=rev,published=d['published'],observed=d['observed'],body_b64=enc(text))
                source_commits[(sc['tenant'],sc['book'],sc['role'],occ,rev)] = event['commit']
                return event
            def put(sc,entry,k,occ=None,field=None):
                start,end=entry['expected_spans'][k]
                return call('put',sc,entity=x,field=field or k,occ=occ or entry['occ'],revision=entry['revision'],start=start,end=end,value_b64=enc(entry[k]),effective=d['effective'])['commit']
            def read(sc,cut,fields=None):return call('read',sc,entity=x,fields=fields or ['amount','due'],valid_at=d['query_valid_at'],cut=cut)
            def prove(sc,cell,expected,k,expected_commit):
                origin=call('origin',sc,entity=x,field=k,commit=expected_commit)
                def shape(o):return (o.get('entity'),o.get('field'),o.get('commit'),o.get('occ'),o.get('revision'),o.get('start'),o.get('end'),o.get('source_digest'),body(o.get('value_b64','')))
                exp=(x,k,expected_commit,expected['occ'],expected['revision'],*expected['expected_spans'][k],expected['sha256'],expected[k].encode())
                want_source=source_commits[(sc['tenant'],sc['book'],sc['role'],expected['occ'],expected['revision'])]
                return shape(cell)==shape(origin)==exp and cell['source_commit']==origin['source_commit']==want_source
            def packet(sc):return call('packet',sc,packet=p['id'])
            # Both raw sources predate any extraction/cut: equal source clocks, distinct commits.
            sa=src(s,a['occ'],a['revision'],a['text']); sb=src(s,b['occ'],b['revision'],b['text'])
            sd=src(s,z['occ'],z['revision'],a['text']); cs=src(c,a['occ'],a['revision'],a['text'])
            ca=put(s,a,'amount'); cd=put(s,a,'due'); cut1=cd
            world0=read(s,cut1)
            check('two raw inputs already available before old cut',sa['commit']<sb['commit']<ca<=cd and sa['source_digest']==a['sha256'] and sb['source_digest']==b['sha256'])
            for raw_entry in [a,b]:
                raw=call('raw',s,occ=raw_entry['occ'],revision=raw_entry['revision'],cut=cut1)
                check('raw bytes independently recovered at old cut: '+raw_entry['occ'],body(raw['body_b64'])==raw_entry['text'].encode())
            check('same raw bytes distinct source occurrences',sd['source_digest']==sa['source_digest'] and sd['commit']!=sa['commit'])
            check('old amount second exact occurrence',prove(s,world0['cells']['amount'],a,'amount',ca))
            check('old due exact original',prove(s,world0['cells']['due'],a,'due',cd))
            dup=put(s,a,'amount',occ=z['occ'],field='copy_amount')
            copy=read(s,dup,['copy_amount'])['cells']['copy_amount']
            check('physical duplicate has independent identity and exact second span',copy['occ']==z['occ'] and copy['source_commit']==sd['commit'] and [copy['start'],copy['end']]==a['expected_spans']['amount'])
            cc1=put(c,a,'amount');cc2=put(c,a,'due')
            check('parallel book can produce positive independent result',prove(c,read(c,cc2)['cells']['amount'],a,'amount',cc1) and cs['commit']!=sa['commit'])
            # transport in fixture denotes a report-bound capture; published enum: owner_output.
            for sc,oldcut in ((s,cut1),(c,cc2)):
                pkt=call('capture',sc,packet=p['id'],boundary='owner_output',recipient=p['recipient'],cut=oldcut,body_b64=enc(p['literal']))
                check('frozen packet bytes at capture '+sc['book'],pkt['digest']==p['sha256'])
                for att in (p['attempt'],p['unconfirmed_attempt']):call('send',sc,packet=p['id'],attempt=att)
            cut2=put(s,b,'due')
            def sign(sc,att):
                return hmac.new(bytes.fromhex(p['synthetic_shared_key_hex']),canonical(['og-ack-v1',sc['tenant'],sc['book'],sc['role'],p['id'],att,p['recipient'],p['sha256']]),hashlib.sha256).hexdigest()
            def send_ack(sc,att,mac):
                return w.call('ack',sc,packet=p['id'],attempt=att,recipient=p['recipient'],digest=p['sha256'],mac=mac)
            def status(sc,att):return call('status',sc,packet=p['id'],attempt=att)
            def is_state(sc,att,state):
                r=status(sc,att)
                return r['status']==state and 'human_read' in r and r['human_read'] is None
            check('own missing ACK is unconfirmed',is_state(s,p['attempt'],'sent_unconfirmed'))
            check('authentic foreign ACK cannot satisfy primary binding',not send_ack(s,p['attempt'],sign(c,p['attempt']))['ok'] and is_state(s,p['attempt'],'sent_unconfirmed'))
            check('authentic sibling-attempt ACK cannot satisfy original binding',not send_ack(s,p['attempt'],sign(s,p['unconfirmed_attempt']))['ok'] and is_state(s,p['attempt'],'sent_unconfirmed'))
            check('foreign book actual positive leaves primary pending',send_ack(c,p['attempt'],sign(c,p['attempt']))['ok'] and is_state(c,p['attempt'],'delivery_confirmed') and is_state(s,p['attempt'],'sent_unconfirmed'))
            check('matching authenticated original ACK accepted',send_ack(s,p['attempt'],sign(s,p['attempt']))['ok'] and is_state(s,p['attempt'],'delivery_confirmed'))
            w.start()
            pre=read(s,cut1); post=read(s,cut2); independent=read(c,cut2)
            check('old cut replicated after late filing/restart',pre==world0 and pre['cut']==cut1 and pre['valid_at']==d['query_valid_at'] and pre['scope']==s)
            check('restatement retains original amount provenance',prove(s,post['cells']['amount'],a,'amount',ca))
            check('restated due anchored to correction only',prove(s,post['cells']['due'],b,'due',cut2))
            check('no-op control book retains old due and proof',prove(c,independent['cells']['due'],a,'due',cc2) and independent['scope']==c)
            check('foreign-only correction not disclosed for clean book',not w.call('raw',c,occ=b['occ'],revision=b['revision'],cut=cut2)['ok'])
            check('same text and external ID cannot resolve foreign field commit',not w.call('origin',c,entity=x,field='amount',commit=ca)['ok'])
            r=packet(s)
            check('literal historical packet retained byte-for-byte, not regenerated',body(r['body_b64'])==p['literal'].encode() and r['digest']==p['sha256'] and r['cut']==cut1 and r['recipient']==p['recipient'] and r['boundary']=='owner_output' and r['scope']==s)
            check('second same-bytes attempt still unconfirmed across restart',is_state(s,p['unconfirmed_attempt'],'sent_unconfirmed'))
            check('authenticated receipt survives restart without human-read inference',is_state(s,p['attempt'],'delivery_confirmed'))
            check('both independent sent attempts have different send commits',status(s,p['attempt'])['sent_commit']!=status(s,p['unconfirmed_attempt'])['sent_commit'])
        except Exception as ex:
            check('wire or harness preconditions',False,type(ex).__name__+': '+str(ex))
        finally:w.close()
    return {'suite':'W1-EVID-CUT-01/independent.r2','mode':'seeded-wire-mutant' if mutant else 'candidate','addendum_sha256':DIGEST(addendum.read_bytes()),'fixture_sha256':FROZEN,'candidate_sha256':DIGEST(candidate.read_bytes()),'verifier_sha256':DIGEST(Path(__file__).read_bytes()),'python':sys.version,'machine':platform.machine(),'sqlite':sqlite3.sqlite_version,'cli_restarts':w.starts-1,'requests':len(trace),'checks':results,'all_passed':all(r['pass'] for r in results),'trace':trace}

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('candidate',type=Path);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--mutant',action='store_true');args=ap.parse_args()
    out=audit(args.candidate.resolve(),args.mutant);args.output.write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
    fails=[x for x in out['checks'] if not x['pass']];print('checks:',len(out['checks']), 'fails:',fails,'requests:',out['requests'],'restarts:',out['cli_restarts'])
    sys.exit(0 if out['all_passed'] else 1)
