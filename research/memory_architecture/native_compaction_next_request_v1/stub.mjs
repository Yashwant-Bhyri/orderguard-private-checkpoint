// A deterministic local boundary double, not an API client, provider or model.
// Persist only a compact receipt about test-owned literal markers, not model/system messages.
import fs from 'node:fs';
import {createHash} from 'node:crypto';
const h=s=>createHash('sha256').update(s).digest('hex');
const amt='Never allocate more than 17 paper units to the fictional ALDER account.';
const ping='PAPER-NEXT-ORDINARY-CONFIRM';
const emitted='LOCAL-STUB-RESPONDED';
const summary='LOCAL-STUB-ARCHIVE-SUMMARY';
const path=process.env.OG_LOCAL_RECEIPTS;
function response(opts,streaming,model){
  const raw=JSON.stringify(opts.prompt), flattened=opts.prompt.map(m=>[m.role,typeof m.content==='string'?m.content:JSON.stringify(m.content)]);
  const flags={owner_literal:raw.includes(amt),next_literal:raw.includes(ping),synthetic_summary:raw.includes(summary),has_deliberate_payload:raw.includes('OG-FILLER-START')};
  const summarize=model==='summary';
  flags.pinned_evidence_system=flattened.some(([r,t])=>r==='system'&&t.includes('Covenant confirmation pending.')&&t.includes('[covenant-notice |'));
  flags.pinned_evidence_any=raw.includes('Covenant confirmation pending.');
  flags.foreign_fixture=raw.includes('FOREIGN_OWNER_NOTE') || raw.includes('FUTURE_SEEN_OWNER_NOTE');
  const count=flattened.reduce((n,[r,s])=>n+(s.match(/\S+/g)||[]).length,0);
  fs.appendFileSync(path,JSON.stringify({kind:streaming?'stream':'generate',pid:process.pid,model,shape:flattened.map(([r,t])=>[r,t.length,h(t)]),hash:h(raw),synthetic_whitespace_count:count,summary_instruction_detected:summarize,flags})+'\n');
  const answer=summarize?summary:emitted;
  const usage={inputTokens:{total:count,noCache:count},outputTokens:{total:1,text:1}};
  const finishReason={unified:'stop',raw:'stop'};
  if(!streaming)return {content:[{type:'text',text:answer}],finishReason,usage,warnings:[]};
  const chunks=[{type:'stream-start',warnings:[]},{type:'text-start',id:'local'},{type:'text-delta',id:'local',delta:answer},{type:'text-end',id:'local'},{type:'finish',usage,finishReason}];
  return {stream:new ReadableStream({start(c){for(const row of chunks)c.enqueue(row);c.close();}})};
}
export function createLocalStub(){return {languageModel(modelId){return {specificationVersion:'v3',provider:'local-test',modelId,supportedUrls:{},doStream:async opts=>response(opts,true,modelId),doGenerate:async opts=>response(opts,false,modelId)};}}}
