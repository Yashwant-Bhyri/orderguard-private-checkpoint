// Inert owner-to-panel composition, not a native collector or physical sink.
import { createOperatorIntake } from "./browser_intake.mjs";
import { createRunBarrier, ROLES } from "../offline_process_supervision/barrier.mjs";

const opaque = value => value !== null && typeof value === "object";
const ref = () => Object.freeze(Object.create(null));
const typed = Object.getPrototypeOf(Uint8Array.prototype);
const byteLength = Object.getOwnPropertyDescriptor(typed, "byteLength").get;
const buffer = Object.getOwnPropertyDescriptor(typed, "buffer").get;

function snapshot(bytes) {
  if (!(bytes instanceof Uint8Array) || !(buffer.call(bytes) instanceof ArrayBuffer)) return null;
  const n = byteLength.call(bytes);
  if (n < 3 || n > 32 * 1024) return null;
  const copy = new Uint8Array(n);
  copy.set(bytes);
  return copy;
}

function stage(bytes, waitExit) {
  let nodes = [];
  const staging = {
    ownerDocument: { createElement: tag => ({ tag, textContent: "" }) },
    replaceChildren(...children) { nodes = children; },
  };
  // A truthy intake result is only token consumption. Recognize the actual
  // closed renderer's verified four-node view, never its generic fallback.
  createOperatorIntake(staging).begin()(bytes, waitExit);
  if (nodes.length !== 4 || nodes.some((node, i) => node.tag !== (i < 2 ? "p" : "pre"))) return null;
  return Object.freeze(nodes.map(({ tag, textContent }) => Object.freeze({ tag, textContent })));
}

