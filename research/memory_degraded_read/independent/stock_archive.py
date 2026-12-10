"""Quiescent #56faa84 stock archive controls while independent read experiment is present."""
import tempfile,sys,subprocess as sp,json
from pathlib import Path
from check import Case, SCOPES, NAMES, Enrollment, Intake, routes, moved,sha,state,ok
from research.memory_archive_restore.cli import ACK,RECEIPT
def run():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t);live=root/'live';live.mkdir();c=Case(live)
        n=NAMES[1];sc=SCOPES[1];owner='publisher-'+n
        with Intake(c.b,Enrollment(sc,owner)) as wr:
            b=wr.read_current(3,('review',),optional_limit=0,archive=True)
        ack=root/'ack.json';ack.write_bytes(routes.raw_json({'schema':ACK,'producer':owner,**b['cut'],'receipt_sha256':b['receipt_sha256']}))
        def call(action,args,rc):
            before=state(live)
            p=sp.run([sys.executable,'-B','-m','research.memory_archive_restore.cli',action,'--ack',str(ack),'--ack-sha256',sha(ack),*args],capture_output=True,timeout=15)
            ok(p.returncode==rc,(action,p));ok(state(live)==before)
            return json.loads(p.stdout)
        ex=root/'export';fresh=root/'new-export'
        base=call('export',[*c.args(n),'--destination',str(ex)],0);ok(base['status']=='EXPORTED')
        faults=[]
        for copy in (False,True):
            with moved(c.a,copy):
                neg=call('export',[*c.args(n),'--destination',str(fresh)],2);ok(not fresh.exists())
                dest=root/('archive-open-'+str(copy))
                resp=call('open',['--archive',str(ex),'--manifest-sha256',base['manifest_sha256'],'--image-sha256',base['image_sha256'],'--destination',str(dest)],0)
                ok(resp['status']=='ARCHIVE_OPENED' and (dest/RECEIPT).read_bytes()==routes.raw_json(b))
                faults.append({'A':'replaced' if copy else 'missing','live_sibling_export':neg['status'],'prior_archived_bytes_exact':True})
        re=call('export',[*c.args(n),'--destination',str(fresh)],0);ok(re['status']=='EXPORTED')
        print(json.dumps({'stock_export_baseline_restored':True,'old_archive_remained_historical':True,'faults':faults},sort_keys=True))
if __name__=='__main__':run()
