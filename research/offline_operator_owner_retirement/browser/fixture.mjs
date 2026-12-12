import {ROLES} from "../../offline_process_supervision/barrier.mjs";
import {createOwnerRetirementPane, MODE} from "../owner_retirement.mjs";

const ref = () => Object.freeze({});
const hash = character => character.repeat(64);
const span = (occurrence, digest, start, quote) => ({occurrence, digest, start, end:start + quote.length, quote});
const binding = (writerSequence, writerHead, dependencies) => ({
  book:"cedar-observatory", bookGeneration:"demo-r1", review:"review-dial", job:"job-dial",
  notice:"notice-dial", writerSequence, writerHead, publication:hash("e"),
  effectiveTick:485, dependencies,
});
const A = binding(58, hash("1"), [
  span("dial-v1", hash("2"), 4, "dial <12>"),
  span("marker-v1", hash("3"), 7, "cedar & chalk"),
]);
const B = binding(60, hash("4"), [
  span("dial-v3", hash("5"), 4, "dial <15>"),
  span("marker-v1", hash("3"), 7, "cedar & chalk"),
]);
export const correction = () => ({
  kind:"SUPERSEDED", predecessor:structuredClone(A), successor:binding(59, hash("6"), [
    span("dial-v2", hash("7"), 4, "dial <12>"), A.dependencies[1],
  ]),
});
export const loss = () => ({kind:"CONTINUITY_LOST", predecessor:structuredClone(A), successor:null});

const requireFact = (value, stage) => {
  if (!value) throw new Error("Synthetic admission withheld: " + stage);
  return value;
};
const canonical = (_key, value) => value && typeof value === "object" && !Array.isArray(value)
  ? Object.fromEntries(Object.keys(value).sort().map(key => [key, value[key]]))
  : value;

// Only model facts. No subprocess, browser transport, stock call, or authority.
export function createFixture() {
  const cases = [A, B].map((data, index) => ({
    id:index ? "case_b" : "case_a", mode:MODE.VERIFIED, scope:ref(),
    phases:[["publication",72]], binding:structuredClone(data),
  }));
  const pane = createOwnerRetirementPane({now:() => 14, attemptMs:90, cases});
  function admit(index) {
    const {id, scope, binding:record} = cases[index];
    const handle = requireFact(pane.owner.accept(id), "accept");
    const permit = requireFact(pane.owner.beginStage(handle, "publication"), "begin");
    const instances = new Map(), parentSession = ref(), nativeSession = ref();
    const start = (role, parent, session) => {
      const instance = ref();
      requireFact(pane.verified.supervisor.started(handle, role, instance, instances.get(parent) ?? null, session), "start");
      instances.set(role, instance);
    };
    const reap = role => {
      const instance = instances.get(role);
      requireFact(pane.verified.supervisor.reaped(handle, role, instance), "reap");
      requireFact(pane.verified.coverage.reaped(handle, role, instance), "coverage");
    };
    start(ROLES.LAUNCHER, null, parentSession);
    for (const role of [ROLES.WITNESS, ROLES.PICKUP, ROLES.SYSTEM_ONE]) {
      start(role, ROLES.LAUNCHER, parentSession);
      reap(role);
    }
    start(ROLES.PROBE, ROLES.LAUNCHER, ref()); reap(ROLES.PROBE);
    start(ROLES.NATIVE, ROLES.LAUNCHER, nativeSession);
    start(ROLES.MCP, ROLES.NATIVE, nativeSession);
    start(ROLES.BRIDGE, ROLES.NATIVE, nativeSession);
    start(ROLES.RECIPIENT, ROLES.BRIDGE, nativeSession);
    for (const role of [ROLES.RECIPIENT, ROLES.BRIDGE, ROLES.MCP, ROLES.NATIVE, ROLES.LAUNCHER]) reap(role);
    const launcher = instances.get(ROLES.LAUNCHER), recipient = instances.get(ROLES.RECIPIENT), invocation = ref();
    const data = {
      kind:"evidence", headline:"Pending · verified current evidence.",
      committed_seq:record.writerSequence, effective_tick:record.effectiveTick,
      required:record.dependencies.map(({start,end,quote}) => ({start,end,quote})),
    };
    const bytes = new TextEncoder().encode(JSON.stringify(data, canonical) + "\n");
    const candidate = requireFact(pane.verified.projection.admit(handle, scope, launcher, recipient, invocation, bytes, 0, null, true), "projection");
    requireFact(pane.verified.supervisor.offer(handle, launcher, recipient, invocation, candidate), "offer");
    requireFact(pane.verified.coverage.sealClosedCohort(handle, ref()), "cohort");
    requireFact(pane.owner.finishStage(handle, permit.token, "COMPLETED"), "finish");
    const proof = requireFact(pane.owner.stage(handle, candidate), "stage");
    requireFact(pane.owner.expose(handle, proof), "expose");
    return handle;
  }
  return {pane, admit};
}
