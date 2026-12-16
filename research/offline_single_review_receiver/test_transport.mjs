import { strict as assert } from 'node:assert';
import { createHash } from 'node:crypto';
import { issuedCallbackReceiver } from './transport.mjs';

const { options, controls, available, unavailable } = JSON.parse(process.argv[2]);
const output = text => ({type:'text', value:text});
const part = (value, toolCallId=options.ticket, toolName='fixture_view') => ({ toolName, toolCallId, output:value });
const prompt = (...content) => [{ role:'tool', content }];
const sha = bytes => createHash('sha256').update(bytes).digest('hex');

for (const [label, settings, text, disposition, exit] of [
  ['current', controls.current, available, 'VERIFIED_CURRENT', 0],
  ['pending-lag', controls.lag, unavailable, 'CURRENT_EVIDENCE_UNAVAILABLE', 0],
  ['proven-foreign', controls.foreign, available, 'FOREIGN_SCOPE', 0],
  ['byte-mismatch', controls.current, unavailable, 'WITHHELD_UNVERIFIED', 2],
  ['wrong-run', controls.current, available, 'WITHHELD_UNVERIFIED', 2],
]) {
  const attempt = issuedCallbackReceiver({ ...options, ...settings,
    run: label === 'wrong-run' ? 'different-run' : options.run });
  // Old and non-tool-role payloads are not eligible.
  assert.deepEqual(attempt(prompt(part(output(text), 'old-ticket'))), {state:'INELIGIBLE'});
  assert.deepEqual(attempt([{role:'assistant', content:[part(output(text))]}]), {state:'INELIGIBLE'});
  const result = attempt(prompt(part({type:'content', value:[{type:'text', text}]})));
  assert.equal(result.state, 'OBSERVED');
  assert.equal(result.exit, exit);
  assert.equal(result.view.status, disposition);
  assert.equal(result.callbackDigest, sha(text));
  assert.equal(result.callbackDigest, result.stdinDigest);
  assert.equal(result.callbackBytes, Buffer.byteLength(text));
  assert.equal(result.callbackBytes, result.stdinBytes);
  assert.equal(result.stdoutDigest, sha(result.stdout));
  assert.deepEqual(JSON.parse(result.stdout), result.view);
  assert.equal(result.view.authorizes_action, false);
  assert.ok(!result.stdout.includes('91 lux'));
  if (disposition === 'VERIFIED_CURRENT') {
    assert.deepEqual(result.view.required.map(row=>row.quote), ['47 lux','northern sensor']);
  } else {
    assert.equal(result.view.required, undefined);
    assert.equal(result.view.current_cut, undefined);
  }
  if (label === 'proven-foreign' || exit === 2) assert.equal(result.view.job_id, undefined);
  assert.deepEqual(attempt(prompt(part(output(text)))), {state:'INELIGIBLE'});
  console.log(label + ': observed byte/exit/display agreement, ignored old and duplicate call');
}

for (const badParts of [
  [part(output(available)), part(output(available))],
  [part({type:'content', value:[{type:'text',text:available},{type:'text',text:available}]})],
  [part(output(available), options.ticket, 'other_tool')],
  [part(output(' '.repeat(65537)))],
  [part(output('\ud800'))],
]) {
  const attempt = issuedCallbackReceiver({ ...options, ...controls.current });
  assert.deepEqual(attempt(prompt(...badParts)), {state:'UNVERIFIED'});
  assert.deepEqual(attempt(prompt(part(output(available)))), {state:'INELIGIBLE'});
}
console.log('five ambiguous/invalid matching callbacks: no child, no later rescue');

// A malformed outer prompt carries no identifiable ticket; fail closed
// without spending the fresh ticket. A subsequent matching call is still eligible.
const shapeGuard = issuedCallbackReceiver({ ...options, ...controls.current });
for (const bad of [null, {}, 'invalid', 1, undefined]) {
  assert.deepEqual(shapeGuard(bad), {state:'UNVERIFIED'});
}
const afterShape = shapeGuard(prompt(part(output(available))));
assert.equal(afterShape.state, 'OBSERVED');
assert.equal(afterShape.view.status, 'VERIFIED_CURRENT');
assert.deepEqual(shapeGuard(prompt(part(output(available)))), {state:'INELIGIBLE'});
console.log('malformed outer prompts: typed no-proof; valid next ticket retained');

// The leaf may reject a pin before reading stdin: do not report an ingress receipt.
const early = issuedCallbackReceiver({ ...options, ...controls.current, observationPin:'0'.repeat(64) });
const unread = early(prompt(part(output(available))));
assert.equal(unread.state, 'UNVERIFIED');
assert.equal(unread.exit, 2);
assert.equal(unread.stdinDigest, undefined);
assert.equal(unread.view, undefined);
assert.deepEqual(early(prompt(part(output(available)))), {state:'INELIGIBLE'});
console.log('early refusal: no fabricated byte receipt or display');
