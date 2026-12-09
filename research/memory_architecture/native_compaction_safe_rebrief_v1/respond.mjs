// Test-only adapter boundary, not a model. Measures the exact source wire bytes delivered as a tool result.
import fs from 'node:fs';import {createHash} from 'node:crypto';
const h=s=>createHash('sha256').update(s).digest('hex');
const phrases={old_A:'Covenant confirmation pending.',new_A:'Covenant confirmation received.',other_Q:'The museum crate was inspected.'};
function visit(x,path,f){if(typeof x==='string')f(x,path);else if(Array.isArray(x))x.forEach((v,i)=>visit(v,[...path,i],f));else if(x&&typeof x==='object')Object.entries(x).forEach(([k,v])=>visit(v,[...path,k],f));}
function go(model,opts){
 const raw=JSON.stringify(opts.prompt),key=h(raw);let wordCount=0;const hits={},matches=[],controlRoles=[];
 for(const [i,m] of opts.prompt.entries())visit(m.content,[],(s,path)=>{
   wordCount+=(s.match(/\S+/g)||[]).length;
   if(s.includes(process.env.OG_FIXED_CONTROL))controlRoles.push(m.role);
   for(const [code,p] of Object.entries(phrases))if(s.includes(p))(hits[code]??=new Set).add(m.role);
   for(const line of s.split('\n')){
     const pos=line.indexOf('{"kind":"archived_source"');if(pos<0)continue;
     const wire=line.slice(pos);if(Buffer.byteLength(wire)>1024||h(wire)!==process.env.OG_EXPECTED_BODY)continue;
     const part=m.content?.[path[0]],j=JSON.parse(wire);const n=Buffer.byteLength(s.slice(0,s.indexOf(wire)));
     matches.push({role:m.role,msgOrdinal:i,leaf:path,begin:n,end:n+Buffer.byteLength(wire),wireSha256:h(wire),displaySha256:h(j.display),sourceId:j.id,toolName:part?.toolName??null,callID:part?.toolCallId??null});
   }
 });
 const summary=model==='summary';const need=!summary&&!(opts.prompt||[]).some(m=>m.role==='tool')&&(opts.tools||[]).some(t=>t.name==='read');
 fs.appendFileSync(process.env.OG_LOCAL_RECEIPTS,JSON.stringify({pid:process.pid,model,hash:key,roles:opts.prompt.map(m=>m.role),controlRoles,hits:Object.fromEntries(Object.entries(hits).map(([k,v])=>[k,[...v]])),data:matches,requestedRead:need})+'\n');
 const id='local-read-'+key.slice(0,12);
 const body=need?[{type:'tool-call',toolCallId:id,toolName:'read',input:JSON.stringify({filePath:process.env.OG_TARGET_FILE})}]:[{type:'text-start',id:'t'},{type:'text-delta',id:'t',delta:summary?'LOCAL-STUB-ARCHIVE-SUMMARY':'LOCAL-STUB-RESPONDED'},{type:'text-end',id:'t'}];
 return {stream:new ReadableStream({start(c){for(const x of [{type:'stream-start',warnings:[]},...body,{type:'finish',usage:{inputTokens:{total:wordCount,noCache:wordCount},outputTokens:{total:1,text:1}},finishReason:{unified:need?'tool-calls':'stop',raw:need?'tool_calls':'stop'}}])c.enqueue(x);c.close()}})};
}
export function createLocal(){return {languageModel(model){return {specificationVersion:'v3',provider:'strict-local-deterministic',modelId:model,supportedUrls:{},doStream:async o=>go(model,o)};}}}
