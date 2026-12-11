// Node-side owner adapter, not a browser API, authorization or sandbox.
// Keep minting, run/cancel, and the intake callback in the trusted owner.
// A launcher must be owner-pinned and must not detach descendants from its
// POSIX group; this seam neither contains nor attests escaped processes.
// Await dispose before replacing the owner. Abrupt owner/host death still
// needs an external supervisor and is not covered by this teardown guard.
import { spawn } from "node:child_process";
import { isAbsolute } from "node:path";

const MAX_STDOUT = 32 * 1024;
const REAP_MS = 750;
const grants = new WeakMap();
const posix = ["darwin", "linux"].includes(process.platform);
const cleanString = value => typeof value === "string" && !value.includes("\0");

export function mintOwnedLaunch({ executable, cwd, args = [], env = {} }) {
  if (!posix || !cleanString(executable) || !isAbsolute(executable) ||
      !cleanString(cwd) || !isAbsolute(cwd) ||
      !Array.isArray(args) || !Array.from(args).every(cleanString) ||
      env === null || ![Object.prototype, null].includes(Object.getPrototypeOf(env)) ||
      !Object.entries(env).every(([key, value]) =>
        /^[A-Za-z_][A-Za-z0-9_]*$/u.test(key) && cleanString(value))) {
    throw new TypeError("Invalid owner launch configuration");
  }
  const grant = Object.freeze(Object.create(null));
  grants.set(grant, { executable, cwd, args: [...args], env: { ...env } });
  return grant;
}

function signalGroup(pid, signal) {
  if (!Number.isSafeInteger(pid) || pid <= 1) return "absent";
  try {
    process.kill(-pid, signal);
    return "present";
  } catch (error) {
    return error.code === "ESRCH" ? "absent" : "unknown";
  }
}

function collect(command, timeoutMs, abort) {
  return new Promise(resolve => {
    const deadline = performance.now() + timeoutMs;
    let child;
    try {
      child = spawn(command.executable, command.args, {
        cwd: command.cwd, env: command.env, shell: false, detached: true,
        stdio: ["ignore", "pipe", "ignore"],
      });
    } catch {
      resolve({ cleanup: true });
      return;
    }

    let chunks = [], size = 0, eof = false, exit, closed = false, invalid = false;
    let timeout, reap, poll, done = false;
    const finish = result => {
      if (done) return;
      done = true;
      clearTimeout(timeout);
      clearTimeout(reap);
      clearTimeout(poll);
      abort.removeEventListener("abort", stop);
      chunks = [];
      resolve(result);
    };
    const observeReap = () => {
      if (closed && signalGroup(child.pid, 0) === "absent") finish({ cleanup: true });
      else if (!done) poll = setTimeout(observeReap, 15);
    };
    function stop() {
      if (invalid || done) return;
      invalid = true;
      chunks = [];
      clearTimeout(timeout);
      // One termination of this owned process group, never respawn. Do not
      // wait for a descendant retaining stdout on an already invalid run.
      signalGroup(child.pid, "SIGKILL");
      child.stdout.destroy();
      reap = setTimeout(() => finish({ cleanup: false }), REAP_MS);
      observeReap();
    }

    child.stdout.on("data", chunk => {
      if (invalid) return;
      size += chunk.length;
      if (size > MAX_STDOUT) stop();
      else chunks.push(chunk);
    });
    child.stdout.once("end", () => { eof = true; });
    child.stdout.once("error", stop);
    child.once("error", stop);
    child.once("exit", (code, signal) => { exit = { code, signal }; });
    child.once("close", (code, signal) => {
      closed = true;
      if (invalid) return;
      if (performance.now() > deadline || !eof || signal !== null || exit?.signal !== null || exit.code !== code ||
          (code !== 0 && code !== 2) || signalGroup(child.pid, 0) !== "absent") {
        stop();
        return;
      }
      finish({ cleanup: true, observed: [Buffer.concat(chunks, size), code] });
    });
    timeout = setTimeout(stop, timeoutMs);
    abort.addEventListener("abort", stop, { once: true });
    if (abort.aborted) stop();
  });
}

// One owner instance per persistent operator intake; pass a function that
// calls the existing intake.begin(). Only an explicit run requests a launch.
// cancel()/dispose() clear the panel synchronously and revoke delivery.
// Their barrier is true only if the panel reset and process cleanup succeeded.
// Returned statuses diagnose plumbing only; "delivered" is not verification.
export function createOwnedOperatorIntake({ launch, begin, timeoutMs = 60_000 }) {
  const command = grants.get(launch);
  if (!command || typeof begin !== "function" ||
      !Number.isSafeInteger(timeoutMs) || timeoutMs < 1 || timeoutMs > 120_000) {
    throw new TypeError("Invalid owner intake configuration");
  }
  grants.delete(launch);
  let tail = Promise.resolve(), active, disposal, disposed = false, cleanup = true;
  function retire() {
    const prior = active, draining = tail;
    active = undefined;
    prior?.abort();
    // The persistent intake clears immediately and replaces the old token.
    // Drop the replacement closure: clearing is not an owned launch.
    let cleared = false;
    try { cleared = typeof begin() === "function"; } catch { /* Report a failed reset. */ }
    return draining.then(() => cleared && cleanup);
  }
  return Object.freeze({
    run() {
      if (disposed || !cleanup) return Promise.resolve(disposed ? "disposed" : "cleanup_unconfirmed");
      const prior = active;
      const current = new AbortController();
      active = current;
      prior?.abort();
      let complete;
      try { complete = begin(); } catch { /* No untrusted error data goes to the panel. */ }
      if (typeof complete !== "function") {
        if (active === current) active = undefined;
        return Promise.resolve("intake_unavailable");
      }
      const attempt = tail.then(async () => {
        if (active !== current) return "superseded";
        const receipt = cleanup ? await collect(command, timeoutMs, current.signal) : { cleanup: false };
        cleanup = receipt.cleanup;
        if (active !== current) return "superseded";
        active = undefined;
        try {
          if (receipt.observed) return complete(...receipt.observed) === false ? "inactive" : "delivered";
          complete(new Uint8Array(), null);
        } catch {
          return "intake_unavailable";
        }
        return cleanup ? "unavailable" : "cleanup_unconfirmed";
      });
      tail = attempt;
      return attempt;
    },
    cancel() {
      return disposed ? disposal : retire();
    },
    dispose() {
      if (!disposed) {
        disposed = true;
        disposal = retire();
      }
      return disposal;
    },
  });
}
