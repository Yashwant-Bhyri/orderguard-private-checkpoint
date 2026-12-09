"""Seeded failure: substitute another book's source commit where occurrences look identical."""
import json,subprocess,sys
p=subprocess.Popen(sys.argv[1:],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
# Independent fixture's first source transport commit belongs to amber, not cedar.
try:
 for line in sys.stdin:
    q=json.loads(line);p.stdin.write(line);p.stdin.flush();r=json.loads(p.stdout.readline())
    if q.get('scope',{}).get('book')=='book-cedar' and r.get('ok'):
        if q['op']=='origin':r['result']['source_commit']=1
        if q['op']=='read':
            for o in r['result']['cells'].values():o['source_commit']=1
    print(json.dumps(r),flush=True)
finally:p.stdin.close();p.wait(timeout=5)
