import assert from "node:assert/strict";
import test from "node:test";
import { ROLES } from "../offline_process_supervision/barrier.mjs";
import { createOwnerRetirementPane, MODE } from "./owner_retirement.mjs";

const ref = () => Object.freeze({});
const hash = char => char.repeat(64);
const stage = "publication";
const unknown = [{tag:"p", text:"Current status not verified."}];
const binding = (writerSequence, quote) => ({
  book:"delta", bookGeneration:"v2", review:"review", job:"job", notice:"notice",
  writerSequence, writerHead:hash("a"), publication:hash("b"), effectiveTick:217,
  dependencies:[
    {occurrence:"one", digest:hash("c"), start:3, end:3+quote.length, quote},
    {occurrence:"two", digest:hash("d"), start:2, end:10, quote:"snow cap"},
  ],
});
function fixture() {
  const A = binding(31, "<meter>"), B = binding(34, "river bend");
  const cases = [A,B].map((f,i) => ({id:i ? "beta" : "alpha", mode:MODE.VERIFIED,
    scope:ref(), phases:[[stage,50]], binding:f}));
  const model = createOwnerRetirementPane({now:() => 7, attemptMs:80, cases});
  const currentSink = () => {
    let view = null, withholds = 0;
    return {
      clear(value, confirm) { view = value; return confirm(view); },
      commit(value, confirm) { view = value; return confirm(view); },
      inspect:() => view,
      withhold() { withholds++; view = null; },
      withholds:() => withholds,
    };
  };
  return { A,B,cases,model,currentSink };
}

function admit(f, index, bytesOverride) {
  const { model:m, cases } = f;
  const { id,scope,binding:b } = cases[index];
  const handle = m.owner.accept(id);
  assert.ok(handle);
  const permit = m.owner.beginStage(handle, stage);
  assert.ok(permit);
  const primary = ref(), child = ref(), instances = new Map();
  function start(role, parent, session) {
    const instance = ref();
    assert.ok(m.verified.supervisor.started(handle, role, instance, instances.get(parent) ?? null, session));
    instances.set(role, instance);
  }
  function reap(role) {
    const instance = instances.get(role);
    assert.ok(m.verified.supervisor.reaped(handle, role, instance));
    assert.ok(m.verified.coverage.reaped(handle, role, instance));
  }
  start(ROLES.LAUNCHER, null, primary);
  for (const role of [ROLES.WITNESS, ROLES.PICKUP, ROLES.SYSTEM_ONE]) {
    start(role, ROLES.LAUNCHER, primary); reap(role);
  }
  start(ROLES.PROBE, ROLES.LAUNCHER, ref()); reap(ROLES.PROBE);
  start(ROLES.NATIVE, ROLES.LAUNCHER, child);
  start(ROLES.MCP, ROLES.NATIVE, child);
  start(ROLES.BRIDGE, ROLES.NATIVE, child);
  start(ROLES.RECIPIENT, ROLES.BRIDGE, child);
  for (const role of [ROLES.RECIPIENT,ROLES.BRIDGE,ROLES.MCP,ROLES.NATIVE,ROLES.LAUNCHER]) reap(role);
  const facts = [instances.get(ROLES.LAUNCHER), instances.get(ROLES.RECIPIENT), ref()];
  const data = {kind:"evidence", headline:"Pending · verified current evidence.",
    committed_seq:b.writerSequence, effective_tick:b.effectiveTick,
    required:b.dependencies.map(({start,end,quote}) => ({start,end,quote}))};
  const wire = Buffer.from(JSON.stringify(bytesOverride ?? data, (_,v) => v && typeof v === "object" && !Array.isArray(v) ? Object.fromEntries(Object.keys(v).sort().map(k => [k,v[k]])) : v)+"\n");
  const candidate = m.verified.projection.admit(handle, scope, ...facts, wire, 0, null, true);
  assert.ok(candidate);
  assert.ok(m.verified.supervisor.offer(handle, ...facts, candidate));
  assert.ok(m.verified.coverage.sealClosedCohort(handle, ref()));
  assert.ok(m.owner.finishStage(handle, permit.token, "COMPLETED"));
  const release = m.owner.stage(handle,candidate);
  assert.ok(release);
  return {handle,release};
}
const loss = predecessor => ({kind:"CONTINUITY_LOST", predecessor, successor:null});

