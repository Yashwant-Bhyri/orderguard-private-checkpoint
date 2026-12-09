"""Isolated capsule worker. No tools, credentials, input discovery, other cases, network or execution API."""
import argparse,json,os,sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from protocol import h,canon,fmt
REV='c202236235762e1c871ad0ccb60c8ee5ba337b9a'
def run(source,task,mode,mark=lambda _stage: None):
 b=source.read_bytes();obj=fmt(b)
 if len(b)>220000 or not isinstance(obj.get('records'),list):raise ValueError('invalid_capsule')
 result={'input_sha256':h(b),'task_sha256':h(task.read_bytes()),'mode':mode,'state':'no_inference','raw':'','model':None,'input_tokens':None,'output_tokens':0}
 if mode=='dry':return result
 if os.getenv('OG_ISOLATED_GPU')!='local_qwen_gated' or os.getenv('HF_HUB_OFFLINE')!='1':raise RuntimeError('isolated GPU runtime not admitted')
 mark('torch_import_enter')
 import torch
 mark('torch_import_return')
 mark('transformers_import_enter')
 from transformers import AutoTokenizer,Qwen3_5ForConditionalGeneration
 mark('transformers_import_return')
 weights=Path('/weights/snapshots')/REV
 mark('device_check_enter')
 if not torch.cuda.is_available() or torch.cuda.device_count()!=1 or 'A6000' not in torch.cuda.get_device_name() or torch.cuda.mem_get_info()[0]<38*2**30:raise RuntimeError('one admitted idle A6000 required')
 mark('device_check_return');mark('tokenizer_load_enter')
 tok=AutoTokenizer.from_pretrained(str(weights),local_files_only=True,trust_remote_code=False)
 mark('tokenizer_load_return');mark('tokenization_enter')
 msg=[{'role':'system','content':task.read_text()},{'role':'user','content':canon(obj).decode()}]
 chat=tok.apply_chat_template(msg,tokenize=False,add_generation_prompt=True,enable_thinking=False)
 inp=tok(chat,return_tensors='pt',add_special_tokens=False);nt=int(inp.input_ids.shape[1]);result.update(input_tokens=nt,model=REV)
 mark('tokenization_return')
 if nt>12288:return {**result,'state':'input_overflow'}
 tic=time.monotonic();torch.manual_seed(0);torch.cuda.reset_peak_memory_stats()
 mark('model_load_enter')
 model=Qwen3_5ForConditionalGeneration.from_pretrained(str(weights),local_files_only=True,trust_remote_code=False,dtype=torch.bfloat16,device_map={'':'cuda:0'}).eval()
 mark('model_load_return');mark('generate_enter')
 with torch.inference_mode():out=model.generate(**inp.to('cuda:0'),do_sample=False,max_new_tokens=768,use_cache=True)
 mark('generate_return');mark('decode_enter')
 seg=out[0,nt:];txt=tok.decode(seg,skip_special_tokens=True).strip()
 mark('decode_return')
 status='output_token_cap' if len(seg)>=768 else ('no_response' if not txt else 'returned')
 if '<think' in txt or '</think>' in txt:status='no_response';txt=''
 return {**result,'state':status,'raw':txt,'output_tokens':len(seg),'seconds':round(time.monotonic()-tic,3),'peak_reserved_gib':round(torch.cuda.max_memory_reserved()/2**30,3)}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--input',type=Path,required=True);a.add_argument('--task',type=Path,required=True);a.add_argument('--mode',choices=('dry','local_qwen'),required=True);p=a.parse_args()
 print(json.dumps(run(p.input,p.task,p.mode),ensure_ascii=False,sort_keys=True))
