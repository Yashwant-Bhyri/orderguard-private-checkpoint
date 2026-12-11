// Local operator presentation. This renders an already-validated launcher
// card only; it neither processes raw transport nor authorizes a review.
const HEADLINES = {
  verified: "Pending · verified current evidence.",
  pending: "Pending · current evidence unavailable.",
  withheld: "Evidence withheld.",
};
const FAILURES = new Map([
  ["OFFLINE_LAUNCH_FAILED", "The offline review did not complete. Contact the workflow owner."],
  ["OFFLINE_HOST_UNSUPPORTED", "This host cannot run the offline review. Use the approved offline setup."],
  ["OFFLINE_LAUNCH_TIMED_OUT", "The offline review timed out. Contact the workflow owner."],
  ["OFFLINE_CHILD_NO_VALIDATED_RESULT", "The offline review ended without a validated result. Contact the workflow owner."],
]);
const hasExact = (obj, keys) => obj !== null && typeof obj === "object" &&
  Object.keys(obj).length === keys.length && keys.every(key => Object.hasOwn(obj, key));
const uint = value => Number.isSafeInteger(value) && value >= 0;
const exactSpan = row => hasExact(row, ["start", "end", "quote"]) &&
  uint(row.start) && uint(row.end) && typeof row.quote === "string" &&
  row.quote.length > 0 && row.quote.length <= 4096 && !/[^ -~]/u.test(row.quote) &&
  row.end - row.start === row.quote.length;

export function replaceOperatorCard(container, result) {
  // Clear first. A late refusal, failure, or unsupported card must never
  // preserve an older verified quote. No HTML parser, anchors or linkifier.
  container.replaceChildren();
  const document = container.ownerDocument;
  function text(tag, content) {
    const element = document.createElement(tag);
    element.textContent = content;
    return element;
  }
  if (hasExact(result, ["kind", "code", "message"]) && result.kind === "launch_failure" &&
      FAILURES.has(result.code) && FAILURES.get(result.code) === result.message) {
    container.replaceChildren(text("p", result.message));
    return;
  }
  if (hasExact(result, ["kind", "headline"]) && result.kind === "evidence" &&
      [HEADLINES.pending, HEADLINES.withheld].includes(result.headline)) {
    container.replaceChildren(text("p", result.headline));
    return;
  }
  if (hasExact(result, ["kind", "headline", "committed_seq", "effective_tick", "required"]) &&
      result.kind === "evidence" && result.headline === HEADLINES.verified &&
      uint(result.committed_seq) && result.committed_seq > 0 && uint(result.effective_tick) &&
      Array.isArray(result.required) && result.required.length === 2 &&
      exactSpan(result.required[0]) && exactSpan(result.required[1])) {
    container.replaceChildren(
      text("p", result.headline),
      text("p", `Sequence ${result.committed_seq} · tick ${result.effective_tick}`),
      ...result.required.map(row => text("pre", `[${row.start},${row.end}) ${row.quote}`)),
    );
    return;
  }
  container.replaceChildren(text("p", "No validated result."));
}

// Connect asynchronous results only through this per-container controller.
// Token identities are local, not a public run ID or source of authority.
export function createOperatorSurface(container) {
  let active;
  return Object.freeze({
    begin() {
      active = Symbol();
      container.replaceChildren();
      return active;
    },
    complete(token, result) {
      if (active === undefined || token !== active) return false;
      active = undefined;
      replaceOperatorCard(container, result);
      return true;
    },
  });
}
