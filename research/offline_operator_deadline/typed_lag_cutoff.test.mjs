import assert from "node:assert/strict";
import test from "node:test";
import { createInertTypedLagCutoff } from "./typed_lag_cutoff.mjs";

const token = () => Object.freeze({});
const paragraph = { tag: "p", text: "Pending · current evidence unavailable." };
const wrapper = Buffer.from('{"headline":"Pending · current evidence unavailable.","kind":"evidence"}\n');
const facts = ["PUBLICATION_LAG", 6, 8, true, true, false];

function fixture() {
  let tick = 0, onClock;
  const p = createInertTypedLagCutoff({
    now: () => { onClock?.(); return tick; },
    attemptMs: 200,
    plans: [["first", [["stock", 120]]], ["second", [["stock", 120]]]],
  });
  return { ...p, at(t) { tick = t; }, hook(fn) { onClock = fn; } };
}

function enroll(p, id = "first") {
  const sender = token();
  const ref = p.owner.accept(id, sender), phase = p.owner.beginStage(ref, "stock");
  assert.ok(ref && phase);
  return {
    ref, sender,
    frame: () => p.wrapperObserver.complete(ref, sender, wrapper, true, 0),
    witness: () => p.lagWitness.verified(ref, token(), ...facts),
    close: () => p.stockCoverage.closed(ref, token()),
    finish: () => p.owner.finishStage(ref, phase.token, "COMPLETED"),
  };
}

function stage(p, run) {
  assert.equal(run.frame(), true);
  assert.equal(run.witness(), true);
  assert.equal(run.close(), true);
  assert.equal(run.finish(), true);
  const permit = p.owner.stageLag(run.ref);
  assert.ok(permit);
  return permit;
}

for (const edge of [199, 200, 201]) {
  test(`separately staged genuine lag at owner clock ${edge} with cutoff 200`, () => {
    const p = fixture(), run = enroll(p);
    p.at(22);
    const permit = stage(p, run), before = p.reader.read();
    assert.deepEqual(before, { view: null, commits: 0 });
    p.at(edge);
    assert.equal(p.owner.publishLag(run.ref, permit), edge === 199);
    if (edge !== 199) {
      assert.equal(p.reader.read(), before);
      assert.equal(p.owner.status(run.ref).outcome, "OWNER_DEADLINE_EXPIRED");
    } else {
      const read = p.reader.read();
      assert.deepEqual(read, { view: paragraph, commits: 1 });
      assert.deepEqual(Object.keys(read.view).sort(), ["tag", "text"]);
      assert.ok(Object.isFrozen(read) && Object.isFrozen(read.view));
      assert.equal(p.owner.publishLag(run.ref, permit), false);
      assert.equal(p.reader.read(), read);
    }
  });
}

test("exact LF/EOF/exit, full lag lineage and independent stock closure are separate", () => {
  const invalidFrames = [
    [wrapper, false, 0],
    [Buffer.from(wrapper.subarray(0, -1)), true, 0],
    [wrapper, true, 2],
    [Buffer.from('{"headline":"Evidence withheld.","kind":"evidence"}\n'), true, 0],
    [Buffer.from('{"code":"OFFLINE_LAUNCH_FAILED","kind":"launch_failure","message":"The offline review did not complete. Contact the workflow owner."}\n'), true, 2],
  ];
  for (const [body, eof, exit] of invalidFrames) {
    const p = fixture(), run = enroll(p);
    assert.equal(p.wrapperObserver.complete(run.ref, run.sender, body, eof, exit), false);
    assert.equal(p.owner.stageLag(run.ref), null);
    assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
  }

  for (const missing of ["lineage", "closure"]) {
    const p = fixture(), run = enroll(p);
    assert.equal(run.frame(), true);
    assert.equal(run.finish(), true);
    if (missing === "lineage") {
      assert.equal(run.close(), true);
      assert.equal(p.lagWitness.verified(run.ref, token(), "PUBLICATION_LAG", 6, 8, false, true, false), false);
      assert.equal(p.lagWitness.verified(run.ref, token(), "PUBLICATION_LAG", 6, 8, true, false, false), false);
      assert.equal(p.lagWitness.verified(run.ref, token(), "PUBLICATION_LAG", 6, 8, true, true, true), false);
    } else {
      assert.equal(run.witness(), true);
    }
    assert.equal(p.owner.stageLag(run.ref), null);
    assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
  }
});

test("copied permit, wrong attempt and wrong wrapper cannot commit or consume a valid lag", () => {
  const p = fixture(), q = fixture(), a = enroll(p), b = enroll(q);
  assert.equal(p.wrapperObserver.complete(a.ref, b.sender, wrapper, true, 0), false);
  const pa = stage(p, a), pb = stage(q, b);
  const before = p.reader.read();
  assert.equal(p.owner.publishLag(a.ref, { ...pa }), false);
  assert.equal(p.owner.publishLag(a.ref, pb), false);
  assert.equal(p.owner.publishLag(b.ref, pa), false);
  assert.equal(p.reader.read(), before);
  assert.equal(p.owner.publishLag(a.ref, pa), true);
});

test("a complete typed stage does not invent timing finish, and pending withdrawal denies", () => {
  const p = fixture(), run = enroll(p);
  assert.equal(run.frame(), true);
  assert.equal(run.witness(), true);
  assert.equal(run.close(), true);
  const permit = p.owner.stageLag(run.ref);
  assert.ok(permit);
  assert.equal(p.owner.publishLag(run.ref, permit), false);
  assert.equal(run.finish(), true);
  assert.equal(p.lagWitness.withhold(run.ref), true);
  assert.equal(p.owner.publishLag(run.ref, permit), false);
  assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
});

test("independent cleanup plus successor start leaves stale lag no clearing or retry permission", () => {
  const p = fixture(), a = enroll(p);
  const pa = stage(p, a);
  p.at(200);
  assert.equal(p.owner.publishLag(a.ref, pa), false);
  assert.equal(p.owner.accept("second", token()), null);
  assert.equal(p.cleanup.confirm(a.ref, "PARTIAL"), false);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  assert.equal(p.owner.accept("first", token()), null);
  p.at(201);
  const b = enroll(p, "second"), pb = stage(p, b);
  assert.equal(p.owner.publishLag(b.ref, pb), true);
  const sentinel = p.reader.read();
  assert.equal(p.owner.publishLag(a.ref, pa), false);
  assert.equal(p.owner.publishLag(b.ref, pa), false);
  assert.equal(p.lagWitness.withhold(a.ref), false);
  assert.equal(p.owner.cancel(a.ref), false);
  assert.equal(p.reader.read(), sentinel);
});

test("final clock callback sees only the previous snapshot, with no intervening publish", () => {
  const p = fixture(), a = enroll(p), permit = stage(p, a);
  const before = p.reader.read();
  let calls = 0;
  p.hook(() => {
    calls++;
    assert.equal(p.reader.read(), before);
    assert.equal(p.owner.publishLag(a.ref, permit), false);
  });
  assert.equal(p.owner.publishLag(a.ref, permit), true);
  assert.equal(calls, 1);
  assert.deepEqual(p.reader.read(), { view: paragraph, commits: 1 });
});