test("private admitted sink, same words correction, old payload across remount, explicit new successor", () => {
  const f = fixture(), m = f.model, sink = f.currentSink();
  const mount = m.owner.mount(sink);
  const a = admit(f, 0);
  assert.equal(sink.inspect(), null, "staged alone cannot paint");
  assert.equal(m.owner.expose(a.handle, ref()), false);
  assert.ok(m.owner.expose(a.handle, a.release));
  const frameA = m.reader.frame(), payload = structuredClone(frameA);
  assert.deepEqual(sink.inspect().rows, [
    {tag:"p",text:"Verified at the recorded cut. Current status not checked."},
    {tag:"p",text:"Sequence 31 · tick 217"},
    {tag:"pre",text:"[3,10) <meter>"},
    {tag:"pre",text:"[2,10) snow cap"},
  ]);
  assert.equal(m.owner.deliver(mount, payload), false);
  const successor = {...f.A, writerSequence:32, writerHead:hash("e"),
    dependencies:[{...f.A.dependencies[0], occurrence:"one-new"},f.A.dependencies[1]]};
  assert.ok(m.observer.retire(a.handle, {kind:"SUPERSEDED", predecessor:f.A, successor}));
  assert.deepEqual(sink.inspect().rows, unknown);
  const remount = f.currentSink(), mountB = m.owner.mount(remount);
  assert.equal(sink.inspect(), null);
  assert.deepEqual(remount.inspect().rows, unknown);
  assert.equal(m.owner.deliver(mountB, payload), false);
  assert.equal(m.owner.deliver(mountB, frameA), false);
  assert.equal(m.owner.deliver(mount, m.reader.frame()), false);
  assert.equal(m.owner.expose(a.handle,a.release), false);
  assert.deepEqual(remount.inspect().rows, unknown);
  assert.ok(m.cleanup.confirm(a.handle,"COMPLETE_OBSERVED"));
  const b = admit(f,1);
  assert.ok(m.owner.expose(b.handle,b.release));
  assert.equal(m.observer.retire(a.handle,loss(f.A)), false);
  assert.equal(m.owner.deliver(mountB,payload), false);
  assert.equal(remount.inspect().rows[2].text,"[3,13) river bend");
});

test("scope loss withdraws, and an unconfirmed sink clear stays distinct from withdrawal", () => {
  for (const fail of [false,true]) {
    const f = fixture(), m = f.model, sink = f.currentSink();
    const lease = m.owner.mount(sink);
    const a = admit(f,0);
    assert.ok(m.owner.expose(a.handle,a.release));
    const old = m.reader.frame();
    assert.equal(m.observer.retire(a.handle,loss({...f.A,book:"different"})),false);
    assert.equal(m.reader.frame(),old);
    if (fail) sink.clear = (_,confirm) => confirm(null); // ACK alone; inspect still old.
    assert.equal(m.observer.retire(a.handle,loss(f.A)),!fail);
    assert.equal(sink.withholds(),fail ? 1 : 0);
    assert.equal(m.owner.deliver(lease,old),false);
    if (fail) {
      assert.equal(m.reader.status(),"display_unconfirmed");
      assert.equal(m.reader.frame(),null);
      assert.equal(m.owner.mount(f.currentSink()),null);
    } else {
      assert.deepEqual(sink.inspect().rows,unknown);
      assert.equal(m.observer.retire(a.handle,loss(f.A)),false);
    }
  }
});

test("a valid pane release cannot mount a different title cut or quoted span", () => {
  const f = fixture(), m = f.model, sink = f.currentSink();
  assert.ok(m.owner.mount(sink));
  const a = admit(f,0,{kind:"evidence", headline:"Pending · verified current evidence.",
    committed_seq:f.A.writerSequence+1, effective_tick:f.A.effectiveTick,
    required:f.A.dependencies.map(({start,end,quote})=>({start,end,quote}))});
  assert.equal(m.owner.expose(a.handle,a.release),false);
  assert.equal(sink.inspect(),null);
  assert.equal(m.reader.frame(),null);
  assert.equal(m.reader.status(),"display_unconfirmed");
});
