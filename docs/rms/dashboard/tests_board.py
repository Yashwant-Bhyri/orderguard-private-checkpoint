import hashlib
import html
import re
import contextlib
import http.client
import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from serve import HERE, REPO_DOC, STATIC, handler

class BoardHTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.repo=Path(self.tmp.name).resolve();self.root=self.repo/'docs/rms/dashboard';self.root.mkdir(parents=True)
        for filename in set(STATIC.values()): (self.root/filename).write_bytes((HERE/filename).read_bytes())
        self.http=ThreadingHTTPServer(('127.0.0.1',0),handler(self.root,self.repo))
        self.thread=threading.Thread(target=self.http.serve_forever,kwargs={'poll_interval':0.01},daemon=True)
        self.thread.start();self.addCleanup(self.stop)
    def stop(self):
        self.http.shutdown();self.thread.join(timeout=3);self.http.server_close()
    def request(self, path, method='GET', headers=None):
        with contextlib.closing(http.client.HTTPConnection('127.0.0.1',self.http.server_port,timeout=2)) as c:
            c.request(method,path,headers=headers or {});r=c.getresponse();return r.status,dict(r.getheaders()),r.read()
    def get_board(self):
        status,_,b=self.request('/api/board');self.assertEqual(status,200);return json.loads(b)
    def test_static_headers_head(self):
        for path in STATIC:
            code,h,b=self.request(path);self.assertEqual(code,200);self.assertTrue(b)
            self.assertIn("connect-src 'self'",h['Content-Security-Policy']);self.assertEqual(h['Cache-Control'],'no-store')
            code,h,empty=self.request(path,'HEAD');self.assertEqual(code,200);self.assertEqual(empty,b'');self.assertEqual(int(h['Content-Length']),len(b))
    def test_verb_origin_path_deny(self):
        for verb in ('POST','PUT','PATCH','DELETE','OPTIONS','CONNECT','TRACE'):
            self.assertEqual(self.request('/api/board',verb)[0],405)
        self.assertEqual(self.request('/api/board',headers={'Host':'not-local.example'})[0],403)
        for path in ('/status.json','/reports.jsonl','/serve.py','/docs/','/docs/../foo','/docs/%2e%2e','/../status.json','/api/board?file=/tmp/foo'):
            self.assertEqual(self.request(path)[0],404,path)
    def test_status_and_journal_with_unknown_fields(self):
        self.assertIsNone(self.get_board()['status'])
        s={'headline':'Test lane','updated_at':'2026-01-01T00:00Z','lanes':[{'name':'Memory','agents':[{'name':'Reviewer','private':'not-for-board'}]}],'private':'not-for-board'}
        (self.root/'status.json').write_text(json.dumps(s))
        r={'title':'Fixture passed','summary':'3 synthetic items','kind':'test','hidden':'not-for-board'}
        (self.root/'reports.jsonl').write_text(json.dumps(r)+'\n{malformed}\n')
        b=self.get_board();self.assertEqual(b['status']['lanes'][0]['agents'][0]['name'],'Reviewer');self.assertEqual(len(b['reports']),1)
        self.assertNotIn('not-for-board',json.dumps(b));self.assertIn('1 incomplete',str(b['warnings']))
        s['headline']='Second checkpoint';(self.root/'status.json').write_text(json.dumps(s));self.assertEqual(self.get_board()['status']['headline'],'Second checkpoint')
    def test_missing_malformed_and_tail(self):
        (self.root/'status.json').write_bytes(b'\xfe');self.assertIsNone(self.get_board()['status'])
        (self.root/'reports.jsonl').write_text('{"title":"ok"}\n'*1050)
        data=self.get_board();self.assertEqual(len(data['reports']),1000);self.assertIn('latest 1,000',str(data['warnings']))
    def test_artifacts_are_exact_and_masked(self):
        slug='build-plan';ref=self.repo/REPO_DOC[slug][2];self.assertEqual(self.request('/docs/'+slug)[0],404)
        ref.write_text('Independent review\nEXAMPLE_API_KEY=abcdef12345\nBearer '+'x'*24)
        code,h,out=self.request('/docs/'+slug);self.assertEqual(code,200);self.assertTrue(h['Content-Type'].startswith('text/plain'))
        self.assertIn(b'Independent review',out);self.assertNotIn(b'abcdef12345',out);self.assertNotIn(b'x'*24,out)
        self.assertTrue(next(d for d in self.get_board()['documents'] if d['slug']==slug)['available'])
    def test_review_contains_only_the_two_reviewed_transcripts(self):
        # Hashing the static HTML text also catches future copy drift or an accidental new case.
        code,_,body=self.request('/')
        self.assertEqual(code,200)
        text=body.decode()
        got={key:hashlib.sha256(html.unescape(raw).encode()).hexdigest()
             for key,raw in re.findall(r'<pre id="transcript-([a-z]+)">(.*?)</pre>',text,re.S)}
        self.assertEqual(got,{"clean":"542a2c4e844566ef04e8118e8a0d6c6fac5ea2bd61caa41b7ba8b5c742e8d756",
                               "missing":"dc2b9f2216e16302f40546fe6825d6b29ed3a4e6ca5f65d5d96b1e6e4dd5be2a"})
        for variant in got:
            self.assertIn('aria-controls="review-'+variant+'-text"',text)
        for path in ('/transcripts/missing','/api/refresh?file=clean.txt','/review.py',
                     '/research/memory_architecture/w1_scoped_review_refresh/clean.txt'):
            self.assertEqual(self.request(path)[0],404)
        self.assertEqual(self.request('/','POST')[0],405)
        self.assertEqual(self.request('/',headers={'Host':'attacker.invalid'})[0],403)

    def test_symlinks_not_exposed(self):
        secret=self.repo/'unlisted.txt';secret.write_text('do not disclose')
        (self.repo/REPO_DOC['build-plan'][2]).symlink_to(secret);self.assertEqual(self.request('/docs/build-plan')[0],404)
        (self.root/'reports.jsonl').symlink_to(secret);self.assertEqual(self.get_board()['reports'],[])
if __name__=='__main__':unittest.main()
