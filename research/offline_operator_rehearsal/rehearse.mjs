import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import { LANE } from "../offline_operator_status/nonverified.mjs";
import { createInertPaneJoin, createMemoryPane } from "../offline_operator_status/pane_join.mjs";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";

const root = fileURLToPath(new URL("../../", import.meta.url));
const pins = JSON.parse(readFileSync(new URL("./pins.json", import.meta.url), "utf8"));
const digest = raw => createHash("sha256").update(raw).digest("hex");
const ref = () => Object.freeze({});
const utf = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });
const wire = value => Buffer.from(JSON.stringify(value) + "\n", "utf8");
const MAX_PLAN = 4096;
const MAX_PIPE = 12 * 1024;
const TICK = 507;

function decodeTransfer(stdout) {
  assert.ok(Buffer.isBuffer(stdout) && stdout.length <= MAX_PIPE, "fixture size");
  const frames = {};
  let cursor = 0;
  for (const lane of ["healthy", "lag"]) {
    const lf = stdout.indexOf(10, cursor);
    assert.ok(lf > cursor && lf - cursor <= 64, "fixture header bound");
    const head = stdout.subarray(cursor, lf);
    assert.ok(head.every(byte => byte >= 32 && byte <= 126), "fixture header bytes");
    const match = /^OG-PREP-REHEARSAL\/1 (healthy|lag) ([1-9][0-9]{0,3})$/u.exec(head.toString("ascii"));
    assert.ok(match && match[1] === lane, "fixture lane or order");
    const n = Number(match[2]);
    const end = lf + 1 + n;
    assert.ok(n <= MAX_PLAN && end < stdout.length && stdout[end] === 10, "fixture byte length or EOF");
    frames[lane] = Object.freeze({ lane, raw: Buffer.from(stdout.subarray(lf + 1, end)) });
    cursor = end + 1;
  }
  assert.equal(cursor, stdout.length, "fixture trailer");
  return frames;
}

function readPythonPlans() {
  const result = spawnSync("python3", ["-E", "-B", "-s", "-m", "research.offline_operator_rehearsal.produce"], {
    cwd: root, env: { PATH: process.env.PATH, LC_ALL: "C.UTF-8" },
    stdio: ["ignore", "pipe", "pipe"], maxBuffer: MAX_PIPE, timeout: 6000,
  });
  assert.equal(result.error, undefined, "local fixture child did not finish within its bounds");
  assert.equal(result.signal, null, "local fixture child did not exit normally");
  assert.equal(result.status, 0, "local fixture child failed");
  assert.equal(result.stderr.length, 0, "unexpected fixture diagnostics");
  return { frames: decodeTransfer(result.stdout), stdout: result.stdout };
}

function checkedPlan(frame, lane) {
  assert.equal(frame.lane, lane, "wrong fixture lane");
  assert.ok(Buffer.isBuffer(frame.raw) && frame.raw.length > 0 && frame.raw.length <= MAX_PLAN, "plan bound");
  const exact = Buffer.from(frame.raw);
  const plan = JSON.parse(utf.decode(exact));
  const pin = pins[lane];
  assert.equal(plan?.schema, "og.offline-operator.single-review-plan/v3", "plan schema");
  assert.ok(plan.root === pin.root && plan.run_id === pin.run, "wrong lane identity");
  assert.ok(plan.source?.effective_tick === TICK && plan.source.writer_seq === pin.seq &&
    plan.source.writer_head === pin.head && plan.pointer_sha256 === pin.pointer &&
    plan.frontier_sha256 === pin.frontier, "wrong cut or pointer");
  assert.equal(digest(exact), pin.plan, "wrong exact plan digest");
  return { seq: plan.source.writer_seq, tick: plan.source.effective_tick };
}

// Synthetic attestation injection only. The local Python child's real EOF and
// exit establish transport, never any of these modeled status/wait observations.
function admitModelVerified(pane, plan) {
  const { owner, verifiedPorts: ports } = pane;
  const epoch = owner.beginVerified();
  assert.ok(epoch);
  const l = ref(), n = ref(), records = new Map();
  function start(role, parent, session) {
    records.set(role, ref());
    assert.equal(ports.supervisor.started(epoch, role, records.get(role), parent ? records.get(parent) : null, session), true);
  }
  function wait(role) {
    assert.equal(ports.supervisor.reaped(epoch, role, records.get(role)), true);
    assert.equal(ports.coverage.reaped(epoch, role, records.get(role)), true);
  }
  start(R.LAUNCHER, null, l);
  for (const role of [R.WITNESS, R.PICKUP, R.SYSTEM_ONE]) { start(role, R.LAUNCHER, l); wait(role); }
  start(R.PROBE, R.LAUNCHER, ref());
  wait(R.PROBE);
  start(R.NATIVE, R.LAUNCHER, n);
  start(R.MCP, R.NATIVE, n);
  start(R.BRIDGE, R.NATIVE, n);
  start(R.RECIPIENT, R.BRIDGE, n);
  for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) wait(role);
  const result = ref(), launcher = records.get(R.LAUNCHER), child = records.get(R.RECIPIENT);
  const modeledProjection = wire({
    committed_seq: plan.seq, effective_tick: plan.tick, headline: "Pending · verified current evidence.",
    kind: "evidence", required: pins.healthy.quote_rows,
  });
  const offer = ports.projection.admit(epoch, launcher, child, result, modeledProjection, 0, null, true);
  assert.ok(offer);
  assert.equal(ports.supervisor.offer(epoch, launcher, child, result, offer), true);
  assert.equal(ports.coverage.sealClosedCohort(epoch, ref()), true);
  assert.ok(owner.publishVerified(epoch, offer));
  return { epoch, offer };
}

