"""Independent paper controls; no model/provider or execution authority."""
import copy
import hashlib
import json
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import unittest
import system_one_read as s

def wire(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(b): return hashlib.sha256(b).hexdigest()
RAW={"leaf-source":"context — 収益","root-source":"Desk: €40"}
def fixture():
    req=dict(scope="fictional/a",claim_key="root",valid_at=6,known_cut=8,required_keys=["leaf","root"])
    spans=[]
    for key,quote in (("leaf","収益"),("root","€40")):
        sid=key+"-source"; b=RAW[sid].encode(); q=quote.encode(); start=b.index(q)
        spans.append(dict(key=key,revision="r2",source_id=sid,quote=quote,source_sha256=digest(b),
                          start=start,end=start+len(q),span_sha256=digest(q)))
    return dict(schema=s.SCHEMA,status="RESOLVED",request=req,spans=spans,authorizes_action=False)
class Endpoint(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.file=Path(self.tmp.name)/"operator.json";self.p=fixture();self.broad=copy.deepcopy(self.p["request"])
        self.command=[sys.executable,"-B",str(Path(__file__).with_name("system_one_read.py")),"--enrollment",str(self.file)]
    def enroll(self,data,fields=None):
        self.file.write_bytes(wire(dict(request=self.broad,packet_sha256=digest(data),source_text=RAW) if fields is None else fields))
    def invoke(self,data,fields=None):
        self.enroll(data,fields)
        return subprocess.run(self.command,input=data,capture_output=True,timeout=5)
    def rejected(self,r):
        self.assertEqual(r.returncode,2);self.assertEqual(r.stdout,b"")
        self.assertNotIn("€40".encode(),r.stderr)
    def test_resolved_returns_only_evidence_and_scope(self):
        data=wire(self.p);r=self.invoke(data);self.assertEqual(r.returncode,0);v=json.loads(r.stdout)
        self.assertTrue(v["source_byte_ranges_independently_checked"]);self.assertTrue(v["evidence_only"])
        self.assertFalse(v["authorizes_action"]);self.assertEqual(v["spans"],self.p["spans"]);self.assertNotIn("advice",v)
        v=json.loads(self.invoke(data,dict(request=self.broad,packet_sha256=digest(data))).stdout)
        self.assertFalse(v["source_byte_ranges_independently_checked"])
    def test_withholds_narrow_same_cut_even_when_rehashed(self):
        x=copy.deepcopy(self.p);x["request"]["required_keys"]=["root"];x["spans"]=x["spans"][1:]
        self.rejected(self.invoke(wire(x)))
        x["request"]=self.broad;self.rejected(self.invoke(wire(x)))
        for f in ("scope","known_cut","valid_at","claim_key"):
            x=copy.deepcopy(self.p);x["request"][f]={"scope":"fictional/b","known_cut":9,"valid_at":7,"claim_key":"leaf"}[f]
            self.rejected(self.invoke(wire(x)))
    def test_bad_span_and_role_and_origin(self):
        for change in (lambda x:x["spans"].reverse(),lambda x:x["spans"][0].update(start=0,end=6),
                       lambda x:x["spans"][0].update(span_sha256="0"*64),lambda x:x["spans"][1].update(source_sha256="0"*64),
                       lambda x:x["spans"][0].update(revision=1),lambda x:x.update(authorizes_action=0),
                       lambda x:x["request"].update(known_cut=True),lambda x:x["request"]["required_keys"].append("root")):
            x=copy.deepcopy(self.p);change(x);self.rejected(self.invoke(wire(x)))
    def test_unresolved_and_contradiction_are_distinct_not_evidence(self):
        for status in ("UNAVAILABLE","CONTRADICTED"):
            x=dict(self.p,status=status,spans=[]);r=self.invoke(wire(x));self.assertEqual(r.returncode,0)
            self.assertEqual(json.loads(r.stdout)["status"],status);self.assertNotIn("spans",json.loads(r.stdout))
            self.rejected(self.invoke(wire(dict(self.p,status=status))))
    def test_reject_prefix_and_additional_documents_or_ambiguous_encodings(self):
        data=wire(self.p)
        for altered in (data[:-1],data+b"\n",data+b" ",data+data,b"\xef\xbb\xbf"+data,
                        data.replace(b'"status":',b'"status":"RESOLVED","status":'),data.replace(b'"known_cut":8',b'"known_cut":8.0')):
            self.rejected(self.invoke(altered))
        self.rejected(self.invoke(data,dict(request=self.broad,packet_sha256="0"*64)))
        self.rejected(self.invoke(data,dict(request=self.broad)))
    def test_real_pipe_late_suffix_never_releases_prefix(self):
        data=wire(self.p);self.enroll(data)
        with subprocess.Popen(self.command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as child:
            child.stdin.write(data);child.stdin.flush()
            self.assertFalse(select.select([child.stdout],[],[],0.1)[0])
            out,_=child.communicate(input=b"\n",timeout=5)
            self.assertEqual((child.returncode,out),(2,b""))
if __name__=="__main__": unittest.main()
