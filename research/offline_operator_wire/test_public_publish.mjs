import assert from "node:assert/strict";
import test from "node:test";
import { createPublicPublishSeam } from "./public_publish.mjs";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";

const token = () => Object.freeze({});
const headline = "Pending · verified current evidence.";
const expectedRows = [
  { tag: "p", textContent: headline },
  { tag: "p", textContent: "Sequence 7 · tick 409" },
  { tag: "pre", textContent: "[4,7) 9 L" },
  { tag: "pre", textContent: "[2,19) <b>liter-text</b>" },
];
function frame(quote = "9 L") {
  return Buffer.from(JSON.stringify({
    committed_seq: 7, effective_tick: 409, headline, kind: "evidence",
    required: [
      { end: 4 + quote.length, quote, start: 4 },
      { end: 19, quote: "<b>liter-text</b>", start: 2 },
    ],
  }) + "\n");
}
function controlled(custom = {}) {
  const pane = { actual: null, commits: 0, withdrawals: 0, clears: 0 };
  const sink = {
    clear(expected, observed) {
      pane.clears++;
      pane.actual = null;
      if (custom.clear) return custom.clear(expected, observed, pane);
      return observed(pane.actual);
    },
    commit(view, observed) {
      pane.commits++;
      if (custom.commit) return custom.commit(view, observed, pane);
      pane.actual = view;
      return observed(pane.actual);
    },
    inspect: () => pane.actual,
    withhold() {
      pane.withdrawals++;
      pane.actual = null;
      custom.withhold?.();
    },
  };
  return { ...createPublicPublishSeam(sink), pane };
}

// Synthetic identities and independent coverage inputs, not OS observations.
function cohort({ owner, supervisor, coverage }, epoch) {
  const launcherSession = token(), nativeSession = token(), instances = {};
  function start(role, parent, session) {
    assert.equal(supervisor.started(epoch, role, instances[role] = token(),
      parent ? instances[parent] : null, session), true);
  }
  function reap(role) {
    assert.equal(supervisor.reaped(epoch, role, instances[role]), true);
    assert.equal(coverage.reaped(epoch, role, instances[role]), true);
  }
  start(R.LAUNCHER, null, launcherSession);
  for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) {
    start(role, R.LAUNCHER, launcherSession);
    reap(role);
  }
  start(R.PROBE, R.LAUNCHER, token());
  reap(R.PROBE);
  start(R.NATIVE, R.LAUNCHER, nativeSession);
  start(R.MCP, R.NATIVE, nativeSession);
  start(R.BRIDGE, R.NATIVE, nativeSession);
  start(R.RECIPIENT, R.BRIDGE, nativeSession);
  const finish = () => {
    for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) reap(role);
  };
  return { epoch, launcher: instances[R.LAUNCHER], recipient: instances[R.RECIPIENT],
    accepted: token(), finish };
}
function args(run) { return [run.epoch, run.launcher, run.recipient, run.accepted]; }
function admit(seam, run, raw = frame()) {
  return seam.projection.admit(...args(run), raw, 0, null, true);
}
function offered(seam, raw = frame()) {
  const run = cohort(seam, seam.owner.begin());
  run.finish();
  const candidate = admit(seam, run, raw);
  assert.ok(candidate);
  assert.equal(seam.supervisor.offer(...args(run), candidate), true);
  return [run, candidate];
}
function seal(seam, run) { assert.equal(seam.coverage.sealClosedCohort(run.epoch, token()), true); }

