import assert from "node:assert/strict";
import test from "node:test";
import { createNonverifiedPresentation, LANE } from "./nonverified.mjs";

const ref = () => Object.freeze({});
const pack = (v, lf = true) => Buffer.from(JSON.stringify(v) + (lf ? "\n" : ""));
const pending = "Pending · current evidence unavailable.";
const withheld = "Evidence withheld.";
const lagFrame = () => pack({ headline: pending, kind: "evidence" });
const refusalFrame = () => pack({ headline: withheld, kind: "evidence" });
const childBytes = () => Buffer.from('{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}');
const safeFailures = [
  ["OFFLINE_LAUNCH_FAILED", "The offline review did not complete. Contact the workflow owner."],
  ["OFFLINE_HOST_UNSUPPORTED", "This host cannot run the offline review. Use the approved offline setup."],
  ["OFFLINE_LAUNCH_TIMED_OUT", "The offline review timed out. Contact the workflow owner."],
  ["OFFLINE_CHILD_NO_VALIDATED_RESULT", "The offline review ended without a validated result. Contact the workflow owner."],
];
const failureFrame = ([code, message] = safeFailures[0], lf = true) => pack({ code, kind: "launch_failure", message }, lf);

function rig(lane = LANE.STOCK, m = createNonverifiedPresentation()) {
  const wrapper = ref(), generation = m.owner.begin(lane, wrapper), child = ref();
  function complete(bytes, exit, eof = true) { return m.wrapperObserver.complete(generation, wrapper, bytes, eof, exit); }
  function lag(witness = ref()) { return m.lagWitness.verified(generation, witness, "PUBLICATION_LAG", 6, 8, true, true, false); }
  function stock(proof = ref()) { return m.stockCoverage.closed(generation, proof); }
  function foreign(proof = ref(), actor = child) { return m.foreignCoverage.closed(generation, actor, proof); }
  function refused(proof = ref(), actor = child, exit = 2, raw = childBytes(), accepted = 0) {
    return m.recipientObserver.refused(generation, actor, proof, exit, raw, accepted);
  }
  function take() { return m.owner.take(generation); }
  return { ...m, m, child, wrapper, generation, complete, lag, stock, foreign, refused, take };
}
function assertParagraph(value, text) {
  assert.deepEqual(value, { tag: "p", text });
  assert.equal(Object.isFrozen(value), true);
  assert.deepEqual(Object.keys(value), ["tag", "text"]);
}

test("no context, no observed EOF, wrong generation and wrong wrapper cannot render", () => {
  const m = createNonverifiedPresentation();
  assert.equal(m.owner.take(), null);
  assert.equal(m.owner.revoke(), false);
  assert.equal(m.wrapperObserver.complete(undefined, ref(), failureFrame(), true, 2), false);
  assert.equal(m.owner.begin("other", ref()), null);
  const x = rig(LANE.STOCK, m);
  assert.equal(x.complete(failureFrame(), 2, false), false);
  assert.equal(m.wrapperObserver.complete(ref(), x.wrapper, failureFrame(), true, 2), false);
  assert.equal(m.wrapperObserver.complete(x.generation, ref(), failureFrame(), true, 2), false);
  assert.equal(x.take(), null);
});

test("lag requires exact wrapper observation, independent lag witness and full stock closure", () => {
  const x = rig(), seal = ref();
  assert.equal(x.complete(lagFrame(), 0), true);
  assert.equal(x.take(), null);
  assert.equal(x.stock(seal), true);
  assert.equal(x.take(), null);
  assert.equal(x.lag(seal), false); // Closure is not independent lineage evidence.
  for (const args of [
    ["UNKNOWN", 6, 8, true, true, false], ["PUBLICATION_LAG", 6, 6, true, true, false],
    ["PUBLICATION_LAG", 6, 8, false, true, false], ["PUBLICATION_LAG", 6, 8, true, false, false],
    ["PUBLICATION_LAG", 6, 8, true, true, true],
  ]) assert.equal(x.lagWitness.verified(x.generation, ref(), ...args), false);
  assert.equal(x.take(), null);
  assert.equal(x.lag(), true);
  assertParagraph(x.take(), pending);
  assert.equal(x.take(), null);
});

test("pending wrapper cannot substitute for actual lag, failed readback or a wrong exit", () => {
  const x = rig();
  assert.equal(x.lag(), true);
  assert.equal(x.stock(), true);
  assert.equal(x.take(), null);
  assert.equal(x.complete(lagFrame(), 2), false);
  assert.equal(x.complete(lagFrame(), 0), false); // Contradictory terminal report does not repair this generation.
  assert.equal(x.take(), null);
  for (const bytes of [Buffer.from(""), lagFrame().subarray(0, -1), Buffer.concat([lagFrame(), lagFrame()]),
    pack({ headline: pending, kind: "evidence", history: "private" })]) {
    const y = rig();
    assert.equal(y.lag(), true);
    assert.equal(y.stock(), true);
    assert.equal(y.complete(bytes, 0), false);
    assert.equal(y.take(), null);
  }
});

