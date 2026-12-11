import assert from "node:assert/strict";
import { MODE, createInertMixedPaneCutoff } from "../offline_operator_deadline/mixed_pane_cutoff.mjs";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";

const BASE = "81a393c1667a3b3a07d7616e77d2a82251c2953c";
const ref = () => Object.freeze({});
const raw = value => Buffer.from(JSON.stringify(value) + "\n");
const pending = "Pending · current evidence unavailable.";
const verified = "Pending · verified current evidence.";
const frames = Object.freeze({
  lag: raw({ headline: pending, kind: "evidence" }),
  verified: raw({
    committed_seq: 12, effective_tick: 731, headline: verified, kind: "evidence",
    required: [{ end: 9, quote: "18 cc", start: 4 }, { end: 11, quote: "<note>.", start: 4 }],
  }),
});
const literal = Object.freeze({
  lag: [{ tag: "p", text: pending }],
  verified: [
    { tag: "p", text: verified }, { tag: "p", text: "Sequence 12 · tick 731" },
    { tag: "pre", text: "[4,9) 18 cc" }, { tag: "pre", text: "[4,11) <note>." },
  ],
});

function fixture() {
  let tick = 10;
  const scopes = { lag: ref(), verified: ref() };
  const pane = createInertMixedPaneCutoff({
    now: () => tick,
    attemptMs: 200,
    cases: [MODE.LAG, MODE.VERIFIED].map(mode => ({
      id: mode, mode, scope: scopes[mode], phases: [["collect", 140], ["assemble", 70]],
    })),
  });
  function prepare(mode) {
    const wrapper = mode === MODE.LAG ? ref() : null;
    const attempt = pane.owner.accept(mode, wrapper);
    assert.ok(attempt);
    tick += 20;
    const collect = pane.owner.beginStage(attempt, "collect");
    assert.ok(collect);
    let candidate = null;
    if (mode === MODE.LAG) {
      assert.equal(pane.lag.wrapper(attempt, wrapper, frames.lag, true, 0), true);
      assert.equal(pane.lag.witnessed(attempt, scopes.lag, ref(), "PUBLICATION_LAG", 10, 12, true, true, false), true);
      assert.equal(pane.lag.closed(attempt, scopes.lag, ref()), true);
    } else {
      const a = ref(), b = ref(), identities = new Map();
      const supervisor = pane.verified.supervisor, coverage = pane.verified.coverage;
      const start = (role, parent, session) => {
        const proc = ref();
        identities.set(role, proc);
        assert.equal(supervisor.started(attempt, role, proc, parent === null ? null : identities.get(parent), session), true);
      };
      const reap = role => {
        const proc = identities.get(role);
        assert.equal(supervisor.reaped(attempt, role, proc), true);
        assert.equal(coverage.reaped(attempt, role, proc), true);
      };
      start(R.LAUNCHER, null, a);
      for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) { start(role, R.LAUNCHER, a); reap(role); }
      start(R.PROBE, R.LAUNCHER, ref()); reap(R.PROBE);
      start(R.NATIVE, R.LAUNCHER, b);
      start(R.MCP, R.NATIVE, b);
      start(R.BRIDGE, R.NATIVE, b);
      start(R.RECIPIENT, R.BRIDGE, b);
      for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) reap(role);
      const facts = [identities.get(R.LAUNCHER), identities.get(R.RECIPIENT), ref()];
      candidate = pane.verified.projection.admit(attempt, scopes.verified, ...facts, frames.verified, 0, null, true);
      assert.ok(candidate);
      assert.equal(supervisor.offer(attempt, ...facts, candidate), true);
      assert.equal(coverage.sealClosedCohort(attempt, ref()), true);
    }
    assert.equal(pane.owner.finishStage(attempt, collect.token, "COMPLETED"), true);
    const assemble = pane.owner.beginStage(attempt, "assemble");
    assert.ok(assemble);
    assert.equal(pane.owner.finishStage(attempt, assemble.token, "COMPLETED"), true);
    const proof = pane.owner.stage(attempt, candidate);
    assert.ok(proof);
    assert.deepEqual(pane.reader.read(), []);
    return { attempt, proof };
  }
  return { pane, prepare, at(value) { tick = value; } };
}

function edge(mode, offset, expectVisible) {
  const scenario = fixture();
  const { pane } = scenario;
  const result = scenario.prepare(mode), before = pane.reader.snapshot();
  scenario.at(10 + offset);
  assert.equal(pane.owner.expose(result.attempt, result.proof), expectVisible);
  if (expectVisible) {
    const observed = pane.reader.snapshot();
    assert.deepEqual(observed, { rows: literal[mode], publications: 1 });
    assert.equal(pane.owner.expose(result.attempt, result.proof), false);
    assert.equal(pane.reader.snapshot(), observed);
    return observed.rows.length;
  }
  assert.equal(pane.owner.status(result.attempt)?.outcome, "OWNER_DEADLINE_EXPIRED");
  assert.equal(pane.reader.snapshot(), before);
  return 0;
}

function race(oldMode, nextMode) {
  const { pane, prepare, at } = fixture();
  const old = prepare(oldMode);
  at(210);
  assert.equal(pane.owner.expose(old.attempt, old.proof), false);
  assert.equal(pane.owner.accept(nextMode, nextMode === MODE.LAG ? ref() : null), null);
  assert.equal(pane.cleanup.confirm(old.attempt, "COMPLETE_OBSERVED"), true);
  at(213);
  const next = prepare(nextMode);
  assert.equal(pane.owner.expose(next.attempt, next.proof), true);
  const observed = pane.reader.snapshot();
  assert.deepEqual(observed, { rows: literal[nextMode], publications: 1 });
  assert.equal(pane.owner.expose(old.attempt, old.proof), false);
  assert.equal(pane.owner.expose(next.attempt, old.proof), false);
  assert.equal(pane.owner.cancel(old.attempt), false);
  assert.equal(pane.owner.dispose(old.attempt), false);
  assert.equal(pane.reader.snapshot(), observed);
  return true;
}

export function rehearse() {
  return {
    schema: "orderguard.mixed-pane-synthetic-receipt.v1",
    base: BASE,
    classification: "deterministic_synthetic_fixture_not_live",
    cutoff_ticks: 200,
    rows_at_199: { lag: edge(MODE.LAG, 199, true), verified: edge(MODE.VERIFIED, 199, true) },
    rows_at_200: { lag: edge(MODE.LAG, 200, false), verified: edge(MODE.VERIFIED, 200, false) },
    late_callbacks_unchanged: {
      lag_to_verified: race(MODE.LAG, MODE.VERIFIED),
      verified_to_lag: race(MODE.VERIFIED, MODE.LAG),
    },
  };
}
