// Opt-in offline v3 callback seam candidate. No OpenCode session or launcher admission.
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { isAbsolute } from 'node:path';

const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const token = x => typeof x === 'string' && /^[A-Za-z0-9_.:/-]{1,96}$/u.test(x);
const pin = x => typeof x === 'string' && /^[a-f0-9]{64}$/u.test(x);
const fatal = bytes => new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes);
const limit = 65536;
const toolName = 'fixture_view';
const moduleName = 'research.offline_single_review_receiver.observe_stdin';

function nativeText(output) {
  if (output?.type === 'text' && typeof output.value === 'string') return output.value;
  if (output?.type === 'content' && Array.isArray(output.value) &&
      output.value.length === 1 && output.value[0]?.type === 'text' &&
      typeof output.value[0].text === 'string') return output.value[0].text;
  return null;
}

function admissible(view, exit, run, observed) {
  if (view?.schema !== 'og.single-review.display/v1' ||
      view.evidence_only !== true || view.authorizes_action !== false) return false;
  if (view.status === 'FOREIGN_SCOPE' || view.status === 'WITHHELD_UNVERIFIED') {
    return Object.keys(view).length === 4 &&
           exit === (view.status === 'FOREIGN_SCOPE' ? 0 : 2);
  }
  if (exit !== 0 || view.run_id !== run || view.observed_pickup_sha256 !== observed ||
      view.job_status !== 'pending') return false;
  if (view.status === 'VERIFIED_CURRENT') return Array.isArray(view.required) && view.required.length === 2;
  return view.status === 'CURRENT_EVIDENCE_UNAVAILABLE' &&
         !Object.hasOwn(view, 'required') && !Object.hasOwn(view, 'current_cut');
}

// Config and observation pins originate from the trusted synthetic harness,
// never from the callback. The caller creates one instance for an issued call.
export function issuedCallbackReceiver({ run, ticket, python, root, enrollment, enrollmentPin,
                                         observation, observationPin }) {
  if (!token(run) || !token(ticket) || !pin(enrollmentPin) || !pin(observationPin) ||
      ![python, root, enrollment, observation].every(p => typeof p === 'string' && isAbsolute(p))) {
    throw new TypeError('invalid synthetic receiver configuration');
  }
  let spent = false;
  return prompt => {
    if (spent) return { state: 'INELIGIBLE' };
    if (!Array.isArray(prompt)) return { state: 'UNVERIFIED' };
    const parts = [];
    for (const message of prompt) {
      if (message?.role !== 'tool') continue;
      for (const part of Array.isArray(message.content) ? message.content : [message.content]) {
        if (part?.toolCallId === ticket) parts.push(part);
      }
    }
    if (!parts.length) return { state: 'INELIGIBLE' };
    spent = true; // No repeat after a matching, ambiguous, or failed attempt.
    const part = parts[0];
    const contents = parts.length === 1 && part.toolName === toolName ? nativeText(part.output) : null;
    if (contents === null || Buffer.byteLength(contents) > limit) return { state: 'UNVERIFIED' };
    const raw = Buffer.from(contents, 'utf8');
    if (!raw.length || fatal(raw) !== contents) return { state: 'UNVERIFIED' };
    const callbackDigest = sha(raw);
    const child = spawnSync(python, ['-E', '-s', '-B', '-m', moduleName,
      '--run-id', run, '--enrollment', enrollment, '--enrollment-sha256', enrollmentPin,
      '--observation', observation, '--observation-sha256', observationPin], {
      cwd: root, env: { PATH: '/usr/bin:/bin', LANG: 'C' },
      input: raw, timeout: 5000, maxBuffer: 131072,
    });
    const attempt = { callbackDigest, callbackBytes: raw.length, exit: child.status };
    try {
      if (child.error || child.signal || ![0, 2].includes(child.status)) throw new Error();
      const ingress = JSON.parse(fatal(child.stderr));
      if (!ingress || Object.keys(ingress).length !== 2 ||
          ingress.input_sha256 !== callbackDigest || ingress.bytes_read !== raw.length) throw new Error();
      const view = JSON.parse(fatal(child.stdout));
      if (!admissible(view, child.status, run, callbackDigest)) throw new Error();
      return { state: 'OBSERVED', ...attempt, stdinDigest: ingress.input_sha256,
        stdinBytes: ingress.bytes_read, stdoutDigest: sha(child.stdout), stdout: child.stdout, view };
    } catch {
      return { state: 'UNVERIFIED', ...attempt };
    }
  };
}