export function createPublicPublishSeam(sink) {
  const { clear, commit, inspect, withhold } = sink;
  if (![clear, commit, inspect, withhold].every(fn => typeof fn === "function")) {
    throw new TypeError("Expected a controlled synchronous sink");
  }
  const lifetime = createRunBarrier();
  const seenResults = new WeakSet();
  let live, exposed = null, busy = false, locked = false, detached = false;
  const current = epoch => live?.epoch === epoch ? live : undefined;
  function fault() {
    locked = true;
    exposed = null;
  }
  function guarded(fallback, operation) {
    if (busy) { fault(); return fallback; }
    if (locked) return fallback;
    busy = true;
    try {
      const outcome = operation();
      if (!locked && lifetime.owner.status() === "cleanup_unconfirmed") {
        fault();
        return fallback;
      }
      return outcome;
    }
    catch { fault(); return fallback; }
    finally {
      if (locked && !detached) {
        detached = true;
        try { withhold.call(sink); } catch { /* Still blocked; cannot attest physical detach. */ }
      }
      busy = false;
    }
  }
  function observe(method, run, view) {
    const receipt = ref();
    let open = true, checked = false, returned;
    const confirmObserved = observedView => {
      if (!open) return null;
      if (checked || locked || live !== run || observedView !== view) {
        fault();
        return null;
      }
      checked = true;
      return receipt;
    };
    try { returned = method.call(sink, view, confirmObserved); }
    finally { open = false; }
    if (!checked || returned !== receipt || locked || live !== run ||
        inspect.call(sink) !== view || locked || live !== run) {
      fault();
      return null;
    }
    return receipt;
  }

  const owner = Object.freeze({
    begin() {
      return guarded(null, () => {
        const epoch = lifetime.owner.begin();
        if (!epoch) return null;
        const run = { epoch };
        live = run;
        exposed = null;
        return observe(clear, run, null) ? epoch : null;
      });
    },
    cancel(epoch) {
      return guarded(false, () => {
        const run = current(epoch);
        if (!run || run.cancelled) return false;
        run.cancelled = true;
        run.admitted = null;
        exposed = null;
        if (!run.taken && !lifetime.owner.revoke(epoch)) { fault(); return false; }
        return observe(clear, run, null) !== null;
      });
    },
    publish(epoch, candidate) {
      return guarded(null, () => {
        const run = current(epoch);
        const entry = run?.admitted;
        if (!run?.sealed || run.cancelled || !run.offered || run.taken ||
            !entry || entry.candidate !== candidate) return null;
        const released = lifetime.owner.take(epoch);
        if (released !== candidate) { fault(); return null; }
        run.taken = true;
        run.admitted = null;
        const view = stage(entry.bytes, entry.waitExit);
        if (!view) { fault(); return null; }
        // Only this trusted, serialized synchronous boundary can publish a
        // view. Transport ACK, a released token, or callback true is not it.
        const receipt = observe(commit, run, view);
        if (!receipt) return null;
        exposed = view;
        return receipt;
      });
    },
    display() { return busy || locked ? null : exposed; },
    status() {
      if (locked) return "display_unconfirmed";
      if (busy) return "view_transition";
      return exposed ? "view_committed" : lifetime.owner.status();
    },
  });

  const supervisor = Object.freeze({
    started(epoch, role, instance, parent, session) {
      return guarded(false, () => {
        const ok = lifetime.supervisor.started(epoch, role, instance, parent, session);
        if (ok && role === ROLES.LAUNCHER) live.launcher = instance;
        if (ok && role === ROLES.RECIPIENT) live.recipient = instance;
        return ok;
      });
    },
    reaped(epoch, role, instance) {
      return guarded(false, () => {
        const ok = lifetime.supervisor.reaped(epoch, role, instance);
        if (ok && role === ROLES.LAUNCHER) live.launcherWaited = true;
        if (ok && role === ROLES.RECIPIENT) live.recipientWaited = true;
        return ok;
      });
    },
    offer(epoch, launcher, recipient, acceptedResult, candidate) {
      return guarded(false, () => {
        const run = current(epoch);
        const entry = run?.admitted;
        if (!run || run.sealed || run.cancelled || run.offered || !entry ||
            run.launcher !== launcher || run.recipient !== recipient ||
            entry.result !== acceptedResult || entry.candidate !== candidate) return false;
        run.offered = lifetime.supervisor.offer(epoch, recipient, candidate);
        return run.offered;
      });
    },
  });

  // Dedicated trusted projection producer. It authenticates the accepted
  // upstream result and that these exact PUBLIC launcher bytes and wait
  // observation belong to it in this epoch. These refs don't establish
  // authentication, provenance, or a real wait if minted by the caller.
  const projection = Object.freeze({
    admit(epoch, launcher, recipient, acceptedResult, publicStdout, waitExit, signal, cleanEOF) {
      return guarded(null, () => {
        const run = current(epoch);
        if (!run || run.sealed || run.cancelled || run.admitted ||
            !run.launcherWaited || !run.recipientWaited ||
            run.launcher !== launcher || run.recipient !== recipient || !opaque(acceptedResult) ||
            seenResults.has(acceptedResult) || waitExit !== 0 || signal !== null || cleanEOF !== true) return null;
        const bytes = snapshot(publicStdout);
        if (!bytes || !stage(bytes, waitExit)) return null;
        const candidate = ref();
        seenResults.add(acceptedResult);
        run.admitted = Object.freeze({ candidate, result: acceptedResult, bytes, waitExit });
        return candidate;
      });
    },
  });

  const coverage = Object.freeze({
    reaped: (...args) => guarded(false, () => lifetime.coverage.reaped(...args)),
    neverStarted: (...args) => guarded(false, () => lifetime.coverage.neverStarted(...args)),
    sealClosedCohort(epoch, separateClosure) {
      return guarded(false, () => {
        const sealed = lifetime.coverage.sealClosedCohort(epoch, separateClosure);
        if (sealed) live.sealed = true;
        return sealed;
      });
    },
    lost(epoch) {
      return guarded(false, () => {
        const lost = lifetime.coverage.lost(epoch);
        if (lost) fault();
        return lost;
      });
    },
  });
  return Object.freeze({ owner, supervisor, projection, coverage });
}
