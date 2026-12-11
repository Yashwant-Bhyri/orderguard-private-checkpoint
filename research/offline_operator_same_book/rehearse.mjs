// Synthetic pane composition only. These pins label fictional data, not authority.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { fileURLToPath, pathToFileURL } from "node:url";

import { LANE } from "../offline_operator_status/nonverified.mjs";
import { createInertPaneJoin, createMemoryPane } from "../offline_operator_status/pane_join.mjs";
import { ROLES as R } from "../offline_process_supervision/barrier.mjs";

const SOURCE = fileURLToPath(new URL("./fixture.py", import.meta.url));
const SCOPE = Object.freeze({
  tenant: "storybook", book: "reed-harbor", generation: "g2", shard: "west",
  review: "pontoon-register", request: "current-depth-and-mooring", effective_tick: 611,
  writer_seq: 8, writer_head: "e4670bbabd86b7304830488b3fd3bdc7431e6ce6f7e6e4ce6e756df084cb1826d",
});
const OLD = "e7ecbde159038bd964b8ebd27563b3dd747c8d4fad3fbaa61f4d7fda3da12588f";
const NEW = "c262329379d7f2869a62c3480b7f82d065c14ab4d155907add40988af5e4942bd";
const PAYLOAD_PINS = Object.freeze({
  lag: "97ac76d7b91dd77a949efc57631714ea002bd2aa734107b92ff67ba7a5bef628",
  current: "6eb5e3d610311c0af34543839994db2501850853e1f4080f62f6dea240aa45ac",
});
const PENDING = "Pending · current evidence unavailable.";
const VERIFIED = "Pending · verified current evidence.";
const EXPECTED_PENDING = [{ tag: "p", text: PENDING }];
const EXPECTED_CURRENT = [
  { tag: "p", text: VERIFIED },
  { tag: "p", text: "Sequence 8 · tick 611" },
  { tag: "pre", text: "[3,15) NEW-DEPTH 5m" },
  { tag: "pre", text: "[6,17) NEW-MOOR 23" },
];
const LIMIT = 4096;
const HEADER = /^OG-SAME-BOOK\/1 (lag|current) ([1-9][0-9]{0,3})$/u;
const decodeUTF8 = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
const token = () => Object.freeze(Object.create(null));
const sortKeys = (_key, value) => value && typeof value === "object" && !Array.isArray(value)
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, value[key]])) : value;
const wire = value => Buffer.from(JSON.stringify(value, sortKeys) + "\n");

function fixtureRead(label) {
  const child = spawnSync("python3", ["-E", "-B", "-s", SOURCE, label], {
    stdio: ["ignore", "pipe", "pipe"], env: { PATH: process.env.PATH, LC_ALL: "C.UTF-8" },
    timeout: 6000, maxBuffer: LIMIT,
  });
  assert.equal(child.error, undefined, "fictional fixture child did not finish");
  assert.equal(child.signal, null, "fictional fixture child stopped by signal");
  assert.equal(child.status, 0, "fictional fixture child did not exit zero");
  assert.equal(child.stderr.length, 0, "fictional fixture child produced diagnostics");
  return child.stdout;
}

function decodeFrame(frame, label) {
  assert.ok(Buffer.isBuffer(frame) && frame.length <= LIMIT, "frame bound");
  const lf = frame.indexOf(10);
  assert.ok(lf > 0 && lf < 64, "header length");
  const header = frame.subarray(0, lf);
  assert.ok(header.every(byte => byte >= 32 && byte <= 126), "header bytes");
  const parsed = HEADER.exec(header.toString("ascii"));
  assert.ok(parsed && parsed[1] === label, "frame label");
  const payload = frame.subarray(lf + 1, -1);
  assert.ok(payload.length === Number(parsed[2]) && frame.at(-1) === 10, "frame length or EOF");
  return { raw: payload, record: JSON.parse(decodeUTF8.decode(payload)) };
}

