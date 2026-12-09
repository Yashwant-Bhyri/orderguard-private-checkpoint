import hashlib,importlib.util,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest import mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("og_original_effect_red",D/"read.py")
m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def cli(*args):
    return subprocess.check_output([sys.executable,"-I","-B",str(D/"read.py"),*args])
class Refusal(unittest.TestCase):
    def test_unknown_cli_does_not_echo_supplied_fields(self):
        raw=cli("unknown-room-hidden-label","--expected-original","private-library-reference")
        self.assertNotIn(b"unknown-room",raw);self.assertNotIn(b"private-library",raw)
        d=json.loads(raw);self.assertEqual(d,m.withheld())
    def test_wrong_original_or_scope_performs_no_read(self):
        with mock.patch.dict(m.ENROLLED,{"room":{"scope":"R","original":"inventory-card"}}),mock.patch.object(m,"checked_file",side_effect=AssertionError("must not open source")):
            self.assertEqual(m.read("room","S","inventory-card"),m.withheld())
            self.assertEqual(m.read("room","R","other-card"),m.withheld())
    def test_pinned_non_economic_document_is_not_an_economic_receipt(self):
        raw=b'{"schema":"library-transfer/1","event_id":"secret-library-item","units":17}'
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/"note";f.write_bytes(raw)
            e={"scope":"library","original":"loan","file":f,"pin":hashlib.sha256(raw).hexdigest()}
            with mock.patch.dict(m.ENROLLED,{"room":e}):
                self.assertEqual(m.read("room","library","loan"),m.withheld())
                f.write_bytes(raw+b"\n");self.assertEqual(m.read("room","library","loan"),m.withheld())
                f.unlink();self.assertEqual(m.read("room","library","loan"),m.withheld())
    def test_duplicate_identity_disallowed_even_if_bytes_pinned(self):
        with tempfile.TemporaryDirectory() as td:
            f=Path(td)/"note";raw=b'{"source":"A","source":"B"}';f.write_bytes(raw)
            with self.assertRaises(ValueError):m.checked_file(f,hashlib.sha256(raw).hexdigest())
if __name__=="__main__":unittest.main()
