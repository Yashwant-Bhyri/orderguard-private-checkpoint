// A local deterministic provider interface. It asks for exactly one scoped MCP read.
// It records only public fixture DTOs plus roles and hashes, not raw host prompts.
import fs from "node:fs";
import {createHash} from "node:crypto";
const hash = x => createHash("sha256").update(x).digest("hex");
const tool = "og_compare_memory_evidence", summary = "OFFLINE-COMPACTION-SUMMARY";
function strings(x) {
  if (typeof x === "string") return [x];
  if (Array.isArray(x)) return x.flatMap(strings);
  return x && typeof x === "object" ? Object.values(x).flatMap(strings) : [];
}
export function createLocalStub() {
  return {languageModel: model => ({
    specificationVersion:"v3", provider:"local-only",modelId:model,supportedUrls:{},
    doStream: async opts => {
      const cells = [], msgs = opts.prompt;
      for (const m of msgs) for (const p of (Array.isArray(m.content)?m.content:[m.content])) {
        for (const s of strings(p)) {
          let dto; try {dto=JSON.parse(s);} catch {continue;}
          if (dto?.earlier?.known_cut === 14 && dto?.later?.known_cut === 20)
            cells.push({role:m.role,id:p?.toolCallId,name:p?.toolName,sha256:hash(s),dto});
        }
      }
      const words=msgs.flatMap(m=>strings(m.content)), flat=words.join("\n");
      const tools=opts.tools?.map(t=>t.name)??[];
      const wants = model!=="summary" && flat.includes(summary) && !flat.includes("MCP-RESTART") &&
        !msgs.some(m=>m.role==="tool") && tools.includes(tool) && !flat.includes("SCRUBBED-ONLY-CALL");
      fs.appendFileSync(process.env.OG_LOCAL_RECEIPTS, JSON.stringify({model, toolListed:tools.includes(tool), requested:wants, hasSummary:flat.includes(summary), hasMarker:flat.includes("MCP-RESTART"), cells})+"\n");
      const body=wants?[{type:"tool-call",toolCallId:"SCRUBBED-ONLY-CALL",toolName:tool,input:JSON.stringify({claim_key:"brief",valid_at:50,earlier_known_cut:14,later_known_cut:20})}]:
        [{type:"text-start",id:"fixed"},{type:"text-delta",id:"fixed",delta:model==="summary"?summary:"LOCAL-STUB-RESPONDED"},{type:"text-end",id:"fixed"}];
      const count=words.reduce((n,s)=>n+(s.match(/\S+/g)||[]).length,0);
      return {stream:new ReadableStream({start(c){for(const x of [{type:"stream-start",warnings:[]},...body,{type:"finish",usage:{inputTokens:{total:count,noCache:count},outputTokens:{total:1,text:1}},finishReason:{unified:wants?"tool-calls":"stop",raw:wants?"tool_calls":"stop"}}])c.enqueue(x);c.close();}})};
    }
  })};
}
