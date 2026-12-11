import assert from "node:assert/strict";
import test from "node:test";
import { createDeadlineOwner } from "./deadline.mjs";

const fake = (plans = [["a", [["stock", 80], ["receiver", 50]]], ["foreign", [["receiver", 50]]]]) => {
  let tick = 1000;
  const owner = createDeadlineOwner({ now: () => tick, attemptMs: 100, plans });
  return { owner, at(value) { tick = 1000 + value; } };
};
const start = (owner, attempt, name) => {
  const permit = owner.beginStage(attempt, name);
  assert(permit);
  return permit;
};
const finish = (owner, attempt, permit) =>
  assert.equal(owner.finishStage(attempt, permit.token, "COMPLETED"), true);

test("queue time and the prior stage both reduce the owner budget", () => {
  const { owner, at } = fake();
  const a = owner.accept("a");
  at(30);
  const s = start(owner, a, "stock");
  assert.equal(s.remainingMs, 70);
  at(90);
  finish(owner, a, s);
  const r = start(owner, a, "receiver");
  assert.equal(r.remainingMs, 10);
  at(99);
  finish(owner, a, r);
  assert.equal(owner.commitTiming(a), true);
  assert.deepEqual(owner.status(a), { outcome: "TIMING_ACCEPTED", cleanupConfirmed: false });
  assert.equal(owner.commitTiming(a), false);
});

test("no stage starts on the owner cutoff, even without a timer callback", () => {
  const { owner, at } = fake();
  const a = owner.accept("a");
  at(100);
  assert.equal(owner.beginStage(a, "stock"), null);
  assert.equal(owner.status(a).outcome, "OWNER_DEADLINE_EXPIRED");
});

test("finishing before cutoff does not permit a commit at or after cutoff", () => {
  for (const edge of [100, 115]) {
    const { owner, at } = fake();
    const a = owner.accept("foreign");
    const s = start(owner, a, "receiver");
    finish(owner, a, s);
    at(edge);
    assert.equal(owner.commitTiming(a), false);
    assert.equal(owner.status(a).outcome, "OWNER_DEADLINE_EXPIRED");
  }
});

test("a completion on its smaller stage boundary stays a stage expiry", () => {
  const { owner, at } = fake();
  const a = owner.accept("a"), s = start(owner, a, "stock");
  at(80);
  assert.equal(owner.finishStage(a, s.token, "COMPLETED"), false);
  assert.equal(owner.beginStage(a, "receiver"), null);
  assert.equal(owner.status(a).outcome, "STAGE_DEADLINE_EXPIRED");
});

test("exact attempt and stage tokens, exact lane sequence, and no overlapping stage", () => {
  const { owner } = fake();
  const a = owner.accept("a"), s = start(owner, a, "stock");
  assert.equal(owner.finishStage({}, s.token, "COMPLETED"), false);
  assert.equal(owner.finishStage(a, {}, "COMPLETED"), false);
  assert.equal(owner.beginStage(a, "receiver"), null);
  assert.equal(owner.commitTiming(a), false);
  finish(owner, a, s);
  assert.equal(owner.beginStage(a, "stock"), null);
  const r = start(owner, a, "receiver");
  assert.equal(owner.finishStage(a, s.token, "COMPLETED"), false);
  finish(owner, a, r);
  assert.equal(owner.commitTiming(a), true);
});

test("explicit cancellation is distinct and cannot return an attempt to eligibility", () => {
  const { owner } = fake();
  const a = owner.accept("a"), s = start(owner, a, "stock");
  assert.equal(owner.cancel(a), true);
  assert.equal(owner.finishStage(a, s.token, "COMPLETED"), false);
  assert.equal(owner.status(a).outcome, "CANCELLED");
  assert.equal(owner.accept("foreign"), null);
  assert.equal(owner.confirmCleanup(a, "PARTIAL"), false);
  assert.equal(owner.accept("foreign"), null);
  assert.equal(owner.confirmCleanup(a, "COMPLETE_OBSERVED"), true);
  assert.equal(owner.accept("a"), null);
  const b = owner.accept("foreign");
  assert(b);
  assert.equal(owner.finishStage(a, s.token, "COMPLETED"), false);
  assert.equal(owner.confirmCleanup(a, "COMPLETE_OBSERVED"), false);
  assert.equal(owner.beginStage(b, "stock"), null);
  assert(start(owner, b, "receiver"));
});

test("no output attestation is unknown, and cannot promote to expiry, lag, or refusal", () => {
  const { owner, at } = fake();
  const a = owner.accept("foreign"), s = start(owner, a, "receiver");
  for (const unmapped of ["PUBLICATION_LAG", "FOREIGN_REFUSAL", "TIMEOUT"]) {
    assert.equal(owner.finishStage(a, s.token, unmapped), false);
    assert.equal(owner.status(a).outcome, null);
  }
  assert.equal(owner.finishStage(a, s.token, "UNKNOWN_FAILURE"), false);
  at(105);
  assert.equal(owner.status(a).outcome, "UNKNOWN_FAILURE");
  assert.equal(owner.commitTiming(a), false);
  assert.equal(owner.accept("a"), null);
});

test("a regressing clock fails closed even after complete cleanup", () => {
  const { owner, at } = fake();
  const a = owner.accept("a");
  at(10);
  const s = start(owner, a, "stock");
  at(9);
  assert.equal(owner.finishStage(a, s.token, "COMPLETED"), false);
  assert.equal(owner.status(a).outcome, "CLOCK_UNAVAILABLE");
  assert.equal(owner.confirmCleanup(a, "COMPLETE_OBSERVED"), true);
  at(11);
  assert.equal(owner.accept("foreign"), null);
});

test("a late observation preserves the earliest elapsed deadline", () => {
  const stageFirst = fake();
  const a = stageFirst.owner.accept("a");
  start(stageFirst.owner, a, "stock");
  stageFirst.at(110);
  assert.equal(stageFirst.owner.status(a).outcome, "STAGE_DEADLINE_EXPIRED");

  const tie = fake();
  const b = tie.owner.accept("a");
  tie.at(30);
  assert.equal(start(tie.owner, b, "stock").remainingMs, 70);
  tie.at(100);
  assert.equal(tie.owner.status(b).outcome, "OWNER_DEADLINE_EXPIRED");
});
