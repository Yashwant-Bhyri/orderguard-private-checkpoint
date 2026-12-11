import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import test from "node:test";
import { CASE, ENTRY, REFUSAL_SHA256, ROLES as R, TOPOLOGY_SHA256, createForeignControlGate } from "./foreign_barrier.mjs";

const hash = data => createHash("sha256").update(data).digest("hex");
const pin = data => Buffer.from(JSON.stringify(data, (_, value) => value && typeof value === "object" && !Array.isArray(value)
  ? Object.fromEntries(Object.keys(value).sort().map(k => [k, value[k]])) : value));
const token = () => Object.freeze({});
const rawRefusal = Buffer.from('{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}');
const roles = [R.LAUNCHER, R.PROBE, R.NATIVE, R.MCP, R.BRIDGE, R.RECIPIENT];

function rig() {
  const issuer = token(), entry = hash("known separate entry");
  const gate = createForeignControlGate(issuer, entry);
  const identity = { review: "glaze-review", job_id: "measure-tile-depth", notice_id: hash("notice"),
    status: "CURRENT_EVIDENCE_UNAVAILABLE" };
  const target = { tenant: "fiction", book: "atelier", generation: "day2" };
  const foreign = { ...target, book: "study" };
  const frame = pin({ ...identity, scope: foreign, schema: "og.system-one-pickup-view/v1", job_status: "pending",
    authorizes_action: false, evidence_only: true, message: "current evidence unavailable" });
  const frameSha = hash(frame);
  function admit(label) {
    const run = "attempt-delta-" + label;
    const enrollment = pin({ ...identity, scope: target, schema: "og.system-one-recipient.enrollment/v1",
      run_id: run, current_cut: null, required: [], source_text: {}, wire_sha256: frameSha });
    const enrollmentSha = hash(enrollment);
    const manifest = pin({ schema: "og.foreign-control-admission/v1", kind: CASE, entry: ENTRY, entry_sha256: entry,
      case_id: "case-" + label, run_id: run, topology_sha256: TOPOLOGY_SHA256,
      frame_bytes: frame.length, frame_sha256: frameSha, target_enrollment_sha256: enrollmentSha,
      refusal_sha256: REFUSAL_SHA256, offered_scope: foreign, target_scope: target });
    const grant = gate.admission.issue(issuer, manifest, hash(manifest), frame, enrollment);
    assert.ok(grant);
    return { grant, run, enrollmentSha };
  }
  const retired = gate.owner.begin(admit("prior").grant);
  assert.equal(gate.owner.revoke(retired), true);
  for (const role of roles) assert.equal(gate.coverage.neverStarted(retired, role), true);
  assert.equal(gate.coverage.sealClosedCohort(retired, token(), null), true);

  const nextGrant = admit("next").grant;
  const { grant, run, enrollmentSha } = admit("current");
  const epoch = gate.owner.begin(grant);
  const [wrapper, probe, native, mcp, bridge, child] = roles.map(token);
  const [outer, ps, ns, call, result] = Array.from({ length: 5 }, token);
  function start(role, instance, parent, session) {
    assert.equal(gate.supervisor.started(epoch, role, instance, parent, session), true);
  }
  start(R.LAUNCHER, wrapper, null, outer);
  start(R.PROBE, probe, wrapper, ps);
  assert.equal(gate.supervisor.reaped(epoch, R.PROBE, probe, 0), true);
  start(R.NATIVE, native, wrapper, ns);
  start(R.MCP, mcp, native, ns);
  start(R.BRIDGE, bridge, native, ns);

  const report = (override = {}) => {
    const a = { epoch, mcp, bridge, call, run, frameSha, size: frame.length, ...override };
    return gate.supervisor.handoff(a.epoch, a.mcp, a.bridge, a.call, a.run, a.frameSha, a.size);
  };
  function finish() {
    start(R.RECIPIENT, child, bridge, ns);
    for (const [role, instance, status] of [[R.RECIPIENT, child, 2], [R.BRIDGE, bridge, 0], [R.MCP, mcp, 0],
      [R.NATIVE, native, 0], [R.LAUNCHER, wrapper, 0]]) {
      assert.equal(gate.supervisor.reaped(epoch, role, instance, status), true);
    }
    assert.equal(gate.supervisor.offer(epoch, child, call, result, run, frameSha, frame.length,
      enrollmentSha, 0, rawRefusal), true);
    for (const [i, instance] of [wrapper, probe, native, mcp, bridge, child].entries()) {
      assert.equal(gate.coverage.reaped(epoch, roles[i], instance), true);
    }
    assert.equal(gate.owner.take(epoch), null);
    assert.equal(gate.coverage.sealClosedCohort(epoch, token(), result), true);
  }
  function permanentlyBlocked() {
    assert.equal(gate.owner.status(), "cleanup_unconfirmed");
    assert.equal(gate.owner.take(epoch), null);
    assert.equal(gate.coverage.sealClosedCohort(epoch, token(), result), false);
    assert.equal(gate.owner.begin(nextGrant), null);
  }
  return { gate, epoch, retired, mcp, bridge, call, run, frame, report, finish, permanentlyBlocked };
}

for (const [description, malformed] of [
  ["wrong exact digest", () => ({ frameSha: hash("different valid-looking digest") })],
  ["partial ingress", x => ({ size: x.frame.length - 1 })],
  ["recycled owned process reference as call", x => ({ call: x.bridge })],
  ["numeric call reference", () => ({ call: 101 })],
]) {
  test("first attributable " + description + " permanently blocks retry", () => {
    const x = rig();
    assert.equal(x.report(malformed(x)), false);
    assert.equal(x.report({ call: token() }), false);
    x.permanentlyBlocked();
  });
}
test("attributable first attempt after the exact bridge has reaped is not replaceable", () => {
  const x = rig();
  assert.equal(x.gate.supervisor.reaped(x.epoch, R.BRIDGE, x.bridge, 0), true);
  assert.equal(x.report(), false);
  x.permanentlyBlocked();
});
test("stale/wrong-run or foreign-pair noise before and after one exact event does not enter cardinality", () => {
  const x = rig();
  const noise = [{ epoch: x.retired }, { run: "different-run" }, { mcp: token() }, { bridge: token() }];
  for (const event of noise) assert.equal(x.report(event), false);
  assert.equal(x.gate.owner.status(), "unconfirmed");
  assert.equal(x.report(), true);
  for (const event of [...noise].reverse()) assert.equal(x.report(event), false);
  assert.equal(x.report(), false); // Exact observation replay, not a second call.
  x.finish();
  assert.deepEqual(x.gate.owner.take(x.epoch), JSON.parse(rawRefusal));
  assert.equal(x.gate.owner.take(x.epoch), null);
});
test("different attributable second call revokes even a completed offer", () => {
  const x = rig();
  assert.equal(x.report(), true);
  x.finish();
  assert.equal(x.report({ call: token() }), false);
  x.permanentlyBlocked();
});
