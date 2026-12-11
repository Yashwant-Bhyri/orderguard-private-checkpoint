// Opt-in synthetic composition only; no external sink is accepted.
import { createDeadlineOwner } from "./deadline.mjs";
import { createInertPaneJoin, createMemoryPane } from "../offline_operator_status/pane_join.mjs";
import { LANE } from "../offline_operator_status/nonverified.mjs";

const LAG = "Pending · current evidence unavailable.";
const opaque = () => Object.freeze(Object.create(null));
const object = value => value !== null && typeof value === "object";
const empty = Object.freeze([]);

export function createInertExactPaneCutoff(config) {
  const deadline = createDeadlineOwner(config);
  const privatePane = createMemoryPane();
  const pane = createInertPaneJoin(privatePane);
  const claimed = new WeakSet(), internal = new WeakSet();
  let active = null, busy = false, halted = false, disposed = false;
  let visible = Object.freeze({ rows: empty, publications: 0 });
  const get = ref => active?.ref === ref ? active : null;

  function guard(no, operation) {
    if (busy || halted) return no;
    busy = true;
    try { return operation(); }
    finally { busy = false; }
  }

  function observe(port, method, accept) {
    return (ref, ...args) => guard(false, () => {
      const run = get(ref);
      if (!run || run.closed || run.proof || run.exposed || !accept(run, args)) return false;
      const ok = pane.statusPorts[port][method](run.generation, ...args);
      if (ok && port !== "wrapper") claimed.add(args[0]);
      return ok;
    });
  }

  function closePane(run, detach) {
    if (!run.closed) {
      // This is an explicit exact-generation owner instruction, not a result
      // callback. Cancellation of visibility does not prove process cleanup.
      deadline.cancel(run.attempt);
      if (!pane.owner.cancel(run.generation)) { halted = true; return false; }
      run.closed = true;
      run.proof = null;
    } else if (!detach) return false;
    if (detach) {
      privatePane.writer.detach();
      disposed = true;
    }
    visible = Object.freeze({ rows: detach ? null : empty, publications: visible.publications });
    return true;
  }

  const owner = Object.freeze({
    accept(id, wrapper) {
      return guard(null, () => {
        if (disposed || !object(wrapper) || claimed.has(wrapper)) return null;
        const attempt = deadline.accept(id);
        if (attempt === null) return null;
        const generation = pane.owner.beginStatus(LANE.STOCK, wrapper);
        if (generation === null) { halted = true; return null; }
        const ref = opaque();
        claimed.add(wrapper);
        claimed.add(ref);
        internal.add(ref);
        active = { ref, attempt, generation, wrapper, closed: false, exposed: false, proof: null };
        visible = Object.freeze({ rows: empty, publications: visible.publications });
        return ref;
      });
    },
    beginStage(ref, name) {
      return guard(null, () => {
        const run = get(ref);
        return run && !run.closed ? deadline.beginStage(run.attempt, name) : null;
      });
    },
    finishStage(ref, token, observation) {
      return guard(false, () => {
        const run = get(ref);
        return Boolean(run && !run.closed && deadline.finishStage(run.attempt, token, observation));
      });
    },
    stageLag(ref) {
      return guard(null, () => {
        const run = get(ref);
        if (!run || run.closed || run.proof || run.exposed || deadline.status(run.attempt)?.outcome !== null) return null;
        if (!pane.owner.publishStatus(run.generation)) return null;
        const rows = privatePane.reader.read();
        // Completion of the exact pane join is private. Copy only its one
        // accepted literal lag row, with no new classifications or evidence.
        if (rows?.length !== 1 || rows[0].tag !== "p" || rows[0].text !== LAG) return null;
        const proof = opaque();
        claimed.add(proof);
        internal.add(proof);
        run.proof = Object.freeze({
          proof,
          next: Object.freeze({ rows, publications: visible.publications + 1 }),
        });
        return proof;
      });
    },
    exposeLag(ref, proof) {
      return guard(false, () => {
        const run = get(ref), candidate = run?.proof;
        if (!run || run.closed || run.exposed || !candidate || candidate.proof !== proof) return false;
        const next = candidate.next;
        // No calls to the exact pane writer, reader, or a renderer after the
        // final clock sample. Memory visibility changes in this same turn.
        if (!deadline.commitTiming(run.attempt)) return false;
        visible = next;
        run.exposed = true;
        return true;
      });
    },
    cancel(ref) {
      return guard(false, () => {
        const run = get(ref);
        return Boolean(run && !disposed && closePane(run, false));
      });
    },
    dispose(ref) {
      return guard(false, () => {
        const run = get(ref);
        return Boolean(run && !disposed && closePane(run, true));
      });
    },
    status(ref) {
      return guard(null, () => {
        const run = get(ref);
        return run && deadline.status(run.attempt);
      });
    },
  });

  const wrapper = Object.freeze({
    complete: observe("wrapper", "complete", (run, args) => args[0] === run.wrapper && args[3] === 0),
  });
  const lag = Object.freeze({
    witnessed: observe("lag", "witnessed", (_run, args) => !internal.has(args[0])),
    withhold(ref) {
      return guard(false, () => {
        const run = get(ref);
        // This invalidates staged work before exposure only. Already
        // published evidence retirement is deliberately not part of this.
        return Boolean(run && !run.exposed && !disposed && closePane(run, false));
      });
    },
  });
  const stockClosure = Object.freeze({
    closed: observe("stockClosure", "closed", (_run, args) => !internal.has(args[0])),
  });
  const cleanup = Object.freeze({
    confirm(ref, observation) {
      return guard(false, () => {
        const run = get(ref);
        return Boolean(run && deadline.confirmCleanup(run.attempt, observation));
      });
    },
  });
  const reader = Object.freeze({
    read: () => visible.rows,
    snapshot: () => visible,
  });
  return Object.freeze({ owner, wrapper, lag, stockClosure, cleanup, reader });
}
