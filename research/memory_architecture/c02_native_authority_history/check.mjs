import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';import {history} from './history.mjs';
const a=history(1),b=history(2);
assert.deepEqual(a,JSON.parse(readFileSync(new URL('./cut-1.json',import.meta.url))));assert.deepEqual(b,JSON.parse(readFileSync(new URL('./cut-2.json',import.meta.url))));
assert.deepEqual(a.evidence,[b.evidence[0]]);assert.equal(b.evidence[1].previous_event_sha256,a.evidence[0].event_sha256);
assert.equal(a.historical_facts.locally_revoked_at_cut,false);assert.equal(a.historical_facts.local_disposition_at_cut,'held');
assert.equal(b.historical_facts.locally_revoked_at_cut,true);assert.equal(b.historical_facts.local_disposition_at_cut,'cancelled');
for(const x of [a,b]){assert.equal(x.historical_facts.approval_events_observed,0);assert.equal(x.historical_facts.revocation_actor,null);
  assert.equal(x.proof_boundaries.retained_order_approval_assertion,null);assert.equal(x.new_request.permission_from_this_history,false);assert.deepEqual(x.side_effects,[]);}
assert.throws(()=>history(3),/UNENROLLED_NATIVE_CUT/);console.log('Two actual native observations matched. No local approval at either cut. Unknown cut refused.');
