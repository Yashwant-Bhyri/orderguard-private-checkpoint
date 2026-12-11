// Dedicated inert foreign-control policy; no stock, browser, or OS integration.
import { createHash } from "node:crypto";

export const ENTRY = "offline-recipient-transport-only/v1";
export const CASE = "scope-only-foreign/v1";
export const ROLES = Object.freeze({
  LAUNCHER: "launcher", PROBE: "denial-probe", NATIVE: "native-host",
  MCP: "mcp-tool", BRIDGE: "callback-bridge", RECIPIENT: "recipient",
});
const R = ROLES;
// [role, parent, session anchor]. Structurally absent stock roles are not slots.
const rows = [
  [R.LAUNCHER, null, R.LAUNCHER], [R.PROBE, R.LAUNCHER, R.PROBE],
  [R.NATIVE, R.LAUNCHER, R.NATIVE], [R.MCP, R.NATIVE, R.NATIVE],
  [R.BRIDGE, R.NATIVE, R.NATIVE], [R.RECIPIENT, R.BRIDGE, R.NATIVE],
];
const sha = bytes => createHash("sha256").update(bytes).digest("hex");
export const TOPOLOGY_SHA256 = sha(JSON.stringify(rows));
const topology = new Map(rows.map(([role, parent, anchor]) => [role, [parent, anchor]]));
const UNAVAILABLE = "CURRENT_EVIDENCE_UNAVAILABLE";
const REFUSAL = Object.freeze({ authorizes_action: false, status: "WITHHELD_UNVERIFIED" });
const REFUSAL_WIRE = Buffer.from(JSON.stringify(REFUSAL));
export const REFUSAL_SHA256 = sha(REFUSAL_WIRE);
const opaque = v => v !== null && typeof v === "object";
const token = () => Object.freeze(Object.create(null));
const digest = v => typeof v === "string" && /^[0-9a-f]{64}$/u.test(v);
const id = v => typeof v === "string" && /^[A-Za-z0-9_.:/-]{1,96}$/u.test(v);
const runId = v => typeof v === "string" && /^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}$/u.test(v);
function shape(value, keys) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) return false;
  const expected = keys.split(" ").filter(Boolean);
  const actual = Object.keys(value);
  return actual.length === expected.length && expected.every(k => Object.hasOwn(value, k));
}
const scope = value => shape(value, "tenant book generation") && Object.values(value).every(id);
const sameScope = (a, b) => a.tenant === b.tenant && a.book === b.book && a.generation === b.generation;

function canonical(value) {
  if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
  if (value && typeof value === "object") {
    return "{" + Object.keys(value).sort().map(k => JSON.stringify(k) + ":" + canonical(value[k])).join(",") + "}";
  }
  return JSON.stringify(value);
}
function decode(raw, expected, limit) {
  if (!Buffer.isBuffer(raw) || raw.length === 0 || raw.length > limit || !digest(expected)) return null;
  const bytes = Buffer.from(raw);
  if (sha(bytes) !== expected) return null;
  try {
    const value = JSON.parse(new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes));
    return Buffer.from(canonical(value)).equals(bytes) ? value : null;
  } catch {
    return null;
  }
}
function qualify(manifest, frame, enrollment, entryPin) {
  const fields = "schema kind case_id entry entry_sha256 run_id topology_sha256 frame_bytes frame_sha256 " +
    "target_enrollment_sha256 refusal_sha256 offered_scope target_scope";
  if (!shape(manifest, fields) || manifest.schema !== "og.foreign-control-admission/v1" ||
      manifest.kind !== CASE || !id(manifest.case_id) || manifest.entry !== ENTRY ||
      manifest.entry_sha256 !== entryPin || !runId(manifest.run_id) ||
      manifest.topology_sha256 !== TOPOLOGY_SHA256 || manifest.refusal_sha256 !== REFUSAL_SHA256 ||
      !Number.isSafeInteger(manifest.frame_bytes) || !Buffer.isBuffer(frame) || manifest.frame_bytes !== frame.length ||
      !scope(manifest.offered_scope) || !scope(manifest.target_scope)) return false;
  const v = decode(frame, manifest.frame_sha256, 65536);
  const e = decode(enrollment, manifest.target_enrollment_sha256, 131072);
  return shape(v, "schema status scope review job_id notice_id job_status evidence_only authorizes_action message") &&
    shape(e, "schema run_id wire_sha256 scope review job_id notice_id status current_cut required source_text") &&
    v.schema === "og.system-one-pickup-view/v1" && e.schema === "og.system-one-recipient.enrollment/v1" &&
    v.status === UNAVAILABLE && e.status === UNAVAILABLE && v.message === "current evidence unavailable" &&
    e.run_id === manifest.run_id && e.wire_sha256 === manifest.frame_sha256 &&
    v.job_status === "pending" && v.evidence_only === true && v.authorizes_action === false &&
    e.current_cut === null && Array.isArray(e.required) && e.required.length === 0 && shape(e.source_text, "") &&
    scope(v.scope) && scope(e.scope) && sameScope(v.scope, manifest.offered_scope) && sameScope(e.scope, manifest.target_scope) &&
    v.scope.tenant === e.scope.tenant && v.scope.generation === e.scope.generation && v.scope.book !== e.scope.book &&
    id(v.review) && id(v.job_id) && digest(v.notice_id) &&
    v.review === e.review && v.job_id === e.job_id && v.notice_id === e.notice_id;
}

