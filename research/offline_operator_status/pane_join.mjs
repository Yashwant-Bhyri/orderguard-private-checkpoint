// Synthetic memory-only composition. Display selection is not run permission.
import { createNonverifiedPresentation } from "./nonverified.mjs";
import { createPublicPublishSeam } from "../offline_operator_wire/public_publish.mjs";

const token = () => Object.freeze(Object.create(null));
const detached = Symbol("unavailable memory pane");
const copy = rows => Object.freeze(rows.map(({ tag, text }) => Object.freeze({ tag, text })));
const empty = Object.freeze([]);

export function createMemoryPane() {
  let mounted = empty;
  return Object.freeze({
    writer: Object.freeze({
      replace(rows) {
        if (mounted === null) throw new Error("memory pane detached");
        mounted = copy(rows);
      },
      detach() { mounted = null; },
    }),
    reader: Object.freeze({ read: () => mounted === null ? null : copy(mounted) }),
  });
}

function equalRows(actual, wanted) {
  return Array.isArray(actual) && actual.length === wanted.length && wanted.every((item, i) => {
    const row = actual[i];
    return row && Object.keys(row).length === 2 && Object.hasOwn(row, "tag") && Object.hasOwn(row, "text") &&
      row.tag === item.tag && row.text === item.text;
  });
}

export function createInertPaneJoin({ writer, reader }) {
  // The owner holds both accepted models privately. External observation
  // ports cannot reach the writer, a renderer callback, or a taken paragraph.
  const status = createNonverifiedPresentation();
  let active, busy = false, locked = false, hidden = false;
  function fault() {
    locked = true;
    active = undefined;
  }
  function guard(no, operation) {
    if (busy) { fault(); return no; }
    if (locked) return no;
    busy = true;
    try {
      const value = operation();
      return locked ? no : value;
    } catch {
      fault();
      return no;
    } finally {
      if (locked && !hidden) {
        hidden = true;
        try { writer.detach(); } catch { /* No attached-view assertion after uncertainty. */ }
      }
      busy = false;
    }
  }
  function write(wanted) {
    writer.replace(wanted);
    if (locked || !equalRows(reader.read(), wanted) || locked) {
      fault();
      return false;
    }
    return true;
  }
  function switchTo(run) {
    if (active?.mode === "status") status.owner.revoke(active.epoch);
    active = run;
  }
  function current(handle, mode) {
    return active && active.handle === handle && active.mode === mode ? active : undefined;
  }
  const forStatus = operation => (handle, ...args) => guard(false, () => {
    const run = current(handle, "status");
    return Boolean(run && operation(run.epoch, ...args));
  });
  const forVerified = operation => (handle, ...args) => guard(false, () => {
    const run = current(handle, "verified");
    return Boolean(run && operation(run.seam, run.epoch, ...args));
  });
  const verifiedCall = (port, method) => forVerified((seam, epoch, ...args) =>
    seam[port][method](epoch, ...args));

  function verifiedSink(run) {
    let view = null, wanted = empty;
    const inspect = () => !locked && active === run && equalRows(reader.read(), wanted) ? view : detached;
    return {
      clear(_, acknowledge) {
        view = null;
        wanted = empty;
        return active === run && write(wanted) ? acknowledge(inspect()) : null;
      },
      commit(staged, acknowledge) {
        view = staged;
        wanted = copy(staged.map(({ tag, textContent }) => ({ tag, text: textContent })));
        return active === run && write(wanted) ? acknowledge(inspect()) : null;
      },
      inspect,
      withhold() { if (active === run) fault(); },
    };
  }

  const owner = Object.freeze({
    beginStatus(lane, wrapper) {
      return guard(null, () => {
        const epoch = status.owner.begin(lane, wrapper);
        if (!epoch) return null;
        const handle = token();
        // Creating the accepted status epoch already invalidated its old one.
        active = { mode: "status", handle, epoch };
        return write(empty) ? handle : null;
      });
    },
    beginVerified() {
      return guard(null, () => {
        const run = { mode: "verified", handle: token() };
        run.seam = createPublicPublishSeam(verifiedSink(run));
        switchTo(run);
        run.epoch = run.seam.owner.begin();
        if (!run.epoch) { fault(); return null; }
        return run.handle;
      });
    },
    cancel(handle) {
      return guard(false, () => {
        if (!active || active.handle !== handle) return false;
        const run = active;
        if (run.mode === "status") {
          status.owner.revoke(run.epoch);
          active = undefined;
          return write(empty);
        }
        const cleared = run.seam.owner.cancel(run.epoch);
        active = undefined;
        if (!cleared) fault();
        return cleared;
      });
    },
    publishStatus(handle) {
      return guard(null, () => {
        const run = current(handle, "status");
        if (!run) return null;
        const row = status.owner.take(run.epoch);
        // Only the accepted model can supply the fixed paragraph. Unlike a
        // callback boolean or input string, this is its exact one-use output.
        return row && write(copy([row])) ? token() : null;
      });
    },
    publishVerified(handle, candidate) {
      return guard(null, () => {
        const run = current(handle, "verified");
        return run ? run.seam.owner.publish(run.epoch, candidate) : null;
      });
    },
  });
  const statusPorts = Object.freeze({
    wrapper: Object.freeze({ complete: forStatus(status.wrapperObserver.complete) }),
    stockClosure: Object.freeze({ closed: forStatus(status.stockCoverage.closed) }),
    lag: Object.freeze({ witnessed: forStatus(status.lagWitness.verified) }),
    recipient: Object.freeze({ refused: forStatus(status.recipientObserver.refused) }),
    foreignClosure: Object.freeze({ closed: forStatus(status.foreignCoverage.closed) }),
  });
  const verifiedPorts = Object.freeze({
    supervisor: Object.freeze({
      started: verifiedCall("supervisor", "started"), reaped: verifiedCall("supervisor", "reaped"),
      offer: verifiedCall("supervisor", "offer"),
    }),
    projection: Object.freeze({
      admit: (handle, ...args) => guard(null, () => {
        const run = current(handle, "verified");
        return run ? run.seam.projection.admit(run.epoch, ...args) : null;
      }),
    }),
    coverage: Object.freeze({
      reaped: verifiedCall("coverage", "reaped"),
      sealClosedCohort: verifiedCall("coverage", "sealClosedCohort"),
      lost: verifiedCall("coverage", "lost"),
    }),
  });
  return Object.freeze({ owner, statusPorts, verifiedPorts });
}
