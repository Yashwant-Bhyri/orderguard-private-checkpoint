// Opt-in owned-memory composition. Never supply these ports to a child.
import { createDeadlineOwner } from "./deadline.mjs";
import { createInertPaneJoin, createMemoryPane } from "../offline_operator_status/pane_join.mjs";
import { LANE } from "../offline_operator_status/nonverified.mjs";

export const MODE = Object.freeze({ VERIFIED: "verified", LAG: "lag" });
const LAG = "Pending · current evidence unavailable.";
const VERIFIED = "Pending · verified current evidence.";
const empty = Object.freeze([]);
const makeRef = () => Object.freeze(Object.create(null));
const object = value => value !== null && typeof value === "object";

export function createInertMixedPaneCutoff({ now, attemptMs, cases }) {
  const enrollment = new Map();
  if (!Array.isArray(cases) || cases.length === 0 || cases.length > 64) throw new TypeError("invalid pane enrollment");
  const plans = cases.map(({ id, mode, scope, phases }) => {
    if (enrollment.has(id) || !Object.values(MODE).includes(mode) || !object(scope)) {
      throw new TypeError("invalid pane case");
    }
    enrollment.set(id, Object.freeze({ mode, scope }));
    return [id, phases];
  });
  const deadline = createDeadlineOwner({ now, attemptMs, plans });
  const hidden = createMemoryPane();
  const pane = createInertPaneJoin(hidden);
  const claimed = new WeakSet(), internal = new WeakSet(), usedResults = new WeakSet();
  let busy = false, halted = false, disposed = false, live = null;
  let readerState = Object.freeze({ rows: empty, publications: 0 });

  function guard(no, f) {
    if (busy || halted) return no;
    busy = true;
    try { return f(); }
    finally { busy = false; }
  }
  const current = ref => live?.ref === ref ? live : null;
  const createHandle = () => {
    const ref = makeRef();
    claimed.add(ref);
    internal.add(ref);
    return ref;
  };
  function observe(mode, no, fn) {
    return (ref, ...args) => guard(no, () => {
      const run = current(ref);
      if (!run || run.closed || run.staged || run.published || run.mode !== mode) return no;
      const result = fn(run, ...args);
      if (hidden.reader.read() === null) { halted = true; return no; }
      return result;
    });
  }
  function close(run, detach) {
    if (!run.closed) {
      deadline.cancel(run.attempt);
      if (!pane.owner.cancel(run.generation)) { halted = true; return false; }
      run.staged = null;
      run.closed = true;
    } else if (!detach) return false;
    if (detach) { hidden.writer.detach(); disposed = true; }
    readerState = Object.freeze({ rows: detach ? null : empty, publications: readerState.publications });
    return true;
  }

  const owner = Object.freeze({
    accept(id, wrapper = null) {
      return guard(null, () => {
        const selected = enrollment.get(id);
        if (disposed || !selected ||
            (selected.mode === MODE.LAG ? !object(wrapper) || claimed.has(wrapper) : wrapper !== null)) return null;
        const attempt = deadline.accept(id);
        if (!attempt) return null;
        const generation = selected.mode === MODE.LAG
          ? pane.owner.beginStatus(LANE.STOCK, wrapper)
          : pane.owner.beginVerified();
        if (!generation) { halted = true; return null; }
        const ref = createHandle();
        if (wrapper !== null) claimed.add(wrapper);
        live = { ...selected, ref, wrapper, attempt, generation, closed: false, published: false, staged: null };
        readerState = Object.freeze({ rows: empty, publications: readerState.publications });
        return ref;
      });
    },
    beginStage(ref, phase) {
      return guard(null, () => {
        const run = current(ref);
        return run && !run.closed ? deadline.beginStage(run.attempt, phase) : null;
      });
    },
    finishStage(ref, permit, outcome) {
      return guard(false, () => {
        const run = current(ref);
        return Boolean(run && !run.closed && deadline.finishStage(run.attempt, permit, outcome));
      });
    },
    stage(ref, candidate = null) {
      return guard(null, () => {
        const run = current(ref);
        if (!run || run.closed || run.staged || run.published || deadline.status(run.attempt)?.outcome !== null) return null;
        const lag = run.mode === MODE.LAG;
        if (lag && candidate !== null) return null;
        const receipt = lag ? pane.owner.publishStatus(run.generation) : pane.owner.publishVerified(run.generation, candidate);
        const rows = hidden.reader.read();
        if (rows === null) { halted = true; return null; }
        if (!receipt || (lag ?
          rows.length !== 1 || rows[0].tag !== "p" || rows[0].text !== LAG :
          rows.length !== 4 || rows[0].text !== VERIFIED ||
            rows.some((row, i) => row.tag !== (i < 2 ? "p" : "pre")))) return null;
        const proof = createHandle();
        run.staged = Object.freeze({
          proof, mode: run.mode,
          snapshot: Object.freeze({ rows, publications: readerState.publications + 1 }),
        });
        return proof;
      });
    },
    expose(ref, proof) {
      return guard(false, () => {
        const run = current(ref), staged = run?.staged;
        if (!run || run.closed || run.published || !staged ||
            staged.mode !== run.mode || staged.proof !== proof) return false;
        const next = staged.snapshot;
        if (!deadline.commitTiming(run.attempt)) return false;
        readerState = next; // Same turn; no callbacks, writes to the hidden pane, or validation.
        run.published = true;
        return true;
      });
    },
    cancel(ref) {
      return guard(false, () => {
        const run = current(ref);
        return Boolean(run && !disposed && close(run, false));
      });
    },
    dispose(ref) {
      return guard(false, () => {
        const run = current(ref);
        return Boolean(run && !disposed && close(run, true));
      });
    },
    status(ref) {
      return guard(null, () => {
        const run = current(ref);
        return run && deadline.status(run.attempt);
      });
    },
  });

  const lag = Object.freeze({
    wrapper: observe(MODE.LAG, false, (run, wrapper, raw, eof, exit) =>
      wrapper === run.wrapper && exit === 0 && pane.statusPorts.wrapper.complete(run.generation, wrapper, raw, eof, exit)),
    witnessed: observe(MODE.LAG, false, (run, scope, witness, ...facts) => {
      if (scope !== run.scope || internal.has(witness)) return false;
      const ok = pane.statusPorts.lag.witnessed(run.generation, witness, ...facts);
      if (ok) claimed.add(witness);
      return ok;
    }),
    closed: observe(MODE.LAG, false, (run, scope, seal) => {
      if (scope !== run.scope || internal.has(seal)) return false;
      const ok = pane.statusPorts.stockClosure.closed(run.generation, seal);
      if (ok) claimed.add(seal);
      return ok;
    }),
  });

  const route = (port, method) => observe(MODE.VERIFIED, false, (run, ...args) =>
    pane.verifiedPorts[port][method](run.generation, ...args));
  const verified = Object.freeze({
    supervisor: Object.freeze({
      started: route("supervisor", "started"),
      reaped: route("supervisor", "reaped"),
      offer: route("supervisor", "offer"),
    }),
    projection: Object.freeze({
      admit: observe(MODE.VERIFIED, null, (run, scope, launcher, recipient, result, ...observations) => {
        if (scope !== run.scope || !object(result) || usedResults.has(result) || internal.has(result)) return null;
        const candidate = pane.verifiedPorts.projection.admit(
          run.generation, launcher, recipient, result, ...observations);
        if (candidate) { usedResults.add(result); internal.add(candidate); claimed.add(candidate); }
        return candidate;
      }),
    }),
    coverage: Object.freeze({
      reaped: route("coverage", "reaped"),
      sealClosedCohort: route("coverage", "sealClosedCohort"),
      lost(ref) {
        return guard(false, () => {
          const run = current(ref);
          if (!run || run.mode !== MODE.VERIFIED || run.closed || run.published) return false;
          const accepted = pane.verifiedPorts.coverage.lost(run.generation);
          if (hidden.reader.read() === null) { halted = true; return true; }
          return accepted;
        });
      },
    }),
  });

  const continuity = Object.freeze({
    withhold(ref, scope) {
      return guard(false, () => {
        const run = current(ref);
        // An authorized pre-exposure observation, not a retirement notification.
        return Boolean(run && !run.published && scope === run.scope && close(run, false));
      });
    },
  });
  const cleanup = Object.freeze({
    confirm(ref, observation) {
      return guard(false, () => {
        const run = current(ref);
        return Boolean(run && deadline.confirmCleanup(run.attempt, observation));
      });
    },
  });
  return Object.freeze({
    owner, verified, lag, continuity, cleanup,
    reader: Object.freeze({ read: () => readerState.rows, snapshot: () => readerState }),
  });
}
