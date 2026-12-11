import assert from "node:assert/strict";
import test from "node:test";
import { createRunBarrier, ROLES as R } from "./barrier.mjs";

const id = () => Object.freeze({});
const roles = [R.LAUNCHER, R.WITNESS, R.PICKUP, R.SYSTEM_ONE, R.PROBE, R.NATIVE, R.MCP, R.BRIDGE, R.RECIPIENT];

function model(barrier = createRunBarrier()) {
  const g = barrier.owner.begin();
  assert.ok(g);
  const outer = id(), probe = id(), native = id();
  const process = new Map(roles.map(role => [role, id()]));
  const parents = new Map([
    [R.LAUNCHER, null], [R.WITNESS, R.LAUNCHER], [R.PICKUP, R.LAUNCHER], [R.SYSTEM_ONE, R.LAUNCHER],
    [R.PROBE, R.LAUNCHER], [R.NATIVE, R.LAUNCHER], [R.MCP, R.NATIVE], [R.BRIDGE, R.NATIVE], [R.RECIPIENT, R.BRIDGE],
  ]);
  const session = role => role === R.PROBE ? probe : roles.indexOf(role) < roles.indexOf(R.NATIVE) ? outer : native;
  const observed = new Set(), reaped = new Set();
  function start(role) {
    const p = parents.get(role), i = process.get(role);
    assert.equal(barrier.supervisor.started(g, role, i, p === null ? null : process.get(p), session(role)), true);
    observed.add(role);
  }
  function exit(role) {
    assert.equal(barrier.supervisor.reaped(g, role, process.get(role)), true);
    reaped.add(role);
  }
  function advance(n) {
    for (const role of roles.slice(observed.size, n)) {
      start(role);
      if ([R.WITNESS, R.PICKUP, R.SYSTEM_ONE, R.PROBE].includes(role)) exit(role);
    }
  }
  function drain() {
    for (const role of [...observed].reverse()) if (!reaped.has(role)) exit(role);
  }
  function attest(except = null) {
    for (const role of roles.filter(r => r !== except)) {
      if (observed.has(role)) assert.equal(barrier.coverage.reaped(g, role, process.get(role)), true);
      else assert.equal(barrier.coverage.neverStarted(g, role), true);
    }
  }
  return { ...barrier, g, process, outer, probe, native, start, exit, advance, drain, attest };
}

test("one result after all nine roles reaped and independently sealed; never on replay", () => {
  const x = model(), result = id(), seal = id();
  x.advance(9);
  assert.equal(x.supervisor.offer(x.g, x.process.get(R.RECIPIENT), result), true);
  assert.equal(x.owner.take(x.g), null);
  assert.equal(x.owner.begin(), null);
  x.drain();
  x.attest(R.PROBE);
  assert.equal(x.coverage.sealClosedCohort(x.g, seal), false);
  assert.equal(x.owner.take(x.g), null);
  assert.equal(x.owner.begin(), null);
  assert.equal(x.coverage.reaped(x.g, R.PROBE, x.process.get(R.PROBE)), true);
  assert.equal(x.owner.take(x.g), null); // Role counts alone are not cohort closure.
  assert.equal(x.coverage.sealClosedCohort(x.g, seal), true);
  assert.equal(x.coverage.sealClosedCohort(x.g, seal), false);
  assert.equal(x.owner.begin(), null); // Cannot bypass delivery decision.
  assert.equal(x.owner.take(x.g), result);
  assert.equal(x.owner.take(x.g), null);
  assert.equal(x.owner.revoke(x.g), false);
  const y = model(x);
  y.advance(9);
  assert.equal(x.supervisor.offer(x.g, x.process.get(R.RECIPIENT), result), false);
  assert.equal(y.supervisor.offer(y.g, y.process.get(R.RECIPIENT), result), false);
  y.drain();
  y.attest();
  assert.equal(y.coverage.sealClosedCohort(y.g, seal), false);
  assert.equal(y.owner.take(y.g), null);
  assert.equal(y.owner.begin(), null);
});

test("revoke before start and at every partial/completed topology prefix", () => {
  for (let count = 0; count <= roles.length; count += 1) {
    const x = model();
    x.advance(count);
    if (count === roles.length) assert.equal(x.supervisor.offer(x.g, x.process.get(R.RECIPIENT), id()), true);
    assert.equal(x.owner.revoke(x.g), true, count.toString());
    assert.equal(x.owner.take(x.g), null);
    assert.equal(x.owner.begin(), null);
    assert.equal(x.owner.status(), "revoked_unconfirmed");
    assert.equal(x.supervisor.offer(x.g, x.process.get(R.RECIPIENT), id()), false);
    x.drain();
    x.attest();
    assert.equal(x.owner.begin(), null);
    assert.equal(x.coverage.sealClosedCohort(x.g, id()), true);
    assert.equal(x.owner.take(x.g), null);
    assert.ok(x.owner.begin());
  }
});

test("cancellation between open spawn and observation must still reap the late instance", () => {
  const x = model();
  x.advance(7);
  assert.equal(x.owner.revoke(x.g), true);
  x.start(R.BRIDGE);
  x.start(R.RECIPIENT);
  x.drain();
  x.attest(R.RECIPIENT);
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), false);
  assert.equal(x.owner.begin(), null);
  assert.equal(x.coverage.reaped(x.g, R.RECIPIENT, x.process.get(R.RECIPIENT)), true);
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), true);
  assert.equal(x.owner.take(x.g), null);
  assert.ok(x.owner.begin());
});

