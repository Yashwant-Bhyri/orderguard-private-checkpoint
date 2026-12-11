import assert from "node:assert/strict";
import { tmpdir } from "node:os";
import test from "node:test";
import { createOperatorIntake } from "./browser_intake.mjs";
import { createOwnedOperatorIntake, mintOwnedLaunch } from "./owned_intake.mjs";

const headline = "Pending · verified current evidence.";
const frame = Buffer.from(JSON.stringify({
  committed_seq: 4, effective_tick: 20, headline, kind: "evidence",
  required: [{ end: 12, quote: "old quote", start: 3 }, { end: 3, quote: "pin", start: 0 }],
}) + "\n");
const displayed = [headline, "Sequence 4 · tick 20", "[3,12) old quote", "[0,3) pin"];
function panel() {
  const el = {
    content: [],
    ownerDocument: { createElement: tag => ({ tag, textContent: "" }) },
    replaceChildren(...nodes) { this.content = nodes; },
  };
  const intake = createOperatorIntake(el);
  return { begin: () => intake.begin(), text: () => el.content.map(node => node.textContent) };
}
function owner(begin) {
  const source = "require('node:fs').writeSync(1, Buffer.from(" +
    JSON.stringify(frame.toString("base64")) + ", 'base64'));";
  const launch = mintOwnedLaunch({ executable: process.execPath, cwd: tmpdir(), args: ["-e", source] });
  return createOwnedOperatorIntake({ launch, begin });
}

test("cancel of an idle owner clears an already delivered card before the barrier settles", async () => {
  const { begin, text } = panel();
  const intake = owner(begin);
  assert.equal(await intake.run(), "delivered");
  assert.deepEqual(text(), displayed);
  const barrier = intake.cancel();
  assert.deepEqual(text(), []);
  assert.equal(await barrier, true);
  assert.equal(await intake.run(), "delivered");
  assert.deepEqual(text(), displayed);
  assert.equal(await intake.dispose(), true);
});

test("dispose of an idle owner clears synchronously without touching a later owner", async () => {
  const { begin, text } = panel();
  const intake = owner(begin);
  assert.equal(await intake.run(), "delivered");
  assert.deepEqual(text(), displayed);
  const barrier = intake.dispose();
  assert.deepEqual(text(), []);
  assert.equal(await barrier, true);
  assert.equal(await intake.run(), "disposed");

  const replacement = owner(begin);
  assert.equal(await replacement.run(), "delivered");
  assert.equal(intake.dispose(), barrier);
  assert.equal(intake.cancel(), barrier);
  assert.deepEqual(text(), displayed);
  assert.equal(await replacement.dispose(), true);
});

test("a canceled queued run's old intake completion cannot repaint the cleared panel", async () => {
  const { begin, text } = panel();
  const completions = [];
  const intake = owner(() => {
    const complete = begin();
    completions.push(complete);
    return complete;
  });
  const run = intake.run();
  const cancel = intake.cancel();
  assert.deepEqual(text(), []);
  assert.equal(completions[0](frame, 0), false);
  assert.equal(await run, "superseded");
  assert.equal(await cancel, true);
  assert.deepEqual(text(), []);
  assert.equal(await intake.dispose(), true);
});

test("a reset failure does not report a successful retirement", async () => {
  const { begin, text } = panel();
  let canReset = true;
  const intake = owner(() => {
    if (!canReset) throw new Error("synthetic UI reset failure");
    return begin();
  });
  assert.equal(await intake.run(), "delivered");
  canReset = false;
  assert.equal(await intake.cancel(), false);
  assert.deepEqual(text(), displayed); // A failed sink is not certified clean.
  canReset = true;
  const disposal = intake.dispose();
  assert.deepEqual(text(), []);
  assert.equal(await disposal, true);
});
