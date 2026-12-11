import { createDeadlineOwner } from "./deadline.mjs";
import { LANE, createNonverifiedPresentation } from "../offline_operator_status/nonverified.mjs";

const REFUSAL_TEXT = "Evidence withheld.";
const reference = () => Object.freeze(Object.create(null));
const object = value => value !== null && typeof value === "object";

/**
 * An inert foreign-refusal-only presenter. Inputs from the wrapper, recipient, foreign coverage and
 * cleanup ports are supplied by the respective trusted synthetic observers;
 * this does not provide their observations or grant execution authority.
 */
export function createInertTypedForeignCutoff(config) {
  const timing = createDeadlineOwner(config);
  const status = createNonverifiedPresentation();
  const reserved = new WeakSet();
  const localHandles = new WeakSet();
  let live = null, busy = false, halted = false;
  let publication = Object.freeze({ view: null, commits: 0 });

  function guard(fallback, fn) {
    if (busy || halted) return fallback;
    busy = true;
    try { return fn(); }
    finally { busy = false; }
  }
  const current = ref => live?.ref === ref ? live : null;
  function revokePending(run) {
    run.withheld = true;
    run.staged = null;
    status.owner.revoke(run.generation);
  }

  const owner = Object.freeze({
    accept(caseId, wrapper) {
      return guard(null, () => {
        if (!object(wrapper) || reserved.has(wrapper)) return null;
        const attempt = timing.accept(caseId);
        if (!attempt) return null;
        const generation = status.owner.begin(LANE.FOREIGN, wrapper);
        if (!generation) { halted = true; return null; }
        const ref = reference();
        reserved.add(ref);
        localHandles.add(ref);
        reserved.add(wrapper);
        live = { ref, attempt, generation, wrapper, withheld: false, staged: null, published: false };
        if (publication.view) publication = Object.freeze({ view: null, commits: publication.commits });
        return ref;
      });
    },
    beginStage(ref, name) {
      return guard(null, () => {
        const run = current(ref);
        if (!run) return null;
        const permit = timing.beginStage(run.attempt, name);
        if (permit) {
          reserved.add(permit);
          reserved.add(permit.token);
          localHandles.add(permit);
          localHandles.add(permit.token);
        }
        return permit;
      });
    },
    finishStage(ref, permit, outcome) {
      return guard(false, () => {
        const run = current(ref);
        return !!run && timing.finishStage(run.attempt, permit, outcome);
      });
    },
    stageRefusal(ref) {
      return guard(null, () => {
        const run = current(ref);
        if (!run || run.withheld || run.staged || run.published || timing.status(run.attempt)?.outcome !== null) return null;
        const result = status.owner.take(run.generation);
        // The unchanged typed path creates this fixed paragraph only when
        // wrapper, exact recipient refusal and independent same-child foreign closure agree.
        if (result?.tag !== "p" || result.text !== REFUSAL_TEXT) return null;
        const permit = reference();
        reserved.add(permit);
        localHandles.add(permit);
        run.staged = Object.freeze({
          type: "FOREIGN_REFUSAL", permit,
          snapshot: Object.freeze({
            view: Object.freeze({ tag: "p", text: result.text }),
            commits: publication.commits + 1,
          }),
        });
        return permit;
      });
    },
    publishRefusal(ref, permit) {
      return guard(false, () => {
        const run = current(ref), candidate = run?.staged;
        if (!run || run.withheld || run.published ||
            candidate?.type !== "FOREIGN_REFUSAL" || candidate.permit !== permit) return false;
        // Prepare the next immutable memory before the last owner sample.
        // No external callback or await between timing result and visibility.
        const next = candidate.snapshot;
        if (!timing.commitTiming(run.attempt)) return false;
        publication = next;
        run.published = true;
        return true;
      });
    },
    cancel(ref) {
      return guard(false, () => {
        const run = current(ref);
        if (!run || !timing.cancel(run.attempt)) return false;
        revokePending(run);
        return true;
      });
    },
    status(ref) {
      return guard(null, () => {
        const run = current(ref);
        return run && timing.status(run.attempt);
      });
    },
  });

  // One frozen synthetic observation set. Once staged, further validly
  // targeted observations aren't incorporated in a live staged claim.
  function observe(ref, callback) {
    return guard(false, () => {
      const run = current(ref);
      if (!run || run.staged || run.withheld || run.published) return false;
      return callback(run);
    });
  }
  const wrapperObserver = Object.freeze({
    complete(ref, wrapper, raw, eof, exit) {
      return observe(ref, run => wrapper === run.wrapper && exit === 0 &&
        status.wrapperObserver.complete(run.generation, wrapper, raw, eof, exit));
    },
  });
  const recipientObserver = Object.freeze({
    refused(ref, child, receipt, exit, raw, acceptedIngressBytes) {
      return observe(ref, run => {
        if (localHandles.has(child) || localHandles.has(receipt)) return false;
        const ok = status.recipientObserver.refused(
          run.generation, child, receipt, exit, raw, acceptedIngressBytes,
        );
        if (ok) { reserved.add(child); reserved.add(receipt); }
        return ok;
      });
    },
  });
  const foreignCoverage = Object.freeze({
    closed(ref, child, closure, kind) {
      return observe(ref, run => {
        // The distinct trusted foreign port reports this type; the label
        // and opaque seal alone do not prove actual foreign closure.
        if (kind !== "FOREIGN_COHORT_CLOSED" || localHandles.has(child) ||
            localHandles.has(closure)) return false;
        const ok = status.foreignCoverage.closed(run.generation, child, closure);
        if (ok) { reserved.add(child); reserved.add(closure); }
        return ok;
      });
    },
    withhold(ref) {
      return guard(false, () => {
        const run = current(ref);
        if (!run || run.withheld || run.published) return false;
        revokePending(run);
        return true;
      });
    },
  });
  const cleanup = Object.freeze({
    confirm(ref, observation) {
      return guard(false, () => {
        const run = current(ref);
        return !!run && timing.confirmCleanup(run.attempt, observation);
      });
    },
  });
  const reader = Object.freeze({ read: () => publication });
  return Object.freeze({ owner, wrapperObserver, recipientObserver, foreignCoverage, cleanup, reader });
}