test("cancellation after full seal but before consumption revokes buffered result", () => {
  const x = model();
  x.advance(9);
  assert.equal(x.supervisor.offer(x.g, x.process.get(R.RECIPIENT), id()), true);
  x.drain();
  x.attest();
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), true);
  assert.equal(x.owner.revoke(x.g), true);
  assert.equal(x.owner.take(x.g), null);
  assert.ok(x.owner.begin());
});

test("duplicates are not coverage and stale generations do not satisfy a current run", () => {
  const x = model();
  x.advance(1);
  const i = x.process.get(R.LAUNCHER);
  assert.equal(x.supervisor.started(x.g, R.LAUNCHER, i, null, x.outer), false);
  x.exit(R.LAUNCHER);
  assert.equal(x.supervisor.reaped(x.g, R.LAUNCHER, i), false);
  assert.equal(x.coverage.reaped(x.g, R.LAUNCHER, i), true);
  assert.equal(x.coverage.reaped(x.g, R.LAUNCHER, i), false);
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), false);
  assert.equal(x.owner.revoke(x.g), true);
  for (const r of roles.slice(1)) assert.equal(x.coverage.neverStarted(x.g, r), true);
  assert.equal(x.coverage.neverStarted(x.g, R.PROBE), false);
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), true);
  const y = model(x);
  assert.equal(x.supervisor.reaped(x.g, R.LAUNCHER, i), false);
  assert.equal(x.coverage.neverStarted(x.g, R.NATIVE), false);
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), false);
  assert.equal(y.owner.take(y.g), null);
  y.advance(1);
  assert.equal(y.owner.status(), "unconfirmed");
});

test("known gaps or foreign instance observations never permit replacement", () => {
  for (const scenario of ["missing-observer", "unknown-role", "wrong-instance", "contradictory-absence"]) {
    const x = model();
    x.advance(2);
    if (scenario === "missing-observer") assert.equal(x.coverage.lost(x.g), true);
    if (scenario === "unknown-role") assert.equal(x.supervisor.started(x.g, "undocumented", id(), null, id()), false);
    if (scenario === "wrong-instance") assert.equal(x.supervisor.reaped(x.g, R.LAUNCHER, id()), false);
    if (scenario === "contradictory-absence") {
      assert.equal(x.owner.revoke(x.g), true);
      assert.equal(x.coverage.neverStarted(x.g, R.WITNESS), false);
    }
    assert.equal(x.owner.status(), "cleanup_unconfirmed");
    assert.equal(x.owner.take(x.g), null);
    assert.equal(x.owner.begin(), null);
    assert.equal(x.coverage.sealClosedCohort(x.g, id()), false);
  }
});

test("separate probe/native sessions and exact parent process identity are mandatory", () => {
  const x = model();
  x.advance(4);
  assert.equal(x.supervisor.started(x.g, R.PROBE, id(), x.process.get(R.LAUNCHER), x.outer), false);
  assert.equal(x.owner.status(), "cleanup_unconfirmed");
  const y = model();
  y.advance(5);
  assert.equal(y.supervisor.started(y.g, R.NATIVE, id(), y.process.get(R.LAUNCHER), y.probe), false);
  assert.equal(y.owner.begin(), null);
  const z = model();
  z.advance(8);
  assert.equal(z.supervisor.started(z.g, R.RECIPIENT, id(), z.process.get(R.NATIVE), z.native), false);
  assert.equal(z.owner.status(), "cleanup_unconfirmed");
});

test("process/generation tokens cannot be reconstructed from numeric identities or recycled", () => {
  const x = model();
  const old = x.process.get(R.LAUNCHER);
  x.advance(1);
  assert.equal(x.owner.revoke(x.g), true);
  x.drain();
  x.attest();
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), true);
  const y = model(x);
  assert.equal(y.supervisor.started({ generation: 2 }, R.LAUNCHER, id(), null, id()), false);
  assert.equal(y.supervisor.started(y.g, R.LAUNCHER, old, null, id()), false);
  assert.equal(y.owner.status(), "cleanup_unconfirmed");
  const numeric = model();
  assert.equal(numeric.supervisor.started(numeric.g, R.LAUNCHER, 918, null, 918), false);
  assert.equal(numeric.owner.status(), "cleanup_unconfirmed");
});

test("unconfirmed roles cannot be silently marked absent in a valid result run", () => {
  const x = model();
  x.advance(6);
  x.drain();
  assert.equal(x.coverage.neverStarted(x.g, R.MCP), false);
  assert.equal(x.coverage.reaped(x.g, R.NATIVE, x.process.get(R.NATIVE)), true);
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), false);
  assert.equal(x.owner.take(x.g), null);
  assert.equal(x.owner.begin(), null);
});

test("an authenticated late-discovered gap revokes a new generation rather than inferring absence", () => {
  const x = model();
  assert.equal(x.owner.revoke(x.g), true);
  x.attest();
  assert.equal(x.coverage.sealClosedCohort(x.g, id()), true);
  const y = model(x);
  assert.equal(x.coverage.lost(id()), false);
  assert.equal(x.coverage.lost(x.g), true);
  assert.equal(y.owner.status(), "cleanup_unconfirmed");
  assert.equal(y.owner.take(y.g), null);
  assert.equal(y.owner.begin(), null);
});
