// Offline provider-interface double; the actual native call ID and tool-role result must match.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
const env=process.env, tool='fixture_view', hash=x=>createHash('sha256').update(x).digest('hex');
const refuse='{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}';
let issued=false, handed=false;
function strings(v){
 if(typeof v==='string')return [v];
 if(Array.isArray(v))return v.flatMap(strings);
 return v&&typeof v==='object'?Object.values(v).flatMap(strings):[];
}
export function createLocalStub(){return {languageModel:model=>({
 specificationVersion:'v3',provider:'file-local',modelId:model,supportedUrls:{},
 doStream:async opts=>{
   const candidates=[],seen=[],freshParts=[];
   for(const m of opts.prompt){
     if(m.role!=='tool')continue;
     for(const p of Array.isArray(m.content)?m.content:[m.content]){
       if(p?.toolName!==tool)continue;
       seen.push(p.toolCallId);
       if(p.toolCallId!==env.OG_TICKET)continue;
       freshParts.push(p);
       for(const s of strings(p.output)){
         // Observe the native text result (including ambiguous concatenation); NEVER reserialize it.
         if(typeof s==='string')candidates.push(s);
       }
     }
   }
   const mode=env.OG_MODE;
   const ask=!issued && mode!=='retained' && opts.tools.some(t=>t.name===tool);
   let display=refuse;
   let eligible=null;
   // The OpenCode AI SDK returns {type:'text',value:...} or {type:'content',value:[{type:'text',text:...}]}.
   if(issued&&!handed&&freshParts.length===1){
     const v=freshParts[0].output;
     if(v?.type==='text' && typeof v.value==='string') eligible=v.value;
     else if(v?.type==='content'&&Array.isArray(v.value)&&v.value.length===1&&v.value[0]?.type==='text'&&typeof v.value[0].text==='string')eligible=v.value[0].text;
   }
   const actual=eligible===null?null:hash(eligible);
   let valid=false;
   if(eligible!==null && Buffer.byteLength(eligible)<=65536 && actual===env.OG_EXPECT){
     try{valid=JSON.parse(eligible)?.schema==='og.system-one-pickup-view/v1'}catch{}
   }
   if(mode!=='seed' && valid){
     handed=true;
     const p=spawnSync(env.OG_PY,['-I','-S','-B',env.OG_BRIDGE,env.OG_CLI,env.OG_ENROLL,env.OG_PIN,
                    env.OG_RUN,env.OG_ACK,env.OG_TICKET],{input:eligible,timeout:12000,maxBuffer:131072,encoding:'utf8',
                    env:{HOME:env.HOME,PATH:'/usr/bin:/bin',TMPDIR:env.TMPDIR}});
     if(p.status===0)display=p.stdout;
   }
   fs.appendFileSync(env.OG_LOCAL_RECEIPTS,JSON.stringify({seen,ask,handed,fresh_parts:freshParts.length,
     callback_body_sha256:actual,callback_bytes:eligible===null?null:Buffer.byteLength(eligible),
     native_text_leaf_hashes:candidates.filter(s=>s.length>12).map(hash),display_sha256:hash(display)})+'\n');
   if(ask)issued=true;
   const body=ask?[{type:'tool-call',toolCallId:mode==='wrong-call'?'wrong'+env.OG_TICKET:env.OG_TICKET,toolName:tool,input:'{}'}]:
      [{type:'text-start',id:'s'},{type:'text-delta',id:'s',delta:display},{type:'text-end',id:'s'}];
   return{stream:new ReadableStream({start(c){for(const x of [{type:'stream-start',warnings:[]},...body,
       {type:'finish',usage:{inputTokens:{total:42,noCache:42},outputTokens:{total:2,text:2}},
       finishReason:{unified:ask?'tool-calls':'stop',raw:ask?'tool_calls':'stop'}}])c.enqueue(x);c.close()}})};
 }})};}
