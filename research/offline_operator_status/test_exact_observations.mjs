import assert from "node:assert/strict";
import test from "node:test";
import { createNonverifiedPresentation, LANE } from "./nonverified.mjs";

const ref = () => Object.freeze({});
const encode = text => Uint8Array.from(new TextEncoder().encode(text));
const unavailable = () => encode('{"headline":"Pending · current evidence unavailable.","kind":"evidence"}\n');
const withheld = () => encode('{"headline":"Evidence withheld.","kind":"evidence"}\n');
const rawChild = () => encode('{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}');
const failure = () => encode('{"code":"OFFLINE_LAUNCH_FAILED","kind":"launch_failure","message":"The offline review did not complete. Contact the workflow owner."}\n');
const ordinaryOffset = raw => new Uint8Array(Uint8Array.from([7, ...raw, 9]).buffer, 1, raw.length);

function stock(m = createNonverifiedPresentation()) {
  const wrapper = ref(), generation = m.owner.begin(LANE.STOCK, wrapper), witness = ref();
  const observe = (args = {}, scope = generation, source = witness) => {
    const data = { code: "PUBLICATION_LAG", publication: 6, writer: 8, prefix: true, pointer: true, packet: false, ...args };
    return m.lagWitness.verified(scope, source, data.code, data.publication, data.writer, data.prefix, data.pointer, data.packet);
  };
  assert.equal(m.wrapperObserver.complete(generation, wrapper, unavailable(), true, 0), true);
  assert.equal(m.stockCoverage.closed(generation, ref()), true);
  return { m, generation, observe, witness };
}
function foreign(m = createNonverifiedPresentation()) {
  const wrapper = ref(), generation = m.owner.begin(LANE.FOREIGN, wrapper), child = ref(), receipt = ref();
  const observe = (args = {}) => {
    const a = { generation, child, receipt, exit: 2, raw: rawChild(), accepted: 0, ...args };
    return m.recipientObserver.refused(a.generation, a.child, a.receipt, a.exit, a.raw, a.accepted);
  };
  assert.equal(m.wrapperObserver.complete(generation, wrapper, withheld(), true, 0), true);
  assert.equal(m.foreignCoverage.closed(generation, child, ref()), true);
  return { m, generation, child, receipt, observe };
}

test("only an exact bounded ordinary byte view is a complete wrapper frame", () => {
  const raw = failure();
  for (const bytes of [Uint8Array.from([0, ...raw]), Uint8Array.from([...raw, 0]), raw.subarray(0, raw.length - 1)]) {
    const m = createNonverifiedPresentation(), wrapper = ref(), generation = m.owner.begin(LANE.STOCK, wrapper);
    assert.equal(m.wrapperObserver.complete(generation, wrapper, bytes, true, 2), false);
    assert.equal(m.owner.take(generation), null);
  }
  const m = createNonverifiedPresentation(), wrapper = ref(), generation = m.owner.begin(LANE.STOCK, wrapper);
  assert.equal(m.wrapperObserver.complete(generation, wrapper, ordinaryOffset(raw), true, 2), true);
  assert.deepEqual(m.owner.take(generation), { tag: "p", text: "The offline review did not complete. Contact the workflow owner." });
});

test("same independent lag identity and facts are a harmless exact replay", () => {
  const x = stock(), old = x.witness;
  assert.equal(x.observe(), true);
  const y = stock(x.m);
  assert.equal(x.observe({ writer: 9 }), false); // old generation
  assert.equal(y.observe({}, y.generation, old), false); // an old unrelated proof ref
  assert.equal(y.observe(), true);
  assert.equal(y.observe(), false);
  assert.deepEqual(y.m.owner.take(y.generation), { tag: "p", text: "Pending · current evidence unavailable." });
  assert.equal(y.m.owner.take(y.generation), null);
});

test("changes to the same witnessed lag facts invalidate the untaken paragraph", () => {
  for (const difference of [{ writer: 9 }, { publication: 7 }, { packet: true }, { code: "RESOLVED" },
    { prefix: false }, { pointer: false }]) {
    const x = stock();
    assert.equal(x.observe(), true);
    assert.equal(x.observe(difference), false);
    assert.equal(x.observe(), false);
    assert.equal(x.m.owner.take(x.generation), null);
  }
});

test("same owned child and exact refusal facts replay by bytes, not backing identity", () => {
  const x = foreign();
  assert.equal(x.observe({ raw: ordinaryOffset(rawChild()) }), true);
  assert.equal(x.observe(), false);
  assert.equal(x.observe({ child: ref(), accepted: 1 }), false);
  assert.equal(x.observe({ generation: ref(), exit: 0 }), false);
  assert.deepEqual(x.m.owner.take(x.generation), { tag: "p", text: "Evidence withheld." });
  assert.equal(x.m.owner.take(x.generation), null);
});

test("same child terminal fact contradiction invalidates an untaken refusal", () => {
  const raw = rawChild();
  for (const difference of [{ exit: 0 }, { accepted: 1 }, { raw: raw.subarray(0, raw.length - 1) },
    { raw: Uint8Array.from([...raw, 10]) }, { receipt: ref() }]) {
    const x = foreign();
    assert.equal(x.observe(), true);
    assert.equal(x.observe(difference), false);
    assert.equal(x.observe(), false);
    assert.equal(x.m.owner.take(x.generation), null);
  }
});

test("an earlier receipt/generation cannot supply or poison new child terminal facts", () => {
  const x = foreign();
  assert.equal(x.observe(), true);
  const y = foreign(x.m);
  assert.equal(x.observe({ exit: 0 }), false);
  assert.equal(y.observe({ receipt: x.receipt, exit: 0 }), false);
  assert.equal(y.m.owner.take(y.generation), null);
  assert.equal(y.observe(), true);
  assert.deepEqual(y.m.owner.take(y.generation), { tag: "p", text: "Evidence withheld." });
});