test("generic refusal needs the actual child exit, raw refusal, zero accepted ingress and its foreign seal", () => {
  const x = rig(LANE.FOREIGN), receipt = ref();
  assert.equal(x.complete(refusalFrame(), 0), true);
  assert.equal(x.take(), null);
  assert.equal(x.refused(ref(), x.child, 0), false);
  assert.equal(x.refused(ref(), x.child, 2, refusalFrame()), false);
  assert.equal(x.refused(ref(), x.child, 2, childBytes(), 1), false);
  assert.equal(x.refused(ref(), x.child, 2, childBytes(), "0"), false);
  assert.equal(x.refused(receipt), true);
  assert.equal(x.take(), null);
  assert.equal(x.foreign(receipt), false); // Child observation is not cohort closure.
  assert.equal(x.foreign(), true);
  assertParagraph(x.take(), withheld);
  assert.equal(x.take(), null);
});

test("wrapper-only generic verdict and foreign cohort for a different child cannot impersonate child refusal", () => {
  const x = rig(LANE.FOREIGN);
  assert.equal(x.complete(refusalFrame(), 0), true);
  assert.equal(x.foreign(), true);
  assert.equal(x.take(), null);
  assert.equal(x.refused(ref(), ref()), false);
  assert.equal(x.refused(), false);
  assert.equal(x.take(), null);
  const y = rig(LANE.FOREIGN);
  assert.equal(y.complete(refusalFrame(), 0), true);
  assert.equal(y.refused(ref(), y.wrapper), false);
  assert.equal(y.foreign(ref(), y.wrapper), false);
  assert.equal(y.take(), null);
});

test("closure lane, raw child vs wrapper bytes and exact exits are not interchangeable", () => {
  const x = rig();
  assert.equal(x.foreign(), false);
  assert.equal(x.refused(), false);
  assert.equal(x.complete(refusalFrame(), 0), false);
  assert.equal(x.take(), null);
  for (const [bytes, exit] of [[refusalFrame(), 2], [childBytes(), 2], [childBytes(), 0], [lagFrame(), 0]]) {
    const y = rig(LANE.FOREIGN);
    assert.equal(y.stock(), false);
    assert.equal(y.lag(), false);
    assert.equal(y.complete(bytes, exit), false);
    assert.equal(y.take(), null);
  }
});

test("each exact operational wrapper frame yields fixed notice without any child or cleanup claim", () => {
  for (const pair of safeFailures) {
    const x = rig();
    assert.equal(x.take(), null);
    assert.equal(x.complete(failureFrame(pair), 2), true);
    assertParagraph(x.take(), pair[1]);
    assert.equal(x.take(), null);
  }
  for (const [bytes, exit] of [[failureFrame(), 0], [failureFrame(safeFailures[0], false), 2],
    [failureFrame(["OFFLINE_LAUNCH_FAILED", "retry now; private log"]), 2],
    [failureFrame(["UNKNOWN_CODE", safeFailures[0][1]]), 2],
    [Buffer.concat([failureFrame(), Buffer.from(" ")]), 2]]) {
    const x = rig();
    assert.equal(x.complete(bytes, exit), false);
    assert.equal(x.take(), null);
  }
});

test("new generation, cancellation, and reused references cannot restore earlier content", () => {
  const x = rig(), old = ref();
  assert.equal(x.complete(lagFrame(), 0), true);
  assert.equal(x.stock(old), true);
  assert.equal(x.lag(), true);
  const y = rig(LANE.STOCK, x.m);
  assert.equal(x.take(), null);
  assert.equal(x.lag(), false);
  assert.equal(y.stock(old), false);
  assert.equal(y.owner.begin(LANE.STOCK, x.wrapper), null);
  assert.equal(y.take(), null);
  assert.equal(y.complete(failureFrame(), 2), true);
  assert.equal(y.owner.revoke(y.generation), true);
  assert.equal(y.take(), null);
});

test("verified output is outside this seam; contradictory complete wrapper observations cannot replace a card", () => {
  const x = rig();
  assert.equal(x.complete(pack({ headline: "Pending · verified current evidence.", kind: "evidence" }), 0), false);
  assert.equal(x.take(), null);
  const y = rig();
  const offered = failureFrame();
  assert.equal(y.complete(offered, 2), true);
  offered.fill(0); // The caller cannot modify the frozen presentation.
  assert.equal(y.complete(failureFrame(), 2), false);
  assertParagraph(y.take(), safeFailures[0][1]);
  const z = rig();
  assert.equal(z.complete(failureFrame(), 2), true);
  assert.equal(z.complete(failureFrame(safeFailures[1]), 2), false);
  assert.equal(z.take(), null);
});
