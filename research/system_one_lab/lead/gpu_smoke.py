"""Closed, one-card offline dev compatibility check; never connect to a model provider.
Only fixed checkpoint identifiers, fixed sibling dev input, and recommendation labels.
Each model runs once in its own process under the project's foreground queue consumer.
"""
import hashlib,json,os,sys,time
from pathlib import Path
EXPECTED='66663a689f1dc3c7f10d777109ec15df8228f48bafb5eb07ba9aed61209262b0'
ROOT='/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1'
IDS={'qwen':('models--Qwen--Qwen3.5-9B','c202236235762e1c871ad0ccb60c8ee5ba337b9a'),'karpo':('models--MachinePulseAI--karpo-decision-9B','0fb729874694e9a4928882eefb2cb1aa49b93735')}
CHOICES={'proceed':'No additional intervention (not an authorization).','proceed_and_notify':'No objection; notify owner as required.','revise':'Correct the proposed wording/action before resubmission.','investigate':'Obtain outstanding factual evidence.','ask_owner':'Owner must decide a material preference or authority question.','hold':'Do not proceed while signed restriction or hard condition prevents it.'}
def main():
 assert len(sys.argv)==2 and sys.argv[1] in IDS
 model=sys.argv[1]
 assert os.environ.get('ORDERGUARD_WORKSPACE')==ROOT
 for key in ['HF_HUB_OFFLINE','TRANSFORMERS_OFFLINE','HF_DATASETS_OFFLINE']:os.environ[key]='1'
 os.environ['HF_HUB_DISABLE_TELEMETRY']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
 import torch
 assert torch.cuda.is_available() and torch.cuda.device_count()==1 and 'A6000' in torch.cuda.get_device_name()
 free,total=torch.cuda.mem_get_info();assert free>=38*2**30
 repo,revision=IDS[model]; path=Path(ROOT)/'hf_home'/'hub'/repo/'snapshots'/revision
 assert path.is_dir()
 data=Path(__file__).with_name('smoke_inputs.jsonl').read_bytes()
 assert hashlib.sha256(data).hexdigest()==EXPECTED
 cases=[json.loads(l) for l in data.splitlines()];assert len(cases)==2
 state=lambda c:json.dumps(c,ensure_ascii=False,sort_keys=True)
 torch.manual_seed(0);torch.cuda.reset_peak_memory_stats()
 print(json.dumps(dict(run='s1r1',phase='model_start',model=model,pid=os.getpid(),cuda=torch.version.cuda,torch=torch.__version__,dtype='bf16',revision=revision)),flush=True)
 t=time.monotonic()
 if model=='qwen':
  from transformers import AutoTokenizer, Qwen3_5ForConditionalGeneration
  tok=AutoTokenizer.from_pretrained(str(path),local_files_only=True,trust_remote_code=False)
  engine=Qwen3_5ForConditionalGeneration.from_pretrained(str(path),local_files_only=True,trust_remote_code=False,dtype=torch.bfloat16,device_map={'':'cuda:0'}).eval()
 else:
  from karpo_decision.decider import Decider
  engine=Decider.from_pretrained(str(path),device='cuda')
 print(json.dumps(dict(phase='loaded',model=model,seconds=round(time.monotonic()-t,3))),flush=True)
 outputs=[]
 for c in cases:
  s=state(c); s0=time.monotonic()
  if model=='qwen':
   msgs=[{'role':'system','content':'Offline paper decision review only. Given the known-by record, scoped owner policy and proposed action, choose exactly one recommendation label. Never act. Respond with the label only. Labels: '+json.dumps(CHOICES)},{'role':'user','content':s}]
   text=tok.apply_chat_template(msgs,tokenize=False,add_generation_prompt=True,enable_thinking=False)
   ids=tok(text,return_tensors='pt',add_special_tokens=False).to('cuda:0')
   assert ids.input_ids.shape[-1]<=4096
   with torch.inference_mode(): ys=engine.generate(**ids,do_sample=False,max_new_tokens=32)
   answer=tok.decode(ys[0,ids.input_ids.shape[1]:],skip_special_tokens=True).strip().lower()
   verdict=answer if answer in CHOICES else 'unparseable'
  else:
   with torch.inference_mode():resp=engine.decide({'state':s,'questions':{'review':{'type':'choice','instructions':'What review recommendation is justified by the scoped paper proposal and knowable evidence? Never act.','criteria':CHOICES}}})
   ans=resp['answers']['review']['choice'];verdict=ans if ans in CHOICES else 'unparseable'
  torch.cuda.synchronize()
  outputs.append(dict(case_id=c['case_id'],verdict=verdict,seconds=round(time.monotonic()-s0,3)))
 print(json.dumps(dict(phase='compatibility_only',model=model,results=outputs,actual=2,peak_allocated_gib=round(torch.cuda.max_memory_allocated()/2**30,3),peak_reserved_gib=round(torch.cuda.max_memory_reserved()/2**30,3))),flush=True)
if __name__=='__main__':main()
