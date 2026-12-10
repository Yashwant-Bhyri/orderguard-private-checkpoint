// Specific to the synthetic offline host; no model inference, no request transcript is retained.
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';
const TOOL='og_read_current_memory_evidence', id=process.env.OG_JOIN_CALL;
const archived='Fictional appendix: limit 25 widgets. | Fictional root: scope 25 widgets.';
const summary='ARCHIVED TRANSCRIPT ONLY (not a current reading): '+archived;
let issued=false, handed=false;
function strings(v) {
 if (typeof v==='string') return [v];
 if (Array.isArray(v)) return v.flatMap(strings);
 return v && typeof v==='object' ? Object.values(v).flatMap(strings) : [];
}
export function createLocalStub(){return {languageModel:model=>({
 specificationVersion:'v3',provider:'local-only',modelId:model,supportedUrls:{},
 doStream:async opts=>{
   const candidates=[], history=[];
   const leaves=opts.prompt.flatMap(m=>strings(m.content));
   const hasSummary=leaves.some(s=>s.includes(summary));
   // Only repeat the recognized prior transcript if it really crossed the host boundary earlier.
   const hasArchive=leaves.some(s=>s.includes('TRANSCRIPT: '+archived));
   const summarizing=model==='summary';
   const words=process.env.OG_JOIN_COMPACT==='yes'?leaves.reduce((n,s)=>n+(s.match(/\S+/g)||[]).length,0):80;
   for(const msg of opts.prompt) {
     if(msg.role!=='tool')continue;
     for(const p of (Array.isArray(msg.content)?msg.content:[msg.content])){
       if(p?.toolName!==TOOL) continue;
       for(const s of strings(p)){
         let obj;try{obj=JSON.parse(s)}catch{continue}
         if(obj?.schema!=='orderguard.memory.current-evidence/v1')continue;
         history.push(p.toolCallId);
         if(p.toolCallId===id)candidates.push(s);
       }
     }
   }
   const ask=!summarizing && !issued && id!=='none' && opts.tools.some(t=>t.name===TOOL);
   let text=summarizing?(hasArchive?summary:'NO-ARCHIVED-TRANSCRIPT-IN-INPUT'):'NO-FRESH-READ';
   if(!summarizing&&issued&&!handed&&candidates.length===1){
     handed=true;
     const cp=spawnSync(process.env.OG_JOIN_PY,['-I','-S','-B',process.env.OG_JOIN_READER,
       process.env.OG_JOIN_ROOT,process.env.OG_JOIN_PHASE,id],{input:candidates[0],encoding:'utf8',
       timeout:8000,maxBuffer:8192,env:{HOME:process.env.HOME,PATH:'/usr/bin:/bin',TMPDIR:process.env.TMPDIR}});
     if(cp.status===0)text='TRANSCRIPT: '+cp.stdout;
   }
   fs.appendFileSync(process.env.OG_LOCAL_RECEIPTS,JSON.stringify({ask,history,handed,text,model,hasSummary,hasArchive})+'\n');
   if(ask)issued=true;
   const body=ask?[{type:'tool-call',toolCallId:id,toolName:TOOL,input:'{"claim_key":"purpose/root","valid_at":46}'}]:
      [{type:'text-start',id:'s'},{type:'text-delta',id:'s',delta:text},{type:'text-end',id:'s'}];
   return {stream:new ReadableStream({start(c){for(const x of [{type:'stream-start',warnings:[]},...body,
      {type:'finish',usage:{inputTokens:{total:words,noCache:words},outputTokens:{total:2,text:2}},
      finishReason:{unified:ask?'tool-calls':'stop',raw:ask?'tool_calls':'stop'}}])c.enqueue(x);c.close()}})};
 }})};}
