"""Local synthetic child crash/stream tests. Never create a real model, GPU job or core dump."""
import ast,copy,hashlib,json,os,sys,tempfile,unittest
from pathlib import Path
import capture,contract
D=Path(__file__).resolve().parent;OLD=D.parent/'dev_checkpoint_capsule'
def run_child(program,timeout=6):
 n=capture.fresh();base="import os,sys,time\nn=os.environ.pop('OG_DEV_STAGE_TAG');i=0\ndef mark(s):\n global i\n i+=1;os.write(2,('\\nOG_DEV_STAGE:'+n+':'+str(i)+':'+s+'\\n').encode())\n"
 return capture.observe([sys.executable,'-I','-B','-c',base+program],nonce=n,timeout=timeout,env={'OG_DEV_STAGE_TAG':n,'PATH':os.getenv('PATH','/usr/bin:/bin')})
class T(unittest.TestCase):
 def test_exit_at_checkpoint(self):
    for point in ('asset_03_ok','tokenizer_load_enter','model_load_enter','generate_enter'):
        i=capture.STAGES.index(point)
        r=run_child(f"for s in {capture.STAGES[:i+1]!r}:mark(s)\nos.write(2,b'private hypothetical diagnostic payload\\n');os.write(1,b'do-not-release-this');os._exit(134)")
        self.assertEqual(r.returncode,134);self.assertEqual(r.trace['last_stage'],point);self.assertEqual(r.stdout,b'');self.assertEqual(r.trace['stdout_bytes_observed'],19);self.assertFalse(r.trace['sequence_invalid']);self.assertNotIn('do-not-release',str(r.trace));self.assertNotIn('private hypothetical',str(r.trace))
 def test_prior_to_guest_marker(self):
    r=run_child('os._exit(134)');self.assertIsNone(r.trace['last_stage']);self.assertEqual(r.returncode,134)
 def test_forged_torn_and_hints(self):
    r=run_child("mark('guest_python_entered');os.write(2,b'OG_DEV_STAGE:wrong:2:model_load_return\\n');os.write(2,b'redacted-path std::bad_alloc redactedprivate\\n');os.write(2,('OG_DEV_STAGE:'+n+':2:boundary_started').encode());os._exit(134)")
    self.assertEqual(r.trace['stages'],['guest_python_entered']);self.assertEqual(r.trace['fixed_native_hint_classes'],['native_bad_alloc']);self.assertNotIn('redacted',str(r.trace))
 def test_bad_sequence(self):
    r=run_child("mark('guest_python_entered');i=3;mark('generate_return');os._exit(134)")
    self.assertTrue(r.trace['sequence_invalid']);self.assertEqual(r.trace['last_stage'],'guest_python_entered')
 def test_fragmented_lines_and_strict_stage_alphabet(self):
    n='1'*32;p=capture.Stages(n)
    for b in ('OG_DEV_STAGE:'+n+':1:guest_python_entered\n'+'OG_DEV_STAGE:'+n+':2:raw_user_text\n').encode():p.feed(bytes([b]))
    self.assertEqual(p.rows,['guest_python_entered']);self.assertFalse(p.gap)
 def test_stream_limits(self):
    r=run_child("mark('guest_python_entered');os.write(2,b'z'*(600000)+b'\\n');mark('boundary_started');os.write(1,b's'*150000)")
    self.assertEqual(r.stdout,b'');self.assertTrue(r.trace['stdout_oversize_discarded']);self.assertEqual(r.trace['last_stage'],'boundary_started');self.assertLess(len(json.dumps(r.trace)),1100)
 def test_timeout(self):
    r=run_child("mark('guest_python_entered');time.sleep(5)",timeout=0.25);self.assertTrue(r.trace['timed_out']);self.assertNotEqual(r.returncode,0);self.assertEqual(r.trace['last_stage'],'guest_python_entered')
 def test_normal_and_zero_exit_does_not_attest(self):
    r=run_child(f"for s in {capture.STAGES!r}:mark(s)\nos.write(1,b'not-a-model-receipt')")
    self.assertEqual(r.trace['stages'],list(capture.STAGES));self.assertEqual(r.returncode,0);self.assertEqual(r.stdout,b'not-a-model-receipt')
    with self.assertRaises(ValueError):contract.check_success({'status':'returned','stages':r.trace['stages']})
 def test_generator_unchanged_after_marker_removal(self):
    old=ast.parse((OLD/'infer_one.py').read_bytes());new=ast.parse((D/'infer_one.py').read_bytes())
    f=next(f for f in new.body if isinstance(f,ast.FunctionDef) and f.name=='run')
    self.assertEqual(f.args.args.pop().arg,'mark');f.args.defaults.pop()
    class Strip(ast.NodeTransformer):
        def visit_Expr(self,x):
            if isinstance(x.value,ast.Call) and isinstance(x.value.func,ast.Name) and x.value.func.id=='mark':return None
            return x
    self.assertEqual(ast.dump(Strip().visit(new)),ast.dump(old))
 def test_unchanged_scope_and_valid_dry(self):
    for name in ('input.json','task.md','model_lock.json','runtime_lock.json','protocol.py'):self.assertEqual((OLD/name).read_bytes(),(D/name).read_bytes())
    def policy(d):
        s=(d/'controller.py').read_text();return s[s.index("    fdfile=t/'seccomp.bpf';rules="):s.index("    script=Path(__file__)")]
    self.assertEqual(policy(OLD),policy(D))
    self.assertEqual(contract.hash_file(D/'infer_one.py'),contract.RUN)
    import infer_one
    self.assertEqual(infer_one.run(D/'input.json',D/'task.md','dry')['state'],'no_inference')
if __name__=='__main__':unittest.main()
