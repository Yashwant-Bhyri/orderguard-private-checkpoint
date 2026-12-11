// Pure owner-side timing model. No timer, I/O, process, or publication authority.
const END = Object.freeze({
  EXPIRED: "OWNER_DEADLINE_EXPIRED",
  STAGE: "STAGE_DEADLINE_EXPIRED",
  CANCELLED: "CANCELLED",
  UNKNOWN: "UNKNOWN_FAILURE",
  CLOCK: "CLOCK_UNAVAILABLE",
  ON_TIME: "TIMING_ACCEPTED",
});
const clean = () => Object.freeze(Object.create(null));
const millis = n => Number.isSafeInteger(n) && n >= 0;
const label = value => typeof value === "string" && /^[a-z][a-z0-9_]{0,31}$/.test(value);

export function createDeadlineOwner({ now, attemptMs, plans }) {
  if (typeof now !== "function" || !millis(attemptMs) || !attemptMs ||
      !Array.isArray(plans) || !plans.length || plans.length > 64) {
    throw new TypeError("invalid deadline enrollment");
  }

  const enrolled = new Map();
  for (const [id, phases] of plans) {
    if (!label(id) || enrolled.has(id) || !Array.isArray(phases) || !phases.length || phases.length > 16) {
      throw new TypeError("invalid deadline plan");
    }
    const seen = new Set();
    enrolled.set(id, phases.map(([name, capMs]) => {
      if (!label(name) || seen.has(name) || !millis(capMs) || !capMs || capMs > attemptMs) {
        throw new TypeError("invalid stage cap");
      }
      seen.add(name);
      return { name, capMs };
    }));
  }

  const spent = new Set();
  let current = null, latest = -1, untrusted = false;
  function sample() {
    if (untrusted) return null;
    let value;
    try { value = now(); } catch { value = null; }
    if (!millis(value) || value < latest) {
      untrusted = true;
      return null;
    }
    latest = value;
    return value;
  }
  function stop(run, end) {
    run.end = end;
    run.stage = null;
  }
  function observe(run) {
    const tick = sample();
    if (tick === null) stop(run, END.CLOCK);
    else if (run.stage && run.stage.cutoff < run.cutoff && tick >= run.stage.cutoff) stop(run, END.STAGE);
    else if (tick >= run.cutoff) stop(run, END.EXPIRED);
    return tick;
  }
  function live(token) {
    if (!current || token !== current.token || current.end !== null) return null;
    const tick = observe(current);
    if (current.end !== null) return null;
    return { run: current, tick };
  }

  return Object.freeze({
    accept(id) {
      if (!enrolled.has(id) || spent.has(id) || (current && !current.cleaned)) return null;
      const tick = sample();
      if (tick === null || !millis(tick + attemptMs)) return null;
      spent.add(id); // Never returns to eligibility, including before first stage.
      current = {
        token: clean(), cutoff: tick + attemptMs, phases: enrolled.get(id),
        next: 0, stage: null, end: null, cleaned: false,
      };
      return current.token;
    },
    beginStage(attempt, name) {
      const active = live(attempt);
      if (!active) return null;
      const { run, tick } = active, phase = run.phases[run.next];
      if (run.stage || !phase || phase.name !== name) return null;
      const remainingMs = Math.min(run.cutoff - tick, phase.capMs);
      const stage = { token: clean(), cutoff: tick + remainingMs };
      run.stage = stage;
      return Object.freeze({ token: stage.token, remainingMs });
    },
    finishStage(attempt, stage, observation) {
      const active = live(attempt);
      if (!active || !active.run.stage || active.run.stage.token !== stage) return false;
      const { run } = active;
      if (observation === "UNKNOWN_FAILURE") {
        stop(run, END.UNKNOWN);
        return false;
      }
      if (observation !== "COMPLETED") return false;
      run.stage = null;
      run.next += 1;
      return true;
    },
    commitTiming(attempt) {
      const active = live(attempt); // Synchronous check, independent of timer scheduling.
      if (!active || active.run.stage || active.run.next !== active.run.phases.length) return false;
      stop(active.run, END.ON_TIME);
      return true;
    },
    cancel(attempt) {
      const active = live(attempt);
      if (!active) return false;
      stop(active.run, END.CANCELLED);
      return true;
    },
    status(attempt) {
      if (!current || current.token !== attempt) return null;
      if (current.end === null) observe(current);
      return Object.freeze({ outcome: current.end, cleanupConfirmed: current.cleaned });
    },
    confirmCleanup(attempt, observation) {
      // Trusted caller's injected test observation; not measured process custody.
      if (!current || current.token !== attempt || current.end === null || current.cleaned ||
          observation !== "COMPLETE_OBSERVED") return false;
      current.cleaned = true;
      return true;
    },
  });
}
