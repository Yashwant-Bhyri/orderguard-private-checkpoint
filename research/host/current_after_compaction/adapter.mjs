// Deterministic provider-interface observer for a disposable fictional session only.
import fs from "node:fs";
import {createHash} from "node:crypto";
const H = s => createHash("sha256").update(s).digest("hex");
const NAME = "og_read_current_memory_evidence", SUMMARY = "OFFLINE-SUMMARY";
function leaves(x) {
  if (typeof x==="string") return [x];
  if (Array.isArray(x)) return x.flatMap(leaves);
  return x && typeof x==="object" ? Object.values(x).flatMap(leaves) : [];
}
export function createLocalStub() {
  return {languageModel: model => ({
    specificationVersion:"v3",provider:"local-only",modelId:model,supportedUrls:{},
    doStream: async opts => {
      const msgs = opts.prompt, all = msgs.flatMap(m=>leaves(m.content)), cells=[];
      for (const m of msgs) for (const p of (Array.isArray(m.content)?m.content:[m.content])) {
        for (const s of leaves(p)) {
          let dto; try {dto=JSON.parse(s);} catch {continue;}
          if (dto?.sampled_writer_frontier?.head_sha256 && Object.hasOwn(dto,"evidence"))
            cells.push({role:m.role,id:p?.toolCallId,name:p?.toolName,digest:H(s),dto});
        }
      }
      const id=process.env.OG_FICTIONAL_CALL, summary=all.some(s=>s.includes(SUMMARY));
      const ask=model!=="summary" && id!=="none" && summary && !cells.some(c=>c.id===id) &&
        opts.tools.some(t=>t.name===NAME);
      fs.appendFileSync(process.env.OG_LOCAL_RECEIPTS,JSON.stringify({model,summary,cells,requested:ask?id:null})+"\n");
      const body=ask?[{type:"tool-call",toolCallId:id,toolName:NAME,input:'{"claim_key":"stored_count","valid_at":12}'}]:
        [{type:"text-start",id:"s"},{type:"text-delta",id:"s",delta:model==="summary"?SUMMARY:"LOCAL-STUB-RESPONDED"},{type:"text-end",id:"s"}];
      const words=all.reduce((a,s)=>a+(s.match(/\S+/g)||[]).length,0);
      return {stream:new ReadableStream({start(c){for(const item of [{type:"stream-start",warnings:[]},...body,
        {type:"finish",usage:{inputTokens:{total:words,noCache:words},outputTokens:{total:1,text:1}},finishReason:{unified:ask?"tool-calls":"stop",raw:ask?"tool_calls":"stop"}}])c.enqueue(item);c.close();}})};
    }
  })};
}
