import { MODE, createInertMixedPaneCutoff } from "../offline_operator_deadline/mixed_pane_cutoff.mjs";

const RECORDED = Object.freeze({ tag: "p", text: "Verified at the recorded cut. Current status not checked." });
const VERIFIED_INPUT = "Pending · verified current evidence.";
const LAG = "Pending · current evidence unavailable.";
const EMPTY = Object.freeze([]);

export { MODE };

/**
 * Synthetic initial display copy only. The caller does not supply a reader,
 * rows, or a "verified" flag: every input snapshot comes from this privately
 * instantiated accepted mixed pane, after its exact admission and deadline.
 */
export function createInertRecordedCutPane(enrollment) {
  const { owner, verified, lag, continuity, cleanup, reader: source } = createInertMixedPaneCutoff(enrollment);
  let last, presented;
  function snapshot() {
    const admitted = source.snapshot();
    if (admitted === last) return presented;
    const rows = admitted.rows;
    let copy = rows === null ? null : EMPTY;
    if (rows?.length === 4 &&
        rows[0].tag === "p" && rows[0].text === VERIFIED_INPUT &&
        rows[1].tag === "p" && rows[2].tag === "pre" && rows[3].tag === "pre") {
      // Keep the exact frozen cut row and literal quote nodes the accepted
      // pane produced. This fixed message cannot originate in the wire.
      copy = Object.freeze([RECORDED, rows[1], rows[2], rows[3]]);
    } else if (rows?.length === 1 && rows[0].tag === "p" && rows[0].text === LAG) {
      copy = rows;
    }
    // Unknown, absent or unsupported is empty, never a lag inference.
    presented = Object.freeze({ rows: copy, publications: admitted.publications });
    last = admitted;
    return presented;
  }
  const reader = Object.freeze({ read: () => snapshot().rows, snapshot });
  return Object.freeze({ owner, verified, lag, continuity, cleanup, reader });
}
