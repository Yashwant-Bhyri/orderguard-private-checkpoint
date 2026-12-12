import { types } from "node:util";

// Synthetic memory-only overlay. Ports are injected trust roles, not attestation.
const ORIGINAL = "Pending · verified current evidence.";
const RECORDED = "Verified at the recorded cut. Current status not checked.";
const UNKNOWN = "Current status not verified.";
const scope = ["book", "bookGeneration", "review", "job", "notice"];
const keys = [...scope, "generation", "writerSequence", "writerHead", "publication",
  "effectiveTick", "dependencies"];
const id = v => typeof v === "string" && /^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,95}$/u.test(v);
const sha = v => typeof v === "string" && /^[0-9a-f]{64}$/u.test(v);
const nat = v => Number.isSafeInteger(v) && v >= 0;
const pos = v => nat(v) && v > 0;
const token = () => Object.freeze(Object.create(null));

function data(v, names) {
  if (v === null || typeof v !== "object" || types.isProxy(v) ||
      ![Object.prototype, null].includes(Object.getPrototypeOf(v)) ||
      Reflect.ownKeys(v).length !== names.length) return null;
  const descriptors = Object.getOwnPropertyDescriptors(v);
  if (names.some(k => !Object.hasOwn(descriptors, k) ||
      !Object.hasOwn(descriptors[k], "value"))) return null;
  return Object.fromEntries(names.map(k => [k, descriptors[k].value]));
}

function list(v, n) {
  if (types.isProxy(v) || !Array.isArray(v) || Object.getPrototypeOf(v) !== Array.prototype ||
      Reflect.ownKeys(v).length !== n + 1) return null;
  const d = Object.getOwnPropertyDescriptors(v);
  if (d.length?.value !== n) return null;
  const values = [];
  for (let i=0; i<n; i++) {
    if (!d[i] || !Object.hasOwn(d[i], "value")) return null;
    values.push(d[i].value);
  }
  return values;
}

function binding(input) {
  const b = data(input, keys);
  if (!b || !scope.every(k => id(b[k])) || !pos(b.generation) ||
      !pos(b.writerSequence) || !nat(b.effectiveTick) ||
      !sha(b.writerHead) || !sha(b.publication)) return null;
  const deps = list(b.dependencies, 2)?.map(d => data(d, ["occurrence","digest","start","end","quote"]));
  if (!deps || deps.some(d => !d || !id(d.occurrence) || !sha(d.digest) ||
      !nat(d.start) || !nat(d.end) || typeof d.quote !== "string" ||
      !d.quote.length || d.quote.length > 4096 || /[^ -~]/u.test(d.quote) ||
      d.end - d.start !== d.quote.length) || deps[0].occurrence === deps[1].occurrence) return null;
  return {...b, dependencies: deps};
}

const sameScope = (a,b) => a.generation === b.generation && scope.every(k => a[k] === b[k]);
const sameLineage = (a,b) => a.occurrence === b.occurrence && a.digest === b.digest;
const sameSpan = (a,b) => sameLineage(a,b) && a.start === b.start && a.end === b.end && a.quote === b.quote;
const sameBinding = (a,b) => sameScope(a,b) && a.writerSequence === b.writerSequence &&
  a.writerHead === b.writerHead && a.publication === b.publication &&
  a.effectiveTick === b.effectiveTick && a.dependencies.every((d,i) => sameSpan(d,b.dependencies[i]));
const rendered = d => ({tag:"pre",text:"[" + d.start + "," + d.end + ") " + d.quote});

function initialRows(raw, b) {
  const rows = list(raw, 4)?.map(r => data(r, ["tag","text"]));
  if (!rows || rows.some(r => !r) || rows[0].tag !== "p" ||
      ![ORIGINAL, RECORDED].includes(rows[0].text)) return null;
  const expected = [{tag:"p",text:rows[0].text},
    {tag:"p",text:"Sequence " + b.writerSequence + " · tick " + b.effectiveTick},
    ...b.dependencies.map(rendered)];
  if (!rows.every((r,i) => r.tag === expected[i].tag && r.text === expected[i].text)) return null;
  return [{tag:"p",text:RECORDED}, ...expected.slice(1)];
}

export function createRetirementOverlay() {
  let state = {handle:null, binding:null, rows:[]};
  let highestGeneration = 0, busy = false;
  function guarded(refused, op) {
    if (busy) return refused;
    busy = true;
    try { return op(); } catch { return refused; } finally { busy = false; }
  }
  return Object.freeze({
    owner: Object.freeze({
      // The caller represents an explicitly admitted fresh view; not a currentness test.
      install(rawRows, rawBinding) {
        return guarded(null, () => {
          const b = binding(rawBinding);
          if (!b || b.generation <= highestGeneration) return null;
          const rows = initialRows(rawRows, b);
          if (!rows) return null;
          const handle = token();
          state = {handle, binding:b, rows};
          highestGeneration = b.generation;
          return handle;
        });
      },
    }),
    verifier: Object.freeze({
      // Only the injected trusted observer may supply causal facts. For uncertain
      // continuity, report loss against the exact held snapshot, not a guessed fork.
      retire(handle, observation) {
        return guarded(false, () => {
          if (state.handle === null || handle !== state.handle) return false;
          const e = data(observation, ["kind","predecessor","successor"]);
          const prior = e && binding(e.predecessor);
          if (!prior || !sameBinding(prior,state.binding)) return false;
          if (e.kind === "CONTINUITY_LOST") {
            if (e.successor !== null) return false;
          } else if (e.kind === "SUPERSEDED") {
            const next = binding(e.successor);
            if (!next || !sameScope(prior,next) || next.effectiveTick !== prior.effectiveTick ||
                next.writerSequence <= prior.writerSequence || next.writerHead === prior.writerHead ||
                prior.dependencies.every((d,i) => sameLineage(d,next.dependencies[i]))) return false;
          } else return false;
          state = {handle:null, binding:null, rows:[{tag:"p",text:UNKNOWN}]};
          return true;
        });
      },
    }),
    reader: Object.freeze({read: () => Object.freeze(state.rows.map(r => Object.freeze({...r})))}),
  });
}
