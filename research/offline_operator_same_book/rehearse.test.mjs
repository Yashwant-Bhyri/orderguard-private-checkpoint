import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import test from "node:test";
import { fileURLToPath } from "node:url";

import { checkSyntheticObservation, rehearsed } from "./rehearse.mjs";

const fixture = fileURLToPath(new URL("./fixture.py", import.meta.url));
function raw(label) {
  const child = spawnSync("python3", ["-E", "-B", "-s", fixture, label]);
  assert.ifError(child.error);
  assert.equal(child.status, 0);
  return child.stdout;
}
function rewrap(record) {
  const body = Buffer.from(JSON.stringify(record));
  return Buffer.concat([Buffer.from(`OG-SAME-BOOK/1 current ${body.length}\n`), body, Buffer.from("\n")]);
}
const content = frame => JSON.parse(frame.subarray(frame.indexOf(10) + 1, -1).toString());
const current = raw("current");

test("pointer-only movement stays pending; fresh recheck yields exact current view", () => {
  const requested = [];
  const cases = rehearsed(label => {
    requested.push(label);
    return raw(label);
  }).scenarios;
  assert.deepEqual(requested, ["lag", "lag", "current", "lag", "stale", "lag", "sibling"]);
  assert.deepEqual(cases.no_recheck.pending, cases.no_recheck.after_selector_change);
  for (const c of Object.values(cases)) {
    assert.equal(c.pointer_only_delta.fixture_read_attempts, 0);
    assert.equal(c.pointer_only_delta.fixture_frames_received, 0);
    assert.equal(c.pointer_only_delta.evidence_commits, 0);
  }
  assert.deepEqual(cases.exact.handoff, []);
  assert.deepEqual(cases.exact.terminal.slice(2).map(row => row.text),
    ["[3,15) NEW-DEPTH 5m", "[6,17) NEW-MOOR 23"]);
});

test("fresh current envelopes do not promote stale or sibling evidence", () => {
  assert.equal(checkSyntheticObservation(raw("stale"), "current"), "wrong_publication");
  assert.equal(checkSyntheticObservation(raw("sibling"), "current"), "wrong_scope");
});

test("matching sequence and wrong writer head fail scope binding", () => {
  const frame = content(current);
  frame.scope.writer_head = "b".repeat(64);
  assert.equal(checkSyntheticObservation(rewrap(frame), "current"), "wrong_scope");
});

test("same cut with changed quote fails exact payload binding", () => {
  const frame = content(current);
  frame.required[0].quote = "NEW-DEPTH 9m";
  assert.equal(checkSyntheticObservation(rewrap(frame), "current"), "wrong_observation_bytes");
  assert.equal(checkSyntheticObservation(current, "current"), null);
});

test("no truncated or extended transport accepted", () => {
  assert.throws(() => checkSyntheticObservation(current.subarray(0, -1), "current"), /EOF/u);
  assert.throws(() => checkSyntheticObservation(Buffer.concat([current, Buffer.from("\n")]), "current"), /EOF/u);
});
