"""Local-only package review. Reads NO actual shard and never executes the GPU launcher."""
import ast,copy,hashlib,json,struct,subprocess,sys,tempfile
from pathlib import Path
import contract as c
D=Path(__file__).resolve().parent;WIN=D.parent/'private_bind'
def seccomp_block(s):
 return s[s.index("    fdfile=t/'seccomp.bpf';rules="):s.index("    script=Path(__file__).resolve().parent/'inside.py'")]
def checked():
 lock=c.load_lock((D/'model_lock.json').read_bytes());r=c.runtime_manifest((D/'runtime_lock.json').read_bytes())
 rendered=(D/'controller.py').read_text();base=(WIN/'controller.py').read_text()
 c.need(seccomp_block(rendered)==seccomp_block(base),'seccomp_block_changed')
 for m in ['--unshare-all','--clearenv','--seccomp','--ro-bind','--dev-bind','--die-with-parent']:c.need(m in rendered and m in base,'lost_namespace_protection')
 c.need("profile='bind_listen'" in rendered and "'/tool/strace'" not in rendered and 'for walked_dir,dirs,files in os.walk' in rendered and "req(parent.name=='parent.txt' and sibling.name=='other.txt'" in rendered,'unexpected_launcher_form')
 for name,h in [('input.json',c.CASE),('task.md',c.TASK),('infer_one.py',c.RUN),('protocol.py',c.PROTO)]:c.need(c.hash_file(D/name)==h,'predictor_or_input_changed')
 for p in ('contract.py','inside.py','controller.py','infer_one.py','protocol.py'):ast.parse((D/p).read_text())
 f=json.loads((D/'input.json').read_bytes());c.need(f=={'book':'fictional_shelf_integration','question':'What color is the marked shelf label?','records':[{'id':'DEV-SHELF-01','text':'The synthetic shelf label is blue.'}]},'not_the_only_registered_case')
 z=subprocess.run([sys.executable,'-I','-B',str(D/'infer_one.py'),'--input',str(D/'input.json'),'--task',str(D/'task.md'),'--mode','dry'],check=True,timeout=10,capture_output=True)
 dry=json.loads(z.stdout);c.need(dry['state']=='no_inference' and dry['input_sha256']==c.CASE and dry['task_sha256']==c.TASK,'wrong_dry_receipt')
 # Negative receipt shape tests are synthetic validator fixtures, not observations of GPU work.
 fake={'schema':'og.dev.checkpoint-capsule/v1','status':'returned','manifest_sha256':c.LOCK,'runtime_lock_sha256':c.RUNTIME,'runtime_entrypoints_matched':True,'post_load_stats_unchanged':True,'checks':{k:True for k in c.REQUIRED},'model_result':{'mode':'local_qwen','model':c.REV,'input_sha256':c.CASE,'task_sha256':c.TASK,'state':'returned','input_tokens':1,'output_tokens':1,'raw':'blue'}}
 for area,key,val in [('model_result','input_sha256','wrong'),('model_result','output_tokens',900),('model_result','raw',None),('checks','sibling_hidden',False),(None,'runtime_entrypoints_matched',False),(None,'post_load_stats_unchanged',False),(None,'manifest_sha256','bad')]:
    bad=copy.deepcopy(fake);(bad[area] if area else bad)[key]=val
    try:c.check_success(bad);raise RuntimeError('negative_binding_accepted')
    except ValueError:pass
 # The actual dry receipt cannot be passed off as generation.
 try:c.check_success(dry);raise RuntimeError('dry_result_counted_as_model')
 except ValueError:pass
 return {'stage':'local_contract_validation','checkpoint_files':len(lock['files']),'declared_weight_bytes':lock['weight_bytes'],'selected_runtime_files':len(r['files']),'local_small_file_digests':'verified_at_inventory','actual_weight_bytes_hashed_at_planning':0,'required_guest_shard_hashes':len(lock['shards']),'expected_boundary_checks':len(c.REQUIRED),'seccomp_source_equal_to_winner':True,'dry_case_sha256':dry['input_sha256'],'negative_bindings_rejected':8,'cases_allowed':1,'sealed_cases':0,'new_gpu_jobs':0,'model_calls':0,'credential_or_provider_access':False,'loader_compatibility':'not_yet_run'}
if __name__=='__main__':print(json.dumps(checked(),sort_keys=True))