function admit(raw, record, phase) {
  if (!record || typeof record !== "object" || !record.scope ||
      Object.keys(record.scope).length !== Object.keys(SCOPE).length ||
      !Object.entries(SCOPE).every(([key, value]) => record.scope[key] === value)) {
    return "wrong_scope";
  }
  const lag = phase === "lag";
  if (record.publication?.sequence !== (lag ? 6 : 8) ||
      record.publication?.pointer !== (lag ? OLD : NEW)) return "wrong_publication";
  if (digest(raw) !== PAYLOAD_PINS[phase]) return "wrong_observation_bytes";
  return null;
}

// Fault-injection seam for independent tests, never a consumed authority.
export function checkSyntheticObservation(frame, phase) {
  assert.ok(phase === "lag" || phase === "current", "unsupported phase");
  const { raw, record } = decodeFrame(frame, phase);
  return admit(raw, record, phase);
}

function publishLag(pane, record) {
  const wrapper = token();
  const handle = pane.owner.beginStatus(LANE.STOCK, wrapper);
  assert.ok(handle);
  const status = pane.statusPorts;
  assert.ok(status.wrapper.complete(handle, wrapper, wire({ headline: PENDING, kind: "evidence" }), true, 0));
  assert.ok(status.lag.witnessed(handle, token(), "PUBLICATION_LAG",
    record.publication.sequence, record.scope.writer_seq, true, true, false));
  assert.equal(pane.owner.publishStatus(handle), null, "pending before injected closure");
  assert.ok(status.stockClosure.closed(handle, token()));
  assert.ok(pane.owner.publishStatus(handle));
  return handle;
}

function publishCurrent(pane, handle, record) {
  // Roles, starts, waits, and seal below are modeled inputs to the pinned pane,
  // never observations of the Python fixture child or any stock process.
  const ports = pane.verifiedPorts;
  const launcherSession = token(), nativeSession = token();
  const entries = new Map();
  const start = (role, parent, session) => {
    const identity = token();
    entries.set(role, identity);
    assert.ok(ports.supervisor.started(handle, role, identity, parent && entries.get(parent), session));
  };
  const reap = role => {
    const identity = entries.get(role);
    assert.ok(ports.supervisor.reaped(handle, role, identity));
    assert.ok(ports.coverage.reaped(handle, role, identity));
  };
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
  for (const role of [R.RECIPIENT, R.BRIDGE, R.MCP, R.NATIVE, R.LAUNCHER]) reap(role);
  const result = token(), launcher = entries.get(R.LAUNCHER), child = entries.get(R.RECIPIENT);
  const projected = wire({
    committed_seq: record.publication.sequence,
    effective_tick: record.scope.effective_tick,
    headline: VERIFIED, kind: "evidence", required: record.required,
  });
  const candidate = ports.projection.admit(handle, launcher, child, result, projected, 0, null, true);
  assert.ok(candidate);
  assert.ok(ports.supervisor.offer(handle, launcher, child, result, candidate));
  assert.equal(pane.owner.publishVerified(handle, candidate), null, "verified before injected closure");
  assert.ok(ports.coverage.sealClosedCohort(handle, token()));
  assert.ok(pane.owner.publishVerified(handle, candidate));
  return candidate;
}

