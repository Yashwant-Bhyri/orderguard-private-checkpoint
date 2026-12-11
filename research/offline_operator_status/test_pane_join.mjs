import assert from "node:assert/strict";
import test from "node:test";
import { LANE } from "./nonverified.mjs";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";
import { createInertPaneJoin, createMemoryPane } from "./pane_join.mjs";

const ref = () => Object.freeze({});
const encode = text => new TextEncoder().encode(text);
const LAG = "Pending · current evidence unavailable.";
const HELD = "Evidence withheld.";
const FAIL = "The offline review timed out. Contact the workflow owner.";
const wrapper = Object.freeze({
  lag: '{"headline":"Pending · current evidence unavailable.","kind":"evidence"}\n',
  withheld: '{"headline":"Evidence withheld.","kind":"evidence"}\n',
  fail: '{"code":"OFFLINE_LAUNCH_TIMED_OUT","kind":"launch_failure","message":"The offline review timed out. Contact the workflow owner."}\n',
});
const childFrame = '{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}';
const priorRows = [
  { tag: "p", text: "Pending · verified current evidence." },
  { tag: "p", text: "Sequence 8 · tick 511" },
  { tag: "pre", text: "[2,11) 16 L/hour" },
  { tag: "pre", text: "[4,13) check tap" },
];
const priorFrame = '{"committed_seq":8,"effective_tick":511,"headline":"Pending · verified current evidence.","kind":"evidence","required":[{"end":11,"quote":"16 L/hour","start":2},{"end":13,"quote":"check tap","start":4}]}\n';
const textRow = text => [{ tag: "p", text }];

function settings(lyingReadback = false) {
  const memory = createMemoryPane();
  const model = createInertPaneJoin({
    writer: memory.writer,
    reader: { read() {
      const attached = memory.reader.read();
      return lyingReadback && attached?.length === 1 ? Array(1) : attached;
    } },
  });
  return { ...model, read: () => memory.reader.read() };
}

function prior(x, commit = true) {
  const { owner, verifiedPorts: p } = x;
  const handle = owner.beginVerified();
  assert.ok(handle);
  const byRole = new Map();
  const launcherSession = ref(), nativeSession = ref();
  function start(role, parent, session) {
    byRole.set(role, ref());
    assert.equal(p.supervisor.started(handle, role, byRole.get(role), parent ? byRole.get(parent) : null, session), true);
  }
  function reaped(role) {
    assert.equal(p.supervisor.reaped(handle, role, byRole.get(role)), true);
    assert.equal(p.coverage.reaped(handle, role, byRole.get(role)), true);
  }
  start(R.LAUNCHER, null, launcherSession);
  for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) { start(role, R.LAUNCHER, launcherSession); reaped(role); }
  start(R.PROBE, R.LAUNCHER, ref());
  reaped(R.PROBE);
  start(R.NATIVE, R.LAUNCHER, nativeSession);
  start(R.MCP, R.NATIVE, nativeSession);
  start(R.BRIDGE, R.NATIVE, nativeSession);
  start(R.RECIPIENT, R.BRIDGE, nativeSession);
  for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) reaped(role);
  const l = byRole.get(R.LAUNCHER), c = byRole.get(R.RECIPIENT), proof = ref();
  const offer = p.projection.admit(handle, l, c, proof, encode(priorFrame), 0, null, true);
  assert.ok(offer);
  assert.equal(p.supervisor.offer(handle, l, c, proof, offer), true);
  assert.equal(p.coverage.sealClosedCohort(handle, ref()), true);
  if (commit) {
    assert.ok(owner.publishVerified(handle, offer));
    assert.deepEqual(x.read(), priorRows);
  }
  return { handle, offer };
}

function selected(x, lane) {
  const remote = ref();
  const handle = x.owner.beginStatus(lane, remote);
  assert.ok(handle);
  assert.deepEqual(x.read(), []);
  const p = x.statusPorts;
  return {
    handle,
    wrapper: (kind, exit = 0) => p.wrapper.complete(handle, remote, encode(wrapper[kind]), true, exit),
    stockSeal: () => p.stockClosure.closed(handle, ref()),
    lag: () => p.lag.witnessed(handle, ref(), "PUBLICATION_LAG", 6, 8, true, true, false),
    foreignSeal: child => p.foreignClosure.closed(handle, child, ref()),
    child: child => p.recipient.refused(handle, child, ref(), 2, encode(childFrame), 0),
  };
}

