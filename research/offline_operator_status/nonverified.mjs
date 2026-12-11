// Status projection only. Trusted ports accept injected same-run attestations.
// Nothing here admits, starts, retries, publishes, or tears down a process.
export const LANE = Object.freeze({ STOCK: "stock", FOREIGN: "foreign" });
const PENDING = "Pending · current evidence unavailable.";
const WITHHELD = "Evidence withheld.";
const FAILURE = Object.freeze({
  OFFLINE_LAUNCH_FAILED: "The offline review did not complete. Contact the workflow owner.",
  OFFLINE_HOST_UNSUPPORTED: "This host cannot run the offline review. Use the approved offline setup.",
  OFFLINE_LAUNCH_TIMED_OUT: "The offline review timed out. Contact the workflow owner.",
  OFFLINE_CHILD_NO_VALIDATED_RESULT: "The offline review ended without a validated result. Contact the workflow owner.",
});
const KIND = Object.freeze({ LAG: "lag", REFUSAL: "refusal", FAILURE: "failure" });
const encode = text => new TextEncoder().encode(text);
const paragraph = text => Object.freeze({ tag: "p", text });
const frames = [
  [0, KIND.LAG, { headline: PENDING, kind: "evidence" }, PENDING],
  [0, KIND.REFUSAL, { headline: WITHHELD, kind: "evidence" }, WITHHELD],
  ...Object.entries(FAILURE).map(([code, message]) => [2, KIND.FAILURE, { code, kind: "launch_failure", message }, message]),
].map(([exit, kind, record, text]) => ({ exit, kind, bytes: encode(JSON.stringify(record) + "\n"),
  model: paragraph(text) }));
const childRefusal = encode('{"authorizes_action":false,"status":"WITHHELD_UNVERIFIED"}');
const opaque = value => value !== null && typeof value === "object";
const epoch = () => Object.freeze(Object.create(null));
const fixed = (raw, expected) => ArrayBuffer.isView(raw) && raw instanceof Uint8Array &&
  raw.byteLength === expected.length && expected.every((byte, i) => raw[i] === byte);
const seq = value => Number.isSafeInteger(value) && value > 0;

export function createNonverifiedPresentation() {
  let live;
  // References have separate roles and are one-use across generations of
  // this instance. This is not authentication or durable replay protection.
  const refs = new WeakMap();
  const fresh = ref => opaque(ref) && !refs.has(ref);
  const claim = (ref, role) => refs.set(ref, role);
  const current = generation => live && live.generation === generation && !live.revoked && !live.invalid ? live : undefined;
  const reject = run => { run.invalid = true; return false; };

  function ownChild(run, child) {
    if (run.child) return run.child === child || reject(run);
    if (!fresh(child)) return false;
    claim(child, "child");
    run.child = child;
    return true;
  }
  function once(run, slot, ref) {
    if (run[slot] === ref) return false; // Duplicate observation, not another proof.
    if (run[slot]) return reject(run);
    if (!fresh(ref)) return false;
    claim(ref, slot);
    run[slot] = ref;
    return true;
  }

  const owner = Object.freeze({
    // Select a new display generation only; this does not permit a launch.
    begin(lane, wrapper) {
      if ((lane !== LANE.STOCK && lane !== LANE.FOREIGN) || !fresh(wrapper)) return null;
      claim(wrapper, "wrapper");
      const generation = epoch();
      claim(generation, "generation");
      live = { generation, lane, wrapper, revoked: false, invalid: false, delivered: false, frame: null,
        stockSeal: null, foreignSeal: null, lagProof: null, child: null, refusalReceipt: null };
      return generation;
    },
    revoke(generation) {
      const run = current(generation);
      if (!run) return false;
      run.revoked = true;
      return true;
    },
    take(generation) {
      const run = current(generation);
      if (!run || !run.frame || run.delivered) return null;
      const ready = run.frame.kind === KIND.FAILURE ||
        (run.frame.kind === KIND.LAG && run.lane === LANE.STOCK && run.stockSeal && run.lagProof) ||
        (run.frame.kind === KIND.REFUSAL && run.lane === LANE.FOREIGN && run.foreignSeal && run.refusalReceipt);
      if (!ready) return null;
      run.delivered = true;
      return run.frame.model; // One fixed text node; no proof, IDs, control or authority.
    },
  });

  const wrapperObserver = Object.freeze({
    // Report the entire observed stdout and actual terminal status from one
    // wrapper instance. Nonfinal chunks are not complete observations.
    complete(generation, wrapper, raw, eof, exit) {
      const run = current(generation);
      if (!run || wrapper !== run.wrapper || eof !== true) return false;
      const frame = frames.find(item => exit === item.exit && fixed(raw, item.bytes));
      if (!frame || (frame.kind === KIND.LAG && run.lane !== LANE.STOCK) ||
          (frame.kind === KIND.REFUSAL && run.lane !== LANE.FOREIGN)) return reject(run);
      if (run.frame) return run.frame === frame ? false : reject(run);
      run.frame = frame;
      return true;
    },
  });

  const stockCoverage = Object.freeze({
    closed(generation, independentlyVerifiedSeal) {
      const run = current(generation);
      return Boolean(run && run.lane === LANE.STOCK && opaque(independentlyVerifiedSeal) &&
        once(run, "stockSeal", independentlyVerifiedSeal));
    },
  });
  const lagWitness = Object.freeze({
    // Independent lineage/pointer checks happen upstream of this port.
    verified(generation, witness, status, publicationSeq, writerSeq, verifiedPrefix, unchangedPointer, packetPresent) {
      const run = current(generation);
      return Boolean(run && run.lane === LANE.STOCK && opaque(witness) && status === "PUBLICATION_LAG" &&
        seq(publicationSeq) && seq(writerSeq) && writerSeq > publicationSeq && verifiedPrefix === true &&
        unchangedPointer === true && packetPresent === false && once(run, "lagProof", witness));
    },
  });

  const recipientObserver = Object.freeze({
    // This port is only for a separately witnessed actual-recipient receipt,
    // never launch-wrapper bytes or an inferred result.
    refused(generation, child, receipt, exit, raw, acceptedIngressBytes) {
      const run = current(generation);
      if (!run || run.lane !== LANE.FOREIGN || !opaque(child) || !opaque(receipt) || child === receipt ||
          exit !== 2 || acceptedIngressBytes !== 0 || !fixed(raw, childRefusal) ||
          (!fresh(receipt) && run.refusalReceipt !== receipt) || !ownChild(run, child)) return false;
      return once(run, "refusalReceipt", receipt);
    },
  });
  const foreignCoverage = Object.freeze({
    closed(generation, child, independentlyVerifiedSeal) {
      const run = current(generation);
      if (!run || run.lane !== LANE.FOREIGN || !opaque(child) || !opaque(independentlyVerifiedSeal) ||
          child === independentlyVerifiedSeal || (!fresh(independentlyVerifiedSeal) &&
          run.foreignSeal !== independentlyVerifiedSeal) || !ownChild(run, child)) return false;
      return once(run, "foreignSeal", independentlyVerifiedSeal);
    },
  });

  return Object.freeze({ owner, wrapperObserver, stockCoverage, lagWitness, recipientObserver, foreignCoverage });
}
