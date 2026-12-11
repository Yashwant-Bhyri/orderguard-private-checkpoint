import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import test from "node:test";
import { CASE, ENTRY, REFUSAL_SHA256, ROLES as R, TOPOLOGY_SHA256, createForeignControlGate } from "./foreign_barrier.mjs";

const id = () => Object.freeze({});
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const entryPin = sha("independently identified inert entry");
const refusal = Buffer.from('{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}');
const roles = [R.LAUNCHER, R.PROBE, R.NATIVE, R.MCP, R.BRIDGE, R.RECIPIENT];
const pin = obj => Buffer.from(JSON.stringify(obj, (_, v) => v !== null && typeof v === "object" && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map(k => [k, v[k]])) : v));

function words(label = "one", mutate = () => {}) {
  const target = { tenant: "imaginary-lab", book: "primary-press", generation: "g9" };
  const offered = { ...target, book: "secondary-press" };
  const status = "CURRENT_EVIDENCE_UNAVAILABLE";
  const run = "binding-" + label;
  const record = { status, review: "interim-press-review", job_id: "press-slot-2", notice_id: sha("test-notice") };
  const view = { ...record, scope: offered, schema: "og.system-one-pickup-view/v1",
    job_status: "pending", evidence_only: true, authorizes_action: false, message: "current evidence unavailable" };
  const enrollment = { ...record, scope: target, schema: "og.system-one-recipient.enrollment/v1",
    run_id: run, current_cut: null, required: [], source_text: {} };
  mutate(view, enrollment);
  const frame = pin(view);
  const frameSha = sha(frame);
  const enrollmentBytes = pin({ ...enrollment, wire_sha256: frameSha });
  const m = { schema: "og.foreign-control-admission/v1", kind: CASE, case_id: "case-" + label,
    entry: ENTRY, entry_sha256: entryPin, run_id: run, topology_sha256: TOPOLOGY_SHA256,
    frame_bytes: frame.length, frame_sha256: frameSha, target_enrollment_sha256: sha(enrollmentBytes),
    refusal_sha256: REFUSAL_SHA256, offered_scope: offered, target_scope: target };
  return { m, frame, enrollmentBytes, run };
}
function issue(gate, issuer, w, edit = {}, presentedPin = null) {
  const raw = pin({ ...w.m, ...edit });
  return gate.admission.issue(issuer, raw, presentedPin ?? sha(raw), w.frame, w.enrollmentBytes);
}
function setup(label = "one", gate = null, issuer = id()) {
  gate ??= createForeignControlGate(issuer, entryPin);
  const w = words(label), grant = issue(gate, issuer, w), epoch = gate.owner.begin(grant);
  assert.ok(grant && epoch);
  const instances = new Map(roles.map(role => [role, id()]));
  const outer = id(), probe = id(), native = id(), call = id(), result = id();
  const seen = new Set(), exited = new Set();
  const pp = new Map([[R.LAUNCHER, null], [R.PROBE, R.LAUNCHER], [R.NATIVE, R.LAUNCHER],
    [R.MCP, R.NATIVE], [R.BRIDGE, R.NATIVE], [R.RECIPIENT, R.BRIDGE]]);
  const args = role => [epoch, role, instances.get(role), pp.get(role) === null ? null : instances.get(pp.get(role)),
    role === R.LAUNCHER ? outer : role === R.PROBE ? probe : native];
  const exit = (role, status = role === R.RECIPIENT ? 2 : 0) => {
    assert.equal(gate.supervisor.reaped(epoch, role, instances.get(role), status), true);
    exited.add(role);
  };
  function handoff(...override) {
    return gate.supervisor.handoff(epoch, instances.get(R.MCP), instances.get(R.BRIDGE),
      ...(override.length ? override : [call, w.run, w.m.frame_sha256, w.m.frame_bytes]));
  }
  function advance(count) {
    for (const r of roles.slice(seen.size, count)) {
      if (r === R.RECIPIENT) assert.equal(handoff(), true);
      assert.equal(gate.supervisor.started(...args(r)), true);
      seen.add(r);
      if (r === R.PROBE) exit(r);
    }
  }
  function offer(patch = {}) {
    const row = { child: instances.get(R.RECIPIENT), call, result, run: w.run, hash: w.m.frame_sha256,
      length: w.m.frame_bytes, enrollment: w.m.target_enrollment_sha256, accepted: 0, raw: refusal, ...patch };
    return gate.supervisor.offer(epoch, row.child, row.call, row.result, row.run, row.hash, row.length,
      row.enrollment, row.accepted, row.raw);
  }
  function drain(skip = null) {
    for (const r of [...seen].reverse()) if (!exited.has(r) && skip !== r) exit(r);
  }
  function attest(skip = null) {
    for (const r of roles.filter(r => r !== skip)) {
      if (seen.has(r)) assert.equal(gate.coverage.reaped(epoch, r, instances.get(r)), true);
      else assert.equal(gate.coverage.neverStarted(epoch, r), true);
    }
  }
  return { ...gate, gate, issuer, grant, epoch, w, instances, outer, probe, native, call, result,
    advance, exit, handoff, offer, drain, attest };
}

