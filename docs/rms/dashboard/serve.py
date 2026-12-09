#!/usr/bin/env python3
"""Read-only loopback reporting console. Python 3.9+, standard library only."""
import argparse
import json
import re
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
# Paths are constants, not values supplied in an HTTP request.
REPO_DOC = {
    'build-plan': ('Master build plan', 'Program', 'docs/rms/MASTER_BUILD_PLAN.md'),
    'memory-certification': ('Memory certification', 'Memory', 'docs/rms/01_MEMORY_CERTIFICATION.md'),
    'first-work': ('First work packages', 'Program', 'docs/rms/02_FIRST_WORK_PACKAGES.md'),
    'founder-brief': ('Founder operating brief', 'Program', 'docs/rms/03_FOUNDER_OPERATING_BRIEF.md'),
    'founder-checkpoints': ('Founder checkpoints', 'Program', 'docs/rms/04_FOUNDER_CHECKPOINTS.md'),
    'handbook-index': ('Engineering handbook', 'Handbook', 'docs/rms/handbook/README.md'),
    'handbook-guide': ('Builder and operator hand guide', 'Handbook', 'docs/rms/handbook/00_HAND_GUIDE.md'),
    'handbook-observability': ('Observability, evaluations, benchmarks', 'Handbook', 'docs/rms/handbook/01_OBSERVABILITY_EVAL_BENCH.md'),
    'handbook-alignment': ('Safety and alignment', 'Handbook', 'docs/rms/handbook/02_SAFETY_ALIGNMENT.md'),
    'handbook-prior-art': ('Scale architecture and prior art', 'Handbook', 'docs/rms/handbook/03_SCALE_PRIOR_ART.md'),
    'handbook-log': ('Decision and risk log', 'Handbook', 'docs/rms/handbook/04_DECISION_LOG.md'),
    'ready-queue': ('Next ready queue', 'Program', 'docs/rms/05_NEXT_READY_QUEUE.md'),
    'memory-orchestrator': ('Memory coordinator', 'Memory', 'docs/rms/memory_cell/00_ORCHESTRATOR.md'),
    'memory-research': ('Research findings', 'Memory', 'docs/rms/memory_cell/01_RESEARCH.md'),
    'memory-principles': ('First principles', 'Memory', 'docs/rms/memory_cell/02_FIRST_PRINCIPLES.md'),
    'memory-architecture': ('Architecture alternatives', 'Memory', 'docs/rms/memory_cell/03_ARCHITECTURE.md'),
    'risk-orchestrator': ('Order risk coordinator', 'Order risk', 'docs/rms/order_risk_cell/00_ORCHESTRATOR.md'),
    'risk-gate': ('Order risk test gate', 'Order risk', 'docs/rms/order_risk_cell/01_TEST_GATE.md'),
    'runtime-checkpoint': ('Codex runtime checkpoint', 'Memory', 'research/memory_architecture/w1_runtime_preflight/STATUS.md'),
}
STATIC = {'/':'index.html', '/index.html':'index.html', '/app.js':'app.js', '/styles.css':'styles.css'}
STATUS_KEYS = ('updated_at', 'headline', 'founder_ask', 'next_checkpoint')
REPORT_KEYS = ('at','lane','agent','kind','title','summary')
# Don't surface incidental keys, even in an allowlisted document. Never read raw agent transcripts.
TOKEN = re.compile(r'(?:sk-[A-Za-z0-9_\-]{16,}|gh[pousr]_[A-Za-z0-9_]{16,}|github_pat_[A-Za-z0-9_]{16,}|AKIA[A-Z0-9]{16}|xox[bpar]-[A-Za-z0-9-]{12,}|Bearer\s+[A-Za-z0-9._~+/=-]{12,}|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----[\s\S]*?(?:-----END (?:[A-Z ]+ )?PRIVATE KEY-----|\Z))',re.I)
ASSIGN = re.compile(r'(?im)(^\s*["\']?(?:[A-Za-z0-9_]*API_KEY|ACCESS_TOKEN|REFRESH_TOKEN|CLIENT_SECRET|PASSWORD)["\']?\s*[:=]\s*).+$')
def redact(value):
    return ASSIGN.sub(r'\1[redacted]',TOKEN.sub('[redacted]', value))
def fields(obj, keys):
    return {k:redact(obj[k][:12000]) if isinstance(obj.get(k),str) else '' for k in keys}
def approved_file(root, rel):
    target = root / rel
    # Do not follow a replaced file or directory symlink.
    if target.resolve() != target or not target.is_file():
        raise FileNotFoundError()
    return target
def read(root, rel, limit):
    with approved_file(root,rel).open('rb') as file:
        value=file.read(limit+1)
    if len(value)>limit:
        raise ValueError('oversize')
    return value
