// Offline deterministic host provider; filters BEFORE forwarding to the separate fixture recipient.
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
import {TOOL,sha,select} from './gate.mjs';
const contract=JSON.parse(process.env.OG_FIXTURE_TICKET);
const issued=new Set(), attempted=new Set(), SUMMARY='LOCAL-BRIEF-SUMMARY';
function strings(x){
 if(typeof x==='string')return [x];
 if(Array.isArray(x))return x.flatMap(strings);
 return x && typeof x==='object'?Object.values(x).flatMap(strings):[];
}
export function createLocalStub(){
 return {languageModel:model=>({specificationVersion:'v3',provider:'local-only',modelId:model,supportedUrls:{},
  doStream:async opts=>{
    const cells=[],all=opts.prompt.flatMap(m=>strings(m.content));
    for(const m of opts.prompt)for(const p of (Array.isArray(m.content)?m.content:[m.content]))for(const s of strings(p)){
      let d;try{d=JSON.parse(s)}catch{continue}
      if(d?.schema==='orderguard.memory.current-evidence/v1')cells.push({role:m.role,name:p?.toolName,id:p?.toolCallId,dto:d});
    }
    const ask=model!=='summary'&&contract.enabled&&all.includes(SUMMARY)&&!issued.has(contract.id)&&opts.tools.some(t=>t.name===TOOL);
    let disposition='UNKNOWN', digest=null, count=null;
    const quote=model==='summary'?null:select(cells,contract,issued.has(contract.id));
    if(quote&&!attempted.has(contract.id)){
      attempted.add(contract.id); // no automatic retry on ambiguous acknowledgment
      const res=spawnSync(process.env.OG_FIXTURE_PYTHON,['-I','-S','-B',process.env.OG_FIXTURE_RECIPIENT,
        process.env.OG_FIXTURE_ACK,contract.id],{input:quote,encoding:'utf8',timeout:3000,maxBuffer:2048,
          env:{LC_ALL:'C',HOME:process.env.HOME,TMPDIR:process.env.TMPDIR},stdio:['pipe','pipe','pipe']});
      if(res.status===0){
        let ack;try{ack=JSON.parse(res.stdout)}catch{}
        if(ack?.id===contract.id&&ack.digest===sha(quote)&&ack.bytes===quote.length&&Number.isSafeInteger(ack.count)){
          disposition='FIXTURE_RECIPIENT_ACK';digest=ack.digest;count=ack.count;
        }
      }
    }
    fs.appendFileSync(process.env.OG_LOCAL_RECEIPTS,JSON.stringify({model,ask,
      visible:cells.map(x=>({id:x.id,status:x.dto.status,seq:x.dto.sampled_writer_frontier?.sequence})),
      disposition,digest,count})+'\n');
    if(ask)issued.add(contract.id);
    const reply=disposition==='FIXTURE_RECIPIENT_ACK'?'LOCAL-STUB-RESPONDED: recipient decoded '+count:'LOCAL-STUB-RESPONDED';
    const body=ask?[{type:'tool-call',toolCallId:contract.id,toolName:TOOL,input:'{"claim_key":"stored_count","valid_at":12}'}]:
      [{type:'text-start',id:'0'},{type:'text-delta',id:'0',delta:model==='summary'?SUMMARY:reply},{type:'text-end',id:'0'}];
    const words=all.reduce((n,s)=>n+(s.match(/\S+/g)||[]).length,0);
    return {stream:new ReadableStream({start(c){for(const e of [{type:'stream-start',warnings:[]},...body,{type:'finish',
      usage:{inputTokens:{total:words,noCache:words},outputTokens:{total:1,text:1}},
      finishReason:{unified:ask?'tool-calls':'stop',raw:ask?'tool_calls':'stop'}}])c.enqueue(e);c.close();}})};
  }})};
}