test("typed lag replaces the independently read verified card with only current fixed text", () => {
  const x = settings();
  const old = prior(x);
  const run = selected(x, LANE.STOCK);
  assert.equal(run.lag(), true);
  assert.equal(run.wrapper("lag"), true);
  assert.equal(x.owner.publishStatus(run.handle), null);
  assert.deepEqual(x.read(), []);
  assert.equal(run.stockSeal(), true);
  assert.ok(x.owner.publishStatus(run.handle));
  assert.deepEqual(x.read(), textRow(LAG));
  assert.equal(x.owner.publishStatus(run.handle), null);
  assert.equal(x.owner.publishVerified(old.handle, old.offer), null);
  assert.deepEqual(x.read(), textRow(LAG));
});

test("withheld requires distinct actual-child-shaped and closure receipts, not a wrapper fallback", () => {
  const x = settings();
  prior(x);
  const y = selected(x, LANE.FOREIGN), child = ref();
  assert.equal(y.wrapper("withheld"), true);
  assert.equal(x.owner.publishStatus(y.handle), null);
  assert.equal(y.foreignSeal(child), true);
  assert.equal(x.owner.publishStatus(y.handle), null);
  assert.deepEqual(x.read(), []);
  assert.equal(y.child(child), true);
  assert.ok(x.owner.publishStatus(y.handle));
  assert.deepEqual(x.read(), textRow(HELD));
});

test("exact operational failure replaces prior evidence without implying a child or cleanup", () => {
  const x = settings();
  prior(x);
  const y = selected(x, LANE.STOCK);
  assert.equal(y.wrapper("fail", 2), true);
  assert.ok(x.owner.publishStatus(y.handle));
  assert.deepEqual(x.read(), textRow(FAIL));
  assert.equal(x.owner.cancel(y.handle), true);
  assert.deepEqual(x.read(), []);
  assert.equal(x.owner.publishStatus(y.handle), null);
});

test("new generation, cancel and out-of-order completion cannot resurrect any older presentation", async () => {
  const x = settings();
  const oldVerified = prior(x, false);
  const previouslySelected = selected(x, LANE.STOCK);
  assert.equal(previouslySelected.wrapper("lag"), true);
  assert.equal(previouslySelected.lag(), true);
  assert.equal(previouslySelected.stockSeal(), true);
  const newer = selected(x, LANE.FOREIGN);
  const child = ref();
  assert.equal(newer.child(child), true);
  assert.equal(newer.foreignSeal(child), true);
  assert.equal(newer.wrapper("withheld"), true);
  assert.ok(x.owner.publishStatus(newer.handle));
  await Promise.resolve();
  assert.equal(x.owner.publishVerified(oldVerified.handle, oldVerified.offer), null);
  assert.equal(x.owner.publishStatus(previouslySelected.handle), null);
  assert.equal(previouslySelected.lag(), false);
  assert.equal(x.owner.cancel(previouslySelected.handle), false);
  assert.deepEqual(x.read(), textRow(HELD));
  assert.equal(x.owner.cancel(newer.handle), true);
  assert.equal(newer.child(child), false);
  assert.equal(x.owner.publishStatus(newer.handle), null);
  assert.deepEqual(x.read(), []);
});

test("fake frame, wrong scoping/exit and direct strings never reach the pane", () => {
  const x = settings();
  prior(x);
  const r = ref(), y = x.owner.beginStatus(LANE.FOREIGN, r);
  const arbitrary = encode('{"headline":"arbitrary output","kind":"evidence"}\n');
  assert.equal(x.statusPorts.wrapper.complete(ref(), r, arbitrary, true, 0), false);
  assert.equal(x.owner.publishStatus("arbitrary output"), null);
  assert.equal(x.statusPorts.wrapper.complete(y, ref(), encode(wrapper.withheld), true, 0), false);
  assert.equal(x.statusPorts.wrapper.complete(y, r, encode(wrapper.withheld), true, 2), false);
  assert.equal(x.statusPorts.wrapper.complete(y, r, arbitrary, true, 0), false);
  assert.equal(x.owner.publishStatus(y), null);
  assert.deepEqual(x.read(), []);
});

test("missing independent readback detaches memory pane without retry or successor", () => {
  const x = settings(true);
  prior(x);
  const y = selected(x, LANE.STOCK);
  assert.equal(y.wrapper("fail", 2), true);
  assert.equal(x.owner.publishStatus(y.handle), null);
  assert.equal(x.read(), null);
  assert.equal(x.owner.publishStatus(y.handle), null);
  assert.equal(x.owner.beginStatus(LANE.FOREIGN, ref()), null);
  assert.equal(x.owner.beginVerified(), null);
});
