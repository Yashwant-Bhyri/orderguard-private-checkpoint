import assert from "node:assert/strict";
import test from "node:test";
import { createInertTypedForeignCutoff } from "./typed_foreign_cutoff.mjs";

const id = () => Object.freeze({});
const frame = Buffer.from('{"headline":"Evidence withheld.","kind":"evidence"}\n');
const childBytes = Buffer.from('{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}');
const foreignKind = "FOREIGN_COHORT_CLOSED";
const empty = { view: null, commits: 0 };
const withheld = { tag: "p", text: "Evidence withheld." };

function fixture(offset = 10) {
  let tick = offset, hook;
  const p = createInertTypedForeignCutoff({
    now() { hook?.(); return tick; },
    attemptMs: 70,
    plans: [["foreign_a", [["transport", 35]]], ["foreign_b", [["transport", 35]]]],
  });
  return { ...p, at(t) { tick = t; }, hook(fn) { hook = fn; } };
}

function begin(p, name = "foreign_a") {
  const wrapper = id(), child = id(), receipt = id(), seal = id();
  const ref = p.owner.accept(name, wrapper);
  assert.ok(ref);
  const phase = p.owner.beginStage(ref, "transport");
  assert.ok(phase);
  return {
    ref, wrapper, child, receipt, seal, phase,
    frame: (raw = frame, eof = true, exit = 0) => p.wrapperObserver.complete(ref, wrapper, raw, eof, exit),
    refused: (raw = childBytes, ingress = 0, exit = 2) =>
      p.recipientObserver.refused(ref, child, receipt, exit, raw, ingress),
    close: (which = child, kind = foreignKind) => p.foreignCoverage.closed(ref, which, seal, kind),
    finish: () => p.owner.finishStage(ref, phase.token, "COMPLETED"),
  };
}
function stage(p, run) {
  assert.equal(run.frame(), true);
  assert.equal(run.refused(), true);
  assert.equal(run.close(), true);
  assert.equal(run.finish(), true);
  const permit = p.owner.stageRefusal(run.ref);
  assert.ok(permit);
  return permit;
}

for (const tick of [79, 80, 81]) {
  test(`owner cutoff 80: fully staged foreign refusal at tick ${tick}`, () => {
    const p = fixture(), a = begin(p);
    p.at(15);
    const permit = stage(p, a), before = p.reader.read();
    assert.deepEqual(before, empty);
    p.at(tick);
    // No observer/status sample before the decisive owner call.
    assert.equal(p.owner.publishRefusal(a.ref, permit), tick === 79);
    if (tick === 79) {
      const snapshot = p.reader.read();
      assert.deepEqual(snapshot, { view: withheld, commits: 1 });
      assert.ok(Object.isFrozen(snapshot) && Object.isFrozen(snapshot.view));
      assert.equal(p.owner.publishRefusal(a.ref, permit), false);
      assert.equal(p.reader.read(), snapshot);
    } else {
      assert.equal(p.reader.read(), before);
      assert.equal(p.owner.status(a.ref).outcome, "OWNER_DEADLINE_EXPIRED");
    }
  });
}

test("wrapper is exact refusal/EOF/exit zero, not a failure or a stock status", () => {
  const failure = Buffer.from('{"code":"OFFLINE_LAUNCH_FAILED","kind":"launch_failure","message":"The offline review did not complete. Contact the workflow owner."}\n');
  const lag = Buffer.from('{"headline":"Pending · current evidence unavailable.","kind":"evidence"}\n');
  for (const [raw, eof, exit] of [[frame, false, 0], [frame.subarray(0, -1), true, 0],
    [frame, true, 2], [failure, true, 2], [lag, true, 0], [childBytes, true, 0]]) {
    const p = fixture(), a = begin(p);
    assert.equal(a.refused() && a.close() && a.finish(), true);
    assert.equal(a.frame(raw, eof, exit), false);
    assert.equal(p.owner.stageRefusal(a.ref), null);
    assert.deepEqual(p.reader.read(), empty);
  }
});

