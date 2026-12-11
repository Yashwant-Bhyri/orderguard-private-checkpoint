import { createDeadlineOwner } from "./deadline.mjs";

const MAX_PROJECTION_CODE_UNITS = 8192;
const emptyProof = () => Object.freeze(Object.create(null));

/*
 * All four ports are local capabilities. The verifier and cleanup ports belong
 * to separately trusted callers, never to a producing child or external input.
 * This module does not attest the content or supervise an operating system.
 */
export function createInertFinalPublication(config) {
  const timing = createDeadlineOwner(config);
  let active = null;
  let state = Object.freeze({ view: null, commits: 0 });
  let busy = false;

  // Protect the synchronous decision even if the injected clock calls back
  // into a port. Reading the last complete state remains safe.
  function exclusive(refusal, operation) {
    if (busy) return refusal;
    busy = true;
    try {
      return operation();
    } finally {
      busy = false;
    }
  }

  const owner = Object.freeze({
    accept(id) {
      return exclusive(null, () => {
        const attempt = timing.accept(id);
        if (attempt === null) return null;
        active = { attempt, claim: null, withhold: false };
        if (state.view !== null) state = Object.freeze({ view: null, commits: state.commits });
        return attempt;
      });
    },
    beginStage(attempt, stage) {
      return exclusive(null, () => timing.beginStage(attempt, stage));
    },
    finishStage(attempt, stage, outcome) {
      return exclusive(false, () => timing.finishStage(attempt, stage, outcome));
    },
    cancel(attempt) {
      return exclusive(false, () => timing.cancel(attempt));
    },
    status(attempt) {
      return exclusive(null, () => timing.status(attempt));
    },
    publish(attempt, proof) {
      return exclusive(false, () => {
        if (!active || active.attempt !== attempt || active.withhold ||
            !active.claim || active.claim.proof !== proof) return false;
        const next = Object.freeze({ view: active.claim.projection, commits: state.commits + 1 });
        // Prepare the exact immutable view before the last clock sample.
        // No external callback or await separates final timing from visibility.
        if (!timing.commitTiming(attempt)) return false;
        state = next;
        return true;
      });
    },
  });

  const verifier = Object.freeze({
    bind(attempt, projection, continuity) {
      return exclusive(null, () => {
        if (!active || active.attempt !== attempt || timing.status(attempt)?.outcome !== null) return null;
        if (continuity !== "CURRENT_CONTINUITY_VERIFIED") {
          active.withhold = true;
          active.claim = null;
          return null;
        }
        if (active.withhold || active.claim || typeof projection !== "string" ||
            projection.length === 0 || projection.length > MAX_PROJECTION_CODE_UNITS) return null;
        const proof = emptyProof();
        active.claim = { proof, projection };
        return proof;
      });
    },
    withhold(attempt) {
      return exclusive(false, () => {
        if (!active || active.attempt !== attempt || timing.status(attempt)?.outcome !== null) return false;
        active.withhold = true;
        active.claim = null;
        return true;
      });
    },
  });

  const cleanup = Object.freeze({
    confirm(attempt, observation) {
      return exclusive(false, () => timing.confirmCleanup(attempt, observation));
    },
  });
  const reader = Object.freeze({ read: () => state });
  return Object.freeze({ owner, verifier, cleanup, reader });
}
