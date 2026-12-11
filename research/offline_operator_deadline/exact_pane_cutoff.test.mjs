import assert from "node:assert/strict";
import test from "node:test";
import { createInertExactPaneCutoff } from "./exact_pane_cutoff.mjs";

const identity = () => Object.freeze({});
const literal = "Pending · current evidence unavailable.";
const expected = [{ tag: "p", text: literal }];
const provision = line => Buffer.from(line + "\n");
const raw = provision('{"headline":"Pending · current evidence unavailable.","kind":"evidence"}');
const terms = ["PUBLICATION_LAG", 6, 8, true, true, false];

function example() {
  let time = 0, hook;
  const p = createInertExactPaneCutoff({
    now: () => { hook?.(); return time; },
    attemptMs: 200,
    plans: [["a", [["stock", 75]]], ["b", [["stock", 75]]]],
  });
  return {
    ...p,
    tick(t) { time = t; },
    fromClock(fn) { hook = fn; },
    enter(id = "a") {
      const wrapper = identity(), ref = p.owner.accept(id, wrapper);
      assert.ok(ref);
      const s = p.owner.beginStage(ref, "stock");
      assert.ok(s);
      return {
        ref, wrapper,
        bytes: () => p.wrapper.complete(ref, wrapper, raw, true, 0),
        lag: () => p.lag.witnessed(ref, identity(), ...terms),
        closure: () => p.stockClosure.closed(ref, identity()),
        finish: () => p.owner.finishStage(ref, s.token, "COMPLETED"),
      };
    },
    ready(run) {
      assert.equal(run.bytes(), true);
      assert.equal(run.lag(), true);
      assert.equal(run.closure(), true);
      assert.equal(run.finish(), true);
      const proof = p.owner.stageLag(run.ref);
      assert.ok(proof);
      return proof;
    },
  };
}

for (const tick of [199, 200, 201]) {
  test(`exact pane proof staged privately: owner cutoff at 200, callback at ${tick}`, () => {
    const p = example(), a = p.enter();
    const clear = p.reader.snapshot();
    p.tick(50);
    const proof = p.ready(a);
    assert.equal(p.reader.snapshot(), clear, "the exact pane's private writer is not the visible writer");
    p.tick(tick);
    assert.equal(p.owner.exposeLag(a.ref, proof), tick === 199);
    if (tick === 199) {
      const published = p.reader.snapshot();
      assert.deepEqual(published, { rows: expected, publications: 1 });
      assert.ok(Object.isFrozen(published) && Object.isFrozen(published.rows) && Object.isFrozen(published.rows[0]));
      assert.equal(p.owner.exposeLag(a.ref, proof), false);
      assert.equal(p.reader.snapshot(), published);
    } else {
      assert.equal(p.reader.snapshot(), clear);
      assert.equal(p.owner.status(a.ref).outcome, "OWNER_DEADLINE_EXPIRED");
    }
  });
}

test("the exact pane requires independent stock witness and closure; it does not invent a stage finish", () => {
  const p = example(), a = p.enter();
  assert.equal(a.bytes(), true);
  assert.equal(p.owner.stageLag(a.ref), null);
  assert.equal(p.lag.witnessed(a.ref, identity(), "PUBLICATION_LAG", 6, 8, true, false, false), false);
  assert.equal(a.lag(), true);
  assert.equal(p.owner.stageLag(a.ref), null);
  assert.equal(a.closure(), true);
  const proof = p.owner.stageLag(a.ref), before = p.reader.snapshot();
  assert.ok(proof);
  assert.equal(p.owner.exposeLag(a.ref, proof), false);
  assert.equal(p.reader.snapshot(), before);
  assert.equal(a.finish(), true);
  assert.equal(p.owner.exposeLag(a.ref, proof), true);
  assert.deepEqual(p.reader.read(), expected);
});

test("no foreign, operational, incomplete or wrong-wrapper output can produce a row", () => {
  const refusals = [
    [provision('{"headline":"Evidence withheld.","kind":"evidence"}'), true, 0],
    [provision('{"code":"OFFLINE_LAUNCH_FAILED","kind":"launch_failure","message":"The offline review did not complete. Contact the workflow owner."}'), true, 2],
    [raw.subarray(0, -1), true, 0],
    [raw, false, 0],
  ];
  for (const [body, eof, exit] of refusals) {
    const p = example(), a = p.enter(), before = p.reader.snapshot();
    assert.equal(p.wrapper.complete(a.ref, identity(), raw, true, 0), false);
    assert.equal(p.wrapper.complete(a.ref, a.wrapper, body, eof, exit), false);
    assert.equal(p.owner.stageLag(a.ref), null);
    assert.equal(p.reader.snapshot(), before);
  }
});

