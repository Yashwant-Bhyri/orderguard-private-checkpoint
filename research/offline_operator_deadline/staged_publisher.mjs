import { createPublicPublishSeam } from "../offline_operator_wire/public_publish.mjs";
import { createInertFinalPublication } from "./final_publication.mjs";

const opaque = () => Object.freeze(Object.create(null));

/**
 * Inert composition. Operator-facing readers get only owned copies. The
 * projection, supervisor, coverage and cleanup authorities are trusted test
 * ports; never hand them to a child or expose them as a transport protocol.
 */
export function createInertStagedPublisher(config) {
  const final = createInertFinalPublication(config);
  let stagedRows = null;
  const seam = createPublicPublishSeam({
    clear(_view, confirm) {
      stagedRows = null;
      return confirm(stagedRows);
    },
    commit(view, confirm) {
      stagedRows = view;
      return confirm(stagedRows);
    },
    inspect: () => stagedRows,
    withhold() { stagedRows = null; },
  });

  const known = new WeakMap();
  let active = null;
  let empty = Object.freeze({ view: null, commits: 0 });
  let ordinal = 0, busy = false, halted = false;

  // The owner's injected clock is the only intentional callback here. Block
  // reentry to any changing port, not just the final publication port.
  function guarded(refusal, operation) {
    if (busy || halted) return refusal;
    busy = true;
    try {
      const result = operation();
      if (seam.owner.status() === "display_unconfirmed") halted = true;
      return result;
    } finally {
      busy = false;
    }
  }
  function current(ref) {
    return active?.ref === ref ? active : null;
  }
  function seamRoute(port, method, refused) {
    return (ref, ...args) => guarded(refused, () => {
      const run = current(ref);
      return run ? port[method](run.epoch, ...args) : refused;
    });
  }
  const owner = Object.freeze({
    accept(id) {
      return guarded(null, () => {
        if (!["idle", "successor_eligible", "view_committed"].includes(seam.owner.status())) return null;
        const attempt = final.owner.accept(id);
        if (attempt === null) return null;
        const epoch = seam.owner.begin();
        if (epoch === null) { halted = true; return null; }
        const ref = opaque();
        active = { ref, attempt, epoch, stage: null, taken: false };
        known.set(ref, active);
        empty = Object.freeze({ view: null, commits: final.reader.read().commits });
        return ref;
      });
    },
    beginStage(ref, name) {
      return guarded(null, () => {
        const run = current(ref);
        return run && final.owner.beginStage(run.attempt, name);
      });
    },
    finishStage(ref, permit, observation) {
      return guarded(false, () => {
        const run = current(ref);
        return run !== null && final.owner.finishStage(run.attempt, permit, observation);
      });
    },
    stageVerified(ref, candidate) {
      return guarded(false, () => {
        const run = current(ref);
        if (!run || run.taken || final.owner.status(run.attempt)?.outcome !== null) return false;
        if (seam.owner.publish(run.epoch, candidate) === null) return false;
        run.taken = true;
        if (!stagedRows || seam.owner.display() !== stagedRows) { halted = true; return false; }
        const rows = Object.freeze(stagedRows.map(({ tag, textContent }) => Object.freeze({ tag, textContent })));
        // Commit a small private marker, not a lossy re-serialization of the
        // real renderer's rows. Those rows can exceed the earlier text bound.
        const key = `verified_stage_${++ordinal}`;
        const proof = final.verifier.bind(run.attempt, key, "CURRENT_CONTINUITY_VERIFIED");
        if (proof === null) return false;
        const record = Object.freeze({ view: rows, commits: final.reader.read().commits + 1 });
        run.stage = { key, proof, record };
        return true;
      });
    },
    publish(ref) {
      return guarded(false, () => {
        const run = current(ref);
        if (!run?.stage || seam.owner.status() !== "view_committed" || !stagedRows) return false;
        // The final controller owns the only externally observable switch.
        // The already-copied rows become readable only when its marker commits.
        return final.owner.publish(run.attempt, run.stage.proof);
      });
    },
    cancel(ref) {
      return guarded(false, () => {
        const run = current(ref);
        if (!run) return false;
        const cancelled = final.owner.cancel(run.attempt);
        const status = final.owner.status(run.attempt);
        if (status && status.outcome !== null && status.outcome !== "TIMING_ACCEPTED" && !run.taken) {
          // Revokes eligibility for pending staging; late physical teardown
          // still needs the separate coverage and cleanup ports.
          seam.owner.cancel(run.epoch);
        }
        return cancelled;
      });
    },
    status(ref) {
      return guarded(null, () => {
        const run = current(ref);
        return run && final.owner.status(run.attempt);
      });
    },
  });
  const supervisor = Object.freeze({
    started: seamRoute(seam.supervisor, "started", false),
    reaped: seamRoute(seam.supervisor, "reaped", false),
    offer: seamRoute(seam.supervisor, "offer", false),
  });
  const projection = Object.freeze({
    admit: seamRoute(seam.projection, "admit", null),
  });
  const coverage = Object.freeze({
    reaped: seamRoute(seam.coverage, "reaped", false),
    neverStarted: seamRoute(seam.coverage, "neverStarted", false),
    sealClosedCohort: seamRoute(seam.coverage, "sealClosedCohort", false),
    lost(ref) {
      return guarded(false, () => {
        const run = known.get(ref);
        // Keep the source seam's behavior: authenticated historical loss
        // prevents any later irreversible publication/successor.
        return run !== undefined && seam.coverage.lost(run.epoch);
      });
    },
  });
  const cleanup = Object.freeze({
    confirm(ref, observation) {
      return guarded(false, () => {
        const run = current(ref);
        return run !== null && ["successor_eligible", "view_committed"].includes(seam.owner.status()) &&
          final.cleanup.confirm(run.attempt, observation);
      });
    },
  });
  const reader = Object.freeze({
    read() {
      const { view } = final.reader.read();
      return view !== null && view === active?.stage?.key ? active.stage.record : empty;
    },
  });
  return Object.freeze({ owner, supervisor, coverage, cleanup, projection, reader });
}
