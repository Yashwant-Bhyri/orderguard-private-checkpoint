import assert from "node:assert/strict";
import test from "node:test";
import {createFixture, correction, loss} from "./fixture.mjs";

function makeSink() {
  let view = null;
  return {
    clear(value, check) { view = value; return check(view); },
    commit(value, check) { view = value; return check(view); },
    inspect: () => view,
    withhold() { view = null; },
  };
}

test("fictional A/B construction uses admitted literal rows only", () => {
  const {pane, admit} = createFixture(), sink = makeSink();
  const mount = pane.owner.mount(sink);
  assert.ok(mount);
  const a = admit(0), held = structuredClone(pane.reader.frame());
  assert.equal(sink.inspect().rows[2].text, "[4,13) dial <12>");
  assert.equal(sink.inspect().rows[3].text, "[7,20) cedar & chalk");
  assert.ok(pane.observer.retire(a, correction()));
  assert.deepEqual(sink.inspect().rows, [{tag:"p", text:"Current status not verified."}]);
  const successorSink = makeSink(), successorMount = pane.owner.mount(successorSink);
  assert.equal(pane.owner.deliver(successorMount, held), false);
  assert.ok(pane.cleanup.confirm(a, "COMPLETE_OBSERVED"));
  assert.ok(admit(1));
  assert.equal(successorSink.inspect().rows[2].text, "[4,13) dial <15>");
  assert.equal(pane.observer.retire(a, loss()), false);
  assert.equal(pane.owner.deliver(successorMount, held), false);
});

test("synthetic departure loss drives independent fixture, not navigation proof", () => {
  const {pane, admit} = createFixture(), sink = makeSink();
  assert.ok(pane.owner.mount(sink));
  const a = admit(0);
  assert.ok(pane.observer.retire(a, loss()));
  assert.deepEqual(sink.inspect().rows, [{tag:"p", text:"Current status not verified."}]);
});
