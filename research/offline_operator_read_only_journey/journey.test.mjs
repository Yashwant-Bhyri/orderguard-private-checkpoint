import assert from "node:assert/strict";
import test from "node:test";
import { runJourney } from "./journey.mjs";

test("operator transcript is literal and shows withdrawal without repeating the old cut", () => {
  const output = runJourney();
  assert.ok(output.startsWith("OrderGuard | Synthetic read-only walkthrough\n"));
  assert.match(output, /No browser, host run, or action/);
  assert.match(output, /1\. Review not started\nNo current evidence\./);
  const sections = output.split("\n\n");
  assert.match(sections[2], /Sequence 58 · tick 485/);
  assert.match(sections[2], /\[4,13\) dial <12>/);
  assert.match(sections[2], /\[7,20\) cedar & chalk/);
  assert.match(sections[3], /Same-word correction[^\n]*\nCurrent status not verified\.$/);
  assert.match(sections[4], /delayed earlier evidence refused\nCurrent status not verified\.$/);
  assert.match(sections[5], /Sequence 60 · tick 485/);
  assert.match(sections[5], /\[4,13\) dial <15>/);
  assert.match(sections[5], /\[7,20\) cedar & chalk/);
  assert.doesNotMatch(sections.slice(3).join("\n"), /Sequence 58|dial <12>/);
  assert.doesNotMatch(output, /review-dial|job-dial|notice-dial|case_[ab]|\/tmp\/|&lt;/);
  assert.equal(runJourney(), output);
});
