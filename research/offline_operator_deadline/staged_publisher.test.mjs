import assert from "node:assert/strict";
import test from "node:test";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";
import { createInertStagedPublisher } from "./staged_publisher.mjs";

const token = () => Object.freeze({});
const headline = "Pending · verified current evidence.";
function bytes(first = "9 L", second = "<b>literal-text</b>") {
  return Buffer.from(JSON.stringify({
    committed_seq: 7, effective_tick: 409, headline, kind: "evidence",
    required: [
      { end: 4 + first.length, quote: first, start: 4 },
      { end: 2 + second.length, quote: second, start: 2 },
    ],
  }) + "\n");
}

function fixture() {
  let time = 1000, sample;
  const p = createInertStagedPublisher({
    now: () => { sample?.(); return time; },
    attemptMs: 100, plans: [["first", [["stock", 65]]], ["second", [["stock", 65]]]],
  });
  return { ...p, at: t => { time = 1000 + t; }, sample: fn => { sample = fn; } };
}

function launch(p, name = "first") {
  const ref = p.owner.accept(name);
  assert.ok(ref);
  const permit = p.owner.beginStage(ref, "stock");
  assert.ok(permit);
  const a = token(), b = token(), refs = {};
  const start = (role, up, session) =>
    assert.equal(p.supervisor.started(ref, role, refs[role] = token(), up ? refs[up] : null, session), true);
  const reap = role => {
    assert.equal(p.supervisor.reaped(ref, role, refs[role]), true);
    assert.equal(p.coverage.reaped(ref, role, refs[role]), true);
  };
  start(R.LAUNCHER, null, a);
  for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) {
    start(role, R.LAUNCHER, a);
    reap(role);
  }
  start(R.PROBE, R.LAUNCHER, token());
  reap(R.PROBE);
  start(R.NATIVE, R.LAUNCHER, b);
  start(R.MCP, R.NATIVE, b);
  start(R.BRIDGE, R.NATIVE, b);
  start(R.RECIPIENT, R.BRIDGE, b);
  return {
    ref, permit,
    args: [ref, refs[R.LAUNCHER], refs[R.RECIPIENT], token()],
    finish() {
      for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) reap(role);
    },
    seal() { assert.equal(p.coverage.sealClosedCohort(ref, token()), true); },
    finishTiming() {
      assert.equal(p.owner.finishStage(ref, permit.token, "COMPLETED"), true);
    },
  };
}

function offer(p, run, frame = bytes()) {
  const candidate = p.projection.admit(...run.args, frame, 0, null, true);
  assert.ok(candidate);
  assert.equal(p.supervisor.offer(...run.args, candidate), true);
  return candidate;
}

test("the real verified projection stays private until one timely owned commit", () => {
  const p = fixture(), r = launch(p);
  r.finish();
  const raw = bytes(), candidate = offer(p, r, raw);
  bytes("8 L").copy(raw); // Only the unchanged seam's copied byte snapshot qualifies.
  r.seal();
  r.finishTiming();
  const prior = p.reader.read();
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  assert.equal(p.reader.read(), prior);
  p.at(99);
  assert.equal(p.owner.publish(r.ref), true);
  const actual = p.reader.read();
  assert.deepEqual(actual, { commits: 1, view: [
    { tag: "p", textContent: headline },
    { tag: "p", textContent: "Sequence 7 · tick 409" },
    { tag: "pre", textContent: "[4,7) 9 L" },
    { tag: "pre", textContent: "[2,21) <b>literal-text</b>" },
  ] });
  assert.ok(Object.isFrozen(actual) && Object.isFrozen(actual.view) && actual.view.every(Object.isFrozen));
  assert.equal(p.owner.publish(r.ref), false);
  assert.equal(p.reader.read(), actual);
});

test("the real projection staged early cannot appear at or after the owner cutoff", () => {
  for (const tick of [100, 117]) {
    const p = fixture(), r = launch(p);
    r.finish();
    const candidate = offer(p, r);
    r.seal();
    r.finishTiming();
    assert.equal(p.owner.stageVerified(r.ref, candidate), true);
    const before = p.reader.read();
    p.at(tick);
    assert.equal(p.owner.publish(r.ref), false);
    assert.equal(p.reader.read(), before);
    assert.deepEqual(before, { view: null, commits: 0 });
    assert.equal(p.owner.status(r.ref).outcome, "OWNER_DEADLINE_EXPIRED");
  }
});

test("missing exact waits, clean EOF, closure or owner finish cannot leak a card", () => {
  const p = fixture(), r = launch(p);
  assert.equal(p.projection.admit(...r.args, bytes(), 0, null, true), null);
  r.finish();
  assert.equal(p.projection.admit(...r.args, bytes(), 0, null, false), null);
  const candidate = offer(p, r);
  assert.equal(p.owner.stageVerified(r.ref, candidate), false);
  assert.equal(p.owner.publish(r.ref), false);
  r.seal();
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  assert.equal(p.owner.publish(r.ref), false);
  assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
  r.finishTiming();
  assert.equal(p.owner.publish(r.ref), true);
});

test("wrong run and foreign candidate cannot stage, offer or publish", () => {
  const p = fixture(), q = fixture(), r = launch(p), s = launch(q);
  r.finish();
  s.finish();
  const candidate = offer(p, r), foreign = offer(q, s);
  r.seal();
  r.finishTiming();
  assert.equal(p.owner.stageVerified(s.ref, candidate), false);
  assert.equal(p.owner.stageVerified(r.ref, foreign), false);
  assert.equal(p.owner.stageVerified(r.ref, token()), false);
  assert.equal(p.owner.publish(s.ref), false);
  assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  assert.equal(p.owner.publish(r.ref), true);
});

