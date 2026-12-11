import assert from "node:assert/strict";
import test from "node:test";
import { createOperatorIntake } from "./browser_intake.mjs";

const encoder = new TextEncoder();
const raw = value => encoder.encode(value);
const sorted = value => Array.isArray(value) ? value.map(sorted) :
  value && typeof value === "object"
    ? Object.fromEntries(Object.keys(value).sort().map(key => [key, sorted(value[key])]))
    : value;
const frame = value => raw(JSON.stringify(sorted(value)) + "\n");
const verified = {
  kind: "evidence", headline: "Pending · verified current evidence.",
  committed_seq: 6, effective_tick: 507,
  required: [
    {start: 11, end: 11 + '<b>https://example.invalid</b>'.length, quote: '<b>https://example.invalid</b>'},
    {start: 9, end: 12, quote: "tap"},
  ],
};
const unavailable = {kind: "evidence", headline: "Pending · current evidence unavailable."};
const withheld = {kind: "evidence", headline: "Evidence withheld."};
const failure = {
  kind: "launch_failure", code: "OFFLINE_LAUNCH_TIMED_OUT",
  message: "The offline review timed out. Contact the workflow owner.",
};
const generic = "No validated result.";
function view() {
  const container = {
    children: [],
    ownerDocument: {
      createElement(tag) {
        assert.ok(["p", "pre"].includes(tag));
        return {tag, textContent: "", set innerHTML(_) { assert.fail("HTML parser"); }};
      },
    },
    replaceChildren(...nodes) { this.children = nodes; },
  };
  const intake = createOperatorIntake(container);
  return { intake, lines: () => container.children.map(node => node.textContent) };
}

test("runner public frame reaches literal display with both original byte ranges", () => {
  const {intake, lines} = view();
  assert.equal(intake.begin()(frame(verified), 0), true);
  assert.deepEqual(lines(), [verified.headline, "Sequence 6 · tick 507",
    ...verified.required.map(row => `[${row.start},${row.end}) ${row.quote}`)]);
});

test("only the matching launcher exit/status pairs are shown", () => {
  const {intake, lines} = view();
  for (const [card, exit, message] of [
    [unavailable, 0, unavailable.headline],
    [withheld, 0, withheld.headline], // recipient exit 2; launcher exit 0
    [failure, 2, failure.message],
    [withheld, 2, generic], [failure, 0, generic], [unavailable, null, generic],
    [unavailable, "0", generic], [unavailable, 1, generic],
  ]) {
    assert.equal(intake.begin()(frame(verified), 0), true);
    const complete = intake.begin();
    assert.deepEqual(lines(), []);
    assert.equal(complete(frame(card), exit), true);
    assert.deepEqual(lines(), [message]);
  }
});

test("malformed, duplicate, extra bytes and diagnostic-shaped input do not surface", () => {
  const {intake, lines} = view();
  const path = "/synthetic/private.log";
  const messages = [
    raw(path + "\n"), raw(JSON.stringify(unavailable)), raw(JSON.stringify(unavailable) + "\r\n"),
    raw(JSON.stringify(unavailable) + "\n\n"), raw(" " + JSON.stringify(unavailable) + "\n"),
    raw(JSON.stringify(unavailable) + "\n" + path + "\n"), raw("\ufeff" + JSON.stringify(unavailable) + "\n"),
    Uint8Array.of(0xc3, 0x28, 10), raw("[".repeat(33 * 1024) + "\n"),
    raw('{"headline":"Evidence withheld.","headline":"Evidence withheld.","kind":"evidence"}\n'),
    raw('{"kind":"evidence","headline":"Evidence withheld."}\n'),
    frame({...unavailable, path}), frame({...failure, message: path}),
  ];
  for (const bytes of messages) {
    assert.equal(intake.begin()(frame(verified), 0), true);
    assert.equal(intake.begin()(bytes, bytes === messages.at(-1) ? 2 : 0), true);
    assert.deepEqual(lines(), [generic]);
  }
});

test("superseded and already consumed callbacks cannot replace the active card", () => {
  const {intake, lines} = view();
  const older = intake.begin();
  const current = intake.begin();
  assert.equal(current(frame(withheld), 0), true);
  assert.equal(older(frame(verified), 0), false);
  assert.equal(current(frame(verified), 0), false);
  assert.deepEqual(lines(), [withheld.headline]);
});
