// Synthetic, file-local model interface. Calls ONE local built-in read tool, never a model or external provider.
import fs from 'node:fs';import {createHash} from 'node:crypto';
const sha=s=>createHash('sha256').update(s).digest('hex');
const ctl='{"authority":"none","known_through":25,"mode":"historical_read_only","scope":"A","v":1}';
const summary='LOCAL-STUB-ARCHIVE-SUMMARY',next='PAPER-NEXT-ORDINARY-CONFIRM',reply='LOCAL-STUB-RESPONDED';
const expected=process.env.OG_TYPED_BODY_SHA;
function visit(x,path,take){
  if(typeof x==='string'){take(x,path);return}
  if(Array.isArray(x)){x.forEach((v,i)=>visit(v,[...path,i],take));return}
  if(x&&typeof x==='object'){Object.entries(x).forEach(([k,v])=>visit(v,[...path,k],take))}
}
function make(model,opts){
  const rows=[],ctrlRoles=[],all=[],seenID=[];
  for(const [i,m] of opts.prompt.entries()){
    const p=m.content;
    visit(p,[],(s,path)=>{
      all.push(s);
      if(s.includes(ctl))ctrlRoles.push(m.role);
      if(s.includes('covenant-notice')||s.includes('Covenant confirmation pending.'))seenID.push(m.role);
      // Match the bytes actually emitted by native Read (in its bounded line), not the file we *expect* it to open.
      for(const line of s.split('\n')){
        const start=line.indexOf('{"kind":"archived_source"');if(start<0)continue;
        const text=line.slice(start);
        if(Buffer.byteLength(text)>1024||sha(text)!==expected)continue;
        const measured=JSON.parse(text);
        const part=Array.isArray(p)&&Number.isInteger(path[0])?p[path[0]]:null;
        const pos=s.indexOf(text);
        rows.push({role:m.role,messageIndex:i,contentLeaf:path,toolCallId:part?.toolCallId??null,toolName:part?.toolName??null,startByte:Buffer.byteLength(s.slice(0,pos)),endByte:Buffer.byteLength(s.slice(0,pos+text.length)),segmentSha256:sha(text),observedSourceId:measured.id,decodedDisplaySha256:sha(measured.display),decodedDisplayBytes:Buffer.byteLength(measured.display),leafSha256:sha(s)});
      }
    });
  }
  const flat=all.join('\n'),roles=opts.prompt.map(m=>m.role),wordCount=all.reduce((n,s)=>n+(s.match(/\S+/g)||[]).length,0);
  const allowed=(opts.tools||[]).map(t=>t.name);
  // After native compaction and *before* the explicit restarted question, ask the real
  // OpenCode built-in read tool for this single synthetic file exactly once.
  const requested=(model!=='summary'&&flat.includes(summary)&&!flat.includes(next)&&!flat.includes('LOCAL-READ-REQUEST')&&!roles.includes('tool')&&allowed.includes('read'));
  const usage={inputTokens:{total:wordCount,noCache:wordCount},outputTokens:{total:1,text:1}};
  const text=model==='summary'?summary:reply;
  const finish={unified:requested?'tool-calls':'stop',raw:requested?'tool_calls':'stop'};
  fs.appendFileSync(process.env.OG_LOCAL_RECEIPTS,JSON.stringify({pid:process.pid,model,requestSha256:sha(JSON.stringify(opts.prompt)),roles,controlRoles:ctrlRoles,occurrences:rows,sourceMarkersInRoles:[...new Set(seenID)],foreign:flat.includes('FOREIGN_OWNER_NOTE'),future:flat.includes('FUTURE_SEEN_OWNER_NOTE'),summary:flat.includes(summary),next:flat.includes(next),filler:flat.includes('OG-FILLER-START'),readRequested:requested,hasReadTool:allowed.includes('read')})+'\n');
  const body=requested?[{type:'tool-call',toolCallId:'LOCAL-READ-REQUEST',toolName:'read',input:JSON.stringify({filePath:process.env.OG_PUBLIC_NOTE})}]:[{type:'text-start',id:'plain'},{type:'text-delta',id:'plain',delta:text},{type:'text-end',id:'plain'}];
  return {stream:new ReadableStream({start(c){for(const x of [{type:'stream-start',warnings:[]},...body,{type:'finish',usage,finishReason:finish}])c.enqueue(x);c.close()}})};
}
export function createLocalStub(){return {languageModel(model){return {specificationVersion:'v3',provider:'strict-fixture',modelId:model,supportedUrls:{},doStream:async o=>make(model,o)};}}}
