// Independently enrolled local producer manifest; no sender or issuer invoked here.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
import {atCut,compare} from './check.mjs';
const base=fileURLToPath(new URL('../paper_revocation_race_v1/',import.meta.url));
const digest=b=>createHash('sha256').update(b).digest('hex');
const pins=readFileSync(base+'pins.txt');
assert.equal(digest(pins),'07c6378165367b6cd0afd1bf3b579c9dd04a234b42cb2b2703b469c06509bb11');
const pinMap=new Map(pins.toString('utf8').trim().split('\n').map(s=>s.split(/\s+/,2).reverse()));
function source(k){
 const rel='cases/'+k+'/',raw=readFileSync(base+rel+'custody.json');
 assert.equal(digest(raw),pinMap.get(rel+'custody.json'));
 const c=JSON.parse(raw);assert.equal(c.physical_sha256,pinMap.get(rel+'receiver.sqlite'));
 assert.equal(c.capture_day,'2030-02-02');assert.equal(c.reservation_unit,'USD_cents');
 return {path:base+rel+'receiver.sqlite',pin:{...c,native_head:c.head},day:c.capture_day};
}
const refs=Object.fromEntries(['race','clean','other'].map(k=>[k,source(k)])),out={};
for(const [k,{path,pin,day}] of Object.entries(refs)){
  const r=atCut(path,pin,day);assert.equal(r.status,'observed_local_ledger_only',JSON.stringify(r));out[k]=r;
  const a=r.accounting;assert.equal(a.all_days_outstanding_held_cents,0);assert.equal(a.day_held_cents,0);
  assert.equal(a.day_charged_to_local_notional_cap_cents,k==='race'?0:40000);assert.equal(a.order_rows,k==='race'?0:1);
  assert.equal(a.day_native_simulated_filled_notional_cents,k==='race'?0:40000);
  assert.equal(a.peak_day_charged_notional_over_native_event_prefixes_cents,k==='race'?0:40000);assert.equal(r.authorization_for_new_use,null);
}
assert.deepEqual(out.race.accounting.authority_transitions,[{kind:'native_revocation',seq:1,closed_held_orders:0,previous_held_cents_all_days:0}]);
for (const k of ['clean','other']){
  const x=compare(refs.race,refs[k],refs.race.day);
  assert.equal(x.status,'unknown');assert.equal(x.reason,'incomparable_native_scope_or_epoch');
}
const negative=atCut(refs.clean.path,refs.race.pin,refs.race.day);assert.equal(negative.status,'unknown');assert.equal(negative.reason,'closed_source_digest_mismatch');
console.log(JSON.stringify({cases:out,incomparable_controls:['race_vs_clean_different_incarnation','race_vs_other_different_scope'],swapped_native_file:negative.reason,
  per_request_denial_from_ledger:null,permission_for_next_request:null,same_book_capacity_combined:null},null,2));