test("one closed, exact private snapshot yields one observed literal display", () => {
  const seam = controlled();
  const offeredBytes = frame();
  const [run, candidate] = offered(seam, offeredBytes);
  assert.equal(seam.owner.publish(run.epoch, candidate), null);
  assert.equal(seam.pane.commits, 0);
  // Mutate original buffer to another well-formed, same-length verified card.
  assert.equal(frame("8 L").length, offeredBytes.length);
  frame("8 L").copy(offeredBytes);
  seal(seam, run);
  const receipt = seam.owner.publish(run.epoch, candidate);
  assert.equal(typeof receipt, "object");
  assert.ok(receipt);
  assert.notEqual(receipt, candidate);
  assert.deepEqual(seam.owner.display(), expectedRows);
  assert.equal(seam.pane.actual, seam.owner.display());
  assert.ok(Object.isFrozen(seam.pane.actual) && seam.pane.actual.every(Object.isFrozen));
  assert.equal(seam.owner.publish(run.epoch, candidate), null);
  assert.equal(seam.pane.commits, 1);
});

test("wrong references and swapped candidates cannot replace two fresh generations", () => {
  const seam = controlled();
  const [first, a] = offered(seam);
  seal(seam, first);
  assert.ok(seam.owner.publish(first.epoch, a));
  const next = cohort(seam, seam.owner.begin());
  assert.equal(seam.owner.display(), null);
  next.finish();
  assert.equal(seam.projection.admit(next.epoch, first.launcher, next.recipient, next.accepted,
    frame(), 0, null, true), null);
  assert.equal(seam.projection.admit(next.epoch, next.launcher, first.recipient, next.accepted,
    frame(), 0, null, true), null);
  assert.equal(seam.projection.admit(next.epoch, next.launcher, next.recipient, first.accepted,
    frame(), 0, null, true), null);
  const b = admit(seam, next, frame("8 L"));
  assert.ok(b);
  assert.equal(seam.supervisor.offer(...args(next), a), false);
  assert.equal(seam.supervisor.offer(next.epoch, next.launcher, next.recipient, token(), b), false);
  assert.equal(seam.supervisor.offer(...args(next), b), true);
  seal(seam, next);
  assert.equal(seam.owner.publish(first.epoch, a), null);
  assert.equal(seam.owner.publish(next.epoch, a), null);
  assert.ok(seam.owner.publish(next.epoch, b));
  assert.equal(seam.owner.display()[2].textContent, "[4,7) 8 L");
  assert.equal(seam.pane.commits, 2);
});

test("no frame before actual wait attestation or after independent closure", () => {
  const seam = controlled();
  const run = cohort(seam, seam.owner.begin());
  assert.equal(admit(seam, run), null);
  run.finish();
  const unoffered = admit(seam, run);
  assert.ok(unoffered);
  assert.equal(seam.owner.publish(run.epoch, unoffered), null);
  seal(seam, run);
  assert.equal(seam.supervisor.offer(...args(run), unoffered), false);
  assert.equal(admit(seam, run), null);
  assert.equal(seam.owner.publish(run.epoch, unoffered), null);
  assert.equal(seam.pane.commits, 0);
  assert.equal(seam.owner.cancel(run.epoch), true);
  assert.ok(seam.owner.begin());
});

test("valid-looking invalid bytes, wrong waits and mutable shared memory never qualify", () => {
  const seam = controlled();
  const run = cohort(seam, seam.owner.begin());
  run.finish();
  const raw = frame();
  for (const [bytes, code, signal, eof] of [
    [raw, 2, null, true], [raw, 0, "SIGTERM", true], [raw, 0, null, false],
    [Buffer.concat([raw, Buffer.from("extra")]), 0, null, true],
    [Buffer.from(JSON.stringify({ headline, kind: "evidence" }) + "\n"), 0, null, true],
    [Buffer.alloc(32 * 1024 + 1, 65), 0, null, true],
    [new Uint8Array(new SharedArrayBuffer(40)), 0, null, true],
  ]) assert.equal(seam.projection.admit(...args(run), bytes, code, signal, eof), null);
  assert.equal(seam.pane.commits, 0);
  assert.equal(seam.owner.display(), null);
});