test("old, cross-owner or copied results cannot clear, publish or detach an already visible successor", () => {
  const p = example(), q = example(), a = p.enter();
  const proofA = p.ready(a);
  assert.equal(p.owner.cancel(a.ref), true);
  assert.equal(p.owner.accept("b", identity()), null);
  assert.equal(p.cleanup.confirm(a.ref, "PARTIAL"), false);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  assert.equal(p.owner.accept("a", identity()), null);
  p.tick(202);
  const b = p.enter("b"), foreign = q.enter();
  const proofB = p.ready(b), foreignProof = q.ready(foreign);
  const empty = p.reader.snapshot();
  assert.equal(p.owner.exposeLag(b.ref, foreignProof), false);
  assert.equal(p.owner.exposeLag(b.ref, { ...proofB }), false);
  assert.equal(p.reader.snapshot(), empty);
  assert.equal(p.owner.exposeLag(b.ref, proofB), true);
  const successor = p.reader.snapshot();
  assert.equal(p.owner.exposeLag(a.ref, proofA), false);
  assert.equal(p.owner.exposeLag(b.ref, proofA), false);
  assert.equal(p.owner.stageLag(a.ref), null);
  assert.equal(p.wrapper.complete(a.ref, a.wrapper, raw, true, 0), false);
  assert.equal(p.owner.cancel(a.ref), false);
  assert.equal(p.owner.dispose(a.ref), false);
  assert.equal(p.reader.snapshot(), successor);
  assert.deepEqual(successor, { rows: expected, publications: 1 });
});

test("explicit exact cancel clears, dispose detaches, neither confirms cleanup", () => {
  const p = example(), a = p.enter();
  const proof = p.ready(a);
  assert.equal(p.owner.exposeLag(a.ref, proof), true);
  assert.equal(p.owner.cancel(a.ref), true);
  assert.deepEqual(p.reader.read(), []);
  assert.equal(p.owner.status(a.ref).cleanupConfirmed, false);
  assert.equal(p.owner.dispose(a.ref), true);
  const detached = p.reader.snapshot();
  assert.equal(p.reader.read(), null);
  assert.equal(p.owner.exposeLag(a.ref, proof), false);
  assert.equal(p.owner.dispose(a.ref), false);
  assert.equal(p.reader.snapshot(), detached);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  assert.equal(p.owner.accept("b", identity()), null);
});

test("reentrant final clock sees prior state and cannot clear, dispose or duplicate exposure", () => {
  const p = example(), a = p.enter();
  const proof = p.ready(a), before = p.reader.snapshot();
  let calls = 0;
  p.fromClock(() => {
    calls++;
    assert.equal(p.reader.snapshot(), before);
    assert.equal(p.owner.cancel(a.ref), false);
    assert.equal(p.owner.dispose(a.ref), false);
    assert.equal(p.owner.accept("b", identity()), null);
    assert.equal(p.owner.exposeLag(a.ref, proof), false);
  });
  assert.equal(p.owner.exposeLag(a.ref, proof), true);
  assert.equal(calls, 1);
  assert.deepEqual(p.reader.snapshot(), { rows: expected, publications: 1 });
});

test("an explicit pre-exposure withhold retires only the pending generation", () => {
  const p = example(), a = p.enter();
  const proof = p.ready(a);
  assert.equal(p.lag.withhold(a.ref), true);
  assert.equal(p.owner.exposeLag(a.ref, proof), false);
  assert.deepEqual(p.reader.snapshot(), { rows: [], publications: 0 });
  assert.equal(p.owner.accept("b", identity()), null);
});

test("an expired staged callback is inert across independently admitted successor exposure", () => {
  const p = example(), a = p.enter(), proofA = p.ready(a);
  p.tick(200);
  assert.equal(p.owner.exposeLag(a.ref, proofA), false);
  assert.equal(p.owner.accept("b", identity()), null);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  p.tick(203);
  const b = p.enter("b"), proofB = p.ready(b);
  assert.equal(p.owner.exposeLag(b.ref, proofB), true);
  const sentinel = p.reader.snapshot();
  assert.equal(p.owner.exposeLag(a.ref, proofA), false);
  assert.equal(p.owner.dispose(a.ref), false);
  assert.equal(p.lag.withhold(a.ref), false);
  assert.equal(p.reader.snapshot(), sentinel);
});
