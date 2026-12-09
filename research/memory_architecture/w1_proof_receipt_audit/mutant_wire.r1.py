"""Seeded protocol mutant: mistakenly trims retained literal payload on read (not capture)."""
import base64,json,subprocess,sys
p=subprocess.Popen(sys.argv[1:],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
try:
 for line in sys.stdin:
    q=json.loads(line); p.stdin.write(line);p.stdin.flush();r=json.loads(p.stdout.readline())
    if q.get('op')=='packet' and r.get('ok'):
        data=r['result']; raw=base64.b64decode(data['body_b64']);data['body_b64']=base64.b64encode(raw.strip()).decode()
    print(json.dumps(r),flush=True)
finally:p.stdin.close();p.wait(timeout=5)
