import assert from "node:assert/strict";
import test from "node:test";
import { createInertFinalPublication } from "./final_publication.mjs";

const CURRENT = "CURRENT_CONTINUITY_VERIFIED";
function fixture() {
  let tick = 1000;
  let onSample = null;
  const p = createInertFinalPublication({
    now: () => {
      if (onSample !== null) onSample();
      return tick;
    },
    attemptMs: 100,
    plans: [["first", [["child", 60]]], ["second", [["child", 60]]]],
  });
  const { owner, verifier } = p;
  return {
    ...p,
    at(n) { tick = 1000 + n; },
    onSample(f) { onSample = f; },
    completed(id, projection = "verified synthetic value") {
      const a = owner.accept(id);
      assert.ok(a);
      const stage = owner.beginStage(a, "child");
      assert.ok(stage);
      assert.equal(owner.finishStage(a, stage.token, "COMPLETED"), true);
      const proof = verifier.bind(a, projection, CURRENT);
      assert.ok(proof);
      return { a, proof };
    },
  };
}

test("an eligible candidate published immediately before the owner cutoff appears once", () => {
  const f = fixture();
  const { a, proof } = f.completed("first");
  f.at(99);
  assert.equal(f.owner.publish(a, proof), true);
  const published = f.reader.read();
  assert.deepEqual(published, { view: "verified synthetic value", commits: 1 });
  assert.ok(Object.isFrozen(published));
  assert.equal(f.owner.publish(a, proof), false);
  f.at(105);
  assert.equal(f.owner.publish(a, proof), false);
  assert.equal(f.reader.read(), published);
});

test("early child completion and child-clock claims cannot authorize publication at or past cutoff", () => {
  for (const edge of [100, 120]) {
    const f = fixture();
    const { a, proof } = f.completed("first");
    const before = f.reader.read();
    f.at(edge);
    const fabricated = Object.freeze({ claimedChildCompletionMs: 5, claimedTimeMs: 50, proof });
    assert.equal(f.owner.publish(a, fabricated), false);
    assert.equal(f.owner.publish(a, proof), false);
    assert.equal(f.reader.read(), before);
    assert.deepEqual(before, { view: null, commits: 0 });
    assert.equal(f.owner.status(a).outcome, "OWNER_DEADLINE_EXPIRED");
  }
});

test("cross-instance and look-alike proof are ignored; cancellation never paints", () => {
  const f = fixture(), g = fixture();
  const { a, proof } = f.completed("first");
  const other = g.completed("first");
  const before = f.reader.read();
  assert.equal(f.owner.publish(a, other.proof), false);
  assert.equal(f.owner.publish(other.a, proof), false);
  assert.equal(f.owner.publish(a, Object.create(null)), false);
  assert.equal(f.owner.cancel(a), true);
  assert.equal(f.owner.publish(a, proof), false);
  assert.equal(f.owner.status(a).outcome, "CANCELLED");
  assert.equal(f.reader.read(), before);
});

test("withheld continuity invalidates a prior proof and cannot rebind this attempt", () => {
  const f = fixture();
  const { a, proof } = f.completed("first");
  const before = f.reader.read();
  assert.equal(f.verifier.withhold(a), true);
  assert.equal(f.verifier.bind(a, "new", CURRENT), null);
  assert.equal(f.owner.publish(a, proof), false);
  assert.equal(f.reader.read(), before);
});

test("unknown continuity cannot mint a proof; malformed projection is not a proof", () => {
  const f = fixture();
  const a = f.owner.accept("first");
  assert.equal(f.verifier.bind(a, {}, CURRENT), null);
  assert.equal(f.verifier.bind(a, "x".repeat(8193), CURRENT), null);
  assert.equal(f.verifier.bind(a, "synthetic", "UNKNOWN"), null);
  assert.equal(f.verifier.bind(a, "synthetic", CURRENT), null);
  assert.equal(f.owner.publish(a, null), false);
  assert.deepEqual(f.reader.read(), { view: null, commits: 0 });
});

test("cleanup is independent; after a new acceptance no previous candidate or display survives", () => {
  const f = fixture();
  const { a, proof } = f.completed("first", "first value");
  assert.equal(f.cleanup.confirm(a, "COMPLETE_OBSERVED"), false);
  assert.equal(f.owner.publish(a, proof), true);
  const first = f.reader.read();
  assert.equal(f.owner.accept("second"), null);
  assert.equal(f.cleanup.confirm(a, "PARTIAL"), false);
  assert.equal(f.reader.read(), first);
  assert.equal(f.cleanup.confirm(a, "COMPLETE_OBSERVED"), true);
  assert.equal(f.owner.accept("first"), null);
  const second = f.completed("second", "second value");
  assert.deepEqual(f.reader.read(), { view: null, commits: 1 });
  assert.equal(f.owner.publish(a, proof), false);
  assert.equal(f.owner.publish(second.a, proof), false);
  assert.equal(f.owner.publish(second.a, second.proof), true);
  assert.deepEqual(f.reader.read(), { view: "second value", commits: 2 });
});

test("clock callback sees only the prior state; cannot interleave a cancellation or proof change", () => {
  const f = fixture();
  const { a, proof } = f.completed("first");
  const old = f.reader.read();
  let observed = 0;
  f.onSample(() => {
    observed++;
    assert.equal(f.reader.read(), old);
    assert.equal(f.owner.cancel(a), false);
    assert.equal(f.verifier.withhold(a), false);
    assert.equal(f.owner.publish(a, proof), false);
  });
  assert.equal(f.owner.publish(a, proof), true);
  assert.equal(observed, 1);
  assert.deepEqual(f.reader.read(), { view: "verified synthetic value", commits: 1 });
});

test("unavailable continuity of the owner clock prevents view mutation after earlier stage completion", () => {
  const f = fixture();
  f.at(10);
  const { a, proof } = f.completed("first");
  const before = f.reader.read();
  f.at(9);
  assert.equal(f.owner.publish(a, proof), false);
  assert.equal(f.owner.status(a).outcome, "CLOCK_UNAVAILABLE");
  assert.equal(f.reader.read(), before);
});

test("verifier proof alone cannot publish while a stage is outstanding", () => {
  const f = fixture();
  const a = f.owner.accept("first");
  const stage = f.owner.beginStage(a, "child");
  const proof = f.verifier.bind(a, "verified synthetic value", CURRENT);
  assert.ok(proof);
  const before = f.reader.read();
  assert.equal(f.owner.publish(a, proof), false);
  assert.equal(f.reader.read(), before);
  assert.equal(f.owner.finishStage(a, stage.token, "COMPLETED"), true);
  assert.equal(f.owner.publish(a, proof), true);
  assert.deepEqual(f.reader.read(), { view: "verified synthetic value", commits: 1 });
});
