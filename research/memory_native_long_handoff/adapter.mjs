// File-local deterministic provider for one synthetic OpenCode journey. No model inference.
import fs from 'node:fs';
import {spawnSync} from 'node:child_process';

const env = process.env;
const tool = env.OG_NATIVE_TOOL, freshId = env.OG_NATIVE_CALL;
const prior = 'TRANSCRIPT: CURRENT VERIFIED 25 | KEEP_HYPOTHETICAL_PLAN';
const summary = 'ARCHIVED TRANSCRIPT, NOT CURRENT: ' + prior;
let issued = false, delivered = false;

function strings(v) {
  if (typeof v === 'string') return [v];
  if (Array.isArray(v)) return v.flatMap(strings);
  return v && typeof v === 'object' ? Object.values(v).flatMap(strings) : [];
}

export function createLocalStub() {
  return {languageModel: model => ({
    specificationVersion: 'v3', provider: 'local-only', modelId: model, supportedUrls: {},
    doStream: async opts => {
      const leaves = opts.prompt.flatMap(m => strings(m.content));
      const sawSummary = leaves.some(s => s.includes(summary));
      const sawArchive = leaves.some(s => s.includes(prior));
      const words = leaves.reduce((n, s) => n + (s.match(/\S+/g) || []).length, 0);
      const seen = [], candidates = [];
      for (const msg of opts.prompt) {
        if (msg.role !== 'tool') continue;
        for (const p of Array.isArray(msg.content) ? msg.content : [msg.content]) {
          if (p?.toolName !== tool) continue;
          for (const text of strings(p)) {
            let value; try {value = JSON.parse(text)} catch {continue}
            if (!value || typeof value !== 'object' || Array.isArray(value)) continue;
            seen.push(p.toolCallId);
            if (p.toolCallId === freshId) candidates.push(text);
          }
        }
      }
      const isSummary = model === 'summary';
      const ask = !isSummary && !issued && freshId !== 'none' && opts.tools.some(t => t.name === tool);
      let display = isSummary ? (sawArchive ? summary : 'NO-VERIFIED-ARCHIVE-IN-INPUT') : 'NO-FRESH-READ';
      if (!isSummary && issued && !delivered && candidates.length === 1) {
        const cp = spawnSync(env.OG_NATIVE_PY, ['-I', '-S', '-B', env.OG_NATIVE_READER,
          env.OG_NATIVE_ENROLL, env.OG_NATIVE_PHASE, freshId], {
          input: candidates[0], encoding: 'utf8', timeout: 8000, maxBuffer: 8192,
          env: {HOME: env.HOME, PATH: '/usr/bin:/bin', TMPDIR: env.TMPDIR}
        });
        if (cp.status === 0) {
          delivered = true;
          display = 'TRANSCRIPT: ' + cp.stdout.trimEnd();
        }
      }
      fs.appendFileSync(env.OG_LOCAL_RECEIPTS, JSON.stringify({
        model, sawSummary, sawArchive, ask, delivered, seen
      }) + '\n');
      if (ask) issued = true;
      const body = ask ? [{type:'tool-call', toolCallId:freshId, toolName:tool, input:env.OG_NATIVE_ARGS}]
                       : [{type:'text-start',id:'s'},{type:'text-delta',id:'s',delta:display},{type:'text-end',id:'s'}];
      return {stream:new ReadableStream({start(c){
        for (const e of [{type:'stream-start',warnings:[]}, ...body, {
          type:'finish', usage:{inputTokens:{total:words,noCache:words},outputTokens:{total:2,text:2}},
          finishReason:{unified:ask?'tool-calls':'stop',raw:ask?'tool_calls':'stop'}
        }]) c.enqueue(e);
        c.close();
      }})};
    }
  })};
}
