// Smoke existing closed HELD baseline, do not run a sender.
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {atCut} from './check.mjs';
import assert from 'node:assert/strict';
const root=fileURLToPath(new URL('../paper_same_receiver_v1/inputs/',import.meta.url));
const bytes=readFileSync(root+'closure.json');
assert.equal(createHash('sha256').update(bytes).digest('hex'),'62fd5fa675f053d1b929dc82b421a0d39d92310878733df40f41173da317d94f');
const held=atCut(root+'receiver.sqlite',JSON.parse(bytes),'2030-02-02');
assert.equal(held.accounting?.all_days_outstanding_held_cents,40000,JSON.stringify(held));assert.equal(held.authorization_for_new_use,null);
console.log(JSON.stringify(held,null,2));