def board(root, docs):
    warnings=[]; status=None; reports=[]
    try:
        item=json.loads(read(root,'status.json',1024*1024))
        if not isinstance(item,dict) or not isinstance(item.get('lanes'), list):
            raise ValueError()
        status=fields(item,STATUS_KEYS); status['lanes']=[]
        for lane in item['lanes'][:100]:
            if not isinstance(lane,dict): continue
            row=fields(lane,('id','name','state','summary','next')); row['agents']=[]
            agents=lane.get('agents',[])
            if isinstance(agents,list):
                row['agents']=[fields(a,('name','role','state')) for a in agents[:100] if isinstance(a,dict)]
            status['lanes'].append(row)
    except (OSError,ValueError,UnicodeError,RecursionError):
        warnings.append('The status file is missing or unreadable. No lane state is inferred.')
    bad=0
    try:
        # Bound requests even after months of appends; newest 1 MiB / 1,000 briefs.
        with approved_file(root,'reports.jsonl').open('rb') as f:
            size=f.seek(0,2); offset=max(0,size-1024*1024); f.seek(offset)
            if offset: f.readline(1024*1024)
            lines = f.read(1024*1024).splitlines()
            if offset or len(lines)>1000: warnings.append('Showing the latest 1,000 briefs or 1 MiB of the journal, whichever is smaller.')
            for line in lines[-1000:]:
                if not line.strip(): continue
                try:
                    obj=json.loads(line)
                    if not isinstance(obj,dict) or not isinstance(obj.get('title'),str): raise ValueError()
                    reports.append(fields(obj,REPORT_KEYS))
                except (ValueError,UnicodeError,RecursionError): bad+=1
    except OSError: warnings.append('No readable journal yet.')
    if bad: warnings.append(f'{bad} incomplete or invalid journal record(s) omitted; other briefs are available.')
    refs=[]
    for slug,(label,group,rel) in REPO_DOC.items():
        try: available = approved_file(docs,rel).stat().st_size <= 512*1024
        except OSError: available=False
        refs.append(dict(slug=slug,title=label,group=group,available=available))
    return dict(status=status,reports=reports,documents=refs,warnings=warnings)

def handler(root=HERE,repo=None):
    root=Path(root).resolve(); repo=Path(repo).resolve() if repo is not None else root.parents[2]
    class Dashboard(BaseHTTPRequestHandler):
        server_version='OrderGuardBoard'
        sys_version=''
        def log_message(self,*args): pass
        def send_body(self, status, value, mime):
            self.send_response(status)
            for k,v in {
                'Content-Type':mime, 'Content-Length':str(len(value)), 'Cache-Control':'no-store',
                'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer',
                'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
            }.items(): self.send_header(k,v)
            self.end_headers()
            if self.command != 'HEAD':
                try: self.wfile.write(value)
                except (BrokenPipeError,ConnectionResetError): pass
        def reject(self,n): self.send_body(n,HTTPStatus(n).phrase.encode(),'text/plain; charset=utf-8')
        def do_GET(self):
            port=self.server.server_address[1]
            if self.headers.get('Host','').lower() not in {f'localhost:{port}',f'127.0.0.1:{port}'}: return self.reject(403)
            try: u=urlsplit(self.path)
            except ValueError: return self.reject(400)
            if u.scheme or u.netloc or u.query or u.fragment or '%' in u.path: return self.reject(404)
            path=u.path
            if path in STATIC:
                try: data=read(root,STATIC[path],512*1024)
                except (ValueError,OSError): return self.reject(404)
                return self.send_body(200,data,{'index.html':'text/html','app.js':'text/javascript','styles.css':'text/css'}[STATIC[path]]+'; charset=utf-8')
            if path=='/api/board':
                return self.send_body(200,json.dumps(board(root,repo),ensure_ascii=False).encode(),'application/json; charset=utf-8')
            if path.startswith('/docs/') and path[6:] in REPO_DOC:
                try: data=redact(read(repo,REPO_DOC[path[6:]][2],512*1024).decode()).encode()
                except (ValueError,OSError,UnicodeError): return self.reject(404)
                return self.send_body(200,data,'text/plain; charset=utf-8')
            return self.reject(404)
        do_HEAD=do_GET
        def deny(self): return self.reject(405)
        do_POST=do_PUT=do_PATCH=do_DELETE=do_CONNECT=do_OPTIONS=do_TRACE=deny
    return Dashboard
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--port',type=int,default=8765); args=cli.parse_args()
    with ThreadingHTTPServer(('127.0.0.1',args.port),handler()) as http:
        print(f'OrderGuard founder board: http://127.0.0.1:{http.server_port}/',flush=True)
        try: http.serve_forever()
        except KeyboardInterrupt: pass
if __name__=='__main__': main()
