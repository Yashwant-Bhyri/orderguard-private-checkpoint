// Signed identity of an actual L8 held event, not authority, advice, or evidence of delivery.
import { createHash, randomBytes, sign, verify, type KeyObject } from 'node:crypto';
import type { DatabaseSync } from 'node:sqlite';
import { verifyLedgerDb, type LedgerHead } from './ledger-verify.js';
import type { OriginalScope } from './paper-execution-original.js';

const TAG = 'orderguard.local-paper.held-review.v1';
const id = (x: unknown) => typeof x === 'string' && /^[A-Za-z0-9._:-]{1,128}$/.test(x);
const hash = (x: unknown) => typeof x === 'string' && /^[a-f0-9]{64}$/.test(x);
const opaque = (x: unknown) => typeof x === 'string' && /^[a-f0-9]{32}$/.test(x);
function requireMatch(ok: unknown): asserts ok { if (!ok) throw Error('Local paper review does not match the witness.'); }

export function parseHeldReviewScope(value: unknown): OriginalScope {
  requireMatch(value && typeof value === 'object' && !Array.isArray(value));
  const { tenantId, bookId, ledgerId, parentId, mandateId, sourceKeySha256 } = value as OriginalScope;
  requireMatch(Object.keys(value).length === 6 && id(tenantId) && id(bookId) && opaque(ledgerId) &&
    id(parentId) && id(mandateId) && hash(sourceKeySha256));
  return { tenantId, bookId, ledgerId, parentId, mandateId, sourceKeySha256 };
}
type HeldOrder = { orderId: string; clientOrderId: string; actionHash: string };
type HeldEvent = { seq: number; previousHash: string };

function body(s: OriginalScope, order: HeldOrder, held: HeldEvent, reviewId: string) {
  requireMatch(id(order.orderId) && id(order.clientOrderId) && hash(order.actionHash) && opaque(reviewId) &&
    Number.isSafeInteger(held.seq) && held.seq > 0 && hash(held.previousHash));
  return { type: TAG, scope: parseHeldReviewScope(s), reviewId, order, held };
}
// Canonical form is a fixed tuple, never insertion order of an arbitrary object from SQLite.
function signingBytes(b: ReturnType<typeof body>) {
  const { scope: s, order: o, held: h } = b;
  return Buffer.from(JSON.stringify([b.type, s.tenantId, s.bookId, s.ledgerId, s.parentId, s.mandateId,
    s.sourceKeySha256, b.reviewId, o.orderId, o.clientOrderId, o.actionHash, h.seq, h.previousHash]));
}
export function issueHeldReview(key: KeyObject, s: OriginalScope, order: HeldOrder, held: HeldEvent) {
  const record = body(s, order, held, randomBytes(16).toString('hex'));
  return { body: record, signature: sign(null, signingBytes(record), key).toString('base64url') };
}
export type HeldReviewRead = { scope: OriginalScope; trustedPublicKey: KeyObject; reviewId: string; exactHead: LedgerHead };
/** Exact-head stock read. No fallback to a look-alike order, existential historical witness, or current mandate. */
export function readHeldReview(db: DatabaseSync, q: HeldReviewRead) {
  const withheld = { status: 'unavailable' as const, identity: null, actionAuthority: false };
  let begun = false;
  try {
    requireMatch(opaque(q.reviewId) && Number.isSafeInteger(q.exactHead?.seq) && q.exactHead.seq > 0 && hash(q.exactHead.hash));
    const scope = parseHeldReviewScope(q.scope), pub = q.trustedPublicKey;
    requireMatch(pub.type === 'public' && pub.asymmetricKeyType === 'ed25519' &&
      createHash('sha256').update(pub.export({type:'spki', format:'der'})).digest('hex') === scope.sourceKeySha256);
    db.exec('BEGIN'); begun = true;
    const meta = (k: string) => db.prepare('SELECT v FROM meta WHERE k=?').get(k)?.v;
    requireMatch(meta('schema') === '2' && meta('mandate_id') === scope.mandateId &&
      JSON.stringify(parseHeldReviewScope(JSON.parse(String(meta('paper_execution_source_v1'))))) === JSON.stringify(scope));
    const policy = JSON.parse(String(meta('paper_policy')));
    requireMatch(policy.ledgerId === scope.ledgerId && policy.parentId === scope.parentId);
    const checked = verifyLedgerDb(db, { mandateId: scope.mandateId, expectHead: q.exactHead });
    requireMatch(checked.ok && checked.head.seq === q.exactHead.seq && checked.head.hash === q.exactHead.hash);
    const rows = db.prepare(`SELECT e.*, o.client_order_id, o.action_hash FROM events e
      JOIN orders o ON o.seq=e.seq AND o.order_id=e.order_id
      WHERE e.type='held' AND json_extract(e.payload,'$.paperHeldReviewV1.body.reviewId')=?`).all(q.reviewId);
    requireMatch(rows.length === 1);
    const row = rows[0]!, raw = JSON.parse(String(row.payload)).paperHeldReviewV1;
    const expected = body(scope, { orderId: String(row.order_id), clientOrderId: String(row.client_order_id), actionHash: String(row.action_hash) },
      { seq: Number(row.seq), previousHash: String(row.prev_hash) }, q.reviewId);
    requireMatch(raw && typeof raw.signature === 'string' && /^[A-Za-z0-9_-]{86}$/.test(raw.signature) &&
      // Exactly the producer's shape, no unauthenticated extension fields.
      JSON.stringify(raw.body) === JSON.stringify(expected) &&
      verify(null, signingBytes(expected), pub, Buffer.from(raw.signature, 'base64url')));
    return { status: 'verified_historical_hold' as const,
      identity: { scope, reviewId: q.reviewId, ...expected.order,
        heldEvent: { seq: expected.held.seq, hash: String(row.hash) }, exactNativeHead: checked.head },
      signature: raw.signature as string, actionAuthority: false };
  } catch {
    return withheld;
  } finally { if (begun) db.exec('ROLLBACK'); }
}