function admitModelLag(pane, plan, read) {
  const { owner, statusPorts: status } = pane;
  const wrapper = ref(), epoch = owner.beginStatus(LANE.STOCK, wrapper);
  assert.ok(epoch);
  assert.deepEqual(read(), []);
  const fixedWrapper = wire({ headline: "Pending · current evidence unavailable.", kind: "evidence" });
  assert.equal(status.wrapper.complete(epoch, wrapper, fixedWrapper, true, 0), true);
  assert.equal(status.lag.witnessed(epoch, ref(), "PUBLICATION_LAG", pins.lag.published_seq,
    plan.seq, true, true, false), true);
  assert.equal(owner.publishStatus(epoch), null, "status without independent closure");
  assert.deepEqual(read(), []);
  assert.equal(status.stockClosure.closed(epoch, ref()), true);
  assert.ok(owner.publishStatus(epoch));
  return epoch;
}

function oneScenario(frames) {
  const memory = createMemoryPane();
  const pane = createInertPaneJoin(memory);
  const read = memory.reader.read;
  let phase = "empty";
  const acceptHealthy = frame => {
    assert.equal(phase, "empty", "out-of-order healthy attempt");
    const model = admitModelVerified(pane, checkedPlan(frame, "healthy"));
    phase = "healthy";
    return model;
  };
  const acceptLag = frame => {
    assert.equal(phase, "healthy", "out-of-order lag attempt");
    const model = admitModelLag(pane, checkedPlan(frame, "lag"), read);
    phase = "lag";
    return model;
  };

  const acceptedHealthy = acceptHealthy(frames.healthy);
  const healthySeen = read();
  assert.deepEqual(healthySeen, [
    { tag: "p", text: "Pending · verified current evidence." },
    { tag: "p", text: "Sequence 6 · tick 507" },
    { tag: "pre", text: "[3,14) flow 16 L/s" },
    { tag: "pre", text: "[3,25) Check ceramic air gate" },
  ]);
  assert.throws(() => acceptLag(frames.healthy), /wrong fixture lane/u);
  assert.throws(() => acceptLag({ ...frames.healthy, lane: "lag" }), /wrong lane identity/u);
  const changedCut = utf.decode(frames.lag.raw).replace('"writer_seq":8', '"writer_seq":6');
  assert.throws(() => acceptLag({ ...frames.lag, raw: Buffer.from(changedCut) }), /wrong cut or pointer/u);
  const changedBytes = utf.decode(frames.lag.raw).replace(/"inventory_sha256":"[0-9a-f]{64}"/u,
    '"inventory_sha256":"' + "0".repeat(64) + '"');
  assert.throws(() => acceptLag({ ...frames.lag, raw: Buffer.from(changedBytes) }), /wrong exact plan digest/u);
  assert.deepEqual(read(), healthySeen, "rejected plan affected previous display");

  const acceptedLag = acceptLag(frames.lag);
  const lagSeen = read();
  assert.deepEqual(lagSeen, [{ tag: "p", text: "Pending · current evidence unavailable." }]);
  assert.equal(pane.owner.publishVerified(acceptedHealthy.epoch, acceptedHealthy.offer), null);
  assert.equal(pane.owner.publishStatus(acceptedLag), null);
  assert.throws(() => acceptHealthy(frames.healthy), /out-of-order healthy attempt/u);
  assert.deepEqual(read(), lagSeen, "late or replayed application affected current display");
  return { healthy: healthySeen, lag: lagSeen };
}

const { frames, stdout } = readPythonPlans();
assert.throws(() => decodeTransfer(stdout.subarray(0, stdout.length - 1)), /fixture byte length or EOF/u);
const seen = oneScenario(frames);
console.log(JSON.stringify({
  schema: "og.synthetic-offline-rehearsal-receipt/v1",
  transport: "one-bounded-python-stdout-pipe",
  transferred: Object.fromEntries(["healthy", "lag"].map(lane => [lane, {
    bytes: frames[lane].raw.length, sha256: digest(frames[lane].raw), writer_seq: pins[lane].seq,
  }])),
  display: seen,
  rejected: ["truncated-transfer", "wrong-lane", "relabelled-lane", "wrong-cut", "wrong-digest", "late-verified", "replayed-status"],
  scope: "injected-wait-closure-lag-facts; synthetic-memory-pane; no-authority",
}));
