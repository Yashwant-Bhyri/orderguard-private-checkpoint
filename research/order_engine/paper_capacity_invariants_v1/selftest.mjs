// Synthetic small transition-algebra tests, NOT a new order or a claim that these events were observed.
import assert from 'node:assert/strict';
import {reconcile,atCut,compare} from './check.mjs';
const d='2030-02-02',prev='2030-02-01';
const held=(seq,id,key,n,rev=0)=>({seq,type:'held',order_id:id,client:key,cents:n,revision:rev});
const filled=(...args)=>({...held(...args),type:'filled'}); // abstract local ledger status only
const row=(seq,id,key,n,status,day=d)=>({seq,order_id:id,client_order_id:key,notional_cents:n,status,day});
const evt=(seq,type,id=null,revision=undefined)=>({seq,type,order_id:id,revision});
// Distinguish a still-counted local prior simulated fill from cross-day and now-cancelled reserves.
const cases=[held(1,'a','one',490),filled(2,'b','two',100),held(3,'c','three',60),evt(4,'revoked')];
const rows=[row(1,'a','one',490,'cancelled'),row(2,'b','two',100,'filled'),row(3,'c','three',60,'cancelled',prev)];
const r=reconcile(cases,rows,d,4,1000,0);
assert.deepEqual([r.day_held_cents,r.day_native_simulated_filled_notional_cents,r.day_cancelled_original_notional_cents,r.day_charged_to_local_notional_cap_cents],[0,100,490,100]);
assert.deepEqual(r.authority_transitions,[{kind:'native_revocation',seq:4,closed_held_orders:2,previous_held_cents_all_days:550}]);
// Refuse contradictory historical arithmetic, typeless/cross-scope arithmetic not silently inferred.
assert.throws(()=>reconcile([...cases,held(5,'x','four',3)],[...rows,row(5,'x','four',3,'held')],d,4,1000,0),/after_native_revocation/);
assert.throws(()=>reconcile([held(1,'a','one',490)],[row(1,'a','one',491,'held')],d,null,1000,0),/creation_not_bound/);
assert.throws(()=>reconcile([evt(1,'policy_activated',null,1),held(2,'a','one',490,0)],[row(2,'a','one',490,'held')],d,null,1000,1),/stale_or_unknown_native_revision/);
const pos=reconcile([evt(1,'policy_activated',null,1),held(2,'a','one',490,1)],[row(2,'a','one',490,'held')],d,null,1000,1);
assert.equal(pos.day_held_cents,490);
// Ending at zero cannot erase a transient overrun under the *pinned* parent ceiling.
assert.throws(()=>reconcile([held(1,'p','p1',680),held(2,'q','q1',680),evt(3,'revoked')],[row(1,'p','p1',680,'cancelled'),row(2,'q','q1',680,'cancelled')],d,3,1000,0),/prefix_exceeds/);
assert.equal(r.peak_day_charged_notional_over_native_event_prefixes_cents,590);
console.log('PASS: model-free integer transition cases; no databases, submits, releases, or external fills.');