test("same-length fallback and noncanonical frames are refused by the actual validator", () => {
  const p = fixture(), r = launch(p);
  r.finish();
  const good = bytes();
  const bad = Buffer.from(good);
  bad[bad.indexOf("verified")] = "V".charCodeAt(0);
  assert.equal(bad.length, good.length);
  assert.equal(p.projection.admit(...r.args, bad, 0, null, true), null);
  assert.equal(p.projection.admit(...r.args, Buffer.concat([good, Buffer.from("\n")]), 0, null, true), null);
  assert.equal(p.projection.admit(...r.args, good, 2, null, true), null);
  assert.equal(p.owner.publish(r.ref), false);
  assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
});

test("a maximal accepted literal projection is not truncated or re-parsed", () => {
  const p = fixture(), r = launch(p);
  const long = "\\".repeat(4096);
  r.finish();
  const candidate = offer(p, r, bytes(long, long));
  r.seal();
  r.finishTiming();
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  assert.equal(p.owner.publish(r.ref), true);
  assert.equal(p.reader.read().view[2].textContent, "[4,4100) " + long);
  assert.equal(p.reader.read().view[3].textContent, "[2,4098) " + long);
});

test("withdrawn cohort observation between staging and commit stops this and the next run", () => {
  const p = fixture(), r = launch(p);
  r.finish();
  const candidate = offer(p, r);
  r.seal();
  r.finishTiming();
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  const before = p.reader.read();
  assert.equal(p.coverage.lost(r.ref), true);
  assert.equal(p.owner.publish(r.ref), false);
  assert.equal(p.reader.read(), before);
  assert.equal(p.owner.accept("second"), null);
});

test("exact cleanup admits a fresh run; old epoch and late cancelled stage cannot publish", () => {
  const p = fixture(), r = launch(p);
  r.finish();
  const candidate = offer(p, r);
  r.seal();
  r.finishTiming();
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  assert.equal(p.owner.publish(r.ref), true);
  assert.equal(p.owner.accept("second"), null);
  assert.equal(p.cleanup.confirm(r.ref, "PARTIAL"), false);
  assert.equal(p.cleanup.confirm(r.ref, "COMPLETE_OBSERVED"), true);
  assert.equal(p.owner.accept("first"), null);
  const s = launch(p, "second");
  s.finish();
  const next = offer(p, s);
  s.seal();
  s.finishTiming();
  assert.equal(p.owner.stageVerified(r.ref, candidate), false);
  assert.equal(p.owner.stageVerified(s.ref, candidate), false);
  assert.equal(p.owner.stageVerified(s.ref, next), true);
  assert.equal(p.owner.cancel(s.ref), true);
  assert.equal(p.owner.publish(s.ref), false);
  assert.deepEqual(p.reader.read(), { view: null, commits: 1 });
});

test("the clock callback cannot interleave coverage updates during the final commit", () => {
  const p = fixture(), r = launch(p);
  r.finish();
  const candidate = offer(p, r);
  r.seal();
  r.finishTiming();
  assert.equal(p.owner.stageVerified(r.ref, candidate), true);
  const before = p.reader.read();
  let calls = 0;
  p.sample(() => {
    calls++;
    assert.equal(p.reader.read(), before);
    assert.equal(p.coverage.lost(r.ref), false);
    assert.equal(p.owner.cancel(r.ref), false);
  });
  assert.equal(p.owner.publish(r.ref), true);
  assert.equal(calls, 1);
  assert.equal(p.reader.read().commits, 1);
});

test("cancelled before starting uses the existing revocation and explicit never-started route", () => {
  const p = fixture();
  const ref = p.owner.accept("first");
  assert.ok(ref);
  assert.equal(p.coverage.neverStarted(ref, R.LAUNCHER), false);
  assert.equal(p.owner.cancel(ref), true);
  assert.equal(p.owner.publish(ref), false);
  assert.equal(p.cleanup.confirm(ref, "COMPLETE_OBSERVED"), false);
  for (const role of Object.values(R)) assert.equal(p.coverage.neverStarted(ref, role), true);
  assert.equal(p.coverage.sealClosedCohort(ref, token()), true);
  assert.equal(p.cleanup.confirm(ref, "COMPLETE_OBSERVED"), true);
  assert.ok(p.owner.accept("second"));
  assert.deepEqual(p.reader.read(), { view: null, commits: 0 });
});

test("historical coverage correction blocks an unexposed successor projection", () => {
  const p = fixture(), a = launch(p);
  a.finish();
  const first = offer(p, a);
  a.seal();
  a.finishTiming();
  assert.equal(p.owner.stageVerified(a.ref, first), true);
  assert.equal(p.owner.publish(a.ref), true);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  const b = launch(p, "second");
  b.finish();
  const second = offer(p, b);
  b.seal();
  b.finishTiming();
  assert.equal(p.owner.stageVerified(b.ref, second), true);
  const before = p.reader.read();
  assert.equal(p.coverage.lost(a.ref), true);
  assert.equal(p.owner.publish(b.ref), false);
  assert.equal(p.reader.read(), before);
  assert.deepEqual(before, { view: null, commits: 1 });
});
