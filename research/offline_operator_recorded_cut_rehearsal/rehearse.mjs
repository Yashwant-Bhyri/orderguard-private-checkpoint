import assert from "node:assert/strict";
import { MODE, createInertRecordedCutPane } from "../offline_operator_recorded_cut/initial_copy.mjs";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";

const base = "62a21c886fb5eb60c7da755482fe7c865a89c974";
const ref = () => Object.freeze({});
const wire = value => Buffer.from(JSON.stringify(value) + "\n");
const recorded = "Verified at the recorded cut. Current status not checked.";
const currentWireLabel = "Pending · verified current evidence.";
const unavailable = "Pending · current evidence unavailable.";
const picks = Object.freeze({
  before: { seq: 18, tick: 640, q: ["8 cc", "Leave <tag> literal"] },
  after: { seq: 32, tick: 641, q: ["16cc", "Tuple <b> remains."] },
});
function card({ seq, tick, q }) {
  return wire({
    committed_seq: seq, effective_tick: tick, headline: currentWireLabel, kind: "evidence",
    required: q.map((quote, i) => ({ end: quote.length + i + 3, quote, start: i + 3 })),
  });
}
function expected({ seq, tick, q }) {
  return [
    { tag: "p", text: recorded },
    { tag: "p", text: `Sequence ${seq} · tick ${tick}` },
    ...q.map((quote, i) => ({ tag: "pre", text: `[${i + 3},${i + 3 + quote.length}) ${quote}` })),
  ];
}

function setup() {
  let time = 9;
  const scope = { before: ref(), after: ref(), lag: ref() };
  const pane = createInertRecordedCutPane({
    now: () => time, attemptMs: 160,
    cases: Object.entries(scope).map(([id, local]) => ({
      id, mode: id === "lag" ? MODE.LAG : MODE.VERIFIED, scope: local,
      phases: [["collect", 120]],
    })),
  });

  function prepare(id) {
    const lag = id === "lag", wrapper = lag ? ref() : null;
    const handle = pane.owner.accept(id, wrapper);
    assert.ok(handle);
    time += 31; // Bounded owner queue time, not a measured duration.
    const phase = pane.owner.beginStage(handle, "collect");
    assert.ok(phase);
    let candidate = null;
    if (lag) {
      assert.equal(pane.lag.wrapper(handle, wrapper, wire({ headline: unavailable, kind: "evidence" }), true, 0), true);
      assert.equal(pane.lag.witnessed(handle, scope.lag, ref(), "PUBLICATION_LAG", 29, 31, true, true, false), true);
      assert.equal(pane.lag.closed(handle, scope.lag, ref()), true);
    } else {
      const ids = new Map(), first = ref(), second = ref();
      const start = (role, parent, session) => {
        ids.set(role, ref());
        assert.equal(pane.verified.supervisor.started(handle, role, ids.get(role), parent ? ids.get(parent) : null, session), true);
      };
      const waited = role => {
        assert.equal(pane.verified.supervisor.reaped(handle, role, ids.get(role)), true);
        assert.equal(pane.verified.coverage.reaped(handle, role, ids.get(role)), true);
      };
      start(R.LAUNCHER, null, first);
      for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) { start(role, R.LAUNCHER, first); waited(role); }
      start(R.PROBE, R.LAUNCHER, ref()); waited(R.PROBE);
      start(R.NATIVE, R.LAUNCHER, second);
      start(R.MCP, R.NATIVE, second);
      start(R.BRIDGE, R.NATIVE, second);
      start(R.RECIPIENT, R.BRIDGE, second);
      for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) waited(role);
      const exact = [ids.get(R.LAUNCHER), ids.get(R.RECIPIENT), ref()];
      if (id === "after") {
        // The authentic previously offered cut is not admitted under a
        // different case's enrolled scope. This is not stock validation.
        assert.equal(pane.verified.projection.admit(
          handle, scope.before, ...exact, card(picks.before), 0, null, true), null);
      }
      candidate = pane.verified.projection.admit(handle, scope[id], ...exact, card(picks[id]), 0, null, true);
      assert.ok(candidate);
      assert.equal(pane.verified.supervisor.offer(handle, ...exact, candidate), true);
      assert.equal(pane.verified.coverage.sealClosedCohort(handle, ref()), true);
    }
    assert.equal(pane.owner.finishStage(handle, phase.token, "COMPLETED"), true);
    const proof = pane.owner.stage(handle, candidate);
    assert.ok(proof);
    assert.deepEqual(pane.reader.read(), []);
    return { handle, proof };
  }
  return { pane, prepare, at(t) { time = t; } };
}

function readLag() {
  const { pane, prepare, at } = setup();
  const held = prepare("lag");
  at(168);
  assert.equal(pane.owner.expose(held.handle, held.proof), true);
  const rows = pane.reader.read();
  assert.deepEqual(rows, [{ tag: "p", text: unavailable }]);
  assert.deepEqual(Object.keys(rows[0]).sort(), ["tag", "text"]);
  return { displayed_rows: rows.length, cut_or_proof_present: false };
}

function readRecordedCut() {
  const { pane, prepare, at } = setup();
  const held = prepare("before");
  at(168);
  assert.equal(pane.owner.expose(held.handle, held.proof), true);
  const rows = pane.reader.read();
  assert.deepEqual(rows, expected(picks.before));
  assert.ok(Object.isFrozen(rows) && rows.every(Object.isFrozen));
  return { headline_exact: rows[0].text === recorded, cut_and_literal_quotes_exact: true };
}

function rejectOldCut() {
  const { pane, prepare, at } = setup();
  const first = prepare("before");
  const blank = pane.reader.snapshot();
  at(169); // Exact equality: acceptance at 9 + 160.
  assert.equal(pane.owner.expose(first.handle, first.proof), false);
  assert.equal(pane.reader.snapshot(), blank);
  assert.equal(pane.owner.status(first.handle)?.outcome, "OWNER_DEADLINE_EXPIRED");
  assert.equal(pane.owner.accept("after"), null);
  assert.equal(pane.cleanup.confirm(first.handle, "COMPLETE_OBSERVED"), true);
  at(173);
  const next = prepare("after");
  assert.equal(pane.owner.expose(next.handle, first.proof), false);
  assert.equal(pane.owner.expose(next.handle, next.proof), true);
  const observed = pane.reader.snapshot();
  assert.deepEqual(observed, { rows: expected(picks.after), publications: 1 });
  assert.equal(pane.owner.expose(first.handle, first.proof), false);
  assert.equal(pane.owner.cancel(first.handle), false);
  assert.equal(pane.reader.snapshot(), observed);
  return { equal_cutoff_unchanged: true, old_attempt_and_wrong_scope_withheld: true };
}

export function rehearse() {
  return {
    schema: "orderguard.recorded-cut-rehearsal-receipt.v1",
    base,
    classification: "deterministic_synthetic_fixture_not_live",
    freshness: "not_checked",
    recorded_cut: readRecordedCut(),
    lag: readLag(),
    refused: rejectOldCut(),
  };
}
