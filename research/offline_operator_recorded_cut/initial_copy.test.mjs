import assert from "node:assert/strict";
import test from "node:test";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";
import { MODE, createInertRecordedCutPane } from "./initial_copy.mjs";

const ref = () => Object.freeze({});
const recorded = "Verified at the recorded cut. Current status not checked.";
const oldHeadline = "Pending · verified current evidence.";
const pending = "Pending · current evidence unavailable.";
const wire = data => Buffer.from(JSON.stringify(data) + "\n", "utf8");
const raw = headline => wire({
  committed_seq: 27, effective_tick: 806, headline, kind: "evidence",
  required: [
    { end: 28, quote: "verified current evidence.", start: 2 },
    { end: 18, quote: "<a>quote</a>!", start: 5 },
  ],
});

function fixture() {
  let clock = 0;
  const currentScope = ref(), lagScope = ref();
  const p = createInertRecordedCutPane({
    now: () => clock, attemptMs: 100,
    cases: [
      { id: "current_x", mode: MODE.VERIFIED, scope: currentScope, phases: [["display", 80]] },
      { id: "lag_y", mode: MODE.LAG, scope: lagScope, phases: [["display", 80]] },
    ],
  });
  return { ...p, currentScope, lagScope, at(n) { clock = n; } };
}

function verifiedFixture(p) {
  const handle = p.owner.accept("current_x");
  assert.ok(handle);
  const phase = p.owner.beginStage(handle, "display");
  assert.ok(phase);
  const main = ref(), native = ref(), rows = {};
  const start = (role, parent, session) => {
    rows[role] = ref();
    assert.equal(p.verified.supervisor.started(handle, role, rows[role], parent ? rows[parent] : null, session), true);
  };
  const reap = role => {
    assert.equal(p.verified.supervisor.reaped(handle, role, rows[role]), true);
    assert.equal(p.verified.coverage.reaped(handle, role, rows[role]), true);
  };
  start(R.LAUNCHER, null, main);
  for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) { start(role, R.LAUNCHER, main); reap(role); }
  start(R.PROBE, R.LAUNCHER, ref()); reap(R.PROBE);
  start(R.NATIVE, R.LAUNCHER, native);
  start(R.MCP, R.NATIVE, native);
  start(R.BRIDGE, R.NATIVE, native);
  start(R.RECIPIENT, R.BRIDGE, native);
  for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) reap(role);
  const facts = [rows[R.LAUNCHER], rows[R.RECIPIENT], ref()];
  return {
    handle,
    admit: (bytes, scope = p.currentScope) => p.verified.projection.admit(handle, scope, ...facts, bytes, 0, null, true),
    finish(candidate) {
      assert.equal(p.verified.supervisor.offer(handle, ...facts, candidate), true);
      assert.equal(p.verified.coverage.sealClosedCohort(handle, ref()), true);
      assert.equal(p.owner.finishStage(handle, phase.token, "COMPLETED"), true);
      return p.owner.stage(handle, candidate);
    },
  };
}

test("only an admitted exact verified group gets the recorded-cut copy; literal bodies stay byte-exact", () => {
  const p = fixture(), x = verifiedFixture(p);
  const held = p.reader.snapshot();
  assert.equal(x.admit(raw(recorded)), null, "the presentation headline is not a wire field");
  assert.equal(x.admit(raw(oldHeadline), p.lagScope), null);
  const admitted = raw(oldHeadline), candidate = x.admit(admitted);
  assert.ok(candidate);
  admitted.fill(0); // Accepted publication retains its own exact copy.
  const proof = x.finish(candidate);
  assert.ok(proof);
  assert.equal(p.reader.snapshot(), held);
  assert.equal(p.owner.expose(x.handle, proof), true);
  const card = p.reader.snapshot();
  assert.equal(card.rows[0].text, recorded);
  assert.equal(Buffer.from(JSON.stringify(card.rows.slice(1))).compare(Buffer.from(JSON.stringify([
    { tag: "p", text: "Sequence 27 · tick 806" },
    { tag: "pre", text: "[2,28) verified current evidence." },
    { tag: "pre", text: "[5,18) <a>quote</a>!" },
  ]))), 0);
  assert.ok(Object.isFrozen(card) && Object.isFrozen(card.rows) && card.rows.every(Object.isFrozen));
  assert.equal(p.reader.snapshot(), card);
  assert.equal(card.publications, 1);
});

test("a genuine lag row remains fixed, and carries no recorded cut or evidence", () => {
  const p = fixture(), wrapper = ref(), handle = p.owner.accept("lag_y", wrapper);
  const phase = p.owner.beginStage(handle, "display");
  assert.ok(phase);
  assert.equal(p.lag.wrapper(handle, wrapper, wire({ headline: pending, kind: "evidence" }), true, 0), true);
  assert.equal(p.lag.witnessed(handle, p.lagScope, ref(), "PUBLICATION_LAG", 8, 10, true, true, false), true);
  assert.equal(p.owner.stage(handle), null);
  assert.equal(p.lag.closed(handle, p.lagScope, ref()), true);
  assert.equal(p.owner.finishStage(handle, phase.token, "COMPLETED"), true);
  assert.equal(p.owner.expose(handle, p.owner.stage(handle)), true);
  assert.deepEqual(p.reader.read(), [{ tag: "p", text: pending }]);
  assert.deepEqual(Object.keys(p.reader.read()[0]).sort(), ["tag", "text"]);
});

test("withheld or incomplete continuity yields no recorded card and is never recast as lag", () => {
  const p = fixture(), x = verifiedFixture(p);
  const proof = x.finish(x.admit(raw(oldHeadline)));
  assert.ok(proof);
  assert.equal(p.continuity.withhold(x.handle, p.currentScope), true);
  assert.equal(p.owner.expose(x.handle, proof), false);
  assert.deepEqual(p.reader.snapshot(), { rows: [], publications: 0 });
});

test("the copy cannot expose late on its own or revive a canceled display", () => {
  const p = fixture(), x = verifiedFixture(p);
  const proof = x.finish(x.admit(raw(oldHeadline)));
  const hidden = p.reader.snapshot();
  p.at(100);
  assert.equal(p.owner.expose(x.handle, proof), false);
  assert.equal(p.reader.snapshot(), hidden);
  assert.equal(p.owner.dispose(x.handle), true);
  const disposed = p.reader.snapshot();
  assert.equal(p.owner.expose(x.handle, proof), false);
  assert.equal(p.reader.snapshot(), disposed);
  assert.deepEqual(disposed, { rows: null, publications: 0 });
});
