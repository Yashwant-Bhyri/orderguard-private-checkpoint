import assert from "node:assert/strict";
import test from "node:test";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";
import { MODE, createInertMixedPaneCutoff } from "./mixed_pane_cutoff.mjs";

const id = () => Object.freeze({});
const lagText = "Pending · current evidence unavailable.";
const verifiedText = "Pending · verified current evidence.";
const lagRows = [{ tag: "p", text: lagText }];
const verifiedRows = [
  { tag: "p", text: verifiedText }, { tag: "p", text: "Sequence 7 · tick 409" },
  { tag: "pre", text: "[4,7) 9 L" }, { tag: "pre", text: "[2,14) <b>lit!</b>." },
];
const wire = value => Buffer.from(JSON.stringify(value) + "\n");
const lagFrame = wire({ headline: lagText, kind: "evidence" });
const card = wire({
  committed_seq: 7, effective_tick: 409, headline: verifiedText, kind: "evidence",
  required: [{ end: 7, quote: "9 L", start: 4 }, { end: 14, quote: "<b>lit!</b>.", start: 2 }],
});
const fixture = () => {
  let now = 0, callback;
  const dry = id(), wet = id();
  const p = createInertMixedPaneCutoff({
    now: () => { callback?.(); return now; },
    attemptMs: 200,
    cases: [
      { id: "dry", mode: MODE.LAG, scope: dry, phases: [["stock", 80]] },
      { id: "wet", mode: MODE.VERIFIED, scope: wet, phases: [["stock", 80]] },
    ],
  });
  return { ...p, dry, wet, time(t) { now = t; }, hook(f) { callback = f; } };
};
function lag(p) {
  const sender = id(), ref = p.owner.accept("dry", sender);
  assert.ok(ref);
  const phase = p.owner.beginStage(ref, "stock");
  assert.ok(phase);
  assert.equal(p.lag.wrapper(ref, sender, lagFrame, true, 0), true);
  assert.equal(p.lag.witnessed(ref, p.wet, id(), "PUBLICATION_LAG", 6, 8, true, true, false), false);
  assert.equal(p.lag.witnessed(ref, p.dry, id(), "PUBLICATION_LAG", 6, 8, true, true, false), true);
  assert.equal(p.owner.stage(ref), null);
  assert.equal(p.lag.closed(ref, p.wet, id()), false);
  assert.equal(p.lag.closed(ref, p.dry, id()), true);
  assert.equal(p.owner.finishStage(ref, phase.token, "COMPLETED"), true);
  const proof = p.owner.stage(ref);
  assert.ok(proof);
  return { ref, proof, sender };
}
function verified(p) {
  const ref = p.owner.accept("wet"), a = id(), b = id(), procs = {};
  assert.ok(ref);
  const phase = p.owner.beginStage(ref, "stock");
  assert.ok(phase);
  const start = (role, parent, session) => assert.equal(
    p.verified.supervisor.started(ref, role, procs[role] = id(), parent ? procs[parent] : null, session), true);
  const finish = role => {
    assert.equal(p.verified.supervisor.reaped(ref, role, procs[role]), true);
    assert.equal(p.verified.coverage.reaped(ref, role, procs[role]), true);
  };
  start(R.LAUNCHER, null, a);
  for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) { start(role, R.LAUNCHER, a); finish(role); }
  start(R.PROBE, R.LAUNCHER, id()); finish(R.PROBE);
  start(R.NATIVE, R.LAUNCHER, b);
  start(R.MCP, R.NATIVE, b);
  start(R.BRIDGE, R.NATIVE, b);
  start(R.RECIPIENT, R.BRIDGE, b);
  const result = id(), roles = [procs[R.LAUNCHER], procs[R.RECIPIENT], result];
  assert.equal(p.verified.projection.admit(ref, p.wet, ...roles, card, 0, null, true), null);
  for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) finish(role);
  assert.equal(p.verified.projection.admit(ref, p.dry, ...roles, card, 0, null, true), null);
  assert.equal(p.verified.projection.admit(ref, p.wet, ...roles, card, 0, null, false), null);
  const childBytes = Buffer.from(card);
  const candidate = p.verified.projection.admit(ref, p.wet, ...roles, childBytes, 0, null, true);
  assert.ok(candidate);
  childBytes.fill(0);
  assert.equal(p.verified.supervisor.offer(ref, ...roles, candidate), true);
  assert.equal(p.owner.stage(ref, candidate), null);
  assert.equal(p.verified.coverage.sealClosedCohort(ref, id()), true);
  assert.equal(p.owner.finishStage(ref, phase.token, "COMPLETED"), true);
  const proof = p.owner.stage(ref, candidate);
  assert.ok(proof);
  return { ref, proof, candidate };
}

