// Inert lifetime policy only. None of these observations is OS evidence by itself.
export const ROLES = Object.freeze({
  LAUNCHER: "launcher", WITNESS: "stock-witness", PICKUP: "pickup",
  SYSTEM_ONE: "system-one", PROBE: "denial-probe", NATIVE: "native-host",
  MCP: "mcp-tool", BRIDGE: "callback-bridge", RECIPIENT: "recipient",
});
const R = ROLES;
// [actual parent role, session anchor, earlier sequential role already reaped].
// The launch owner's own lifetime is outside this per-run cohort.
const topology = new Map([
  [R.LAUNCHER, [null, R.LAUNCHER, null]],
  [R.WITNESS, [R.LAUNCHER, R.LAUNCHER, null]],
  [R.PICKUP, [R.LAUNCHER, R.LAUNCHER, R.WITNESS]],
  [R.SYSTEM_ONE, [R.LAUNCHER, R.LAUNCHER, R.PICKUP]],
  [R.PROBE, [R.LAUNCHER, R.PROBE, R.SYSTEM_ONE]],
  [R.NATIVE, [R.LAUNCHER, R.NATIVE, R.PROBE]],
  [R.MCP, [R.NATIVE, R.NATIVE, null]],
  [R.BRIDGE, [R.NATIVE, R.NATIVE, null]],
  [R.RECIPIENT, [R.BRIDGE, R.NATIVE, null]],
]);
const opaque = value => value !== null && typeof value === "object";
const token = () => Object.freeze(Object.create(null));

export function createRunBarrier() {
  let live;
  let compromised = false;
  const usedInstances = new WeakSet();
  const usedSessions = new WeakSet();
  const usedSeals = new WeakSet();
  const usedResults = new WeakSet();
  const knownRuns = new WeakSet();

  function current(epoch) {
    return live?.epoch === epoch ? live : undefined;
  }
  function nextAllowed() {
    return !compromised && (!live || (live.closed && (live.revoked || live.released)));
  }
  function fault(run) {
    compromised = true;
    if (run) {
      run.revoked = true;
      run.result = null;
    }
    return false;
  }

  const owner = Object.freeze({
    begin() {
      if (!nextAllowed()) return null;
      const epoch = token();
      knownRuns.add(epoch);
      live = { epoch, started: new Map(), sessions: new Map(), review: new Map(),
        revoked: false, closed: false, released: false, result: null };
      return epoch;
    },
    revoke(epoch) {
      const run = current(epoch);
      if (!run || run.revoked || run.released) return false;
      // Erase pending delivery before any caller initiates external cleanup.
      run.revoked = true;
      run.result = null;
      return true;
    },
    take(epoch) {
      const run = current(epoch);
      if (!run || compromised || !run.closed || run.revoked || run.released || !run.result) return null;
      const result = run.result;
      run.result = null;
      run.released = true;
      return result;
    },
    status() {
      if (compromised) return "cleanup_unconfirmed";
      if (!live) return "idle";
      if (!live.closed) return live.revoked ? "revoked_unconfirmed" : "unconfirmed";
      if (live.revoked || live.released) return "successor_eligible";
      return live.result ? "delivery_eligible" : "closed_no_result";
    },
  });

  const supervisor = Object.freeze({
    // instance and session are private, non-recycled authenticated references
    // minted by the real supervisor adapter, never numbers or derived from PID.
    started(epoch, role, instance, parent, session) {
      const run = current(epoch);
      if (!run || compromised) return false;
      const old = run.started.get(role);
      if (old && old.instance === instance && old.parent === parent && old.session === session) return false;
      const rule = topology.get(role);
      if (run.closed || old || !rule || !opaque(instance) || !opaque(session) || usedInstances.has(instance) ||
          run.review.has(role)) return fault(run);
      const [parentRole, anchor, priorRole] = rule;
      const up = run.started.get(parentRole);
      if (parentRole === null ? parent !== null : (!up || up.reaped || up.instance !== parent)) return fault(run);
      if (priorRole !== null && !run.started.get(priorRole)?.reaped) return fault(run);
      if (role === R.BRIDGE && !run.started.has(R.MCP)) return fault(run);
      if (anchor === role) {
        if (usedSessions.has(session)) return fault(run);
        run.sessions.set(role, session);
        usedSessions.add(session);
      } else if (run.sessions.get(anchor) !== session) return fault(run);
      usedInstances.add(instance);
      run.started.set(role, { instance, parent, session, reaped: false });
      return true;
    },
    reaped(epoch, role, instance) {
      const run = current(epoch);
      if (!run || compromised) return false;
      const row = run.started.get(role);
      if (!row || row.instance !== instance) return fault(run);
      if (row.reaped) return false;
      if (run.closed) return fault(run);
      row.reaped = true;
      return true;
    },
    // An already separately validated evidence output. Not how validity is
    // determined; this reference only specifies its lifetime release.
    offer(epoch, recipientInstance, validatedResult) {
      const run = current(epoch);
      if (!run || compromised || run.revoked || run.released || run.result || !opaque(validatedResult) ||
          usedResults.has(validatedResult)) return false;
      if (run.started.get(R.RECIPIENT)?.instance !== recipientInstance || !opaque(recipientInstance)) return false;
      usedResults.add(validatedResult);
      run.result = validatedResult;
      return true;
    },
  });

  // Give this separate port only to the independent coverage attester. Role
  // claims below must be based on its same-run ownership/lifecycle evidence.
  const coverage = Object.freeze({
    reaped(epoch, role, instance) {
      const run = current(epoch);
      if (!run || compromised || !topology.has(role) || !opaque(instance)) return false;
      const row = run.started.get(role);
      if (!row || row.instance !== instance) return fault(run);
      if (!row.reaped) return false;
      const prior = run.review.get(role);
      if (prior === instance) return false;
      if (prior !== undefined || run.closed) return fault(run);
      run.review.set(role, instance);
      return true;
    },
    // An explicit never-spawned proof for a controlled role, not an empty
    // process query. Only accepted after the owner has revoked this run.
    neverStarted(epoch, role) {
      const run = current(epoch);
      if (!run || compromised || !run.revoked || !topology.has(role)) return false;
      if (run.started.has(role)) return fault(run);
      if (run.review.get(role) === null) return false;
      if (run.closed) return fault(run);
      run.review.set(role, null);
      return true;
    },
    // This is a claim by the coverage authority that the spawn doors are
    // closed, inherited pipes drained/closed, and no child escaped observation.
    // Role agreement by itself is not sufficient to assert that claim.
    sealClosedCohort(epoch, independentClosure) {
      const run = current(epoch);
      if (!run || compromised || run.closed || !opaque(independentClosure) || usedSeals.has(independentClosure) ||
          run.review.size !== topology.size || knownRuns.has(independentClosure) ||
          usedInstances.has(independentClosure) || usedSessions.has(independentClosure)) return false;
      for (const role of topology.keys()) {
        const seen = run.started.get(role);
        if (seen ? (!seen.reaped || run.review.get(role) !== seen.instance) :
            (!run.revoked || run.review.get(role) !== null)) return false;
      }
      usedSeals.add(independentClosure);
      run.closed = true;
      return true;
    },
    // An authenticated report of incomplete coverage invalidates the owner,
    // even if it implicates a previously released generation. Cannot retract
    // an already returned result; blocks any not-yet-returned one and restart.
    lost(epoch) {
      if (!opaque(epoch) || !knownRuns.has(epoch) || compromised) return false;
      fault(live);
      return true;
    },
  });
  return Object.freeze({ owner, supervisor, coverage });
}
