// Local closed synthetic fixture only. Never open ReceiverCore or any writer.
import { createHash } from 'node:crypto';
import { readFileSync, lstatSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { verifyLedgerDb } from '../../../receiver/core/ledger-verify.ts';
export const hash = b => createHash('sha256').update(b).digest('hex');
const validHead = h => h && Number.isSafeInteger(h.seq) && h.seq > 0 && /^[0-9a-f]{64}$/.test(h.hash);
export function checkpoint(bytes, expectedDigest) {
  if (!/^[a-f0-9]{64}$/.test(expectedDigest) || hash(bytes) !== expectedDigest) throw Error('CHECKPOINT_NOT_PINNED');
  const x = JSON.parse(bytes);
  if (x.format !== 'orderguard/synthetic-native-observation-frontier.v1' || typeof x.scope !== 'string' || !x.scope ||
    !Array.isArray(x.heads) || x.heads.length < 1 || x.heads.length > 128 ||
    !x.heads.every((h,i) => validHead(h) && (!i || h.seq > x.heads[i-1].seq))) throw Error('INVALID_CHECKPOINT');
  return x;
}
// obs.coveredPin is the actual native recorded-head inclusion check for a later physical file.
// Equality/strict-prefix tests also require both hashes, not just sequence or mandate.
export function compare(obs, pin) {
  const latest = pin.heads.at(-1);
  if (!obs.verify.ok) return 'INTERNAL_REPLAY_FAILED';
  if (obs.scope !== pin.scope) return 'WRONG_MANDATE';
  const h = obs.verify.head, at = pin.heads.find(x=>x.seq===h.seq);
  if (!validHead(h)) return 'HEAD_OUTSIDE_FIXTURE_CONTRACT';
  if (h.seq === latest.seq) return h.hash === latest.hash ? 'MATCHES_PINNED_FRONTIER' : 'CONFLICTING_HEAD';
  if (h.seq > latest.seq) return obs.coveredPin === true ? 'EXTENDS_PINNED_FRONTIER_TAIL_UNATTESTED' : 'PINNED_ANCESTOR_NOT_PROVEN';
  if (!at) return 'SHORTER_ANCESTRY_UNPROVED';
  return at.hash === h.hash ? 'INTACT_BUT_STALE' : 'CONFLICTING_PREFIX';
}
function closedFile(path) {
  const s = lstatSync(path);
  if (!s.isFile() || s.size > 8*1024*1024 || ['-wal','-shm','-journal','.lock'].some(x=>existsSync(path+x))) throw Error('REQUIRES_CLOSED_STANDALONE_FIXTURE');
  return hash(readFileSync(path));
}
export function inspect(dbPath, pin) {
  const p=resolve(dbPath), sha=closedFile(p), uri=pathToFileURL(p);
  uri.search='?mode=ro&immutable=1';
  const db=new DatabaseSync(uri.href,{readOnly:true});
  let o;
  try {
    const scope=db.prepare("SELECT v FROM meta WHERE k='mandate_id'").get()?.v;
    const replay=verifyLedgerDb(db);
    const scoped = scope===pin.scope ? verifyLedgerDb(db,{mandateId:pin.scope,expectHead:pin.heads.at(-1)}) : null;
    o={source:'fresh_readonly_native_verifyLedgerDb',snapshot_sha256:sha,scope,verify:replay,coveredPin:scoped?.ok??null};
  } finally { db.close(); }
  if (closedFile(p)!==sha) throw Error('CLOSED_FILE_CHANGED');
  return {...o, result:compare(o,pin), expected_scope:pin.scope, expected_head:pin.heads.at(-1), production_completeness:'NOT_ESTABLISHED'};
}
if (process.argv[1] && import.meta.url===pathToFileURL(resolve(process.argv[1])).href) {
  try {
    if(process.argv.length !== 5) throw Error('usage: node guard.mjs CLOSED_FIXTURE.sqlite CHECKPOINT.json TRUSTED_CHECKPOINT_SHA256');
    const [db,fp,sha]=process.argv.slice(2);
    const res=inspect(db,checkpoint(readFileSync(fp),sha));
    console.log(JSON.stringify(res,null,2));
    if(res.result!=='MATCHES_PINNED_FRONTIER') process.exitCode=2;
  } catch(e) { console.error(JSON.stringify({result:'UNVERIFIED',reason:String(e.message)}));process.exitCode=1; }
}