for (const [first, second, expected] of [[lag, verified, verifiedRows], [verified, lag, lagRows]]) {
  test(`${first.name} late callback cannot mutate exact-pane ${second.name} successor`, () => {
    const p = fixture(), a = first(p);
    p.time(200);
    const empty = p.reader.snapshot();
    assert.equal(p.owner.expose(a.ref, a.proof), false);
    assert.equal(p.reader.snapshot(), empty);
    const next = first === lag ? () => p.owner.accept("wet") : () => p.owner.accept("dry", id());
    assert.equal(next(), null);
    assert.equal(p.cleanup.confirm(a.ref, "PARTIAL"), false);
    assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
    p.time(201);
    const b = second(p);
    assert.equal(p.owner.expose(b.ref, a.proof), false);
    assert.equal(p.owner.expose(b.ref, b.proof), true);
    const sentinel = p.reader.snapshot();
    assert.deepEqual(sentinel, { rows: expected, publications: 1 });
    assert.equal(p.owner.expose(a.ref, a.proof), false);
    assert.equal(p.owner.stage(a.ref, a.candidate), null);
    assert.equal(p.owner.cancel(a.ref), false);
    assert.equal(p.owner.dispose(a.ref), false);
    assert.equal(p.continuity.withhold(a.ref, first === lag ? p.dry : p.wet), false);
    assert.equal(p.reader.snapshot(), sentinel);
  });
}

for (const [admit, expected] of [[lag, lagRows], [verified, verifiedRows]]) {
  test(`${admit.name} uses one final time gate at 199/200/201`, () => {
    for (const time of [199, 200, 201]) {
      const p = fixture(), a = admit(p), before = p.reader.snapshot();
      assert.deepEqual(before, { rows: [], publications: 0 });
      p.time(time);
      assert.equal(p.owner.expose(a.ref, a.proof), time === 199);
      if (time === 199) assert.deepEqual(p.reader.snapshot(), { rows: expected, publications: 1 });
      else assert.equal(p.reader.snapshot(), before);
      const stable = p.reader.snapshot();
      assert.equal(p.owner.expose(a.ref, a.proof), false);
      assert.equal(p.reader.snapshot(), stable);
    }
  });
}

test("only enrolled typed and scoped capabilities may route; authentic withheld coverage is not publishable", () => {
  const p = fixture();
  assert.equal(p.owner.accept("wet", id()), null);
  assert.equal(p.owner.accept("dry"), null);
  const a = verified(p), before = p.reader.snapshot();
  assert.equal(p.lag.wrapper(a.ref, id(), lagFrame, true, 0), false);
  assert.equal(p.continuity.withhold(a.ref, p.dry), false);
  assert.equal(p.verified.coverage.lost(a.ref), true);
  assert.equal(p.owner.expose(a.ref, a.proof), false);
  assert.equal(p.owner.accept("dry", id()), null);
  assert.equal(p.reader.snapshot(), before);
});

test("reentrant clock sees old memory; stale-shaped calls cannot cross the final transition", () => {
  const p = fixture(), a = verified(p), prior = p.reader.snapshot();
  let calls = 0;
  p.hook(() => {
    calls++;
    assert.equal(p.reader.snapshot(), prior);
    assert.equal(p.owner.expose(a.ref, a.proof), false);
    assert.equal(p.owner.dispose(a.ref), false);
    assert.equal(p.continuity.withhold(a.ref, p.wet), false);
  });
  assert.equal(p.owner.expose(a.ref, a.proof), true);
  assert.equal(calls, 1);
  assert.deepEqual(p.reader.snapshot(), { rows: verifiedRows, publications: 1 });
});

test("exact manual disposal detaches a published pane but confirms no cleanup", () => {
  const p = fixture(), a = lag(p);
  assert.equal(p.owner.expose(a.ref, a.proof), true);
  assert.equal(p.owner.dispose(a.ref), true);
  assert.equal(p.reader.read(), null);
  assert.equal(p.owner.status(a.ref).cleanupConfirmed, false);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  assert.equal(p.owner.accept("wet"), null);
});

test("successful verified-to-lag shows only the unavailable row in the same owned pane", () => {
  const p = fixture(), a = verified(p);
  assert.equal(p.owner.expose(a.ref, a.proof), true);
  assert.deepEqual(p.reader.read(), verifiedRows);
  assert.equal(p.owner.accept("dry", id()), null);
  assert.equal(p.cleanup.confirm(a.ref, "COMPLETE_OBSERVED"), true);
  p.time(60);
  const b = lag(p);
  assert.deepEqual(p.reader.snapshot(), { rows: [], publications: 1 });
  assert.equal(p.owner.expose(b.ref, b.proof), true);
  assert.equal(p.owner.expose(a.ref, a.proof), false);
  assert.deepEqual(p.reader.snapshot(), { rows: lagRows, publications: 2 });
});