function trajectory(sourceRead, recheckLabel, expectedRefusal, recheck = true) {
  const memory = createMemoryPane();
  const read = memory.reader.read;
  const counters = {
    fixture_read_attempts: 0, fixture_frames_received: 0,
    fixture_children_exited_zero: sourceRead === fixtureRead ? 0 : null,
    pending_commits: 0, evidence_commits: 0,
  };
  const transport = [];
  const fixture = label => {
    counters.fixture_read_attempts++;
    const stdout = sourceRead(label);
    if (sourceRead === fixtureRead) counters.fixture_children_exited_zero++;
    const parsed = decodeFrame(stdout, label === "lag" ? "lag" : "current");
    counters.fixture_frames_received++;
    transport.push({ label, bytes: stdout.length, sha256: digest(stdout) });
    return parsed;
  };
  const pane = createInertPaneJoin({
    reader: memory.reader,
    writer: {
      replace(rows) {
        memory.writer.replace(rows);
        if (rows.length === 1) counters.pending_commits++;
        if (rows.length === 4) counters.evidence_commits++;
      },
      detach: memory.writer.detach,
    },
  });
  const lag = fixture("lag");
  assert.equal(admit(lag.raw, lag.record, "lag"), null);
  const previous = publishLag(pane, lag.record);
  const pending = read();
  assert.deepEqual(pending, EXPECTED_PENDING);
  // Deliberately unobserved by the read path: move only a fixture selector.
  // An actual publication, subscription, or automatic recheck would be a
  // different experiment. No fixture function is invoked at this boundary.
  const beforeSelectorChange = { ...counters };
  let publicationSelector = "lag";
  publicationSelector = recheckLabel;
  const afterSelectorChange = read();
  assert.deepEqual(afterSelectorChange, pending);
  assert.deepEqual(counters, beforeSelectorChange);
  const pointerOnlyDelta = {
    fixture_read_attempts: counters.fixture_read_attempts - beforeSelectorChange.fixture_read_attempts,
    fixture_frames_received: counters.fixture_frames_received - beforeSelectorChange.fixture_frames_received,
    fixture_children_exited_zero: sourceRead === fixtureRead
      ? counters.fixture_children_exited_zero - beforeSelectorChange.fixture_children_exited_zero : null,
    pending_commits: counters.pending_commits - beforeSelectorChange.pending_commits,
    evidence_commits: counters.evidence_commits - beforeSelectorChange.evidence_commits,
  };
  const oldWhilePending = pane.owner.publishStatus(previous);
  assert.equal(oldWhilePending, null);
  assert.deepEqual(read(), pending);
  if (!recheck) {
    return { pending, after_selector_change: afterSelectorChange, pointer_only_delta: pointerOnlyDelta,
      counters, transport };
  }

  // The one explicit, synthetic recheck in this trajectory. Negative
  // trajectories are separate; never recover from a refusal by reading again.
  const fresh = pane.owner.beginVerified();
  assert.ok(fresh);
  assert.notEqual(previous, fresh);
  const handoff = read();
  assert.deepEqual(handoff, []);
  assert.equal(pane.owner.publishStatus(previous), null);
  assert.deepEqual(read(), handoff);
  const current = fixture(publicationSelector);
  const refusal = admit(current.raw, current.record, "current");
  assert.equal(refusal, expectedRefusal);
  let accepted;
  if (!refusal) accepted = publishCurrent(pane, fresh, current.record);
  const terminal = read();
  assert.deepEqual(terminal, refusal ? [] : EXPECTED_CURRENT);
  assert.equal(pane.owner.publishStatus(previous), null);
  if (accepted) assert.equal(pane.owner.publishVerified(fresh, accepted), null);
  assert.deepEqual(read(), terminal);
  assert.deepEqual(counters, {
    fixture_read_attempts: 2, fixture_frames_received: 2,
    fixture_children_exited_zero: sourceRead === fixtureRead ? 2 : null,
    pending_commits: 1, evidence_commits: refusal ? 0 : 1,
  });
  return { pending, after_selector_change: afterSelectorChange, pointer_only_delta: pointerOnlyDelta,
    handoff, terminal, refusal, counters, transport };
}

export function rehearsed(sourceRead = fixtureRead) {
  return {
    schema: "og.synthetic-offline-same-book-receipt/v1",
    scope: "framed-fictional-fixtures; copied-memory-view; injected-authority; no-launch",
    scenarios: {
      no_recheck: trajectory(sourceRead, "current", null, false),
      exact: trajectory(sourceRead, "current", null),
      same_book_stale: trajectory(sourceRead, "stale", "wrong_publication"),
      sibling_same_cut: trajectory(sourceRead, "sibling", "wrong_scope"),
    },
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  console.log(JSON.stringify(rehearsed()));
}
