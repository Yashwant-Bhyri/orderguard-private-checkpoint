// Deterministic fixture for the actual native callback, never a remote model.
import fs from 'node:fs';
import {createHash} from 'node:crypto';

const env = process.env, tool = 'og_read_src_memory_current';
const marker = 'ARCHIVED-FIXTURE-PROOF-25';
const schema = 'og.memory-native-tool.read/v1';
const tape = value => fs.appendFileSync(env.OG_LOCAL_RECEIPTS, JSON.stringify(value) + '\n');
const digest = text => createHash('sha256').update(text).digest('hex');

function strings(value) {
  if (typeof value === 'string') return [value];
  if (Array.isArray(value)) return value.flatMap(strings);
  return value && typeof value === 'object' ? Object.values(value).flatMap(strings) : [];
}

function eventID() {
  try { return fs.readFileSync(env.OG_REQUIRED_EVENT_FILE, 'utf8').trim(); }
  catch (error) { if (error.code === 'ENOENT') return ''; throw error; }
}

function findTool(prompt, id) {
  const matching = [];
  for (const row of prompt) {
    if (row.role !== 'tool') continue;
    for (const part of Array.isArray(row.content) ? row.content : [row.content]) {
      if (part.toolName !== tool || part.toolCallId !== id) continue;
      for (const text of strings(part)) {
        let value;
        try { value = JSON.parse(text); } catch { continue; }
        if (value?.schema === schema) matching.push({text, value});
      }
    }
  }
  return matching.length === 1 ? matching[0] : null;
}

export function createLocalStub() {
  return {languageModel: model => ({
    specificationVersion: 'v3', provider: 'local-only', modelId: model, supportedUrls: {},
    async doStream(opts) {
      const prompt = opts.prompt, last = prompt.filter(row => row.role === 'user').at(-1);
      const lastUser = strings(last?.content).join('\n');
      const context = prompt.flatMap(row => strings(row.content)).join('\n');
      const event = eventID();
      const phase = lastUser.includes('OG-NATIVE-INITIAL') ? 'initial'
        : lastUser.includes('OG-NATIVE-AFTER-ACK') ? 'after-ack'
        : lastUser.includes('OG-NATIVE-REFRESH') ? 'refresh'
        : event && (lastUser.includes(event) || (
          lastUser.includes('OG-NATIVE-CLI-PICKUP') && context.includes(event)
        )) ? 'notice' : 'ordinary';
      const id = 'og-native-required-' + phase;
      const prior = context.includes(marker);
      let displayed = 'NO-FRESH-PROOF', emitted = false, inputHash = null, status = null;
      const names = (opts.tools || []).map(r => r.name);
      if (['initial','notice','after-ack','refresh'].includes(phase)) {
        const match = findTool(prompt, id);
        if (match) {
          const outer = match.value;
          inputHash = digest(match.text);
          status = outer.status;
          if (outer.status === 'RESOLVED' && outer.authorizes_action === false) {
            if (phase === 'initial') displayed = marker;
            if (phase === 'refresh') displayed = 'FRESH-FIXTURE-PROOF';
          }
        } else if (names.includes(tool)) {
          emitted = true;
        }
      }
      tape({phase, step:emitted ? 'requested-tool' : 'responded', lastContainsEvent:!!event && lastUser.includes(event),
        sawArchive:prior, contextContainsEvent:!!event && context.includes(event), call:emitted || inputHash ? id : null, inputHash, status, toolVisible:names.includes(tool)});
      const body = emitted ? [{type:'tool-call', toolCallId:id, toolName:tool, input:'{}'}]
        : [{type:'text-start',id:'status'},{type:'text-delta',id:'status',delta:displayed},{type:'text-end',id:'status'}];
      return {stream:new ReadableStream({start(controller) {
        const words = (context.match(/\S+/g) || []).length;
        for (const item of [{type:'stream-start',warnings:[]}, ...body, {
          type:'finish', usage:{inputTokens:{total:words,noCache:words},outputTokens:{total:2,text:2}},
          finishReason:{unified:emitted ? 'tool-calls' : 'stop',raw:emitted ? 'tool_calls' : 'stop'}
        }]) controller.enqueue(item);
        controller.close();
      }})};
    }
  })};
}