test("one attributed exact case/entry/run/topology with pinned bytes; grants and case/run cannot be replayed", () => {
  const issuer = id(), g = createForeignControlGate(issuer, entryPin), w = words();
  assert.equal(issue(g, id(), w), null);
  for (const patch of [{ schema: "wrong" }, { kind: "healthy" }, { entry: "stock" },
    { entry_sha256: sha("other-entry") }, { topology_sha256: sha("nine roles") },
    { refusal_sha256: sha("wrapper text") }, { run_id: "other-run" },
    { frame_sha256: sha("offered hash") }, { target_enrollment_sha256: sha("other enrollment") },
    { frame_bytes: w.m.frame_bytes + 1 }]) assert.equal(issue(g, issuer, w, patch), null);
  assert.equal(issue(g, issuer, w, {}, sha("uncorrelated manifest")), null);
  const grant = issue(g, issuer, w);
  assert.ok(grant);
  assert.equal(issue(g, issuer, w), null);
  assert.equal(issue(g, issuer, w, { case_id: "second-case-same-run" }), null);
  assert.equal(issue(g, issuer, words("two"), { case_id: w.m.case_id }), null);
  assert.equal(g.owner.begin(id()), null);
  const epoch = g.owner.begin(grant);
  assert.ok(epoch);
  assert.equal(g.owner.begin(grant), null);
  assert.equal(g.owner.revoke(epoch), true);
  for (const role of roles) assert.equal(g.coverage.neverStarted(epoch, role), true);
  assert.equal(g.coverage.sealClosedCohort(epoch, id(), null), true);
  assert.equal(g.owner.begin(grant), null);
});

test("only canonical schema-complete pending unavailable with foreign book and matching other bindings", () => {
  const issuer = id(), gate = createForeignControlGate(issuer, entryPin);
  const mutations = [
    (v, e) => { v.scope.book = e.scope.book; },
    v => { v.scope.tenant = "other"; },
    v => { v.scope.generation = "g10"; },
    v => { v.job_id = "another-job"; },
    v => { v.review = "another-review"; },
    v => { v.notice_id = sha("another notice"); },
    v => { v.current_cut = null; },
    v => { delete v.message; },
    v => { v.authorizes_action = true; },
    v => { v.status = "VERIFIED_PICKUP"; },
    (_, e) => { e.current_cut = { seq: 1 }; },
    (_, e) => { e.source_text = { "": "malformed extra key" }; },
    (_, e) => { e.required = ["historical"]; },
  ];
  for (const mutate of mutations) assert.equal(issue(gate, issuer, words("wrong", mutate)), null);
  const w = words("extra-lf");
  const lf = Buffer.concat([w.frame, Buffer.from("\n")]), d = sha(lf);
  const e = JSON.parse(w.enrollmentBytes);
  w.frame = lf;
  w.enrollmentBytes = pin({ ...e, wire_sha256: d });
  w.m = { ...w.m, frame_bytes: lf.length, frame_sha256: d, target_enrollment_sha256: sha(w.enrollmentBytes) };
  assert.equal(issue(gate, issuer, w), null);
  assert.ok(issue(gate, issuer, words("exact")));
});

test("valid six-role chain releases only generic refusal once after independent closure", () => {
  const x = setup(), seal = id();
  x.advance(6);
  x.drain();
  x.attest();
  assert.equal(x.coverage.sealClosedCohort(x.epoch, seal, x.result), false); // Cannot offer after a closure.
  assert.equal(x.offer(), true);
  assert.equal(x.offer(), false);
  assert.equal(x.owner.take(x.epoch), null);
  assert.equal(x.owner.begin(issue(x.gate, x.issuer, words("next"))), null);
  assert.equal(x.coverage.sealClosedCohort(x.epoch, x.result, x.result), false); // Seal != result.
  assert.equal(x.coverage.sealClosedCohort(x.epoch, seal, id()), false); // Seal covers exact frozen candidate.
  assert.equal(x.coverage.sealClosedCohort(x.epoch, seal, x.result), true);
  assert.equal(x.coverage.sealClosedCohort(x.epoch, seal, x.result), false);
  assert.deepEqual(x.owner.take(x.epoch), JSON.parse(refusal));
  assert.equal(x.owner.take(x.epoch), null);
  assert.equal(x.offer(), false);
  assert.equal(x.owner.status(), "successor_eligible");
});

test("same fresh observed child/exit, callback, run, full input, enrollment and raw refusal required", () => {
  const x = setup();
  x.advance(6);
  assert.equal(x.offer(), false); // No actual recipient reap with status 2.
  x.drain();
  for (const patch of [{ child: id() }, { call: id() }, { run: "another" }, { hash: sha("foreign") },
    { length: x.w.m.frame_bytes - 1 }, { enrollment: sha("not target") }, { accepted: 1 }, { accepted: "0" },
    { raw: Buffer.concat([refusal, Buffer.from("\n")]) }, { raw: Buffer.from("wrapper-only") }]) {
    assert.equal(x.offer(patch), false);
    assert.equal(x.owner.take(x.epoch), null);
  }
  assert.equal(x.offer(), true);
  const y = setup();
  y.advance(6);
  y.exit(R.RECIPIENT, 0);
  y.drain();
  assert.equal(y.offer(), false);
});

