import test from "node:test";
import assert from "node:assert/strict";
import { createRetirementOverlay } from "./retirement.mjs";

const digest = c => c.repeat(64);
const observed = {
  generation: 7, book: "synthetic-atlas", bookGeneration: "g-3",
  review: "review-a", job: "job-a", notice: "notice-a",
  writerSequence: 19, writerHead: digest("a"), publication: digest("b"),
  effectiveTick: 44,
  dependencies: [
    { occurrence: "source-1", digest: digest("c"), start: 2, end: 7, quote: "8 jar" },
    { occurrence: "decision-1", digest: digest("d"), start: 4, end: 8, quote: "hold" },
  ],
};
const headline = "Verified at the recorded cut. Current status not checked.";
const neutral = [{ tag: "p", text: "Current status not verified." }];
const expected = [
  {tag: "p", text: headline}, {tag: "p", text: "Sequence 19 · tick 44"},
  {tag: "pre", text: "[2,7) 8 jar"}, {tag: "pre", text: "[4,8) hold"}
];
const candidate = [{tag: "p",text: "Pending · verified current evidence."}, ...expected.slice(1)];
const copy = x => JSON.parse(JSON.stringify(x));
const supersede = x => ({...copy(x), writerSequence: 20, writerHead: digest("e"),
  dependencies: [{...x.dependencies[0], occurrence: "source-2", digest: digest("f")}, x.dependencies[1]]});
const setup = () => {
  const overlay = createRetirementOverlay();
  const token = overlay.owner.install(copy(candidate), copy(observed));
  assert.ok(token);
  assert.deepEqual(overlay.reader.read(), expected);
  return {overlay, token};
};

test("same visible text at new source lineage withdraws the entire card, even under the old pointer", () => {
  const {overlay, token} = setup();
  const prior = overlay.reader.read();
  const event = {kind:"SUPERSEDED", predecessor:copy(observed), successor:supersede(observed)};
  assert.equal(overlay.verifier.retire(token,event), true);
  assert.deepEqual(overlay.reader.read(),neutral);
  assert.equal(overlay.verifier.retire(token,event), false);
  assert.deepEqual(overlay.reader.read(),neutral);
  assert.deepEqual(prior,expected);
  assert.equal(overlay.owner.install(copy(candidate),copy(observed)),null);
});
test("scope lookalike, mismatched predecessor or non-descendant does not retire a valid selected card", () => {
  const {overlay, token} = setup();
  const other = {...copy(observed),book:"sibling"};
  for (const predecessor of [other, {...copy(observed),publication:digest("f")},
    {...copy(observed),writerHead:digest("f")}]) {
    assert.equal(overlay.verifier.retire(token,{kind:"SUPERSEDED",predecessor,successor:supersede(predecessor)}),false);
  }
  for (const successor of [{...supersede(observed),writerSequence:19},
    {...supersede(observed),book:"sibling"},{...supersede(observed),dependencies:observed.dependencies}])
    assert.equal(overlay.verifier.retire(token,{kind:"SUPERSEDED",predecessor:copy(observed),successor}),false);
  assert.equal(overlay.verifier.retire({}, {kind:"CONTINUITY_LOST",predecessor:observed,successor:null}), false);
  assert.deepEqual(overlay.reader.read(),expected);
});
test("trusted loss removes both spans without asserting lag; a fresh generation alone may show a new snapshot", () => {
  const {overlay, token} = setup();
  const loss = {kind:"CONTINUITY_LOST",predecessor:observed,successor:null};
  assert.equal(overlay.verifier.retire(token,loss),true);
  assert.deepEqual(overlay.reader.read(),neutral);
  const newer = {...supersede(observed),generation:8};
  const nextRows = candidate.map((row,i)=>i===1?{...row,text:"Sequence 20 · tick 44"}:row);
  const next = overlay.owner.install(nextRows,newer);
  assert.ok(next);
  assert.equal(overlay.verifier.retire(token,loss),false);
  assert.equal(overlay.reader.read()[1].text,"Sequence 20 · tick 44");
});
test("snapshot and exact scope binding are copied; unsupported or partial input never installs", () => {
  const overlay=createRetirementOverlay();
  for (const rows of [candidate.slice(0,3),candidate.map((x,i)=>i===2?{...x,text:"[2,7) 9 jar"}:x)])
    assert.equal(overlay.owner.install(rows,observed),null);
  const rows=copy(candidate), bound=copy(observed);
  const token=overlay.owner.install(rows,bound);
  assert.ok(token);
  rows[2].text="changed";bound.dependencies[0].digest=digest("f");
  assert.deepEqual(overlay.reader.read(),expected);
  assert.equal(overlay.verifier.retire(token,{kind:"CONTINUITY_LOST",predecessor:observed,successor:null}),true);
  assert.deepEqual(overlay.reader.read(),neutral);
});

test("view descriptors never invoke getters; invalid loss inputs cannot cause withdrawal", () => {
  const {overlay,token} = setup();
  let called = 0;
  const event = {kind:"CONTINUITY_LOST",get predecessor(){called++;return observed;},successor:null};
  assert.equal(overlay.verifier.retire(token,event),false);
  assert.equal(overlay.verifier.retire(token,{kind:"CONTINUITY_LOST",predecessor:observed,successor:observed}),false);
  assert.equal(called,0);
  assert.deepEqual(overlay.reader.read(),expected);
});

test("proxy inputs cannot invoke user code at any observed boundary", () => {
  const {overlay, token} = setup();
  let calls = 0;
  const trap = value => new Proxy(value, {
    getPrototypeOf(){calls++;return Object.prototype;},
    ownKeys(){calls++;return [];}
  });
  assert.equal(overlay.owner.install(trap(candidate), {...copy(observed),generation:8}), null);
  assert.equal(overlay.verifier.retire(token, trap({})), false);
  assert.equal(overlay.verifier.retire(token, {
    kind:"CONTINUITY_LOST", predecessor:{...copy(observed),dependencies:[trap(observed.dependencies[0]),observed.dependencies[1]]},
    successor:null
  }), false);
  assert.equal(calls,0);
  assert.deepEqual(overlay.reader.read(),expected);
});