test("cancel after offer or late coverage loss withholds a view without replacement", () => {
  const seam = controlled();
  const [cancelled, a] = offered(seam);
  assert.equal(seam.owner.cancel(cancelled.epoch), true);
  seal(seam, cancelled);
  assert.equal(seam.owner.publish(cancelled.epoch, a), null);
  const [second, b] = offered(seam);
  seal(seam, second);
  assert.ok(seam.owner.publish(second.epoch, b));
  assert.equal(seam.coverage.lost(cancelled.epoch), true);
  assert.equal(seam.owner.status(), "display_unconfirmed");
  assert.equal(seam.owner.begin(), null);
  assert.equal(seam.owner.display(), null);
  assert.equal(seam.pane.actual, null);
  assert.equal(seam.pane.withdrawals, 1);
});

test("reentrant cancellation during commit faults even if the stand-in finishes mutation", () => {
  let epoch, later;
  const seam = controlled({ commit(view, confirm, pane) {
    const prior = confirm(view);
    assert.equal(seam.owner.cancel(epoch), false);
    later = confirm;
    pane.actual = view;
    return prior;
  } });
  const [run, candidate] = offered(seam);
  epoch = run.epoch;
  seal(seam, run);
  assert.equal(seam.owner.publish(epoch, candidate), null);
  assert.equal(later(seam.pane.actual), null);
  assert.equal(seam.owner.display(), null);
  assert.equal(seam.pane.actual, null);
  assert.equal(seam.pane.withdrawals, 1);
  assert.equal(seam.owner.begin(), null);
  assert.equal(seam.owner.publish(epoch, candidate), null);
  assert.equal(seam.pane.commits, 1);
});

test("truthy, asynchronous, partial, swapped and post-mutation throw are not receipts", () => {
  const faults = [
    () => true,
    () => undefined,
    () => Promise.resolve(true),
    (view, confirm) => confirm(view.slice(0, 3)),
    (view, confirm) => confirm(view), // Exact receipt echo; separate readback is partial.
    (view, confirm) => confirm(Object.freeze([...view])),
    (view, confirm) => { confirm(view); throw new Error("after write"); },
    (view, confirm) => { const r = confirm(view); confirm(view); return r; },
  ];
  for (const miscommit of faults) {
    const seam = controlled({ commit(view, ack, pane) {
      pane.actual = view.slice(0, 3);
      return miscommit(view, ack);
    } });
    const [run, candidate] = offered(seam);
    seal(seam, run);
    assert.equal(seam.owner.publish(run.epoch, candidate), null);
    assert.equal(seam.owner.publish(run.epoch, candidate), null);
    assert.equal(seam.owner.begin(), null);
    assert.equal(seam.owner.status(), "display_unconfirmed");
    assert.equal(seam.owner.display(), null);
    assert.equal(seam.pane.actual, null);
    assert.equal(seam.pane.withdrawals, 1);
    assert.equal(seam.pane.commits, 1);
  }
});

test("failed clear after earlier view removes exposure and locks the successor", () => {
  const seam = controlled({ clear(_, ack, pane) {
    if (pane.clears > 1) throw new Error("clear unconfirmed");
    return ack(null);
  } });
  const [run, candidate] = offered(seam);
  seal(seam, run);
  assert.ok(seam.owner.publish(run.epoch, candidate));
  assert.equal(seam.owner.begin(), null);
  assert.equal(seam.owner.display(), null);
  assert.equal(seam.pane.actual, null);
  assert.equal(seam.owner.status(), "display_unconfirmed");
  assert.equal(seam.owner.begin(), null);
  assert.equal(seam.pane.withdrawals, 1);
});

test("reentrant begin during clear cannot mint a replacement epoch", () => {
  const seam = controlled({ clear(_, confirm) {
    assert.equal(seam.owner.begin(), null);
    return confirm(null);
  } });
  assert.equal(seam.owner.begin(), null);
  assert.equal(seam.owner.begin(), null);
  assert.equal(seam.owner.status(), "display_unconfirmed");
  assert.equal(seam.pane.clears, 1);
  assert.equal(seam.pane.withdrawals, 1);
  assert.equal(seam.pane.commits, 0);
});
