// Opt-in owner composition. No physical renderer or authenticated observer.
import { createInertRecordedCutPane, MODE } from "../offline_operator_recorded_cut/initial_copy.mjs";
import { createRetirementOverlay } from "../offline_operator_retirement/retirement.mjs";

export { MODE };
const token = () => Object.freeze(Object.create(null));
const fields = ["book", "bookGeneration", "review", "job", "notice", "writerSequence",
  "writerHead", "publication", "effectiveTick", "dependencies"];
const copyBinding = (binding, generation) => {
  if (!binding || typeof binding !== "object" || Reflect.ownKeys(binding).length !== fields.length ||
      !fields.every(key => Object.hasOwn(binding, key))) return null;
  return { ...structuredClone(binding), generation };
};

export function createOwnerRetirementPane({ now, attemptMs, cases }) {
  const source = createInertRecordedCutPane({ now, attemptMs, cases });
  const enrolled = new Map(cases.map(({ id, mode, binding }) => [
    id, { mode, binding: mode === MODE.VERIFIED ? copyBinding(binding, 0) : null },
  ]));
  if ([...enrolled.values()].some(item => item.mode === MODE.VERIFIED && !item.binding)) {
    throw new TypeError("missing private verified binding");
  }

  const overlay = createRetirementOverlay();
  let active = null, mounted = null, frame = null;
  let revision = 0, generation = 0, locked = false, busy = false, detached = false;
  const fault = () => { locked = true; frame = null; };
  function guard(no, operation) {
    if (busy) { fault(); return no; }
    if (locked || detached) return no;
    busy = true;
    try { const out = operation(); return locked ? no : out; }
    catch { fault(); return no; }
    finally {
      if (locked && mounted) {
        const { sink } = mounted;
        mounted = null;
        try { sink.withhold(); } catch { /* Authorization stays blocked, not a detach proof. */ }
      }
      busy = false;
    }
  }
  // Same synchronous, exact-readback/closure rule as the pinned display seam.
  function observe(mount, method, value) {
    const receipt = token();
    let open = true, checked = false, returned;
    const confirm = seen => {
      if (!open) return null;
      if (checked || locked || mounted !== mount || seen !== value) {
        fault();
        return null;
      }
      checked = true;
      return receipt;
    };
    try { returned = mount.sink[method](value, confirm); }
    finally { open = false; }
    if (!checked || returned !== receipt || locked || mounted !== mount ||
        mount.sink.inspect() !== value || locked || mounted !== mount) {
      fault();
      return false;
    }
    return true;
  }
  function publish(rows, withdraw = false) {
    if (!mounted) return false;
    const next = rows?.length ? Object.freeze({
      revision: ++revision, rows: Object.freeze(rows.map(row => Object.freeze({ ...row }))),
    }) : null;
    frame = null;
    if ((withdraw || next === null) && !observe(mounted, "clear", null)) return false;
    if (next && !observe(mounted, "commit", next)) return false;
    frame = next;
    return true;
  }

  const owner = Object.freeze({
    accept(id, wrapper = null) {
      return guard(null, () => {
        if (!mounted || !enrolled.has(id)) return null;
        const ref = source.owner.accept(id, wrapper);
        if (!ref) return null;
        const slot = enrolled.get(id);
        active = { ref, mode: slot.mode, binding: slot.binding && { ...slot.binding, generation: ++generation },
          handle: null, exposed: false, retired: false };
        return publish(null) ? ref : null;
      });
    },
    beginStage: (...args) => guard(null, () => source.owner.beginStage(...args)),
    finishStage: (...args) => guard(false, () => source.owner.finishStage(...args)),
    stage: (...args) => guard(null, () => source.owner.stage(...args)),
    status: (...args) => guard(null, () => source.owner.status(...args)),
    expose(ref, proof) {
      return guard(false, () => {
        const run = active;
        if (!run || run.ref !== ref || !mounted || !source.owner.expose(ref, proof)) return false;
        const rows = source.reader.read();
        if (run.mode === MODE.VERIFIED) {
          run.handle = overlay.owner.install(rows, run.binding);
          if (!run.handle) { fault(); return false; }
        }
        run.exposed = true;
        return publish(run.handle ? overlay.reader.read() : rows);
      });
    },
    cancel(ref) {
      return guard(false, () => {
        if (active?.ref !== ref || !source.owner.cancel(ref)) return false;
        active = null;
        return publish(null);
      });
    },
    dispose(ref) {
      return guard(false, () => {
        if (active?.ref !== ref || !source.owner.dispose(ref)) return false;
        active = null;
        const ok = publish(null);
        if (ok) { detached = true; mounted = null; }
        return ok;
      });
    },
    mount(sink) {
      return guard(null, () => {
        if (!sink || !["clear", "commit", "inspect", "withhold"].every(name => typeof sink[name] === "function")) {
          return null;
        }
        const previous = frame;
        frame = null;
        if (mounted && !observe(mounted, "clear", null)) return null;
        mounted = { id: token(), sink };
        if (!observe(mounted, "clear", null)) return null;
        if (previous && !publish(previous.rows)) return null;
        return mounted.id;
      });
    },
    deliver(mount, offered) {
      return guard(false, () => {
        if (!mounted || mounted.id !== mount || !frame || offered !== frame) return false;
        return observe(mounted, "commit", frame);
      });
    },
  });
  const observer = Object.freeze({
    retire(ref, observation) {
      return guard(false, () => {
        const run = active;
        if (!run || ref !== run.ref || !run.exposed || run.retired || !run.handle || !observation) return false;
        const { kind, predecessor, successor } = observation;
        const expected = copyBinding(predecessor, run.binding.generation);
        const next = successor === null ? null : copyBinding(successor, run.binding.generation);
        if (!expected || (successor !== null && !next) ||
            !overlay.verifier.retire(run.handle, {kind, predecessor: expected, successor: next})) return false;
        run.retired = true;
        run.handle = null;
        return publish(overlay.reader.read(), true);
      });
    },
  });
  const reader = Object.freeze({
    frame: () => busy || locked || detached ? null : frame,
    status: () => locked ? "display_unconfirmed" : busy ? "view_transition" :
      detached ? "display_detached" : frame ? "view_committed" : "display_clear",
  });
  return Object.freeze({ owner, observer, reader, verified: source.verified,
    lag: source.lag, continuity: source.continuity, cleanup: source.cleanup });
}