test("separate exact recipient refusal must have no input and cannot be the wrapper", () => {
  for (const [raw, ingress, exit] of [
    [Buffer.concat([childBytes, Buffer.from("\n")]), 0, 2], [childBytes, -0, 2],
    [childBytes, 1, 2], [childBytes, 0, 0], [frame, 0, 2],
  ]) {
    const p = fixture(), a = begin(p);
    assert.equal(a.frame() && a.close() && a.finish(), true);
    assert.equal(a.refused(raw, ingress, exit), false);
    assert.equal(p.owner.stageRefusal(a.ref), null);
    assert.deepEqual(p.reader.read(), empty);
  }
  const p = fixture(), a = begin(p);
  assert.equal(p.recipientObserver.refused(a.ref, a.wrapper, id(), 2, childBytes, 0), false);
  assert.equal(p.recipientObserver.refused(a.ref, a.child, a.phase.token, 2, childBytes, 0), false);
});

test("foreign closure is a distinct observation of the exact refusing child", () => {
  for (const wrong of ["missing", "wrong_child", "stock_kind", "child_alias"]) {
    const p = fixture(), a = begin(p);
    assert.equal(a.frame() && a.refused() && a.finish(), true);
    if (wrong === "wrong_child") assert.equal(a.close(id()), false);
    if (wrong === "stock_kind") assert.equal(a.close(a.child, "STOCK_COHORT_CLOSED"), false);
    if (wrong === "child_alias")
      assert.equal(p.foreignCoverage.closed(a.ref, a.child, a.child, foreignKind), false);
    assert.equal(p.owner.stageRefusal(a.ref), null);
    assert.deepEqual(p.reader.read(), empty);
  }
});

test("copy, wrong attempt and uncompleted timing cannot release a valid stage", () => {
  const p = fixture(), a = begin(p), q = fixture(), b = begin(q);
  assert.equal(a.frame() && a.refused() && a.close(), true);
  const permit = p.owner.stageRefusal(a.ref), other = stage(q, b);
  assert.ok(permit);
  assert.equal(p.owner.publishRefusal(a.ref, permit), false);
  assert.equal(a.finish(), true);
  assert.equal(p.owner.publishRefusal(a.ref, { ...permit }), false);
  assert.equal(p.owner.publishRefusal(a.ref, other), false);
  assert.equal(p.owner.publishRefusal(b.ref, permit), false);
  assert.equal(p.owner.cancel(a.ref), true);
  assert.equal(p.owner.publishRefusal(a.ref, permit), false);
  assert.deepEqual(p.reader.read(), empty);
});

test("trusted foreign-coverage veto can withhold a privately staged refusal", () => {
  const p = fixture(), a = begin(p), permit = stage(p, a);
  assert.equal(p.foreignCoverage.withhold(a.ref), true);
  assert.equal(p.foreignCoverage.withhold(a.ref), false);
  assert.equal(p.owner.publishRefusal(a.ref, permit), false);
  assert.equal(p.owner.accept("foreign_b", id()), null);
  assert.deepEqual(p.reader.read(), empty);
});

test("separate cleanup, no retry and stale calls cannot clear a successor", () => {
  const p = fixture(), a = begin(p), permit = stage(p, a);
  p.at(80);
  assert.equal(p.owner.publishRefusal(a.ref, permit), false);
  assert.equal(p.owner.accept("foreign_b", id()), null);
  assert.equal(p.cleanup.confirm(a.ref, a.seal), false);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  assert.equal(p.owner.accept("foreign_a", id()), null);
  const b = begin(p, "foreign_b"), bPermit = stage(p, b);
  assert.equal(p.owner.publishRefusal(b.ref, bPermit), true);
  const sentinel = p.reader.read();
  assert.equal(p.owner.publishRefusal(a.ref, permit), false);
  assert.equal(p.owner.publishRefusal(b.ref, permit), false);
  assert.equal(p.owner.cancel(a.ref), false);
  assert.equal(p.foreignCoverage.withhold(a.ref), false);
  assert.equal(a.refused(), false);
  assert.equal(a.close(), false);
  assert.equal(p.reader.read(), sentinel);
});

test("last owner-clock callback sees old snapshot; no reentrant mutator", () => {
  const p = fixture(), a = begin(p), permit = stage(p, a), before = p.reader.read();
  p.at(79);
  let reads = 0;
  p.hook(() => {
    reads++;
    assert.equal(p.reader.read(), before);
    assert.equal(p.owner.publishRefusal(a.ref, permit), false);
    assert.equal(p.owner.cancel(a.ref), false);
  });
  assert.equal(p.owner.publishRefusal(a.ref, permit), true);
  assert.equal(reads, 1);
  assert.deepEqual(p.reader.read(), { view: withheld, commits: 1 });
});