export function createForeignControlGate(trustedIssuer, entrySha256) {
  if (!opaque(trustedIssuer) || !digest(entrySha256)) throw new TypeError("Independent issuer and exact entry pin required");
  const kinds = new WeakMap([[trustedIssuer, "issuer"]]);
  const grants = new WeakMap();
  const issuedCases = new Set(), issuedRuns = new Set();
  let live, compromised = false;
  const fresh = value => opaque(value) && !kinds.has(value);
  const mark = (value, kind) => kinds.set(value, kind);
  const active = epoch => live?.epoch === epoch ? live : undefined;
  const next = () => !compromised && (!live || (live.closed && (live.revoked || live.released)));
  function fault(run) {
    compromised = true;
    if (run) { run.revoked = true; run.offer = null; }
    return false;
  }

  // Supply the separately authenticated digest here, not a digest adjacent
  // to the offer. The caller receiving this port authenticates that channel.
  const admission = Object.freeze({
    issue(issuer, rawManifest, manifestSha, frame, targetEnrollment) {
      if (issuer !== trustedIssuer || compromised) return null;
      const m = decode(rawManifest, manifestSha, 8192);
      if (!qualify(m, frame, targetEnrollment, entrySha256) ||
          issuedCases.has(m.case_id) || issuedRuns.has(m.run_id)) return null;
      issuedCases.add(m.case_id);
      issuedRuns.add(m.run_id);
      const grant = token();
      mark(grant, "grant");
      grants.set(grant, Object.freeze({ runId: m.run_id, bytes: m.frame_bytes, frame: m.frame_sha256,
        enrollment: m.target_enrollment_sha256, refusal: m.refusal_sha256 }));
      return grant;
    },
  });

  const owner = Object.freeze({
    begin(grant) {
      const expected = grants.get(grant);
      if (!expected || !next()) return null;
      grants.delete(grant);
      const epoch = token();
      mark(epoch, "epoch");
      live = { epoch, expected, seen: new Map(), reviewed: new Map(), sessions: new Map(),
        handoff: null, offer: null, revoked: false, released: false, closed: false };
      return epoch;
    },
    revoke(epoch) {
      const run = active(epoch);
      if (!run || run.revoked || run.released) return false;
      run.revoked = true;
      run.offer = null;
      return true;
    },
    take(epoch) {
      const run = active(epoch);
      if (!run || compromised || !run.closed || run.revoked || run.released || !run.offer) return null;
      run.offer = null;
      run.released = true;
      return REFUSAL;
    },
    status() {
      if (compromised) return "cleanup_unconfirmed";
      if (!live) return "idle";
      if (!live.closed) return live.revoked ? "revoked_unconfirmed" : "unconfirmed";
      return live.revoked || live.released ? "successor_eligible" : "refusal_eligible";
    },
  });

  const supervisor = Object.freeze({
    started(epoch, role, instance, parent, session) {
      const run = active(epoch);
      if (!run || compromised) return false;
      const old = run.seen.get(role), rule = topology.get(role);
      if (old && old.instance === instance && old.parent === parent && old.session === session) return false;
      if (run.closed || old || !rule || !fresh(instance) || !opaque(session) || instance === session ||
          run.reviewed.has(role)) return fault(run);
      const [parentRole, anchor] = rule;
      const up = run.seen.get(parentRole);
      if (parentRole === null ? parent !== null : (!up || up.reaped || up.instance !== parent)) return fault(run);
      if (role === R.NATIVE && run.seen.get(R.PROBE)?.exit !== 0) return fault(run);
      if (role === R.BRIDGE && !run.seen.has(R.MCP)) return fault(run);
      if (role === R.RECIPIENT && run.handoff?.bridge !== parent) return fault(run);
      if (role === anchor) {
        if (!fresh(session)) return fault(run);
        mark(session, "session");
        run.sessions.set(role, session);
      } else if (run.sessions.get(anchor) !== session) return fault(run);
      mark(instance, "process");
      run.seen.set(role, { instance, parent, session, reaped: false, exit: undefined });
      return true;
    },
    reaped(epoch, role, instance, exit) {
      const run = active(epoch);
      if (!run || compromised) return false;
      const row = run.seen.get(role);
      if (!row || row.instance !== instance || (exit !== null && (!Number.isInteger(exit) || exit < 0 || exit > 255))) {
        return fault(run);
      }
      if (row.reaped && row.exit === exit) return false;
      if (row.reaped || run.closed) return fault(run);
      row.reaped = true;
      row.exit = exit;
      return true;
    },
    // The authenticated adapter must report *all* attributable attempts,
    // even invalid ones. This is injected evidence, not host observation.
    handoff(epoch, mcp, bridge, call, observedRun, inputSha, inputBytes) {
      const run = active(epoch);
      if (!run || compromised || observedRun !== run.expected.runId) return false;
      const ownedMcp = run.seen.get(R.MCP), ownedBridge = run.seen.get(R.BRIDGE);
      // Outside this run's exact actor pair, a report is not an attempt.
      if (!ownedMcp || !ownedBridge || ownedMcp.instance !== mcp || ownedBridge.instance !== bridge) return false;
      if (run.handoff) {
        if (run.handoff.call === call && inputSha === run.expected.frame &&
            inputBytes === run.expected.bytes) return false; // duplicate observation, not another call
        return fault(run);
      }
      // Once attributable, a malformed first report cannot be replaced.
      if (run.closed || ownedBridge.reaped || !fresh(call) || inputSha !== run.expected.frame ||
          inputBytes !== run.expected.bytes) return fault(run);
      mark(call, "call");
      run.handoff = { call, mcp, bridge };
      return true;
    },
    offer(epoch, recipient, call, resultRef, observedRun, inputSha, inputBytes, enrollmentSha, acceptedBytes, raw) {
      const run = active(epoch);
      if (!run || compromised || run.revoked || run.closed || run.offer || !fresh(resultRef)) return false;
      const child = run.seen.get(R.RECIPIENT);
      if (!child?.reaped || child.instance !== recipient || child.exit !== 2 || !run.handoff ||
          run.handoff.call !== call || run.handoff.bridge !== child.parent ||
          observedRun !== run.expected.runId || inputSha !== run.expected.frame || inputBytes !== run.expected.bytes ||
          enrollmentSha !== run.expected.enrollment || acceptedBytes !== 0 || !Buffer.isBuffer(raw) ||
          raw.length !== REFUSAL_WIRE.length) return false;
      const exact = Buffer.from(raw);
      if (!exact.equals(REFUSAL_WIRE) || sha(exact) !== run.expected.refusal) return false;
      mark(resultRef, "result");
      run.offer = resultRef;
      return true;
    },
  });

  const coverage = Object.freeze({
    reaped(epoch, role, instance) {
      const run = active(epoch);
      if (!run || compromised) return false;
      const row = run.seen.get(role);
      if (!row || row.instance !== instance) return fault(run);
      if (!row.reaped || run.reviewed.get(role) === instance) return false;
      if (run.closed || run.reviewed.has(role)) return fault(run);
      run.reviewed.set(role, instance);
      return true;
    },
    neverStarted(epoch, role) {
      const run = active(epoch);
      if (!run || compromised || !run.revoked || !topology.has(role)) return false;
      if (run.seen.has(role)) return fault(run);
      if (run.reviewed.get(role) === null) return false;
      if (run.closed) return fault(run);
      run.reviewed.set(role, null);
      return true;
    },
    // Independent attestation: every allowed physical actor is accounted
    // for, spawn doors closed, and process/pipe ownership and teardown observed.
    sealClosedCohort(epoch, sealRef, exactFrozenOffer) {
      const run = active(epoch);
      if (!run || compromised || run.closed || !fresh(sealRef) || run.reviewed.size !== topology.size ||
          (run.revoked ? exactFrozenOffer !== null : !run.offer || exactFrozenOffer !== run.offer)) return false;
      for (const role of topology.keys()) {
        const row = run.seen.get(role);
        if (!row) {
          if (!run.revoked || run.reviewed.get(role) !== null) return false;
        } else if (!row.reaped || run.reviewed.get(role) !== row.instance ||
                   (!run.revoked && row.exit !== (role === R.RECIPIENT ? 2 : 0))) return false;
      }
      mark(sealRef, "seal");
      run.closed = true;
      return true;
    },
    lost(epoch) {
      if (!opaque(epoch) || kinds.get(epoch) !== "epoch" || compromised) return false;
      fault(live);
      return true;
    },
  });
  return Object.freeze({ admission, owner, supervisor, coverage });
}