test("wrapper-only generic output cannot earn a refusal even if other roles exited", () => {
  const x = setup();
  x.advance(5);
  x.drain();
  x.attest(R.RECIPIENT);
  assert.equal(x.offer(), false);
  assert.equal(x.coverage.neverStarted(x.epoch, R.RECIPIENT), false);
  assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), x.result), false);
  assert.equal(x.owner.take(x.epoch), null);
  assert.equal(x.owner.begin(issue(x.gate, x.issuer, words("replacement"))), null);
});

test("opposite stage identities, extra roles and a second tool callback cannot certify", () => {
  const x = setup();
  x.advance(1);
  assert.equal(x.supervisor.started(x.epoch, R.PROBE, id(), x.instances.get(R.LAUNCHER), x.outer), false);
  assert.equal(x.owner.status(), "cleanup_unconfirmed");
  const y = setup();
  y.advance(2);
  assert.equal(y.supervisor.started(y.epoch, R.NATIVE, id(), y.instances.get(R.LAUNCHER), y.probe), false);
  assert.equal(y.owner.status(), "cleanup_unconfirmed");
  const z = setup();
  z.advance(6);
  assert.equal(z.handoff(), false);
  assert.equal(z.handoff(id(), z.w.run, z.w.m.frame_sha256, z.w.m.frame_bytes), false);
  assert.equal(z.owner.status(), "cleanup_unconfirmed");
  const a = setup();
  a.advance(6);
  a.drain();
  assert.equal(a.offer(), true);
  assert.equal(a.supervisor.started(a.epoch, "stock-witness", id(), null, id()), false);
  assert.equal(a.owner.status(), "cleanup_unconfirmed");
  assert.equal(a.owner.take(a.epoch), null);
});

test("cancel after exact child candidate but before release; clean cancellation is not a candidate", () => {
  for (const afterSeal of [false, true]) {
    const x = setup();
    x.advance(6);
    x.drain();
    assert.equal(x.offer(), true);
    x.attest();
    if (afterSeal) assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), x.result), true);
    assert.equal(x.owner.revoke(x.epoch), true);
    assert.equal(x.owner.take(x.epoch), null);
    assert.equal(x.offer(), false);
    if (!afterSeal) {
      assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), x.result), false);
      assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), null), true);
    }
    assert.equal(x.owner.status(), "successor_eligible");
  }
});

test("all six cancellation cuts need independent relevant-role coverage, not stock never-started slots", () => {
  for (let n = 0; n < roles.length; n += 1) {
    const x = setup();
    x.advance(n);
    assert.equal(x.owner.revoke(x.epoch), true);
    x.drain();
    x.attest(R.RECIPIENT);
    assert.equal(x.coverage.neverStarted(x.epoch, "pickup"), false);
    assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), null), false);
    assert.equal(x.owner.status(), "revoked_unconfirmed");
    assert.equal(x.coverage.neverStarted(x.epoch, R.RECIPIENT), true);
    assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), null), true);
    assert.equal(x.owner.take(x.epoch), null);
    assert.equal(x.owner.status(), "successor_eligible");
  }
});

test("hidden descendants or missing coverage disqualify even a fully observed valid recipient", () => {
  const x = setup();
  x.advance(6);
  x.drain();
  assert.equal(x.offer(), true);
  x.attest(R.MCP);
  assert.equal(x.coverage.sealClosedCohort(x.epoch, id(), x.result), false);
  assert.equal(x.coverage.lost(x.epoch), true);
  assert.equal(x.owner.status(), "cleanup_unconfirmed");
  assert.equal(x.owner.take(x.epoch), null);
  assert.equal(x.owner.begin(issue(x.gate, x.issuer, words("other"))), null);
});

test("late replay cannot cross the new run's epoch, result/closure namespaces or scoped wire pin", () => {
  const x = setup(), seal = id();
  x.advance(6);
  x.drain();
  assert.equal(x.offer(), true);
  x.attest();
  assert.equal(x.coverage.sealClosedCohort(x.epoch, seal, x.result), true);
  assert.ok(x.owner.take(x.epoch));
  const y = setup("two", x.gate, x.issuer);
  assert.equal(x.offer(), false);
  assert.equal(x.coverage.sealClosedCohort(x.epoch, seal, x.result), false);
  y.advance(6);
  y.drain();
  assert.equal(y.offer({ result: x.result }), false);
  assert.equal(y.offer({ result: seal }), false);
  assert.equal(y.offer({ run: x.w.run }), false);
  assert.equal(y.offer(), true);
  y.attest();
  assert.equal(y.coverage.sealClosedCohort(y.epoch, seal, y.result), false);
  assert.equal(y.coverage.sealClosedCohort(y.epoch, y.call, y.result), false);
  assert.equal(y.coverage.sealClosedCohort(y.epoch, id(), y.result), true);
  assert.ok(y.owner.take(y.epoch));
});
